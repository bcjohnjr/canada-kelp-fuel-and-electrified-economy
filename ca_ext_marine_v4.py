"""Incremental joint marine/terrestrial screen. Device savings not credited to national costs."""
from pathlib import Path
import math
import pandas as pd
from ca_ext_model import A,solve,crf
R=Path(__file__).resolve().parent
AREA=3330.7; TOTAL_AREA=25215.85; BASE_YIELD=12*.85; DM=.12; NATURAL=.85
FUEL=45.5368491288/20.120559; REFINERY=3.473963478175702*1000/20.120559
CASES=[('Original learning yield',100,1,1,0),('Correa annual line yield',103.25,1,1,0),('Camus high crop / 50% occupancy',124,.5,1,.5),('Camus high crop / 75% occupancy',124,.75,1,.5),('Camus high crop / full occupancy',124,1,1,.5),('Buschmann projected maximum / full occupancy',200,1,1,.5),('Buschmann projected maximum / 75% occupancy',200,.75,1,.5),('Camus trim failure / no regrowth',124,1,.6,.5),('Camus unverified second cut +30%',124,1,1.3,.5)]
def main():
 base,_,_=solve('V3 reference'); rows=[]; cache={}
 for name,wet,occ,regrowth,rope in CASES:
  gross=wet*DM*occ*regrowth; eff=gross*NATURAL; delta=max(0,eff-BASE_YIELD)*AREA*100/1e6
  for marginal in [150,250,350,500]:
   line_cost=(9900-2500)*rope*occ*(crf(.07,5)+.03)*AREA*100/1e9
   trials=[]
   for fraction in [0,.25,.5,.75,1]:
    if delta<=0 and fraction>0:continue
    mass=delta*fraction; fuel=mass*FUEL; kcost=mass*(marginal+REFINERY)/1000+line_cost*fraction
    if fuel>A['baseline_eft_twh']+1e-8:continue
    cap=max(0,A['baseline_eft_twh']-fuel)
    if cap not in cache:cache[cap]=solve('combined',eft_cap=cap)[0]
    t=cache[cap]; combined=A['baseline_cost_bn']+t['net_delta_bn']+kcost-fuel*A['avoided_cad_mwh']/1000
    trials.append((combined,fraction,mass,fuel,kcost,t))
   annual,fraction,mass,fuel,kcost,t=min(trials,key=lambda z:(z[0],z[1]))
   rows.append(dict(case=name,wet_t_ha=wet,dry_fraction=DM,occupancy=occ,net_cut_multiplier=regrowth,gross_dry_t_ha=gross,effective_dry_t_ha=eff,baseline_effective_dry_t_ha=BASE_YIELD,physical_extra_dry_mt=delta,physical_extra_liquid_twh=delta*FUEL,assumed_marginal_farm_cad_dry_t=marginal,refinery_cad_dry_t=REFINERY,full_upgrade_rope_bn=line_cost,selected_fraction=fraction,selected_extra_dry_mt=mass,selected_kelp_liquid_twh=fuel,selected_terrestrial_liquid_twh=t['fuel_twh'],selected_htgr_modules=t['modules'],terrestrial_cost_bn=t['cost_bn'],incremental_kelp_cost_bn=kcost,remaining_eft_twh=A['baseline_eft_twh']-fuel-t['fuel_twh'],conditional_annual_bn=annual,conditional_winter_bn=annual+A['baseline_winter_bn']-A['baseline_cost_bn'],difference_vs_v3_bn=annual-base['conditional_annual_bn'],extra_refinery_electricity_twh=mass*10.983813158100002/20.120559,extra_refinery_heat_twh=mass*9.455768482933333/20.120559,extra_kelp_n_uptake_kt=mass*20))
 pd.DataFrame(rows).to_csv(R/'ca_ext_bc_kelp_joint_sensitivity.csv',index=False)
 area_pass=39308.75; cycle=14400; cycles=area_pass*1e6/cycle
 modes=[('Conventional',90.9),('Grid bare hose, 10%',55.6),('Grid faired, 10%',33.9),('Grid faired, 20%',23.8),('Grid faired, 30%',20.3),('Grid chopping stress',149.85007360436774)]
 h=[]
 for n,mj in modes:
  gwh=cycles*mj/3.6e6
  h.append(dict(case=n,cycle_mj=mj,cycle_m2=cycle,area_pass_km2=area_pass,annual_component_gwh=gwh,saving_gwh=cycles*(90.9-mj)/3.6e6,saving_pct=100*(1-mj/90.9)))
 pd.DataFrame(h).to_csv(R/'ca_ext_canada_harvester_energy.csv',index=False)
 drones=[]
 for density in [0,.25,.5,1,1.5,2,3,4,5]:
  units=TOTAL_AREA*density; energy=units*.4*365/1e6; annual=units*(12000*crf(.06,6)+800)/1e6
  for benefit in [0,5000,10000,20000]:
   gross=TOTAL_AREA*benefit*(1-math.exp(-density))/1e6
   drones.append(dict(density_per_km2=density,units_equivalent=units,pv_charging_gwh=energy,annual_cost_cad_m=annual,assumed_max_avoided_cad_km2=benefit,avoided_support_cost_cad_m=gross,conditional_net_cad_m=gross-annual))
 pd.DataFrame(drones).to_csv(R/'ca_ext_canada_utility_drone_sensitivity.csv',index=False)
 print(pd.DataFrame(rows).query('assumed_marginal_farm_cad_dry_t==250')[['case','effective_dry_t_ha','physical_extra_liquid_twh','selected_kelp_liquid_twh','selected_terrestrial_liquid_twh','conditional_annual_bn']].to_string(index=False))
if __name__=='__main__':main()
