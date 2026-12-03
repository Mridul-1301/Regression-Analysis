"""Shared offline slide layout, diagrams, charts, and full timed speaker scripts."""
from pathlib import Path
import csv
import html
import json
from speaker_scripts import get_scripts

ROOT = Path(__file__).resolve().parents[1]
BYLINE = 'Team 14 · Arya Desai, Ayush Mehrotra, Mridul Iyer'
COLORS = ['#9a3847', '#c6933c', '#177780']


def rows(name):
    with (ROOT/'results'/f'{name}.csv').open() as f:
        return list(csv.DictReader(f))


def bullets(*items):
    return '<ul class="bullets">'+''.join('<li>'+x+'</li>' for x in items)+'</ul>'


def box(label, title, detail='', cls=''):
    return f'<div class="block {cls}"><div class="label">{label}</div><h2>{title}</h2><p>{detail}</p></div>'


def columns(left, right, cls=''):
    return f'<div class="columns {cls}"><div>{left}</div><div>{right}</div></div>'


def flow(*steps):
    return '<div class="flow">'+ '<div class="arrow" aria-hidden="true">→</div>'.join(steps)+'</div>'


def spread(title, label, left, right, explanation):
    return f'<div class="spread"><div class="label">{label}</div><h2>{title}</h2><div class="spread-pair"><span>{left}</span><b>−</b><span>{right}</span></div><p>{explanation}</p></div>'


def bars(labels, values, title, maximum=None, digits=3, colors=None):
    """Horizontal vector bars with a common zero and labels from result tables."""
    maximum = maximum or max(values)*1.15
    colors = colors or COLORS
    height = 72+len(values)*95
    content = [f'<text x="0" y="25" font-size="23" font-weight="700">{html.escape(title)}</text>']
    for i,(label,value) in enumerate(zip(labels,values)):
        y = 65+i*95
        content += [f'<text x="0" y="{y+28}" font-size="24">{html.escape(label)}</text>',
                    f'<rect x="170" y="{y}" width="{value/maximum*390:.3f}" height="44" rx="3" fill="{colors[i%len(colors)]}"/>',
                    f'<text x="{180+value/maximum*390:.3f}" y="{y+30}" font-size="25" font-weight="700">{value:.{digits}f}</text>']
    content.append(f'<text x="170" y="{height-4}" font-size="16" fill="#60737a">0</text>')
    metadata = html.escape(json.dumps(dict(labels=labels, values=values, title=title, maximum=maximum, digits=digits, colors=colors)), quote=True)
    return f'<svg data-chart="{metadata}" class="bar-chart" role="img" aria-label="{html.escape(title)}" viewBox="0 0 670 {height}">'+''.join(content)+'</svg>'


def model_steps():
    return '<div class="model-steps">'+box('CAPM','Market','Capital Asset Pricing Model')+box('FF3','+ Size + Value','Fama–French three-factor model')+box('FF5','+ Profitability + Investment','Fama–French five-factor model')+'</div>'


STYLE = '''
*{box-sizing:border-box}body{margin:0;background:#152e35;color:#17333b;font-family:Arial,sans-serif}.stage{position:relative;margin:12px auto}.slide{display:none;position:absolute;left:0;top:0;width:1280px;height:720px;padding:45px 58px 42px;background:white;transform-origin:top left;overflow:hidden}.slide.active{display:block}.kicker{color:#177780;font-size:15px;letter-spacing:.08em;text-transform:uppercase;font-weight:bold;margin-bottom:15px}h1{font-size:43px;line-height:1.12;margin:0 0 12px;letter-spacing:-.7px}h2{font-size:29px;line-height:1.15;margin:9px 0 13px}p{margin:8px 0;line-height:1.35}.subtitle{font-size:23px;color:#60737a;margin-bottom:26px}.content{height:460px}.columns{display:grid;grid-template-columns:1fr 1fr;gap:42px;align-items:start}.columns.wide{grid-template-columns:1.65fr 1fr}.columns.narrow{grid-template-columns:1fr 1.5fr}.bullets{padding-left:26px;margin:15px 0;font-size:26px;line-height:1.32}.bullets li{padding-left:5px;margin:0 0 22px}.bullets li::marker{color:#177780}.bullets strong{font-weight:700}.label{font-size:17px;font-weight:bold;letter-spacing:.04em;color:#177780;text-transform:uppercase}.block{padding:23px 25px;background:#eef5f5;min-width:0}.block p{font-size:23px;color:#496169}.block h2{font-size:30px}.flow{display:flex;align-items:stretch;gap:12px;margin:28px 0}.flow>.block{flex:1;padding:23px 19px}.arrow{display:flex;align-items:center;color:#177780;font-size:36px}.flow h2{font-size:27px}.flow p{font-size:21px}.spread{background:#eef5f5;padding:25px 28px;min-height:260px}.spread h2{margin-bottom:22px}.spread-pair{display:grid;grid-template-columns:1fr 35px 1fr;align-items:center;gap:10px;font-size:28px;font-weight:bold;line-height:1.2;min-height:83px}.spread-pair b{color:#9a3847;text-align:center}.spread p{font-size:22px;margin-top:18px;color:#496169}.bar-chart{display:block;width:100%;max-height:400px;fill:#17333b}.big{font-size:68px;font-weight:bold;color:#177780;margin:12px 0}.small{font-size:20px;color:#60737a;line-height:1.4}.formula{font-size:32px;line-height:1.5;padding:22px;background:#eef5f5;margin:12px 0 24px}.equation-label{font-size:20px;display:block;color:#496169}.example{display:flex;align-items:center;gap:18px;margin-top:20px}.example .block{flex:1;text-align:center}.example h2{font-size:39px}.data-grid{display:grid;grid-template-columns:repeat(2,1fr);gap:14px}.data-grid div{font-size:22px;padding:14px 18px;background:#eef5f5}.model-steps{display:grid;gap:12px}.model-steps .block{padding:15px 22px;display:grid;grid-template-columns:90px 1fr;align-items:center;column-gap:14px}.model-steps .label{font-size:24px;grid-row:span 2}.model-steps h2{font-size:24px;margin:0 0 4px}.model-steps p{font-size:18px;margin:0}.lane{display:grid;grid-template-columns:190px 1fr 40px 1fr;gap:16px;align-items:center;background:#eef5f5;padding:20px 24px;margin:18px 0;font-size:25px;line-height:1.25}.lane strong{color:#177780;font-size:23px}.lane span{display:block}.lane small{font-size:18px;color:#496169;display:block;margin-top:8px}.timeline{display:grid;grid-template-columns:2fr 1fr;gap:18px;margin:20px 0 26px}.timeline div{padding:20px;background:#17333b;color:white;font-size:25px}.timeline div:last-child{background:#177780}.timeline small{display:block;font-size:19px;margin-top:8px}.measure{display:grid;grid-template-columns:190px 1fr;gap:25px;padding:21px 0;border-bottom:1px solid #dbe5e6;font-size:24px;line-height:1.3}.measure strong{color:#177780}.figure{display:block;width:100%;height:390px;object-fit:contain}.compact-table{border-collapse:collapse;width:100%;font-size:24px;margin:18px 0}.compact-table th,.compact-table td{padding:18px 17px;border-bottom:1px solid #dbe5e6;text-align:right}.compact-table th:first-child,.compact-table td:first-child{text-align:left}.compact-table th{font-size:20px;color:#496169;background:#eef5f5}.foot{position:absolute;bottom:25px;left:58px;right:100px;font-size:13px;color:#60737a}.folio{position:absolute;right:58px;bottom:25px;font-size:14px;color:#60737a}.cover{background:#17333b;color:white}.cover .kicker,.cover .subtitle,.cover .foot,.cover .folio{color:#b7d9dc}.cover h1{font-size:51px;max-width:1050px}.cover .block{background:#28464e;color:white}.cover .block p,.cover .label{color:#b7d9dc}.cover .bullets li::marker{color:#b7d9dc}.toolbar{display:flex;align-items:center;justify-content:center;gap:16px;padding:10px;flex-wrap:wrap;color:white;font-size:15px}.toolbar button{font:inherit;padding:8px 14px;background:white;color:#17333b;border:0;cursor:pointer}.toolbar a{color:white}.notes{background:white;max-width:1050px;padding:28px;margin:18px auto;font-size:20px;line-height:1.5}.notes[hidden]{display:none}.notes li{margin:13px 0}.notes h2{font-size:25px}.notes .source{font-size:15px;color:#60737a}.notes .transition{font-weight:bold;color:#177780}button:focus,a:focus{outline:3px solid #c6933c;outline-offset:3px}.live .content{height:475px}.live .bullets{font-size:25px}.live .bullets li{margin-bottom:19px}.live .subtitle{margin-bottom:20px}.live .model-steps .block{padding:13px 19px}.live .model-steps h2{font-size:23px}.live .model-steps p{font-size:17px}.live .lane{font-size:22px;padding:16px 20px;grid-template-columns:130px 1fr 35px 1fr}.live .content>.lane{margin-top:15px}.takeaway{font-size:25px;font-weight:bold;background:#eef5f5;padding:19px 24px;margin-top:14px}.takeaway small{font-size:21px;display:block;margin-top:10px;font-weight:normal}.live .bar-chart{max-height:337px}.live .big{font-size:64px;margin-top:0}
@media print{body{background:white}.stage{width:1280px!important;height:auto!important;margin:0}.slide,.slide.active{position:relative;display:block;transform:none!important;break-after:page;page-break-after:always}.slide:last-child{break-after:auto;page-break-after:auto}.toolbar,.notes{display:none!important}*{-webkit-print-color-adjust:exact;print-color-adjust:exact}}@page{size:1280px 720px;margin:0}
'''
SCRIPT = '''
const slides=[...document.querySelectorAll('.slide')];let current=0;
function size(){const scale=Math.max(.1,Math.min((innerWidth-24)/1280,(innerHeight-90)/720));const stage=document.querySelector('.stage');stage.style.width=(1280*scale)+'px';stage.style.height=(720*scale)+'px';slides.forEach(s=>s.style.transform='scale('+scale+')');}
function show(n){current=Math.max(0,Math.min(slides.length-1,n));slides.forEach((s,k)=>s.classList.toggle('active',k===current));document.getElementById('counter').textContent=(current+1)+' / '+slides.length;document.getElementById('notes-body').innerHTML=notes[current];history.replaceState(null,'','#slide-'+(current+1));}
document.getElementById('prev').onclick=()=>show(current-1);document.getElementById('next').onclick=()=>show(current+1);document.getElementById('toggle').onclick=()=>{const n=document.getElementById('notes');n.hidden=!n.hidden;document.getElementById('toggle').setAttribute('aria-pressed',String(!n.hidden));};document.getElementById('print').onclick=()=>window.print();document.addEventListener('keydown',e=>{if(['BUTTON','A'].includes(e.target.tagName)&&e.key===' ')return;if(['ArrowRight','PageDown',' '].includes(e.key)){e.preventDefault();show(current+1);}if(['ArrowLeft','PageUp'].includes(e.key)){e.preventDefault();show(current-1);}if(e.key==='Home')show(0);if(e.key==='End')show(slides.length-1);if(e.key.toLowerCase()==='n')document.getElementById('toggle').click();});window.addEventListener('resize',size);size();let initial=parseInt(location.hash.replace('#slide-',''),10);show(Number.isFinite(initial)?initial-1:0);
'''


def render(slides, minutes):
    assert sum(s['seconds'] for s in slides)==minutes*60
    scripts = get_scripts(minutes)
    assert len(scripts) == len(slides)
    sections=[]; note_html=[]; note_text=[]; elapsed=0
    for i,s in enumerate(slides,1):
        start=f'{elapsed//60:02d}:{elapsed%60:02d}';elapsed+=s['seconds'];end=f'{elapsed//60:02d}:{elapsed%60:02d}'
        sections.append(f'<section class="slide {s.get("style","")} {"live" if minutes==3 else ""} {"active" if i==1 else ""}" id="slide-{i}" aria-label="Slide {i}: {html.escape(s["title"])}" data-duration="{s["seconds"]}"><div class="kicker">Beyond Beta / Team 14 / {s["section"]}</div><h1>{s["title"]}</h1><p class="subtitle">{s["subtitle"]}</p><div class="content">{s["content"]}</div><div class="foot">{s["footer"]}</div><div class="folio">{i:02d} / {len(slides):02d}</div></section>')
        speaker=s.get('speaker','Team 14')
        segments = scripts[i-1]
        assert sum(duration for duration, _ in segments) == s['seconds']
        cursor = elapsed-s['seconds']
        spoken_html=[]; spoken_text=[]
        for duration, words in segments:
            stamp=f'{cursor//60:02d}:{cursor%60:02d}–{(cursor+duration)//60:02d}:{(cursor+duration)%60:02d}'
            spoken_html.append('<h3>'+stamp+'</h3>'+''.join('<p>'+html.escape(p)+'</p>' for p in words.split('\n\n')))
            spoken_text.append('['+stamp+']\n'+words)
            cursor += duration
        note_html.append(f'<h2>{speaker} · {start}–{end}</h2>'+''.join(spoken_html)+f'<p class="source">Source reference (not spoken): {html.escape(s["source"])}</p>')
        note_text.append(f'SLIDE {i}: {s["title"]}\nPRESENTER: {speaker}\nTIME: {start}–{end} ({s["seconds"]} seconds)\n\n'+'\n\n'.join(spoken_text))
    doc='<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Team 14 — '+str(minutes)+'-minute presentation</title><style>'+STYLE+'</style></head><body><main class="stage">'+''.join(sections)+'</main><nav class="toolbar" aria-label="Slide controls"><button id="prev">Previous</button><span id="counter" aria-live="polite"></span><button id="next">Next</button><button id="toggle" aria-pressed="false">Speaker script (N)</button><button id="print">Print / Save PDF</button><a href="index.html">Research blog</a></nav><aside class="notes" id="notes" hidden><div id="notes-body"></div></aside><script>const notes='+json.dumps(note_html)+';'+SCRIPT+'</script></body></html>'
    (ROOT/f'docs/slides-{minutes}.html').write_text(doc)
    (ROOT/f'presentations/{minutes}-minute.html').write_text(f'<!doctype html><html lang="en"><meta charset="utf-8"><meta http-equiv="refresh" content="0;url=../docs/slides-{minutes}.html"><title>{minutes}-minute presentation</title><a href="../docs/slides-{minutes}.html">Open presentation</a></html>')
    (ROOT/f'presentations/speaker-notes-{minutes}.txt').write_text(BYLINE+f'\n{minutes}-MINUTE PRESENTATION\n\nFull spoken script. Timestamps show target elapsed time from the beginning of the talk. Read the paragraphs, not the headings or timestamps. Allow short pauses for diagrams and speaker handoffs. Rehearse once with a timer; actual duration depends on speaking pace.\n\n'+'\n\n'.join(note_text)+'\n')
