"""Two slides for the three-minute talk: question/design, then one main result."""
import json
from slide_design import ROOT, rows, bullets, columns, bars, model_steps, render


def get_live_slides():
    summary=json.loads((ROOT/'results/summary.json').read_text())
    means=summary['mean_industry_rmse']
    gain=100*(1-means['FF5']/means['FF3'])
    losses={r['industry']:r for r in rows('loss_comparisons') if r['comparison']=='FF3'}
    nd=float(losses['NoDur']['rmse_reduction_pct'])
    energy=abs(float(losses['Enrgy']['rmse_reduction_pct']))
    assert sum(float(r['low'])<=0<=float(r['high']) for r in losses.values())==8
    forecast={r['industry']:float(r['rmse']) for r in rows('out_of_sample') if r['model']=='Lagged_FF5'}
    baseline={r['industry']:float(r['rmse']) for r in rows('out_of_sample') if r['model']=='mean'}
    assert len(forecast)==10 and all(forecast[i]>baseline[i] for i in forecast)
    footer='Kenneth French Data Library. 2000–2025 sample; September 2026 source vintage.'
    slides=[dict(
        title='Do extra factors explain industry returns?',
        subtitle='Question: how much does a richer model improve explanation over time?',
        section='Question and design',seconds=90,speaker='Team 14',footer=footer,
        content=columns(bullets('<strong>10 US industry portfolios</strong>, 312 months each.',
                                '<strong>2000–2025:</strong> model industry return minus the risk-free return.',
                                'Compare market-only, three-factor, and five-factor models.'),model_steps())+
                '<div class="lane"><strong>Key choice</strong><span>Learn from earlier months</span><b>→</b><span>Explain a later month using its actual factors<small>This is explanation after factors become known</small></span></div>',
        source='results/summary.json; docs/index.html#methods'),
        dict(title='The extra gain beyond FF3 is modest',
             subtitle='2015–2025: error using the target month’s known factors',
             section='Result',seconds=90,speaker='Team 14',footer=footer,
             content=columns(bars(['CAPM','FF3','FF5'],[means[m] for m in ['CAPM','FF3','FF5']],
                                  'Mean industry RMSE (percentage points)',maximum=4.5),
                             f'<div class="big">{gain:.1f}%</div><p class="small">lower mean error: FF5 versus FF3</p>'+bullets(
                                 f'Nondurables: <strong>{nd:.1f}% lower</strong> error.',
                                 f'Energy: <strong>{energy:.1f}% higher</strong> error.'),'wide')+
                     '<div class="takeaway">Most industry improvement intervals include zero.<small>Forecasting: lagged FF5 loses to the historical mean in all 10 industries.</small></div>',
             source='results/out_of_sample.csv; results/loss_comparisons.csv; results/bootstrap_sensitivity.csv')]
    return slides


if __name__=='__main__':
    render(get_live_slides(),3)
