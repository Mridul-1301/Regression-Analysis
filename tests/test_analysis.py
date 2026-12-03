"""Independent checks of parsing, units, time ordering, and reported estimates."""
import unittest,sys,json,hashlib,tempfile,zipfile,shutil
from pathlib import Path
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from analyze import parse_zip,IND,FACT,fit,block_ci,validate_sources,grs_test
class AnalysisChecks(unittest.TestCase):
 def setUp(self):
  self.d=pd.read_csv(ROOT/'data/processed/monthly.csv',index_col=0,parse_dates=True)
 def test_fixed_sample_and_units(self):
  self.assertEqual(len(self.d),312)
  self.assertTrue(self.d.index.equals(pd.date_range('2000-01-01','2025-12-01',freq='MS')))
  self.assertFalse(self.d.isna().any().any())
  for i in IND:np.testing.assert_allclose(self.d['return_'+i]-self.d.RF,self.d['excess_'+i],atol=1e-12)
 def test_grs_independent_multivariate_wald(self):
  import statsmodels.api as sm
  from scipy.stats import f
  reported=pd.read_csv(ROOT/'results/grs.csv').set_index('model')
  self.assertEqual(set(reported.index),{'CAPM','FF3','FF5','FF3_common'})
  models={'CAPM':FACT[:1],'FF3':[c+'_FF3' for c in FACT[:3]],'FF5':FACT,'FF3_common':FACT[:3]}
  for name,cols in models.items():
   x=sm.add_constant(self.d[cols]);t=len(x);n=len(IND);k=len(cols)
   fits=[sm.OLS(self.d['excess_'+i],x).fit() for i in IND]
   alpha=np.array([m.params['const'] for m in fits]);e=np.column_stack([m.resid for m in fits])
   # Independent regression route: covariance of OLS intercepts, then scale Wald.
   alpha_cov=(e.T@e/(t-k-1))*fits[0].normalized_cov_params.loc['const','const']
   wald=alpha@np.linalg.solve(alpha_cov,alpha)
   expected=wald*(t-n-k)/(n*(t-k-1))
   row=reported.loc[name]
   self.assertAlmostEqual(row.grs_f,expected,places=10)
   self.assertAlmostEqual(row.p,f.sf(expected,n,t-n-k),places=10)
   self.assertAlmostEqual(row.mean_abs_alpha_pp,np.abs(alpha).mean(),places=10)
   self.assertEqual((row.n_months,row.n_assets,row.n_factors,row.df1,row.df2),(t,n,k,n,t-n-k))
 def test_grs_single_asset_and_unit_invariance(self):
  import statsmodels.api as sm
  factors=self.d[FACT].to_numpy();y=self.d[['excess_'+i for i in IND]].to_numpy()
  single=grs_test(y[:,:1],factors)
  ordinary=sm.OLS(y[:,0],sm.add_constant(factors)).fit()
  self.assertAlmostEqual(single['grs_f'],ordinary.tvalues[0]**2,places=10)
  full=grs_test(y,factors);scaled=grs_test(y/100,factors/100)
  self.assertAlmostEqual(full['grs_f'],scaled['grs_f'],places=10)
  self.assertAlmostEqual(full['mean_abs_alpha_pp']/100,scaled['mean_abs_alpha_pp'],places=10)
  with self.assertRaisesRegex(ValueError,'nonsingular'):grs_test(np.column_stack([y[:,0],y[:,0]]),factors)
 def test_monthly_value_weighted_parser(self):
  a,_=parse_zip(ROOT/'data/raw/industries.zip',True)
  self.assertEqual(len(a.columns),10)
  self.assertTrue(a.index.is_unique)
  self.assertGreater(len(a),1000)
  # The calendar also excludes accidental annual-panel parsing.
  self.assertEqual(str(a.index[0].date()),'1926-07-01')
  # Put a misleading equal-weight header first to check selection by panel name.
  fixture='Header\nAverage Equal Weighted Returns -- Monthly\n,NoDur\n192607,99\n\nAverage Value Weighted Returns -- Monthly\n,NoDur\n192607,1.44\n\n'
  with tempfile.TemporaryDirectory() as directory:
   path=Path(directory)/'panels.zip'
   with zipfile.ZipFile(path,'w') as archive:archive.writestr('panels.csv',fixture)
   selected,_=parse_zip(path,True)
   self.assertAlmostEqual(selected.iloc[0,0],1.44)
 def test_estimates_independent_lstsq(self):
  c=pd.read_csv(ROOT/'results/coefficients.csv');x=np.column_stack([np.ones(312),self.d[FACT]])
  for ind in IND:
   b=np.linalg.lstsq(x,self.d['excess_'+ind],rcond=None)[0]
   reported=c[(c.industry==ind)&(c.model=='FF5')].set_index('term').loc[['const']+FACT,'estimate']
   np.testing.assert_allclose(b,reported,atol=1e-10)
 def test_temporal_validation_and_lag_alignment(self):
  p=pd.read_csv(ROOT/'results/predictions.csv',parse_dates=['month','train_end'])
  self.assertEqual(len(p),1320);self.assertTrue((p.train_end==p.month-pd.offsets.MonthBegin(1)).all())
  self.assertFalse(p.duplicated(['month','industry']).any())
  self.assertEqual(p.month.min(),pd.Timestamp('2015-01-01'))
  for ind in IND:
   for t in [180,242,311]:
    row=p[(p.industry==ind)&(p.month==self.d.index[t])].iloc[0]
    x=np.column_stack([np.ones(t),self.d[FACT].iloc[:t]])
    b=np.linalg.lstsq(x,self.d['excess_'+ind].iloc[:t],rcond=None)[0]
    self.assertAlmostEqual(row.FF5,np.r_[1,self.d[FACT].iloc[t]]@b,places=10)
    x=np.column_stack([np.ones(t-1),self.d[FACT].iloc[:t-1]])
    b=np.linalg.lstsq(x,self.d['excess_'+ind].iloc[1:t],rcond=None)[0]
    self.assertAlmostEqual(row.Lagged_FF5,np.r_[1,self.d[FACT].iloc[t-1]]@b,places=10)
 def test_snapshot_hashes(self):
  manifest=validate_sources()
  self.assertEqual(json.loads((ROOT/'results/summary.json').read_text())['sources'],manifest)
  with tempfile.TemporaryDirectory() as directory:
   raw=Path(directory)
   for name in ['manifest.json','ff3.zip','ff5.zip','industries.zip']:shutil.copy2(ROOT/'data/raw'/name,raw/name)
   with (raw/'ff3.zip').open('ab') as f:f.write(b'tampered')
   with self.assertRaisesRegex(ValueError,'hash mismatch'):validate_sources(raw)
 def test_nested_fit_and_metrics(self):
  a=pd.read_csv(ROOT/'results/in_sample.csv').pivot(index='industry',columns='model',values='r2')
  self.assertTrue((a.FF5>=a.FF3_common-1e-12).all())
  p=pd.read_csv(ROOT/'results/predictions.csv');m=pd.read_csv(ROOT/'results/out_of_sample.csv')
  for r in m.itertuples():
   g=p[p.industry==r.industry];self.assertAlmostEqual(r.rmse,np.sqrt(np.mean((g.actual-g[r.model])**2)),places=10)
 def test_processed_source_alignment(self):
  for name,is_industry in [('industries',True),('ff3',False),('ff5',False)]:
   raw,_=parse_zip(ROOT/'data/raw'/(name+'.zip'),is_industry)
   columns=IND if is_industry else (FACT+['RF'] if name=='ff5' else FACT[:3])
   processed=['return_'+c if is_industry else c+'_FF3' if name=='ff3' else c for c in columns]
   np.testing.assert_allclose(raw.loc[self.d.index,columns],self.d[processed],atol=1e-12)
 def test_trimmed_sensitivity_has_no_inference(self):
  import statsmodels.api as sm
  table=pd.read_csv(ROOT/'results/sensitivity.csv')
  trimmed=table[table.check=='drop_cooks_gt_4_over_n'].set_index('industry')
  self.assertEqual(len(trimmed),10);self.assertTrue(trimmed.alpha_p.isna().all())
  x=np.column_stack([np.ones(len(self.d)),self.d[FACT]])
  for ind in IND:
   y=self.d['excess_'+ind].to_numpy();m=sm.OLS(y,x).fit()
   keep=m.get_influence().cooks_distance[0]<=4/len(y)
   expected=np.linalg.lstsq(x[keep],y[keep],rcond=None)[0][0]
   self.assertAlmostEqual(trimmed.loc[ind,'alpha'],expected,places=10)
   self.assertEqual(trimmed.loc[ind,'n'],keep.sum())
  with self.assertRaisesRegex(ValueError,'consecutive'):
   fit(self.d.excess_NoDur.drop(self.d.index[2]),self.d[FACT].drop(self.d.index[2]))
 def test_bootstrap_sensitivity_and_circular_blocks(self):
  table=pd.read_csv(ROOT/'results/bootstrap_sensitivity.csv')
  self.assertEqual(len(table),30)
  self.assertFalse(table.duplicated(['industry','block_length']).any())
  self.assertEqual(set(table.block_length),{6,12,24})
  self.assertTrue((table.replications==10000).all());self.assertTrue((table.seed==2026).all())
  pred=pd.read_csv(ROOT/'results/predictions.csv')
  for ind in IND:
   g=pred[pred.industry==ind];loss=(g.actual-g.FF3)**2-(g.actual-g.FF5)**2
   np.testing.assert_allclose(table[table.industry==ind].mean_mse_gain,loss.mean(),atol=1e-12)
  # A full-length circular block contains every observation, whatever its start.
  values=np.array([1.,4.,-2.,9.,3.])
  np.testing.assert_allclose(block_ci(values,block=len(values),replications=500),[values.mean()]*2,atol=1e-12)
  six=table[(table.block_length==6)&table.industry.isin(['NoDur','Shops'])]
  self.assertTrue(((six.low<0)&(six.high>0)).all())
if __name__=='__main__':unittest.main()
