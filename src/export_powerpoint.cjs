/** Build the final editable, audience-only PowerPoints from source and results.
 * Requires Node.js, the packages in package.json, and Chrome/Chromium.
 * Chrome supplies layout measurements; no slide screenshots enter the PPTX.
 * Text, diagrams, tables, and all charts are native PowerPoint objects.
 */
const fs = require('node:fs');
const path = require('node:path');
const os = require('node:os');
const {spawnSync} = require('node:child_process');
const {pathToFileURL} = require('node:url');
const pptxgen = require('pptxgenjs');
const {chromium} = require('playwright');
const JSZip = require('jszip');
const ROOT = path.resolve(__dirname, '..');
const THEME = {dk1:'17333B',lt1:'FFFFFF',dk2:'496169',lt2:'EEF5F5',accent1:'177780',accent2:'9A3847',accent3:'C6933C',accent4:'60737A',accent5:'B7D9DC',accent6:'28464E',hlink:'177780',folHlink:'9A3847'};
const esc = s => String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&apos;'}[c]));
const inch = px => px / 96;
const pt = px => Math.round(px * 1.5) / 2;
const csv = name => {
 const lines=fs.readFileSync(path.join(ROOT,'results',name+'.csv'),'utf8').trim().split(/\r?\n/);
 const header=lines.shift().split(',');
 return lines.map(line=>Object.fromEntries(line.split(',').map((v,i)=>[header[i],v])));
};

async function inspect(page, minutes, layoutDir) {
 await page.goto(pathToFileURL(path.join(layoutDir,`slides-${minutes}.html`)).href);
 await page.addStyleTag({content:'.slide{display:block!important;position:relative!important;transform:none!important}.stage{width:1280px!important;height:auto!important;margin:0!important}'});
 return await page.locator('.slide').evaluateAll(slides=>slides.map((s,index)=>{
  const origin=s.getBoundingClientRect();
  const rect=e=>{const r=e.getBoundingClientRect();return{x:r.x-origin.x,y:r.y-origin.y,w:r.width,h:r.height}};
  const color=v=>{const c=v.match(/[\d.]+/g);return c&&!(c.length===4&&+c[3]===0)?c.slice(0,3).map(n=>(+n).toString(16).padStart(2,'0')).join('').toUpperCase():null};
  const style=e=>{const c=getComputedStyle(e);return{fontSize:parseFloat(c.fontSize),color:color(c.color),bold:+c.fontWeight>=600,align:c.textAlign}};
  const backgrounds=[];const fragments=[];const lists=[];const charts=[];const tables=[];
  for(const e of s.querySelectorAll('*')){
   if(e.closest('svg,table'))continue;
   const c=getComputedStyle(e),r=rect(e),fill=color(c.backgroundColor);
   if(fill&&r.w&&r.h) backgrounds.push({...r,fill});
   if(parseFloat(c.borderBottomWidth)>0)backgrounds.push({...r,y:r.y+r.h,h:0,line:color(c.borderBottomColor)});
  }
  const excluded='svg,table,li,h1,.subtitle,.kicker,.foot,.folio';
  const walker=document.createTreeWalker(s,NodeFilter.SHOW_TEXT);
  let node;
  while(node=walker.nextNode()){
   if(node.parentElement.closest(excluded)||!node.textContent.trim())continue;
   const css=style(node.parentElement);let groups=[];
   for(let j=0;j<node.length;j++){
    const r=document.createRange();r.setStart(node,j);r.setEnd(node,j+1);const b=r.getBoundingClientRect();
    if(!b.width||!b.height)continue;
    const prev=groups.at(-1);let ch=node.textContent[j];
    if(ch==='\n'||ch==='\t')ch=' ';
    if(prev&&Math.abs(prev.y-(b.y-origin.y))<1){prev.text+=ch;prev.w=b.right-origin.x-prev.x;}
    else groups.push({text:ch,x:b.x-origin.x,y:b.y-origin.y,w:b.width,h:b.height});
   }
   for(const g of groups)if(g.text.trim())fragments.push({...g,...css});
  }
  for(const li of s.querySelectorAll('li')){
   const runs=[];const walk=document.createTreeWalker(li,NodeFilter.SHOW_TEXT);let n;
   while(n=walk.nextNode())if(n.textContent)runs.push({text:n.textContent,...style(n.parentElement)});
   lists.push({...rect(li),...style(li),runs});
  }
  for(const svg of s.querySelectorAll('svg.bar-chart')) charts.push({...rect(svg),...JSON.parse(svg.dataset.chart)});
  for(const table of s.querySelectorAll('table'))tables.push({...rect(table),rows:[...table.rows].map(r=>[...r.cells].map(c=>c.innerText)),widths:[...table.rows[0].cells].map(c=>rect(c).w)});
  const item=sel=>{const e=s.querySelector(sel);return {...rect(e),...style(e),text:e.innerText}};
  return {index:index+1,background:color(getComputedStyle(s).backgroundColor),title:item('h1'),subtitle:item('.subtitle'),kicker:item('.kicker'),footer:item('.foot'),backgrounds,fragments,lists,charts,tables,rolling:s.querySelector('img.figure')?rect(s.querySelector('img.figure')):null};
 }));
}

async function finalize(file, chartSources) {
 const zip=await JSZip.loadAsync(fs.readFileSync(file));
 for(const name of Object.keys(zip.files).filter(n=>/^ppt\/theme\/theme\d+\.xml$/.test(n))){
  let xml=await zip.file(name).async('string');
  xml=xml.replace(/<a:clrScheme\b[^>]*>[\s\S]*?<\/a:clrScheme>/,`<a:clrScheme name="Beyond Beta">${Object.entries(THEME).map(([k,v])=>`<a:${k}><a:srgbClr val="${v}"/></a:${k}>`).join('')}</a:clrScheme>`);
  zip.file(name,xml);
 }
 // Put a readable source outside each embedded worksheet's plotted ranges.
 const chartRels=Object.keys(zip.files).filter(n=>/^ppt\/charts\/_rels\/chart\d+\.xml\.rels$/.test(n)).sort((a,b)=>+a.match(/chart(\d+)/)[1]-+b.match(/chart(\d+)/)[1]);
 for(const [number,source] of chartSources.entries()){
  const chart=await zip.file(chartRels[number]).async('string');
  const target=chart.match(/Target="([^\"]+\.xlsx)"/)[1];
  const name=path.posix.normalize('ppt/charts/'+target);
  const book=await JSZip.loadAsync(await zip.file(name).async('nodebuffer'));
  let sheet=await book.file('xl/worksheets/sheet1.xml').async('string');
  const nums=[...sheet.matchAll(/<row\b[^>]*\br="(\d+)"/g)].map(m=>+m[1]);const row=Math.max(...nums)+3;
  if(source.dates){
   sheet=sheet.replace(/(<row\b[^>]*\br="(\d+)"[^>]*>)([\s\S]*?)(<\/row>)/g,(all,open,n,body,close)=>{const value=+n===1?'Month (YYYY-MM)':source.dates[+n-2];return value?open+body+`<c r="E${n}" t="inlineStr"><is><t>${esc(value)}</t></is></c>`+close:all;});
  }
  const sourceText=typeof source==='string'?source:source.text;
  sheet=sheet.replace('</sheetData>',`<row r="${row}"><c r="A${row}" t="inlineStr"><is><t>${esc(sourceText)}</t></is></c></row></sheetData>`);
  sheet=sheet.replace(/<dimension ref="[^"]+"\/>/,'');
  book.file('xl/worksheets/sheet1.xml',sheet);zip.file(name,await book.generateAsync({type:'nodebuffer'}));
 }
 for(const name of Object.keys(zip.files))if(zip.files[name].dir)delete zip.files[name];
 fs.writeFileSync(file,await zip.generateAsync({type:'nodebuffer',compression:'DEFLATE'}));
}

async function build(data, minutes) {
 const pres=new pptxgen();pres.layout='LAYOUT_WIDE';
 pres.author='Arya Desai, Ayush Mehrotra, Mridul Iyer';pres.subject='Data Challenge 10: industry returns and financial factor models';
 pres.title=`Beyond Beta — ${minutes}-minute presentation`;pres.company='Team 14';pres.lang='en-US';
 pres.theme={headFontFace:'Arial',bodyFontFace:'Arial',lang:'en-US'};
 const C=pres.SchemeColor;
 const scheme=hex=>{const map={'17333B':C.text1,FFFFFF:C.background1,496169:C.text2,EEF5F5:C.background2,177780:C.accent1,'9A3847':C.accent2,C6933C:C.accent3,'60737A':C.accent4,B7D9DC:C.accent5,'28464E':C.accent6};return map[hex]||hex};
 const geom=r=>({x:inch(r.x),y:inch(r.y),w:inch(r.w),h:inch(r.h)});
 const chartSources=[];let currentSection='';
 for(const d of data){
  const section=minutes===20?(d.index<=5?'Mridul | Slides 1–5':d.index<=10?'Arya | Slides 6–10':'Ayush | Slides 11–16'):(d.index===1?'Question and design':'Result');
  if(section!==currentSection){pres.addSection({title:section});currentSection=section;}
  const master=`Frame ${minutes}-${d.index}`;
  // Named placeholders preserve the canonical geometry and theme for restyling.
  const objects=['title','subtitle','kicker'].map(name=>({placeholder:{options:{name,type:name==='title'?'title':'body',...geom(d[name]),h:inch(d[name].h+7),fontSize:pt(d[name].fontSize),bold:d[name].bold,color:scheme(d[name].color),margin:0,breakLine:false,valign:'top',align:'left'},text:''}}));
  objects.push({text:{text:d.footer.text,options:{...geom(d.footer),h:.2,fontSize:10,color:scheme(d.footer.color),margin:0,isTextBox:true,objectName:'Source footer'}}});
  pres.defineSlideMaster({title:master,background:{color:scheme(d.background)},objects,slideNumber:{x:12.15,y:7.04,w:.55,h:.2,fontSize:10,color:scheme(d.footer.color),margin:0,align:'right'}});
  const slide=pres.addSlide({masterName:master,sectionTitle:section});
  for(const name of ['title','subtitle','kicker'])slide.addText(d[name].text,{placeholder:name,align:'left',objectName:name[0].toUpperCase()+name.slice(1)});
  for(const b of d.backgrounds){
   if(b.line)slide.addShape(pres.ShapeType.line,{...geom(b),line:{color:scheme(b.line),width:.6},objectName:'Row divider'});
   else slide.addShape(pres.ShapeType.rect,{...geom(b),line:{transparency:100},fill:{color:scheme(b.fill)},objectName:'Diagram panel'});
  }
  for(const f of d.fragments){
   slide.addText(f.text,{...geom(f),w:inch(f.w+5),h:inch(f.h+3),fontSize:pt(f.fontSize),bold:f.bold,color:scheme(f.color),margin:0,valign:'mid',wrap:false,breakLine:false,isTextBox:true,objectName:'Explanation'});
  }
  for(const li of d.lists){
   slide.addText(li.runs.map(r=>r.text).join(''),{x:inch(li.x-22),y:inch(li.y+1),w:inch(li.w+22),h:inch(li.h+8),fontSize:pt(li.fontSize),color:scheme(li.color),margin:0,valign:'top',bullet:{indent:20},hanging:4,paraSpaceAfter:0,breakLine:false,isTextBox:true,objectName:'Bullet point'});
  }
  for(const t of d.tables){
   const table=t.rows.map((r,i)=>r.map((text,j)=>({text,options:{bold:i===0,align:j===0?'left':'right',color:i===0?C.text2:C.text1,fill:i===0?C.background2:C.background1,fontSize:i===0?15:18}})));
   slide.addTable(table,{...geom(t),colW:t.widths.map(inch),rowH:inch(t.h/t.rows.length),margin:[.12,.17,.12,.17],border:{type:'solid',pt:.5,color:'DBE5E6'},color:C.text1,fontSize:18,autoPage:false,objectName:'GRS results'});
  }
  for(const c of d.charts){
   slide.addText(c.title,{x:inch(c.x),y:inch(c.y),w:inch(c.w),h:.35,fontSize:17,bold:true,color:C.text1,margin:0,isTextBox:true,objectName:'Chart heading'});
   slide.addChart(pres.ChartType.bar,[{name:c.title,labels:c.labels,values:c.values}],{
    x:inch(c.x),y:inch(c.y)+.4,w:inch(c.w),h:inch(c.h)-.4,barDir:'bar',catAxisLabelFontSize:18,valAxisLabelFontSize:11,
    catAxisLabelFontFace:'+mn-lt',valAxisLabelFontFace:'+mn-lt',dataLabelFormatCode:'0.'+'0'.repeat(c.digits),dataLabelBkgrdColor:C.background1,
    dataLabelPosition:'outEnd',dataLabelColor:C.text1,dataLabelFontFace:'+mn-lt',dataLabelFontSize:18,showValue:true,showLegend:false,
    chartColors:c.colors.map(x=>x.replace('#','')),showTitle:false,showBorder:false,showCatName:false,
    valAxisMinVal:0,valAxisMaxVal:c.maximum,valAxisMajorUnit:c.maximum,catAxisLineShow:false,valAxisLineShow:false,
    catAxisLabelColor:C.text1,valAxisLabelColor:C.accent4,catGridLine:{style:'none'},valGridLine:{style:'none'},
    catAxisLabelPos:'low',catAxisOrientation:'maxMin',showShadow:false,gapSizePct:95,showMarker:false,
    showCatName:false,showSerName:false,objectName:'Editable comparison chart'
   });
   chartSources.push('Source: Team 14 results/summary.json; '+c.title+'. Equal average across ten industry regressions. '+(c.title.includes('R²')?'Full sample 2000–2025.':'Evaluation 2015–2025.'));
  }
  if(d.rolling){
   const r=d.rolling,rows=csv('rolling');
   slide.addText('60-month FF5 market slopes with 95% uncertainty limits',{x:inch(r.x),y:inch(r.y),w:inch(r.w),h:.24,fontSize:12,color:C.text1,margin:0,isTextBox:true,objectName:'Chart heading'});
   for(const [i,[industry,title]] of [['HiTec','High technology'],['Enrgy','Energy'],['Utils','Utilities'],['Durbl','Consumer durables']].entries()){
    const subset=rows.filter(x=>x.industry===industry);const labels=subset.map((x,j)=>j%60===0?x.month.slice(0,4):'');
    const x=inch(r.x)+(i%2)*inch(r.w/2),y=inch(r.y)+.28+Math.floor(i/2)*inch((r.h-32)/2);
    const series=[['beta','Market beta'],['low','Lower 95% limit'],['high','Upper 95% limit']].map(([key,name])=>({name,labels,values:subset.map(x=>+x[key])}));
    slide.addChart(pres.ChartType.line,series,{x,y,w:inch(r.w/2)-.08,h:inch((r.h-32)/2)-.07,
      showTitle:true,title,titleFontFace:'+mj-lt',titleFontSize:12,titleColor:C.text1,showLegend:false,
      chartColors:[THEME.accent1,'BDD2D3','BDD2D3'],lineSize:1,lineDataSymbol:'none',showMarker:false,showValue:false,
      catAxisLabelFontFace:'+mn-lt',valAxisLabelFontFace:'+mn-lt',catAxisLabelFontSize:9,valAxisLabelFontSize:9,
      catAxisLabelColor:C.accent4,valAxisLabelColor:C.accent4,catAxisLabelRotate:0,catAxisLabelFrequency:'1',
      catAxisLineShow:false,valAxisLineShow:false,catGridLine:{style:'none'},valGridLine:{color:'E4EBEB',size:.5},
      showBorder:false,objectName:'Editable rolling market slope'});
    chartSources.push({text:'Source: Team 14 results/rolling.csv; '+title+'. 60-month FF5 market beta and pointwise 95% HAC limits. Monthly dates appear in column E; sparse year labels keep the chart readable.',dates:subset.map(x=>x.month.slice(0,7))});
   }
  }
 }
 const file=path.join(ROOT,'presentations',minutes===20?'Team14_20Minute_Presentation.pptx':'Team14_Slides.pptx');
 await pres.writeFile({fileName:file});await finalize(file,chartSources);
 console.log(`${file}: ${data.length} slides, ${chartSources.length} editable charts, no speaker cues or scripts embedded.`);
}

(async()=>{
 const args=process.argv.slice(2);
 if(args.length && !(args.length===2 && args[0]==='--minutes' && ['3','20'].includes(args[1])))throw new Error('Usage: node src/export_powerpoint.cjs [--minutes 3|20]');
 const selectedMinutes=args.length?[Number(args[1])]:[20,3];
 const browserPath=process.env.CHROME_PATH||['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome','/usr/bin/google-chrome','/usr/bin/chromium',process.env.PROGRAMFILES&&path.join(process.env.PROGRAMFILES,'Google/Chrome/Application/chrome.exe')].find(p=>p&&fs.existsSync(p));
 if(!browserPath)throw new Error('Set CHROME_PATH to your installed Chrome/Chromium executable.');
 const layoutDir=fs.mkdtempSync(path.join(os.tmpdir(),'team14-layout-'));
 let browser;
 try{
  const localPython=path.join(ROOT,'.venv',process.platform==='win32'?'Scripts/python.exe':'bin/python');
  const python=process.env.PYTHON_PATH||(fs.existsSync(localPython)?localPython:process.platform==='win32'?'python':'python3');
  const result=spawnSync(python,[path.join(ROOT,'src/build_slides.py'),'--layout-dir',layoutDir],{cwd:ROOT,encoding:'utf8',env:{...process.env,PYTHONDONTWRITEBYTECODE:'1'}});
  if(result.error||result.status!==0)throw new Error('Slide source generation failed: '+(result.error||result.stderr));
  browser=await chromium.launch({executablePath:browserPath,headless:true});
  const page=await browser.newPage({viewport:{width:1280,height:900}});
  for(const minutes of selectedMinutes)await build(await inspect(page,minutes,layoutDir),minutes);
 }finally{
  if(browser)await browser.close();
  fs.rmSync(layoutDir,{recursive:true,force:true});
 }
})().catch(e=>{console.error(e);process.exit(1)});
