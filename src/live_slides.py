"""Two-slide live talk: research design, then explanatory and forecast results."""
import json
from slide_design import ROOT, BYLINE, rows, bullets, bars, render


def get_live_slides():
    summary = json.loads((ROOT/'results/summary.json').read_text())
    means = summary['mean_industry_rmse']
    gain = 100*(1-means['FF5']/means['FF3'])
    losses = {r['industry']: r for r in rows('loss_comparisons') if r['comparison']=='FF3'}
    nd = float(losses['NoDur']['rmse_reduction_pct'])
    energy = abs(float(losses['Enrgy']['rmse_reduction_pct']))
    uncertain = sum(float(r['low']) <= 0 <= float(r['high']) for r in losses.values())
    forecast = {r['industry']: float(r['rmse']) for r in rows('out_of_sample') if r['model']=='Lagged_FF5'}
    baseline = {r['industry']: float(r['rmse']) for r in rows('out_of_sample') if r['model']=='mean'}
    assert len(forecast)==10 and all(forecast[i]>baseline[i] for i in forecast)
    footer = 'Source: Kenneth French Data Library, September 2026 vintage. Team 14 calculations.'
    design = '''
    <div class="live-design">
      <div class="live-data">
        <h2>What we study</h2>
        <div class="sample-number">10 industries</div>
        <p class="sample-period">312 monthly returns each, 2000–2025</p>
        ''' + bullets('US stock portfolios, with larger firms given more weight.',
                      'Outcome: industry return minus the risk-free return.') + '''
        <p class="live-motive">More inputs mean more complexity.</p>
      </div>
      <div class="live-models">
        <h2>Three models of monthly returns</h2>
        <div class="model-row"><strong>CAPM</strong><div><b>Market</b><small>Capital Asset Pricing Model</small></div></div>
        <div class="model-row"><strong>FF3</strong><div><b>Market + size + value</b><small>Fama–French three-factor model</small></div></div>
        <div class="model-row"><strong>FF5</strong><div><b>Market + size + value<br>+ profitability + investment</b><small>Fama–French five-factor model</small></div></div>
      </div>
    </div>
    <div class="live-method">
      <div><h2>Learn from earlier months</h2><p>Start with 2000–2014.<br>Refit each month as the sample grows.</p></div>
      <div class="method-arrow">→</div>
      <div><h2>Evaluate 2015–2025</h2><p>Use each target month’s actual factors.<br>These explain returns after the month unfolds.</p></div>
    </div>'''
    result = f'''
    <div class="live-results">
      <div class="live-chart">
        <h2>Same-month explanation, 2015–2025</h2>
        <p class="metric-definition">RMSE = root mean squared error; lower is better</p>
        {bars(['CAPM','FF3','FF5'], [means[m] for m in ['CAPM','FF3','FF5']], 'Mean industry error (percentage points)', maximum=4.5)}
        <p class="uncertainty"><b>{uncertain} of 10</b> industries: 95% intervals include zero gain.<br>Evidence of a widespread gain is uncertain.</p>
      </div>
      <div class="live-interpretation">
        <div class="gain-number">{gain:.1f}%</div>
        <p class="gain-label">lower mean error<br>for FF5 versus FF3</p>
        <h2>The gain varies by industry</h2>
        {bullets(f'Nondurables: {nd:.1f}% lower error.', f'Energy: {energy:.1f}% higher error.')}
        <p class="gain-detail">A reduction in model error,<br>not an increase in investment returns.</p>
      </div>
    </div>
    <div class="live-forecast">
      <div><h2>Next-month forecasting</h2><p>Use the previous month’s factors.</p></div>
      <div><b>Lagged FF5 loses to the historical mean in all 10 industries.</b><p>Mean RMSE: {means['Lagged_FF5']:.3f} versus {means['mean']:.3f} percentage points.</p></div>
    </div>'''
    return [
        dict(title='Do extra factors explain industry returns?', subtitle=BYLINE,
             section='Question and design', seconds=90, speaker='Team 14', footer=footer,
             content=design, source='results/summary.json; docs/index.html#methods'),
        dict(title='FF5 adds a small gain in explanation', subtitle=BYLINE,
             section='Findings', seconds=90, speaker='Team 14', footer=footer,
             content=result, source='results/out_of_sample.csv; results/loss_comparisons.csv')]


if __name__=='__main__':
    render(get_live_slides(), 3)
