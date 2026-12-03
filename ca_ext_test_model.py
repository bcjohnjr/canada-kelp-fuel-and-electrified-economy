import unittest
import numpy as np,pandas as pd
from ca_ext_model import A,solve,R,inventory
class Test(unittest.TestCase):
 def setUp(self):
  self.s=pd.read_csv(R/'ca_ext_scenarios.csv').set_index('case');self.d=pd.read_csv(R/'ca_ext_allocations.csv');self.n=pd.read_csv(R/'ca_ext_nutrient_balance.csv')
 def test_no_double_count(self):
  i=pd.read_csv(R/'ca_ext_resource_inventory.csv');self.assertAlmostEqual(i.legacy_reserved_mt.sum(),15); self.assertTrue(np.allclose(i.eligible_mt,i.legacy_reserved_mt+i.cap_mt)); self.assertTrue((self.s.fuel_twh<=A['baseline_eft_twh']+1e-8).all())
 def test_npk(self): self.assertTrue(np.allclose(self.n.export_kt,self.n[['aqueous_kt','hydrochar_kt','biochar_kt','mineral_kt','black_carbon_kt']].sum(axis=1)))
 def test_carbon(self):
  c=pd.read_csv(R/'ca_ext_carbon_balance.csv').iloc[0];self.assertAlmostEqual(c.target_c_mt,c.retained_biogenic_c_mt+c.external_retained_c_mt);self.assertEqual(c.approved_soil_fossil_c_mt,0)
 def test_capacity(self):
  for (case,reg),d in self.d.groupby(['case','region']):self.assertLessEqual(d.thermal_twh.sum(),self.s.loc[case,reg+'_modules']*A['module_mwth']*8760*A['module_cf']/1e6+1e-7)
 def test_stoich(self): self.assertTrue(np.allclose(self.s.black_carbon_kt,.75*self.s.methane_kt))
 def test_switch(self): self.assertEqual(self.s.loc['no_HTGR','modules'],0);self.assertEqual(self.s.loc['no_pyrolysis','methane_kt'],0);self.assertEqual(self.s.loc['low_avoid','feed_mt'],0)
 def test_cost(self): self.assertTrue(np.allclose(self.s.net_delta_bn,self.s.cost_bn-self.s.fuel_twh*self.s.avoid/1000));self.assertTrue(np.allclose(self.s.conditional_annual_bn,A['baseline_cost_bn']+self.s.net_delta_bn,equal_nan=True))
 def test_repeat(self):
  x,_,_=solve('repeat');self.assertAlmostEqual(x['net_delta_bn'],self.s.loc['central','net_delta_bn'],places=8)
 def test_inventory(self):
  c=pd.read_csv(R/'ca_ext_crop_inputs.csv');self.assertTrue(np.allclose(c[['prairie_share','east_share','other_share']].sum(axis=1),1));self.assertTrue((c.collection_cap<=.4).all())
 def test_fossil_soil(self): self.assertEqual(self.s.loc['central','conditional_fossil_retained_mt'],0);self.assertGreater(self.s.loc['conditional_black_carbon_soil_50pct','conditional_fossil_retained_mt'],0)
if __name__=='__main__':unittest.main(verbosity=2)
