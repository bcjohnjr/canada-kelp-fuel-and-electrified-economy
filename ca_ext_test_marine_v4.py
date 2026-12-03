import unittest
import numpy as np
import pandas as pd
from ca_ext_marine_v4 import R,A,AREA,FUEL,BASE_YIELD
from ca_ext_model import solve
class MarineTest(unittest.TestCase):
 def setUp(self):
  self.k=pd.read_csv(R/'ca_ext_bc_kelp_joint_sensitivity.csv');self.h=pd.read_csv(R/'ca_ext_canada_harvester_energy.csv');self.d=pd.read_csv(R/'ca_ext_canada_utility_drone_sensitivity.csv')
 def test_no_double_count(self):self.assertTrue((self.k.remaining_eft_twh>=-1e-8).all());self.assertTrue(np.allclose(self.k.remaining_eft_twh+self.k.selected_kelp_liquid_twh+self.k.selected_terrestrial_liquid_twh,A['baseline_eft_twh']))
 def test_binding_cap(self):
  q,_,_=solve("binding check",eft_cap=10);self.assertLessEqual(q["fuel_twh"],10+1e-8);self.assertGreater(q["fuel_twh"],9.99)
 def test_transfer(self):self.assertTrue(np.allclose(self.k.effective_dry_t_ha,self.k.wet_t_ha*self.k.dry_fraction*self.k.occupancy*self.k.net_cut_multiplier*.85))
 def test_area_cap(self):self.assertTrue(self.k.selected_fraction.between(0,1).all());self.assertTrue(np.allclose(self.k.selected_extra_dry_mt,self.k.physical_extra_dry_mt*self.k.selected_fraction))
 def test_fuel(self):self.assertTrue(np.allclose(self.k.selected_kelp_liquid_twh,self.k.selected_extra_dry_mt*FUEL))
 def test_optional_upgrade(self):self.assertTrue((self.k.difference_vs_v3_bn<=1e-7).all());self.assertTrue((self.k.loc[self.k.effective_dry_t_ha<=BASE_YIELD,'selected_fraction']==0).all())
 def test_energy(self):self.assertAlmostEqual(self.h.iloc[0].annual_component_gwh,68.92680121527778);self.assertAlmostEqual(self.h.iloc[2].annual_component_gwh,25.705374710648147);self.assertLess(self.h.iloc[-1].saving_pct,0)
 def test_drone(self):t=self.d[self.d.density_per_km2==2];self.assertTrue(np.allclose(t.pv_charging_gwh,7.3630282));self.assertTrue(np.allclose(t.annual_cost_cad_m,163.41643684548856));self.assertTrue((self.d[self.d.assumed_max_avoided_cad_km2==0].conditional_net_cad_m<=0).all())
 def test_map_area(self):m=pd.read_csv(R/'ca_ext_marine_regions.csv');self.assertAlmostEqual(m.least_cost_km2.sum(),25215.85);self.assertTrue((m.least_cost_km2<=m.area_cap_km2).all())
if __name__=='__main__':unittest.main(verbosity=2)
