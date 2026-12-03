"""Deterministic stratified joint stress ensemble; frequencies are not probabilities."""
from ca_ext_model import A,solve,R,crf
from ca_ext_marine_v4 import AREA,BASE_YIELD,FUEL,REFINERY
import numpy as np,pandas as pd
from scipy.stats import qmc
N=64; SEED=20261203
ranges={'capex':(3500,6000),'site_capex':(200e6,800e6),'finance':(.04,.07),'grid':(60,160),'gas_west':(1.6,8),'gas_east':(3,10),'avoid':(130,321.49),'removal_mult':(.6,1.25),'hemp_mult':(0,1),'biocrude':(.2,.38),'leak':(.01,.04),'oxidation':(0,.1),'wet_t_ha':(100,200),'dry_fraction':(.10,.14),'occupancy':(.5,1),'nutrient_factor':(.65,.85),'farm_cost':(150,500)}
def main():
 u=qmc.LatinHypercube(d=len(ranges),seed=SEED).random(N);rows=[]
 for i,v in enumerate(u):
  x={k:lo+(hi-lo)*z for (k,(lo,hi)),z in zip(ranges.items(),v)};p={k:x[k] for k in list(ranges)[:12]};base=solve('stress',**p)[0];delta=max(0,x['wet_t_ha']*x['dry_fraction']*x['occupancy']*x['nutrient_factor']-BASE_YIELD)*AREA*100/1e6
  line=(9900-2500)*.5*x['occupancy']*(crf(x['finance'],5)+.03)*AREA*100/1e9
  candidates=[]
  for f in [0,.25,.5,.75,1] if delta>0 else [0]:
   mass=f*delta;fuel=mass*FUEL;cap=A['baseline_eft_twh']-fuel
   if cap<0:continue
   t=base if f==0 else solve('stress',eft_cap=cap,**p)[0]
   cost=t['net_delta_bn']+mass*(x['farm_cost']+REFINERY)/1000+line*f-fuel*x['avoid']/1000
   candidates.append((cost,f,fuel,t))
  net,f,fuel,t=min(candidates,key=lambda z:(z[0],z[1]));valid=t['legacy_shortfall_mt']<1e-8
  rows.append(dict(draw=i,**x,legacy_shortfall_mt=t['legacy_shortfall_mt'],valid_reference=valid,kelp_fraction=f,kelp_fuel_twh=fuel,terrestrial_fuel_twh=t['fuel_twh'],modules=t['modules'],remaining_eft_twh=A['baseline_eft_twh']-fuel-t['fuel_twh'],conditional_annual_bn=A['baseline_cost_bn']+net if valid else np.nan,conditional_winter_bn=A['baseline_winter_bn']+net if valid else np.nan,terrestrial_gross_ghg_mt=t['ghg_mt'],external_biochar_mt=t['external_biochar_mt']))
 d=pd.DataFrame(rows);d.to_csv(R/'ca_ext_stress_ensemble.csv',index=False);v=d[d.valid_reference];print('valid',len(v),'of',len(d),'winter quantiles',v.conditional_winter_bn.quantile([.05,.5,.95]).to_dict(),'below petroleum 2025',sum(v.conditional_winter_bn<A['petroleum_2025_bn']),'below October 2026',sum(v.conditional_winter_bn<A['petroleum_oct2026_bn']),'HTGR selected',sum(v.modules>0),'kelp selected',sum(v.kelp_fraction>0))
 assert (d.remaining_eft_twh>=-1e-7).all();assert d.loc[~d.valid_reference,'conditional_winter_bn'].isna().all();assert (v.conditional_winter_bn<=A['baseline_winter_bn']+1e-7).all()
if __name__=='__main__':main()
