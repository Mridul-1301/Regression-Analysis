"""Independent checks of parsing, units, time ordering, and reported estimates."""
import unittest,sys,json,hashlib
from pathlib import Path
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from analyze import parse_zip,IND,FACT
class AnalysisChecks(unittest.TestCase):
 def setUp(self):
  self.d=pd.read_csv(ROOT/'data/processed/monthly.csv',index_col=0,parse_dates=True)
 def test_fixed_sample_and_units(self):
  self.assertEqual(len(self.d),312)
  self.assertTrue(self.d.index.equals(pd.date_range('2000-01-01','2025-12-01',freq='MS')))
  self.assertFalse(self.d.isna().any().any())
  for i in IND:np.testing.assert_allclose(self.d['return_'+i]-self.d.RF,self.d['excess_'+i],atol=1e-12)
 def test_monthly_value_weighted_parser(self):
  a,_=parse_zip(ROOT/'data/raw/industries.zip',True)
  self.assertEqual(len(a.columns),10)
  self.assertTrue(a.index.is_unique)
  self.assertGreater(len(a),1000)
  # First published monthly row must be 192607, not an annual or equal-weight panel.
  self.assertEqual(str(a.index[0].date()),'1926-07-01')
 def test_estimates_independent_lstsq(self):
  c=pd.read_csv(ROOT/'results/coefficients.csv');x=np.column_stack([np.ones(312),self.d[FACT]])
  for ind in IND:
   b=np.linalg.lstsq(x,self.d['excess_'+ind],rcond=None)[0]
   reported=c[(c.industry==ind)&(c.model=='FF5')].set_index('term').loc[['const']+FACT,'estimate']
   np.testing.assert_allclose(b,reported,atol=1e-10)
 def test_temporal_validation_and_lag_alignment(self):
  p=pd.read_csv(ROOT/'results/predictions.csv',parse_dates=['month','train_end'])
  self.assertEqual(len(p),1320);self.assertTrue((p.train_end<p.month).all())
  self.assertEqual(p.month.min(),pd.Timestamp('2015-01-01'))
  for ind in IND:
   row=p[p.industry==ind].iloc[0]
   x=np.column_stack([np.ones(180),self.d[FACT].iloc[:180]])
   b=np.linalg.lstsq(x,self.d['excess_'+ind].iloc[:180],rcond=None)[0]
   self.assertAlmostEqual(row.FF5,np.r_[1,self.d[FACT].iloc[180]]@b,places=10)
   x=np.column_stack([np.ones(179),self.d[FACT].iloc[:179]])
   b=np.linalg.lstsq(x,self.d['excess_'+ind].iloc[1:180],rcond=None)[0]
   self.assertAlmostEqual(row.Lagged_FF5,np.r_[1,self.d[FACT].iloc[179]]@b,places=10)
 def test_snapshot_hashes(self):
  s=json.loads((ROOT/'results/summary.json').read_text())
  for f in s['sources']:self.assertEqual(hashlib.sha256((ROOT/'data/raw'/f['file']).read_bytes()).hexdigest(),f['sha256'])
 def test_nested_fit_and_metrics(self):
  a=pd.read_csv(ROOT/'results/in_sample.csv').pivot(index='industry',columns='model',values='r2')
  self.assertTrue((a.FF5>=a.FF3_common-1e-12).all())
  p=pd.read_csv(ROOT/'results/predictions.csv');m=pd.read_csv(ROOT/'results/out_of_sample.csv')
  for r in m.itertuples():
   g=p[p.industry==r.industry];self.assertAlmostEqual(r.rmse,np.sqrt(np.mean((g.actual-g[r.model])**2)),places=10)
if __name__=='__main__':unittest.main()
