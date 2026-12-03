"""Reproduce Challenge 10 from archived French Data Library ZIP files.
Returns stay in percentage points. No random train/test splits.
"""
from pathlib import Path
import io, re, json, zipfile, hashlib, platform
import numpy as np
import pandas as pd
import scipy
import statsmodels.api as sm
from statsmodels.stats.multitest import multipletests
from statsmodels.stats.diagnostic import acorr_ljungbox, het_breuschpagan
from statsmodels.stats.outliers_influence import variance_inflation_factor
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT = Path(__file__).resolve().parents[1]
RAW, OUT, FIG = ROOT/'data/raw', ROOT/'results', ROOT/'docs/assets'
IND = ['NoDur','Durbl','Manuf','Enrgy','HiTec','Telcm','Shops','Hlth','Utils','Other']
FACT = ['Mkt-RF','SMB','HML','RMW','CMA']
NAMES = dict(zip(IND,['Consumer nondurables','Consumer durables','Manufacturing','Energy','High technology','Telecommunications','Shops','Health','Utilities','Other']))
URLS = {'industries':'10_Industry_Portfolios_CSV.zip','ff3':'F-F_Research_Data_Factors_CSV.zip','ff5':'F-F_Research_Data_5_Factors_2x3_CSV.zip'}

def parse_zip(path, industry=False):
    with zipfile.ZipFile(path) as z:
        text = z.read(z.namelist()[0]).decode('utf-8-sig')
    lines = text.splitlines()
    if industry:
        panel = next(i for i, line in enumerate(lines)
                     if line.strip() == 'Average Value Weighted Returns -- Monthly')
        start = next(i for i in range(panel + 1, len(lines))
                     if lines[i].strip().startswith(',NoDur'))
    else:
        start = next(i for i, line in enumerate(lines) if line.strip().startswith(',Mkt-RF'))
    rows=[]
    for line in lines[start+1:]:
        if re.match(r'^\s*\d{6},',line): rows.append(line)
        elif rows: break
    df = pd.read_csv(io.StringIO(lines[start]+'\n'+'\n'.join(rows)),index_col=0)
    df.columns = df.columns.str.strip()
    df.index = pd.to_datetime(df.index.astype(str),format='%Y%m')
    assert df.index.is_unique and df.index.is_monotonic_increasing
    return df.replace([-99.99,-999],np.nan), text.splitlines()[0]

def fit(y,x,lag=6):
    # Row-based HAC lags must represent consecutive calendar months.
    expected = pd.date_range(y.index[0], periods=len(y), freq='MS')
    if not y.index.equals(expected) or not y.index.equals(x.index):
        raise ValueError('Monthly HAC requires aligned, consecutive monthly observations.')
    return sm.OLS(y,sm.add_constant(x,has_constant='add')).fit(cov_type='HAC',cov_kwds={'maxlags':lag},use_t=False)

def block_ci(v,seed=2026,block=12,replications=2000):
    rng=np.random.default_rng(seed); n=len(v)
    starts=rng.integers(0,n,(replications,int(np.ceil(n/block))))
    idx=((starts[:,:,None]+np.arange(block))%n).reshape(replications,-1)[:,:n]
    return np.quantile(np.asarray(v)[idx].mean(axis=1),[.025,.975])

def grs_test(y, factors):
    """Classical joint-alpha F test (Gibbons, Ross and Shanken, 1989).

    Rows are common months; columns are assets/factors. Both covariance matrices
    use divisor T, so F=(T-N-K)/N * (alpha' Sigma^-1 alpha)/(1+mu' Omega^-1 mu).
    Exact F inference assumes independent Gaussian errors with constant covariance,
    conditional on factors, and stable coefficients. This is not HAC inference.
    """
    y, factors = np.asarray(y, dtype=float), np.asarray(factors, dtype=float)
    if y.ndim != 2 or factors.ndim != 2 or len(y) != len(factors):
        raise ValueError('GRS requires aligned two-dimensional asset and factor arrays.')
    t, n = y.shape; k = factors.shape[1]
    if n < 1 or k < 1 or t <= n+k or not (np.isfinite(y).all() and np.isfinite(factors).all()):
        raise ValueError('GRS requires finite data, positive dimensions, and T > N + K.')
    design = np.column_stack([np.ones(t), factors])
    if np.linalg.matrix_rank(design) != k+1:
        raise ValueError('GRS factor design must have full column rank.')
    coefficients = np.linalg.lstsq(design, y, rcond=None)[0]
    alpha = coefficients[0]
    residuals = y-design@coefficients
    centered = factors-factors.mean(axis=0)
    sigma = residuals.T@residuals/t
    omega = centered.T@centered/t
    if np.linalg.matrix_rank(sigma) != n:
        raise ValueError('GRS residual covariance must be nonsingular.')
    mean = factors.mean(axis=0)
    statistic = (t-n-k)/n * (alpha@np.linalg.solve(sigma, alpha))/(1+mean@np.linalg.solve(omega, mean))
    return dict(n_months=t, n_assets=n, n_factors=k, df1=n, df2=t-n-k,
                grs_f=float(statistic), p=float(scipy.stats.f.sf(statistic,n,t-n-k)),
                mean_abs_alpha_pp=float(np.mean(np.abs(alpha))))

def validate_sources(raw=RAW):
    """Validate against the archived manifest before producing any outputs."""
    manifest=json.loads((raw/'manifest.json').read_text())
    if {entry['file'] for entry in manifest} != {key+'.zip' for key in URLS} or len(manifest) != len(URLS):
        raise ValueError('Source manifest must contain exactly the three archived input ZIPs.')
    for entry in manifest:
        actual=hashlib.sha256((raw/entry['file']).read_bytes()).hexdigest()
        if actual != entry['sha256']:
            raise ValueError('Archived source hash mismatch: '+entry['file'])
    return manifest

def main():
    manifest=validate_sources()
    for p in [OUT,FIG,ROOT/'data/processed']: p.mkdir(parents=True,exist_ok=True)
    tables={}
    for key,url in URLS.items():
        p=RAW/(key+'.zip'); tables[key],header=parse_zip(p,key=='industries')
        entry=next(row for row in manifest if row['file']==p.name)
        assert header==entry['header'], f'Source header mismatch: {p.name}'
    dates=pd.date_range('2000-01-01','2025-12-01',freq='MS')
    d={k:v.reindex(dates) for k,v in tables.items()}
    for k,v in d.items():
        assert not v.isna().any().any(),f'Missing data in fixed sample: {k}'
    assert np.allclose(d['ff3']['RF'],d['ff5']['RF'])
    factor_differences=(d['ff3'][['Mkt-RF','SMB','HML']]-d['ff5'][['Mkt-RF','SMB','HML']]).abs().max().to_dict()
    y=d['industries'].sub(d['ff5']['RF'],axis=0)
    xs={'CAPM':d['ff5'][['Mkt-RF']], 'FF3':d['ff3'][['Mkt-RF','SMB','HML']], 'FF5':d['ff5'][FACT], 'FF3_common':d['ff5'][FACT[:3]]}
    pd.DataFrame([dict(model=name, **grs_test(y,x)) for name,x in xs.items()]).to_csv(OUT/'grs.csv',index=False)
    clean=d['industries'].add_prefix('return_').join(d['ff5']).join(d['ff3'][['Mkt-RF','SMB','HML']].add_suffix('_FF3')).join(y.add_prefix('excess_'))
    clean.index.name='month'; clean.to_csv(ROOT/'data/processed/monthly.csv')
    desc=pd.DataFrame({'mean_monthly_excess_pp':y.mean(),'monthly_sd_pp':y.std(),'min_pp':y.min(),'max_pp':y.max()}); desc.to_csv(OUT/'descriptive.csv')
    scores=[]; coef=[]; diag=[]; joint=[]; stability=[]; roll=[]; sensitivity=[]
    for ind in IND:
        for name,x in xs.items():
            m=fit(y[ind],x); ci=m.conf_int()
            scores.append(dict(industry=ind,model=name,n=int(m.nobs),r2=m.rsquared,adjusted_r2=m.rsquared_adj,rmse=np.sqrt(np.mean(m.resid**2))))
            for term in m.params.index:
                coef.append(dict(industry=ind,model=name,term=term,estimate=m.params[term],se=m.bse[term],p=m.pvalues[term],low=ci.loc[term,0],high=ci.loc[term,1]))
            if name=='FF5':
                ordinary=sm.OLS(y[ind],sm.add_constant(x)).fit()
                diag.append(dict(industry=ind,ljung_box_p=acorr_ljungbox(m.resid,lags=[12],return_df=True)['lb_pvalue'].iloc[0],breusch_pagan_p=het_breuschpagan(m.resid,sm.add_constant(x))[1],max_cooks=float(ordinary.get_influence().cooks_distance[0].max())))
                joint.append(dict(industry=ind,p=float(m.wald_test('RMW = 0, CMA = 0',scalar=True).pvalue)))
                for lag in [3,12]:
                    alt=fit(y[ind],x,lag)
                    sensitivity.append(dict(industry=ind,check=f'HAC_{lag}',alpha=alt.params['const'],alpha_p=alt.pvalues['const']))
                keep=ordinary.get_influence().cooks_distance[0] <= 4/len(y)
                # Trimming introduces calendar gaps and selects on fitted residuals.
                # Retain coefficient sensitivity, without trimmed-sample inference.
                alt=sm.OLS(y.loc[keep,ind],sm.add_constant(x.loc[keep])).fit()
                sensitivity.append(dict(industry=ind,check='drop_cooks_gt_4_over_n',alpha=alt.params['const'],alpha_p=np.nan,n=int(keep.sum())))
        x=sm.add_constant(xs['FF5']); post=(x.index>='2013-01-01').astype(int)
        interactions=x.mul(post,axis=0).add_prefix('post_'); full=x.join(interactions)
        br=sm.OLS(y[ind],full).fit(cov_type='HAC',cov_kwds={'maxlags':6})
        restriction=', '.join(c+' = 0' for c in interactions)
        stability.append(dict(industry=ind,p=float(br.wald_test(restriction,scalar=True).pvalue)))
        for t in range(59,len(y)):
            m=fit(y[ind].iloc[t-59:t+1],xs['FF5'].iloc[t-59:t+1])
            roll.append(dict(month=y.index[t],industry=ind,beta=m.params['Mkt-RF'],low=m.conf_int().loc['Mkt-RF',0],high=m.conf_int().loc['Mkt-RF',1]))
    scores=pd.DataFrame(scores); co=pd.DataFrame(coef)
    co['q_alpha']=np.nan
    for name in xs:
        mask=(co.model==name)&(co.term=='const'); co.loc[mask,'q_alpha']=multipletests(co.loc[mask,'p'],method='fdr_bh')[1]
    scores.to_csv(OUT/'in_sample.csv',index=False); co.to_csv(OUT/'coefficients.csv',index=False)
    pd.DataFrame(diag).to_csv(OUT/'diagnostics.csv',index=False)
    pd.DataFrame(sensitivity).to_csv(OUT/'sensitivity.csv',index=False)
    for name,records in [('added_factors',joint),('stability',stability)]:
        table=pd.DataFrame(records);table['q']=multipletests(table.p,method='fdr_bh')[1];table.to_csv(OUT/(name+'.csv'),index=False)
    rolling=pd.DataFrame(roll);rolling.to_csv(OUT/'rolling.csv',index=False)
    vx=sm.add_constant(xs['FF5']); pd.DataFrame({'factor':FACT,'vif':[variance_inflation_factor(vx.values,i) for i in range(1,6)]}).to_csv(OUT/'vif.csv',index=False)
    # Expanding estimation: for each target month, use outcomes strictly before it.
    # Contemporaneous tests condition on realized factors; lagged tests do not.
    predictions=[]
    for t in range(180,len(y)):
        for ind in IND:
            row={'month':y.index[t],'industry':ind,'actual':y[ind].iloc[t],'mean':y[ind].iloc[:t].mean(),'train_end':y.index[t-1]}
            for name,x in xs.items():
                b=np.linalg.lstsq(sm.add_constant(x.iloc[:t]).values,y[ind].iloc[:t].values,rcond=None)[0]
                row[name]=np.r_[1,x.iloc[t].values]@b
            # Previous month's factors are assumed available at target-month start.
            b=np.linalg.lstsq(sm.add_constant(xs['FF5'].iloc[:t-1]).values,y[ind].iloc[1:t].values,rcond=None)[0]
            row['Lagged_FF5']=np.r_[1,xs['FF5'].iloc[t-1].values]@b
            predictions.append(row)
    pred=pd.DataFrame(predictions);pred.to_csv(OUT/'predictions.csv',index=False)
    metrics=[]; gains=[]; bootstrap_sensitivity=[]
    for ind,g in pred.groupby('industry',sort=False):
        base=np.mean((g.actual-g['mean'])**2)
        for name in [*xs,'Lagged_FF5','mean']:
            mse=np.mean((g.actual-g[name])**2)
            metrics.append(dict(industry=ind,model=name,rmse=np.sqrt(mse),mae=np.mean(abs(g.actual-g[name])),r2_vs_mean=1-mse/base))
        for name in ['CAPM','FF3','FF3_common']:
            loss=(g.actual-g[name])**2-(g.actual-g.FF5)**2;lo,hi=block_ci(loss)
            gains.append(dict(industry=ind,comparison=name,mean_mse_gain=loss.mean(),low=lo,high=hi,rmse_reduction_pct=100*(1-np.sqrt(np.mean((g.actual-g.FF5)**2)/np.mean((g.actual-g[name])**2)))))
        loss=(g.actual-g.FF3)**2-(g.actual-g.FF5)**2
        for block in [6,12,24]:
            lo,hi=block_ci(loss,block=block,replications=10000)
            bootstrap_sensitivity.append(dict(industry=ind,comparison='FF3',block_length=block,replications=10000,seed=2026,mean_mse_gain=loss.mean(),low=lo,high=hi))
    metrics=pd.DataFrame(metrics);gains=pd.DataFrame(gains)
    metrics.to_csv(OUT/'out_of_sample.csv',index=False);gains.to_csv(OUT/'loss_comparisons.csv',index=False)
    pd.DataFrame(bootstrap_sensitivity).to_csv(OUT/'bootstrap_sensitivity.csv',index=False)
    period=[]
    for label,start,end in [('2015–2019','2015','2019-12-31'),('2020–2025','2020','2025-12-31'),('Excluding Mar–Apr 2020','2015','2025-12-31')]:
        g=pred[(pred.month>=start)&(pred.month<=end)]
        if label.startswith('Excluding'):g=g[~g.month.isin(pd.to_datetime(['2020-03-01','2020-04-01']))]
        for name in ['CAPM','FF3','FF5','Lagged_FF5','mean']:
            period.append(dict(period=label,model=name,pooled_rmse=np.sqrt(np.mean((g.actual-g[name])**2))))
    pd.DataFrame(period).to_csv(OUT/'period_sensitivity.csv',index=False)
    plt.rcParams.update({'font.family':'sans-serif','font.size':11,'axes.spines.top':False,'axes.spines.right':False,'figure.facecolor':'#faf8f3','axes.facecolor':'#faf8f3','savefig.facecolor':'#faf8f3'})
    colors=['#9a3847','#cc9b4c','#1b6a72']
    def save(name):
        plt.tight_layout();plt.savefig(FIG/(name+'.png'),dpi=180,bbox_inches='tight');plt.close()
    fig,ax=plt.subplots(figsize=(10,5))
    for j,name in enumerate(['CAPM','FF3','FF5']):
        ax.bar(np.arange(10)+(j-1)*.25,scores[scores.model==name].set_index('industry').loc[IND,'adjusted_r2'],.24,label=name,color=colors[j])
    ax.set(xticks=np.arange(10),xticklabels=IND,ylabel='Adjusted R²',ylim=(0,1),title='More factors explain more variation, unevenly across industries');ax.legend(ncol=3);save('fit')
    heat=co[(co.model=='FF5')&(co.term!='const')].pivot(index='industry',columns='term',values='estimate').loc[IND,FACT]
    fig,ax=plt.subplots(figsize=(9,6));im=ax.imshow(heat,cmap='RdBu_r',vmin=-1.5,vmax=1.5)
    ax.set(xticks=range(5),xticklabels=FACT,yticks=range(10),yticklabels=IND,title='Five-factor exposures differ across industries')
    for i in range(10):
        for j in range(5):ax.text(j,i,f'{heat.iloc[i,j]:.2f}',ha='center',va='center',color='white' if abs(heat.iloc[i,j])>1 else '#18282d')
    fig.colorbar(im,ax=ax,label='Return slope (pp / pp)');save('exposures')
    fig,ax=plt.subplots(figsize=(10,5))
    for j,name in enumerate(['CAPM','FF3','FF5']):
        ax.bar(np.arange(10)+(j-1)*.25,metrics[metrics.model==name].set_index('industry').loc[IND,'rmse'],.24,label=name,color=colors[j])
    ax.set(xticks=np.arange(10),xticklabels=IND,ylabel='Monthly RMSE (percentage points)',title='2015–2025: expanding-window conditional fit');ax.legend(ncol=3);save('holdout')
    fig,axes=plt.subplots(2,2,figsize=(11,6),sharex=True)
    for ax,ind in zip(axes.flat,['HiTec','Enrgy','Utils','Durbl']):
        r=rolling[rolling.industry==ind];ax.plot(r.month,r.beta,color='#1b6a72');ax.fill_between(r.month,r.low,r.high,alpha=.15,color='#1b6a72');ax.axhline(1,color='gray',lw=.7);ax.set_title(NAMES[ind]);ax.set_ylabel('Market beta')
    fig.suptitle('60-month FF5 market exposures with pointwise 95% HAC intervals');save('rolling')
    a=co[(co.model=='FF5')&(co.term=='const')].set_index('industry').loc[IND]
    fig,ax=plt.subplots(figsize=(9,5));ax.errorbar(a.estimate,np.arange(10),xerr=[a.estimate-a.low,a.high-a.estimate],fmt='o',color='#1b6a72',capsize=3);ax.axvline(0,color='gray',lw=1);ax.set(yticks=range(10),yticklabels=IND,xlabel='Monthly alpha (percentage points)',title='FF5 intercepts with pointwise 95% HAC intervals');save('alpha')
    fig,ax=plt.subplots(figsize=(10,5))
    for j,name in enumerate(['Lagged_FF5','mean']):
        ax.bar(np.arange(10)+(j-.5)*.35,metrics[metrics.model==name].set_index('industry').loc[IND,'rmse'],.34,label={'Lagged_FF5':'Previous-month factors','mean':'Expanding historical mean'}[name],color=[colors[0],colors[2]][j])
    ax.set(xticks=np.arange(10),xticklabels=IND,ylabel='Monthly RMSE (percentage points)',title='Forecasting with lagged factors faces a harder test');ax.legend();save('forecast')
    summary={'sample_start':'2000-01','sample_end':'2025-12','months':len(y),'industries':IND,'evaluation_months':132,'seed':2026,'bootstrap_replications':2000,'block_length':12,'missing_values_in_sample':int(clean.isna().sum().sum()),'max_factor_file_difference_pp':factor_differences,'sources':manifest,'versions':{'python':platform.python_version(),'numpy':np.__version__,'pandas':pd.__version__,'scipy':scipy.__version__,'statsmodels':sm.__version__,'matplotlib':matplotlib.__version__},'mean_adjusted_r2':scores.groupby('model').adjusted_r2.mean().to_dict(),'mean_industry_rmse':metrics.groupby('model').rmse.mean().to_dict()}
    summary['bootstrap_sensitivity']={'block_lengths':[6,12,24],'replications':10000,'seed':2026,'comparison':'FF5 versus published FF3','industries':'all ten'}
    (OUT/'summary.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
