"""Build speaker scripts and optional temporary layouts for native PowerPoint export."""
import json
from slide_design import ROOT, rows, bullets, box, columns, flow, spread, bars, render

SUMMARY=json.loads((ROOT/'results/summary.json').read_text())
RMSE=SUMMARY['mean_industry_rmse']; R2=SUMMARY['mean_adjusted_r2']
GRS={r['model']:r for r in rows('grs')}
GAINS={r['industry']:r for r in rows('loss_comparisons') if r['comparison']=='FF3'}
COEF={(r['industry'],r['term']):float(r['estimate']) for r in rows('coefficients') if r['model']=='FF5'}
PERIOD={(r['period'],r['model']):float(r['pooled_rmse']) for r in rows('period_sensitivity')}
GAIN=100*(1-RMSE['FF5']/RMSE['FF3'])
slides=[]
DATA_SOURCE='Kenneth French Data Library. 2000–2025 sample; September 2026 source vintage.'


def add(title,subtitle,content,seconds,source,section='Study',style=''):
    i=len(slides)+1
    speaker='Mridul' if i<=5 else 'Arya' if i<=10 else 'Ayush'
    slides.append(dict(title=title,subtitle=subtitle,content=content,seconds=seconds,
                       source=source,section=section,
                       speaker=speaker,style=style,footer=DATA_SOURCE))


add('Do extra factors explain industry returns?',
    'Beyond Beta · Regression Analysis · Challenge 10',
    bullets('Compare a market-only model with models that add more stock-return patterns.',
            'Ask how well each model explains changes in industry returns over time.')+
    flow(box('Question','What helps?','Market alone or extra factors?'),
         box('Method','Compare fairly','Same industries and months'),
         box('Evidence','Check later data','Explanation and forecasting')),
    40,'docs/index.html#question','Question',style='cover')

add('Our data: ten industries, 312 months',
    'One monthly return for each industry portfolio, January 2000–December 2025',
    columns(bullets('A portfolio is a group of stocks; larger companies receive more weight.',
                    'Use all ten industries, including technology, energy, and utilities.',
                    'Outcome: industry return minus the risk-free return.'),
            box('One real observation','January 2000: nondurables','Industry return: −4.72%<br>Risk-free return: 0.41%')+
            '<div class="formula">−4.72 − 0.41 = <strong>−5.13</strong><span class="equation-label">Excess return, in percentage points</span></div>'),
    80,'data/processed/monthly.csv; data/raw/manifest.json','Data')

add('CAPM starts with the market',
    'CAPM = Capital Asset Pricing Model',
    '<div class="formula">Industry excess return = α + β × market excess return + error</div>'+
    columns(bullets('<strong>β, beta:</strong> how strongly the industry moves with the market.',
                    '<strong>α, alpha:</strong> the baseline left after accounting for the market.',
                    'Fit the line by minimizing squared errors.'),
            box('How to read a slope','If beta is 1.2','A 1-percentage-point market move is associated with a 1.2-point industry move.')+
            '<p class="small">Illustration only. Alpha and the unexplained error also affect the return.</p>'),
    75,'src/analyze.py; docs/index.html#methods','Models')

add('FF3 adds size and value',
    'FF3 = Fama–French three-factor model: market + size + value',
    columns(spread('Size','SMB: Small Minus Big','Smaller<br>companies','Larger<br>companies','Compare the returns of the two groups.'),
            spread('Value','HML: High Minus Low','High book-to-<br>market stocks','Low book-to-<br>market stocks','Book-to-market compares accounting equity with stock-market value.'))+
    bullets('Both inputs are return differences, not raw company measures.'),
    85,'Fama and French (1993), doi:10.1016/0304-405X(93)90023-5','Models')

add('FF5 adds profitability and investment',
    'FF5 = Fama–French five-factor model',
    columns(spread('Profitability','RMW: Robust Minus Weak','Stronger operating<br>profitability','Weaker operating<br>profitability','Do returns move with the profitability spread?'),
            spread('Investment','CMA: Conservative Minus Aggressive','Lower growth<br>in company assets','Higher growth<br>in company assets','Investment here means growth in company assets.'))+
    bullets('Estimate a separate slope for each of the five factors.'),
    85,'Fama and French (2015), doi:10.1016/j.jfineco.2014.10.010','Models')

add('Prepare one consistent monthly dataset',
    'The same observations support every main comparison',
    flow(box('1','Select','Monthly, value-weighted tables'),box('2','Align','Match dates and percentage-point units'),box('3','Verify','No missing months; source hashes match'))+
    bullets('Keep genuine extreme returns in the main analysis.',
            'Published FF3 and FF5 use different size-factor definitions.',
            'Also compare FF5 with <strong>FF3_common</strong>, using identical first-three factors.'),
    75,'data/raw/manifest.json; results/summary.json','Comparison')

add('Two questions require different information',
    'Coefficients always use earlier outcomes; the factor date changes',
    '<div class="timeline"><div>Fit on 2000–2014<small>Start with 180 months</small></div><div>Evaluate 2015–2025<small>Update one month at a time</small></div></div>'+
    '<div class="lane"><strong>Explain January</strong><span>Earlier coefficients<br>+ January factors</span><b>→</b><span>January return<small>Factors are known after the month unfolds</small></span></div>'+
    '<div class="lane"><strong>Forecast January</strong><span>Earlier coefficients<br>+ December factors</span><b>→</b><span>January return<small>A separately fitted lagged-factor regression</small></span></div>',
    110,'results/predictions.csv; src/analyze.py','Comparison')

add('Judge fit, error size, and uncertainty',
    'A better-looking fit is only one part of the evidence',
    '<div class="measure"><strong>Adjusted R²</strong><span>How much return variation is explained?<br>Allows for the number of predictors.</span></div>'+
    '<div class="measure"><strong>RMSE</strong><span>Root mean squared error: square errors, average, then take the square root. Lower is better.</span></div>'+
    '<div class="measure"><strong>Uncertainty</strong><span>Allow for related monthly errors; resample blocks of months when comparing models.</span></div>'+
    '<p class="small">RMSE is in monthly percentage points. We compare the same industries over the same months.</p>',
    80,'results/in_sample.csv; results/out_of_sample.csv; results/loss_comparisons.csv','Measures')

add('Extra factors improve average fitted explanation',
    'Full sample, 2000–2025; equal average across ten industries',
    columns(bars(['CAPM','FF3','FF5'],[R2[m] for m in ['CAPM','FF3','FF5']],'Mean adjusted R²',maximum=1),
            bullets('Higher bars mean more month-to-month variation is explained.',
                    f"Market beta differs: durables <strong>{COEF['Durbl','Mkt-RF']:.3f}</strong>, utilities <strong>{COEF['Utils','Mkt-RF']:.3f}</strong>.",
                    'This fitted comparison does not establish future accuracy.'),'wide'),
    75,'results/summary.json; results/coefficients.csv','Results')

add('The gain beyond FF3 is small and uneven',
    '2015–2025 evaluation using the target month’s known factors',
    columns(bars(['CAPM','FF3','FF5'],[RMSE[m] for m in ['CAPM','FF3','FF5']],'Mean industry RMSE (percentage points)',maximum=4.5),
            '<div class="big">'+f'{GAIN:.1f}%</div><p class="small">lower mean RMSE for FF5 versus FF3</p>'+bullets(
                f'Nondurables: {float(GAINS["NoDur"]["rmse_reduction_pct"]):.1f}% lower error.',
                f'Energy: {abs(float(GAINS["Enrgy"]["rmse_reduction_pct"])):.1f}% higher error.',
                'Eight of ten improvement intervals include zero.'),'wide'),
    90,'results/out_of_sample.csv; results/loss_comparisons.csv','Results')

add('The lagged forecast loses to a simple average',
    '2015–2025; only previous-month factors enter the forecast',
    columns(bars(['Past mean','Lagged FF5'],[RMSE['mean'],RMSE['Lagged_FF5']],'Mean industry RMSE (percentage points)',maximum=7,colors=['#177780','#9a3847']),
            bullets('<strong>All ten industries:</strong> lagged FF5 has larger errors.',
                    'Baseline: the industry’s average return observed so far.',
                    'This finding concerns one lagged specification.'),'wide'),
    75,'results/out_of_sample.csv; results/predictions.csv','Results')

add('One full-period slope can hide change',
    'Rolling five-year estimates show how market exposure evolves',
    columns('<img class="figure" src="assets/rolling.png" alt="Four industries’ rolling FF5 market betas with pointwise uncertainty intervals">',
            bullets('Each estimate uses the latest <strong>60 months</strong>.',
                    'A January 2013 split test rejects unchanged coefficients in <strong>8 of 10</strong> industries.',
                    'The chosen split does not locate the true date of a change.'),'wide'),
    70,'results/rolling.csv; results/stability.csv','Reliability')

alpha_table='<table class="compact-table"><thead><tr><th>Model</th><th>Mean |alpha|<br>pp/month</th><th>GRS p-value</th></tr></thead><tbody>'+''.join(f'<tr><td>{m}</td><td>{float(GRS[m]["mean_abs_alpha_pp"]):.3f}</td><td>{float(GRS[m]["p"]):.4f}</td></tr>' for m in ['CAPM','FF3','FF5'])+'</tbody></table>'
add('Do all ten alphas equal zero?',
    'GRS = Gibbons–Ross–Shanken joint-intercept test',
    columns(alpha_table+'<p class="small">Mean |alpha| averages magnitudes so positive and negative alphas do not cancel.</p>',
            bullets('FF3 narrowly rejects joint zero alphas at an unadjusted 5% threshold.',
                    'CAPM and FF5 do not reject; that does not prove zero alphas.',
                    'Classical GRS assumes stable coefficients and independent errors with constant covariance.'),'wide'),
    75,'results/grs.csv; results/coefficients.csv; doi:10.2307/1913625','Reliability')

add('Stress tests keep the conclusion cautious',
    'Small gains are sensitive to the period and uncertainty calculation',
    columns(box('Pooled RMSE: FF3 to FF5','2015–2019',f'{PERIOD["2015–2019","FF3"]:.3f} → {PERIOD["2015–2019","FF5"]:.3f}')+
            '<div style="height:18px"></div>'+box('Pooled RMSE: FF3 to FF5','2020–2025',f'{PERIOD["2020–2025","FF3"]:.3f} → {PERIOD["2020–2025","FF5"]:.3f}'),
            bullets('The later period shows almost no pooled error reduction.',
                    'With six-month blocks, the two positive improvement intervals also include zero.',
                    'Removing influential months changes alpha estimates; we report coefficient changes only.')),
    65,'results/period_sensitivity.csv; results/bootstrap_sensitivity.csv; results/sensitivity.csv','Reliability')

add('AI helped build; checks drove corrections',
    'All three team members contributed to coding with Codex assistance',
    flow(box('Draft','Generate','Parsing, code, figures, text'),box('Run','Check','Source data and independent calculations'),box('Revise','Correct','Factor definitions and inference'))+
    bullets('A failed check exposed differences between the factor files.',
            'Independent calculations verified coefficients and prediction errors.',
            'Team checks traced source arithmetic, Energy RMSE, and training dates.'),
    60,'docs/index.html#ai; tests/test_analysis.py','Process')

add('What this study leaves open',
    'Use the findings within the setting we actually tested',
    columns(bullets('US industry portfolios may behave differently from individual stocks or other markets.',
                    'Revised historical data do not recreate what investors knew at every past date.',
                    'Observed associations do not establish cause and effect.'),
            box('Next experiment','Compare updating rules','Use a separate validation period to compare rolling and expanding fits.')+
            '<div style="height:18px"></div>'+box('Full evidence','Research blog','Methods, data, code, results, and references')),
    60,'docs/index.html#conclusion','Limits')

if __name__=='__main__':
    import argparse
    from pathlib import Path
    from live_slides import get_live_slides
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--layout-dir', type=Path, help='Temporary layout directory supplied by the PowerPoint exporter')
    args = parser.parse_args()
    render(slides,20,layout_dir=args.layout_dir)
    render(get_live_slides(),3,layout_dir=args.layout_dir)
    print('Built internal timestamped scripts' + (' and temporary PowerPoint layouts.' if args.layout_dir else '.'))
