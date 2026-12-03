import unittest
import pandas as pd,numpy as np
from ca_ext_model import R,A,solve
from ca_ext_stress import N,ranges
class Stress(unittest.TestCase):
 def setUp(self):self.d=pd.read_csv(R/'ca_ext_stress_ensemble.csv')
 def test_draws(self):
  self.assertEqual(len(self.d),N);self.assertEqual(self.d.draw.nunique(),N)
  for k,(lo,hi) in ranges.items():self.assertTrue(self.d[k].between(lo,hi).all())
 def test_cap(self):self.assertTrue(np.allclose(self.d.remaining_eft_twh+self.d.kelp_fuel_twh+self.d.terrestrial_fuel_twh,A['baseline_eft_twh']));self.assertTrue((self.d.remaining_eft_twh>=-1e-7).all())
 def test_validity(self):self.assertTrue(self.d.loc[~self.d.valid_reference,'conditional_winter_bn'].isna().all());self.assertTrue((self.d.loc[self.d.valid_reference,'conditional_winter_bn']<=A['baseline_winter_bn']+1e-7).all())
 def test_site_charge(self):
  a=solve('base')[0];b=solve('high site',site_capex=800e6)[0];self.assertGreaterEqual(b['net_delta_bn'],a['net_delta_bn']-1e-8)
 def test_finance(self):
  a=solve('base')[0];b=solve('high finance',finance=.07)[0];self.assertGreaterEqual(b['net_delta_bn'],a['net_delta_bn']-1e-8)
if __name__=='__main__':unittest.main(verbosity=2)
