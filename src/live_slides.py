"""Build the approved two-slide live talk as self-contained HTML and timed notes.

Called by build_slides.py. All displayed performance values come from results/.
The same HTML is the source for the two-page Canvas PDF.
"""
from pathlib import Path
import csv
import html
import json

ROOT = Path(__file__).resolve().parents[1]
BYLINE = 'Beyond Beta, Team 14     Arya Desai, Ayush Mehrotra, Mridul Iyer'

STYLE = '''
*{box-sizing:border-box}body{margin:0;background:#142f37;color:#183139;font-family:"Helvetica Neue",Arial,sans-serif}
.stage{position:relative;margin:12px auto}.slide{display:none;position:absolute;top:0;left:0;width:1280px;height:720px;background:#faf8f3;transform-origin:top left;overflow:hidden}.slide.active{display:block}
.byline{position:absolute;left:64px;top:27px;font-size:16px;color:#53686c}
h1{position:absolute;left:64px;top:70px;margin:0;font-size:42.667px;line-height:1.2;font-weight:700}
.subtitle{position:absolute;left:64px;top:139px;margin:0;font-size:25.333px;line-height:1.3;color:#53686c}
.text{position:absolute;margin:0;line-height:1.35}.heading{font-weight:700}.teal{color:#1b6a72}
.source{position:absolute;left:64px;bottom:25px;width:1080px;font-size:13.333px;font-style:italic;color:#53686c}
.folio{position:absolute;right:64px;bottom:25px;font-size:13.333px;color:#53686c}
.timing{position:absolute;left:64px;top:510px;width:1152px;height:126px;background:#1b6a72;color:white}
.timing h2{margin:19px 23px 12px;font-size:28px;line-height:1.2}.timing p{margin:0 23px;font-size:22.667px;line-height:1.35}
.toolbar{display:flex;justify-content:center;align-items:center;gap:18px;padding:10px;flex-wrap:wrap;color:white;font-size:15px}
button{font:inherit;padding:8px 14px;background:#faf8f3;color:#183139;border:0;cursor:pointer}.toolbar a{color:white}
button:focus,a:focus{outline:3px solid #cc9b4c;outline-offset:3px}.notes{max-width:1100px;margin:15px auto;padding:24px;background:#faf8f3;font-size:18px;line-height:1.6}.notes[hidden]{display:none}.notes li{margin:12px 0}
@media print{body{background:white}.stage{width:1280px!important;height:auto!important;margin:0}.slide,.slide.active{position:relative;display:block;transform:none!important;width:1280px;height:720px;break-after:page;page-break-after:always}.slide:last-child{break-after:auto;page-break-after:auto}.toolbar,.notes{display:none!important}*{-webkit-print-color-adjust:exact;print-color-adjust:exact}}
@page{size:1280px 720px;margin:0}
'''

SCRIPT = '''
const slides=[...document.querySelectorAll('.slide')];let current=0;
function size(){const scale=Math.max(.1,Math.min((innerWidth-24)/1280,(innerHeight-90)/720));const stage=document.querySelector('.stage');stage.style.width=(1280*scale)+'px';stage.style.height=(720*scale)+'px';slides.forEach(s=>s.style.transform='scale('+scale+')');}
function show(n){current=Math.max(0,Math.min(slides.length-1,n));slides.forEach((s,k)=>s.classList.toggle('active',k===current));document.getElementById('counter').textContent=(current+1)+' / '+slides.length;document.getElementById('notes-body').innerHTML='<h2>Slide '+(current+1)+' — 90 seconds</h2>'+notes[current].map(t=>'<p>'+t+'</p>').join('');history.replaceState(null,'','#slide-'+(current+1));}
document.getElementById('prev').onclick=()=>show(current-1);document.getElementById('next').onclick=()=>show(current+1);
document.getElementById('toggle').onclick=()=>{const n=document.getElementById('notes');n.hidden=!n.hidden;document.getElementById('toggle').setAttribute('aria-pressed',String(!n.hidden));};
document.getElementById('print').onclick=()=>window.print();
document.addEventListener('keydown',e=>{if(['BUTTON','A'].includes(e.target.tagName)&&e.key===' ')return;if(['ArrowRight','PageDown',' '].includes(e.key)){e.preventDefault();show(current+1);}if(['ArrowLeft','PageUp'].includes(e.key)){e.preventDefault();show(current-1);}if(e.key==='Home')show(0);if(e.key==='End')show(slides.length-1);if(e.key.toLowerCase()==='n')document.getElementById('toggle').click();});
window.addEventListener('resize',size);size();let initial=parseInt(location.hash.replace('#slide-',''),10);show(Number.isFinite(initial)?initial-1:0);
'''


def text(value, x, y, width, size=26.667, classes=''):
    return f'<p class="text {classes}" style="left:{x}px;top:{y}px;width:{width}px;font-size:{size}px">{value}</p>'


def chart_svg(models, means):
    """Vector chart, with values and accessible labels generated from the same data."""
    colors = ['#9a3847', '#cc9b4c', '#1b6a72']
    grid = []
    for tick in range(5):
        y = 277 - tick / 4.2 * 252
        grid.append(f'<line x1="42" x2="730" y1="{y}" y2="{y}" stroke="#d9d8d0"/><text x="29" y="{y+7}" text-anchor="end" font-size="21" fill="#53686c">{tick}</text>')
    bars = []
    for i, (model, value, color) in enumerate(zip(models, means, colors)):
        x = 99 + i * 220
        height = value / 4.2 * 252
        bars.append(f'<rect x="{x}" y="{277-height}" width="112" height="{height}" rx="2" fill="{color}"/><text x="{x+56}" y="{266-height}" text-anchor="middle" font-size="27" font-weight="700">{value:.3f}</text><text x="{x+56}" y="310" text-anchor="middle" font-size="26">{model}</text>')
    return '<svg role="img" aria-labelledby="chart-title chart-desc" viewBox="0 0 730 321" style="position:absolute;left:64px;top:268px;width:730px;height:321px;fill:#183139"><title id="chart-title">Mean industry conditional RMSE, 2015–2025</title><desc id="chart-desc">'+html.escape(', '.join(f'{m}: {v:.3f} percentage points' for m,v in zip(models,means)))+'</desc>'+''.join(grid+bars)+'</svg>'


def build_live_deck():
    with (ROOT/'results/out_of_sample.csv').open() as f:
        rows = list(csv.DictReader(f))
    with (ROOT/'results/loss_comparisons.csv').open() as f:
        comparisons = list(csv.DictReader(f))
    models = ['CAPM','FF3','FF5']
    means = [sum(float(r['rmse']) for r in rows if r['model']==m)/10 for m in models]
    gain = 100*(1-means[2]/means[1])
    forecast = {r['industry']:float(r['rmse']) for r in rows if r['model']=='Lagged_FF5'}
    baseline = {r['industry']:float(r['rmse']) for r in rows if r['model']=='mean'}
    assert len(forecast)==len(baseline)==10 and all(forecast[i]>baseline[i] for i in forecast), 'Review the forecasting takeaway if results change.'
    losses = {r['industry']:r for r in comparisons if r['comparison']=='FF3'}
    nd = float(losses['NoDur']['rmse_reduction_pct'])
    en = abs(float(losses['Enrgy']['rmse_reduction_pct']))
    zero = sum(float(r['low'])<=0<=float(r['high']) for r in losses.values())
    assert len(losses)==10 and zero==8, 'Review the live-talk interpretation if results change.'

    cues = [[
        '00:00–00:30 — Question and motivation. We are Team 14, Beyond Beta. We asked whether extra financial factors help explain how industry returns vary over time. A factor summarizes a broad stock-market pattern. Different industries may respond differently to those patterns. We wanted to know whether a more complicated model improves the explanation enough to justify its extra inputs.',
        '00:30–01:30 — Data and modeling choice. We use ten US industry portfolios from the Kenneth French Data Library, covering 312 months from 2000 through 2025. We model each industry return minus the risk-free return. The Capital Asset Pricing Model, or CAPM, uses the market alone. The Fama–French three-factor model, FF3, adds size and value. FF5 also adds profitability and investment. Our key choice is to evaluate later months using coefficients estimated from earlier months. We begin with 2000 through 2014 and evaluate 2015 through 2025. However, the calculation uses the target month’s actual factors. It therefore measures explanation after those factors become known. We run a separate experiment with previous-month factors to study forecasting.'
    ], [
        f'01:30–03:00 — Result and interpretation. The bars average the ten industries’ root mean squared errors, or RMSEs. This measures error size and gives larger errors more weight. Lower is better. CAPM averages {means[0]:.3f} percentage points, FF3 {means[1]:.3f}, and FF5 {means[2]:.3f}. Moving from FF3 to FF5 lowers the average error by about {gain:.1f} percent. The benefit differs across industries: nondurables improves by {nd:.1f} percent, while energy gets {en:.1f} percent worse. We checked uncertainty by resampling groups of consecutive months. Eight of ten improvement intervals include zero, and changing the group length makes even the two positive results uncertain. So the average improvement beyond FF3 is small, and the evidence varies by industry. In the separate forecasting experiment, lagged FF5 loses to the historical mean in all ten industries. Our main lesson is that factors help explain returns, but the {gain:.1f} percent gain uses same-month information. It does not establish better advance forecasts.'
    ]]
    titles = ['Do extra factors explain industry returns?', 'FF5’s extra factors bring a modest gain']
    subtitles = ['A richer model should earn its added complexity', 'Conditional evaluation, 2015–2025. Lower error is better']
    footers = ['Source: Kenneth French Data Library, 10 Industry Portfolios and Fama–French factors. September 2026 vintage.', 'Source: Beyond Beta analysis of Kenneth French data. Bars average ten industry RMSEs. September 2026 vintage.']
    first = text('Data',64,220,495,28,'heading')+text('10 US industry portfolios',64,272,495,34.667,'heading')+text('312 monthly observations<br>January 2000–December 2025',64,332,495)+text('Outcome: industry return minus<br>the risk-free return',64,409,495,25.333)+text('Models',640,220,576,28,'heading')
    for i,(model,description) in enumerate([('CAPM','Market'),('FF3','Market + size + value'),('FF5','Adds profitability + investment')]):
        first += text(model,640,278+i*63,105,29.333,'heading teal')+text(description,769,280+i*63,447)
    first += '<div class="timing"><h2>Estimate with earlier months. Evaluate with the target month’s factors</h2><p>2015–2025 evaluation measures explanation after the month ends.<br>Forecasting requires information available beforehand.</p></div>'
    second = text('Mean industry RMSE (percentage points)',64,215,730,25.333,'heading')+chart_svg(models,means)+text(f'{gain:.1f}%',855,217,361,76,'heading teal')+text('lower average RMSE<br>than FF3',855,323,361,30.667)+text('Gains vary by industry',855,437,361,26.667,'heading')+text(f'Nondurables: {nd:.1f}% lower<br>Energy: {en:.1f}% higher',855,485,361,25.333)+text('Most industry improvement intervals include zero.',64,600,1152,26.667,'heading')+text('Forecasting: lagged FF5 loses to the historical mean in all 10 industries.',64,643,1152,24)
    second = second.replace('class="text heading" style="left:64px;top:600px;', 'class="text heading" style="color:#9a3847;left:64px;top:600px;')
    sections = []
    for i,body in enumerate([first,second]):
        sections.append(f'<section class="slide {"active" if i==0 else ""}" id="slide-{i+1}" aria-label="Slide {i+1}" data-duration="90"><div class="byline">{html.escape(BYLINE)}</div><h1>{html.escape(titles[i])}</h1><p class="subtitle">{html.escape(subtitles[i])}</p>{body}<div class="source">{html.escape(footers[i])}</div><div class="folio">{i+1}</div></section>')
    doc = '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Team 14 — Three-minute presentation</title><style>'+STYLE+'</style></head><body><main class="stage">'+''.join(sections)+'</main><nav class="toolbar" aria-label="Slide controls"><button id="prev">Previous</button><span id="counter" aria-live="polite"></span><button id="next">Next</button><button id="toggle" aria-pressed="false">Presenter notes (N)</button><button id="print">Print / Save PDF</button><a href="index.html">Research blog</a></nav><aside class="notes" id="notes" hidden><div id="notes-body"></div></aside><script>const notes='+json.dumps([[html.escape(c) for c in group] for group in cues])+';'+SCRIPT+'</script></body></html>'
    (ROOT/'docs/slides-3.html').write_text(doc)
    (ROOT/'presentations/3-minute.html').write_text('<!doctype html><html lang="en"><meta charset="utf-8"><meta http-equiv="refresh" content="0;url=../docs/slides-3.html"><title>Three-minute presentation</title><a href="../docs/slides-3.html">Open three-minute presentation</a></html>')
    sources = [
        'Data: https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html. Archived September 2026 vintage; not a point-in-time investment backtest.',
        'Models: Fama and French (1993), https://doi.org/10.1016/0304-405X(93)90023-5; Fama and French (2015), https://doi.org/10.1016/j.jfineco.2014.10.010. FF3 and FF5 use different SMB definitions. The full study includes FF3_common to isolate the extra factors.',
        'Chart: results/out_of_sample.csv, mean of ten industry RMSEs per model. This is not pooled RMSE. Labels use three decimals; relative changes use unrounded values.',
        'Intervals and industry examples: results/loss_comparisons.csv. Intervals concern paired mean squared-error differences, not the mean RMSE plotted here. Main bootstrap uses 12-month blocks, 2,000 replications, seed 2026. Intervals are pointwise and unadjusted across industries.',
        'Block sensitivity: results/bootstrap_sensitivity.csv. All ten industries, 6/12/24-month blocks, 10,000 replications, seed 2026. Nondurables and shops both include zero with six-month blocks.',
        'AI assistance and team checks: docs/index.html#ai. Full analysis, stability results, limitations, and references: docs/index.html.'
    ]
    notes = BYLINE+'\nTHREE-MINUTE LIVE PRESENTATION\nRead the timed paragraphs; the sources below are preparation material, not part of the talk. Choose speaker handoffs before rehearsing.\n\n'+ '\n\n'.join(f'SLIDE {i+1}: {titles[i]}\nTIME: {"00:00–01:30" if i==0 else "01:30–03:00"} (90 seconds)\n\n'+'\n\n'.join(group) for i,group in enumerate(cues))+'\n\nRehearse with a timer, including speaker handoffs. Allocations do not guarantee spoken duration.\n\nSOURCES AND TECHNICAL NOTES\n'+'\n\n'.join(sources)+'\n'
    (ROOT/'presentations/speaker-notes-3.txt').write_text(notes)


if __name__ == '__main__':
    build_live_deck()
