"""Two slides for the three-minute talk: question/design, then one main result."""
import json
from slide_design import ROOT, rows, bullets, columns, bars, model_steps, render


def build_live_deck():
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
        notes=[
            'First 30 seconds: We are Team 14. We ask whether extra stock-market patterns help explain how industry returns change over time. More inputs should earn their place in the model.',
            'Next 60 seconds: Point to the three model rows. CAPM uses the market. The Fama–French models add size and value, then profitability and investment. We use ten industries and 312 months.',
            'Follow the arrow: coefficients use earlier data, but the evaluation uses the target month’s actual factors. That helps explain a completed month. It cannot forecast that month in advance.'
        ],next='Show the size of the gain and the forecasting check.',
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
             notes=[
                 f'Final 90 seconds: RMSE means root mean squared error. It measures error size; lower is better. Read the bars: {means["CAPM"]:.3f}, {means["FF3"]:.3f}, and {means["FF5"]:.3f} percentage points.',
                 f'The FF3-to-FF5 step is only about {gain:.1f}% lower error. Nondurables improves, but energy gets worse. Eight of ten improvement intervals include zero, so the evidence is uncertain.',
                 'Point to the final line: the separate forecast uses previous-month factors and loses to the historical mean in every industry. Extra factors add some explanation here, but this result does not establish better advance forecasts.'
             ],next='End the talk.',source='results/out_of_sample.csv; results/loss_comparisons.csv; results/bootstrap_sensitivity.csv')]
    render(slides,3)


if __name__=='__main__':
    build_live_deck()
