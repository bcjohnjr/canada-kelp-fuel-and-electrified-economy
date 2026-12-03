"""Canada terrestrial HTL extension; conditional marginal displacement, not original LP reoptimization."""
from pathlib import Path
import json, csv, math, itertools
import numpy as np
import pandas as pd
from scipy.optimize import milp, Bounds, LinearConstraint
R=Path(__file__).resolve().parent
A=json.loads((R/'ca_ext_assumptions.json').read_text())
REG=['Prairies','East','Other']; TECH=['grid_electrolysis','grid_pyrolysis','HTGR_electrolysis','HTGR_pyrolysis']
def crf(r,n): return r/(1-(1+r)**-n)
def inventory(p):
 c=pd.read_csv(R/'ca_ext_crop_inputs.csv'); h=pd.read_csv(R/'ca_ext_hemp_inputs.csv'); rows=[]
 for _,x in c.iterrows():
  gross=x.production_mt_2025*x.dry_fraction*x.residue_to_product_dry
  for region,col in zip(REG,['prairie_share','east_share','other_share']):
   g=gross*x[col]; eligible=g*x.collection_cap*p['removal_mult']*(1-x.existing_use_fraction)
   rows.append(dict(crop=x.crop,region=region,gross_mt=g,eligible_mt=eligible,feed_cad_t=x.cost_cad_t,n=x.n_kg_t,p=x.p_kg_t,k=x.k_kg_t,hemp=False))
 total=sum(x['eligible_mt'] for x in rows)
 for x in rows:
  x['legacy_reserved_mt']=x['eligible_mt']*min(1,A['baseline_agri_residue_mt']/total);x['cap_mt']=max(0,x['eligible_mt']-x['legacy_reserved_mt'])
 for region in REG:
  z=h[h.region==region]; cap=z.scenario_max_ha.sum()*p['hemp_mult']*A['hemp_yield_t_ha']/1e6
  rows.append(dict(crop='Dedicated hemp',region=region,gross_mt=cap,eligible_mt=cap,legacy_reserved_mt=0,cap_mt=cap,feed_cad_t=A['hemp_cost_cad_t'],n=A['hemp_npk_kg_t'][0],p=A['hemp_npk_kg_t'][1],k=A['hemp_npk_kg_t'][2],hemp=True))
 return pd.DataFrame(rows),total

def coeff(x,tech,p):
 a=A; f=a['biochar_fraction']; b=1-f; yd=p['biocrude']; h2=b*yd*a['h2_kg_per_t_biocrude']; fuel=b*yd*a['upgrade_yield']*a['fuel_mj_kg']/3.6
 heat=b*a['htl_heat_mwh_t']+f*a['biochar_heat_mwh_t']; pyro='pyrolysis' in tech; nuc=tech.startswith('HTGR')
 el=b*a['htl_power_mwh_t']+f*a['biochar_power_mwh_t']+h2*(a['pyro_power_kwh_kg'] if pyro else a['electrolysis_power_kwh_kg'])/1000
 thermal=heat/a['heat_delivery_efficiency']+el/a['electric_efficiency'] if nuc else 0
 gas=h2*a['methane_kg_kg_h2'] if pyro else 0; black=3*h2 if pyro else 0
 npk=np.array([x.n,x.p,x.k]); aq=npk*b*np.array(a['aqueous_partition'])*np.array(a['aqueous_availability']); hc=npk*b*np.array(a['solid_partition'])*np.array(a['solid_availability']); bc=npk*f*np.array(a['biochar_availability']); mineral=np.maximum(npk-aq-hc-bc,0)
 bio=f*a['biochar_yield']; hydro=b*a['hydrochar_yield']; retained=bio*a['biochar_c_fraction']*a['biochar_retention']+hydro*a['hydrochar_c_fraction']*a['hydrochar_retention']; target=a['biomass_c_fraction']*a['soil_proxy_fraction']; fossil_retained=min(max(target-retained,0),black/1000*p['fossil_soil']*.8); ext=max(target-retained-fossil_retained,0)/(a['biochar_c_fraction']*a['biochar_retention'])
 gas_price=(p['gas_west'] if x.region=='Prairies' else p['gas_east'])*3.6
 process=a['htl_capex_cad_per_annual_t']*(crf(p['finance'],a['htl_life'])+a['htl_fixed_om_frac'])+a['htl_variable_cad_t']
 cost=x.feed_cad_t+process+a['treatment_cad_t']+a['monitoring_cad_t']+f*a['biochar_processing_cad_t']+mineral@np.array(a['mineral_cad_kg'])+ext*a['external_biochar_cad_t']
 cost+=h2*(a['pyro_nonenergy_cad_kg'] if pyro else a['electrolysis_nonenergy_cad_kg'])+gas*a['methane_lhv_kwh_kg']/1000*gas_price+black/1000*a['carbon_management_cad_t']
 cost+=thermal*a['nuclear_variable_cad_mwhth'] if nuc else el*p['grid']+heat*a['heat_cad_mwh']
 # Gas leakage measured as fraction of gas extracted, net methane enters process. Conservative fossil-C oxidation sensitivity.
 ghg=a['upstream_feed_kgco2e_t']+mineral@np.array(a['mineral_embodied_kg_per_kg'])+gas*p['leak']/(1-p['leak'])*a['methane_gwp']+h2*a['gas_other_kgco2e_kg_h2']*pyro+black*p['oxidation']*44/12+(thermal*a['nuclear_ci_kg_mwhth'] if nuc else (el+heat)*a['grid_ci_kg_mwh'])
 return dict(fuel=fuel,h2=h2,gas=gas,black=black,heat=heat,el=el,thermal=thermal,cost=cost,ghg=ghg,aq=aq,hc=hc,bc=bc,mineral=mineral,npk=npk,retained=retained,target=target,external_char=ext,bio=bio,hydro=hydro,fossil_retained=fossil_retained)

def solve(name,**kw):
 p=dict(removal_mult=1,hemp_mult=1,biocrude=A['biocrude_yield'],gas_west=A['gas_cad_gj_west'],gas_east=A['gas_cad_gj_east'],grid=A['grid_cad_mwh'],capex=A['htgr_capex_cad_kwth'],avoid=A['avoided_cad_mwh'],leak=A['methane_leakage'],oxidation=A['carbon_oxidation_fraction'],allow_htgr=True,allow_pyro=True,fossil_soil=0.0,eft_cap=A['baseline_eft_twh'],site_capex=A['module_site_capex_cad'],finance=A['finance']);p.update(kw)
 inv,eligible=inventory(p); coeffs=[]; keys=[]
 for i,x in inv.iterrows():
  for t in TECH:
   keys.append((i,t));coeffs.append(coeff(x,t,p))
 n=len(keys); size=n+len(REG); obj=np.zeros(size); ub=np.ones(size)*np.inf; integrality=np.zeros(size); integrality[n:]=1
 module_twh=A['module_mwth']*8760*A['module_cf']/1e6
 capital=(p['capex']*A['module_mwth']*1000+p['site_capex']); module_fixed=capital*(crf(p['finance'],A['module_life'])+A['fixed_om_fraction'])/1e6
 for j,(i,t) in enumerate(keys):
  q=coeffs[j];obj[j]=q['cost']-p['avoid']*q['fuel'];ub[j]=inv.loc[i,'cap_mt'] if (p['allow_htgr'] or not t.startswith('HTGR')) and (p['allow_pyro'] or 'pyrolysis' not in t) else 0
 obj[n:]=module_fixed;ub[n:]=100 if p['allow_htgr'] else 0
 mats=[];rhs=[]
 for i in inv.index:
  row=np.zeros(size)
  for j,(ii,t) in enumerate(keys):
   if ii==i:row[j]=1
  mats.append(row);rhs.append(inv.loc[i,'cap_mt'])
 row=np.zeros(size);row[:n]=[q['fuel'] for q in coeffs];mats.append(row);rhs.append(p['eft_cap'])
 for k,r in enumerate(REG):
  row=np.zeros(size)
  for j,(i,t) in enumerate(keys):
   if inv.loc[i,'region']==r:row[j]=coeffs[j]['thermal']
  row[n+k]=-module_twh;mats.append(row);rhs.append(0)
 res=milp(obj,integrality=integrality,bounds=Bounds(0,ub),constraints=LinearConstraint(np.array(mats),-np.inf,rhs),options={'mip_rel_gap':1e-8,'time_limit':30}); assert res.success,res.message
 z=res.x; records=[]
 for j,(i,t) in enumerate(keys):
  if z[j]<1e-8:continue
  q=coeffs[j]; x=inv.loc[i]; mass=z[j]; d=dict(case=name,region=x.region,crop=x.crop,technology=t,feed_mt=mass,cap_mt=x.cap_mt)
  for key in ['fuel','heat','el','thermal']:d[key+'_twh']=q[key]*mass
  for key in ['h2','gas','black','ghg']:d[key+'_kt']=q[key]*mass
  for key in ['retained','target','external_char','bio','hydro','fossil_retained']:d[key+'_mt']=q[key]*mass
  for e,k in enumerate('NPK'):
   for field in ['npk','aq','hc','bc','mineral']:d[field+'_'+k+'_kt']=q[field][e]*mass
  d['variable_bn']=q['cost']*mass/1000;records.append(d)
 df=pd.DataFrame(records); sm=df.select_dtypes('number').sum() if len(df) else pd.Series(dtype=float)
 def v(k):return float(sm.get(k,0))
 modules=int(round(sum(z[n:]))); fixed=modules*module_fixed/1000; cost=v('variable_bn')+fixed; fuel=v('fuel_twh'); net=cost-fuel*p['avoid']/1000
 summary=dict(case=name,**p,eligible_residue_mt=eligible,legacy_reserved_mt=min(eligible,A['baseline_agri_residue_mt']),legacy_shortfall_mt=max(0,A['baseline_agri_residue_mt']-eligible),feed_mt=v('feed_mt'),hemp_mt=float(df.loc[df.crop=='Dedicated hemp','feed_mt'].sum()) if len(df) else 0,fuel_twh=fuel,modules=modules,**{r+'_modules':int(round(z[n+k])) for k,r in enumerate(REG)},heat_twh=v('heat_twh'),electricity_twh=v('el_twh'),htgr_thermal_twh=v('thermal_twh'),h2_kt=v('h2_kt'),methane_kt=v('gas_kt'),black_carbon_kt=v('black_kt'),ghg_mt=v('ghg_kt')/1000,cost_bn=cost,fixed_htgr_bn=fixed,net_delta_bn=net,conditional_annual_bn=A['baseline_cost_bn']+net if eligible>=A['baseline_agri_residue_mt'] else np.nan,conditional_winter_bn=A['baseline_winter_bn']+net if eligible>=A['baseline_agri_residue_mt'] else np.nan,uranium_proxy_tu_y=modules*A['module_mwth']/1000*A['uranium_tu_per_gwth_year_proxy'],gas_bcf_y=v('gas_kt')*1e6/(0.716*0.028316846592)/1e9,external_biochar_mt=v('external_char_mt'),conditional_fossil_retained_mt=v('fossil_retained_mt'))
 assert abs(net-res.fun/1000)<1e-7
 for e in 'NPK':assert abs(v('npk_'+e+'_kt')-sum(v(k+'_'+e+'_kt') for k in ['aq','hc','bc','mineral']))<1e-7
 assert abs(v('target_mt')-v('retained_mt')-v('fossil_retained_mt')-v('external_char_mt')*A['biochar_c_fraction']*A['biochar_retention'])<1e-7
 assert fuel<=p['eft_cap']+1e-7
 assert v('black_kt')<=3*v('h2_kt')+1e-7
 return summary,df,inv

def main():
 cases={'central':{},'no_HTGR':{'allow_htgr':False},'no_pyrolysis':{'allow_pyro':False},'low_capex':{'capex':2000},'high_capex':{'capex':5500},'cheap_gas':{'gas_west':1.6,'gas_east':3},'expensive_gas':{'gas_west':8,'gas_east':10},'cheap_power':{'grid':60},'expensive_power':{'grid':160},'low_avoid':{'avoid':130},'shadow_avoid':{'avoid':A['baseline_dropin_shadow_cad_mwh']},'low_removal':{'removal_mult':.6},'higher_removal':{'removal_mult':1.25},'no_hemp':{'hemp_mult':0},'lower_yield':{'biocrude':.20},'high_yield':{'biocrude':.38},'leak_4pct_oxidation_10pct':{'leak':.04,'oxidation':.1},'conditional_black_carbon_soil_10pct':{'fossil_soil':.1},'conditional_black_carbon_soil_50pct':{'fossil_soil':.5}}
 ss=[];ds=[]
 for name,kw in cases.items():
  s,d,i=solve(name,**kw);ss.append(s);ds.append(d)
  if name=='central':i.to_csv(R/'ca_ext_resource_inventory.csv',index=False)
 pd.DataFrame(ss).to_csv(R/'ca_ext_scenarios.csv',index=False); d=pd.concat(ds,ignore_index=True);d.to_csv(R/'ca_ext_allocations.csv',index=False)
 z=d[d.case=='central']; rows=[]
 for e in 'NPK':
  rows.append(dict(element=e,export_kt=z['npk_'+e+'_kt'].sum(),aqueous_kt=z['aq_'+e+'_kt'].sum(),hydrochar_kt=z['hc_'+e+'_kt'].sum(),biochar_kt=z['bc_'+e+'_kt'].sum(),black_carbon_kt=0,mineral_kt=z['mineral_'+e+'_kt'].sum(),source={'N':'Canadian nitrogen plants','P':'Imported phosphate / verified recovered P','K':'Saskatchewan potash'}[e]))
 pd.DataFrame(rows).to_csv(R/'ca_ext_nutrient_balance.csv',index=False)
 pd.DataFrame([dict(harvested_c_mt=z.feed_mt.sum()*A['biomass_c_fraction'],target_c_mt=z.target_mt.sum(),retained_biogenic_c_mt=z.retained_mt.sum(),external_biochar_mt=z.external_char_mt.sum(),external_retained_c_mt=z.external_char_mt.sum()*A['biochar_c_fraction']*A['biochar_retention'],fossil_black_carbon_mt=z.black_kt.sum()/1000,approved_soil_fossil_c_mt=0)]).to_csv(R/'ca_ext_carbon_balance.csv',index=False)
 pd.DataFrame([solve(f'capex_{cap}',capex=cap)[0] for cap in [1500,2000,2500,3000,3500,3750,4000,4250,4500,4750,5000,5500,6000]]).to_csv(R/'ca_ext_htgr_capex_sweep.csv',index=False)
 print(pd.DataFrame(ss)[['case','feed_mt','hemp_mt','fuel_twh','modules','h2_kt','black_carbon_kt','cost_bn','net_delta_bn','conditional_annual_bn']].to_string(index=False))
if __name__=='__main__':main()
