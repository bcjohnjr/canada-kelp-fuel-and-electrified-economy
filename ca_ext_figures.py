from pathlib import Path
import pandas as pd,numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import geopandas as gpd
from pyproj import Transformer
from matplotlib.lines import Line2D
from matplotlib.patches import Ellipse
from PIL import Image
R=Path(__file__).resolve().parent
plt.rcParams.update({'font.size':10,'font.family':'DejaVu Sans','axes.spines.top':False,'axes.spines.right':False,'svg.fonttype':'none'})
def save(fig,name):
 for ext in ['svg','png','tif']:
  fig.savefig(R/f'ca_ext_{name}.{ext}',dpi=600 if ext=='tif' else 180,facecolor='white',bbox_inches='tight',**({'pil_kwargs':{'compression':'tiff_lzw'}} if ext=='tif' else {}))
 plt.close(fig)
def main():
 n=pd.read_csv(R/'ca_ext_nutrient_balance.csv'); c=pd.read_csv(R/'ca_ext_carbon_balance.csv').iloc[0]; s=pd.read_csv(R/'ca_ext_scenarios.csv'); z=s.iloc[0]
 fig,ax=plt.subplots(figsize=(7,4.2),layout='constrained'); bot=np.zeros(3); x=np.arange(3)
 for col,label,color in [('aqueous_kt','Treated aqueous nutrients','#25839b'),('hydrochar_kt','HTL solids','#55896d'),('biochar_kt','Biomass biochar','#9dbb87'),('mineral_kt','External fertilizer','#c89459')]:
  v=n[col].values;ax.bar(x,v,bottom=bot,label=label,color=color,width=.55);bot+=v
 ax.scatter(x,n.export_kt,marker='_',s=650,color='#252525',label='Harvest export target',zorder=4);ax.set_xticks(x,['Nitrogen (N)','Phosphorus (P)','Potassium (K)']);ax.set_ylabel('Plant-available element (kt/yr)');ax.set_ylim(0,240);ax.legend(loc='upper left',fontsize=8,ncol=2,frameon=False);ax.grid(axis='y',alpha=.15);ax.set_axisbelow(True)
 for i,v in enumerate(bot):ax.text(i,v+4,f'{v:.1f}',ha='center',fontsize=9)
 save(fig,'Fig8_NPK_balance')
 fig,ax=plt.subplots(figsize=(7,4),layout='constrained'); vals=[c.target_c_mt,c.retained_biogenic_c_mt,c.external_retained_c_mt,c.fossil_black_carbon_mt];ax.bar(range(4),vals,color=['#376b7e','#55896d','#c89459','#444444']);ax.set_xticks(range(4),['Retained-C\nproxy target','Internal\nbiogenic C','Purchased\nbiochar C','Fossil black C\nmanaged separately']);ax.set_ylabel('Carbon (Mt C/yr)');ax.set_ylim(0,1.15);ax.grid(axis='y',alpha=.15)
 for i,v in enumerate(vals):ax.text(i,v+.025,f'{v:.3f}',ha='center')
 save(fig,'Fig9_carbon_balance')
 fig,ax=plt.subplots(figsize=(8,5.4),layout='constrained'); cases=['central','no_HTGR','no_pyrolysis','low_capex','high_capex','no_hemp','low_removal','lower_yield','high_yield','low_avoid'];t=s.set_index('case').loc[cases];y=np.arange(len(t));ax.scatter(t.conditional_annual_bn,y,marker='o',label='Annual balance',color='#2d7f77');ax.scatter(t.conditional_winter_bn,y,marker='s',label='With inherited winter premium',color='#596d91');ax.set_yticks(y,[x.replace('_',' ') for x in cases]);ax.invert_yaxis();ax.axvline(84.2133104668,color='#bd5b46',ls='--',label='2025 petroleum expenditure');ax.axvline(90.51,color='#555555',ls=':',label='Original winter case');ax.set_xlim(min(t.conditional_annual_bn.min(),84.21)-1,max(t.conditional_winter_bn.max(),90.51)+1);ax.set_xlabel('Conditional expenditure (CAD bn/year)');ax.legend(fontsize=8,loc='upper center',bbox_to_anchor=(.5,-.13),ncol=2,frameon=False);ax.grid(axis='x',alpha=.15);save(fig,'Fig10_sensitivity')
 # Geographically projected screening map; no claims of delineated farms or permitted sites.
 g=gpd.read_file(R/'ca_ext_basemap.geojson').to_crs('EPSG:3347');tr=Transformer.from_crs('EPSG:4326','EPSG:3347',always_xy=True);fig,ax=plt.subplots(figsize=(11,6.8),layout='constrained');g.plot(ax=ax,color='#e8e5dc',edgecolor='#a6a49b',linewidth=.45)
 def xy(lon,lat):return tr.transform(lon,lat)
 for lon,lat,w,h in [(-111,51.4,950000,420000),(-101.5,50.7,850000,350000),(-82.5,43.6,430000,220000),(-72.8,46.1,420000,200000)]:
  x,y=xy(lon,lat);ax.add_patch(Ellipse((x,y),w,h,facecolor='#8dc49a',alpha=.5,edgecolor='#377c4d',linewidth=.8,zorder=3))
 route=pd.read_csv(R/'ca_ext_route.csv');
 for _,t in route.groupby('polyline',sort=False):ax.plot(*xy(t.lon.values,t.lat.values),color='#bd4c49',linewidth=1.6,zorder=5)
 h=pd.read_csv(R/'ca_ext_hemp_inputs.csv');ax.scatter(*xy(h.lon.values,h.lat.values),s=18+70*h.scenario_max_ha/h.scenario_max_ha.max(),marker='^',color='#145c35',edgecolors='white',linewidth=.5,zorder=7)
 m=pd.read_csv(R/'ca_ext_map_points.csv');styles={'Marine hub':('o','#26718c'),'HTGR candidate':('s','#ba6b2b'),'Gas resource':('D','#5e5551'),'Uranium district':('P','#824b99'),'Thorium occurrence':('X','#8a659c'),'Potash district':('*','#c59b31')}
 for k,(mark,col) in styles.items():
  t=m[m.category==k];ax.scatter(*xy(t.lon.values,t.lat.values),marker=mark,color=col,s=42 if k!='Potash district' else 80,edgecolors='white',linewidth=.5,zorder=8,label=k)
 for lon,lat,label in [(-112,47.5,'PRAIRIES'),(-80,40.5,'GREAT LAKES'),(-69,49.8,'ST LAWRENCE'),(-121,57.8,'Montney'),(-105,60.0,'Athabasca Basin'),(-100,55.0,'Potash districts')]:
  x,y=xy(lon,lat);ax.text(x,y,label,fontsize=9,ha='center',color='#424843',zorder=9)
 # schematic marine zones preserve original model distinction, not mapped farm boundaries
 for lon,lat,label in [(-131,52.3,'Pacific kelp'),(-62,44.2,'Atlantic kelp'),(-91.5,58.2,'Hudson Bay\nconditional')]:
  x,y=xy(lon,lat);ax.scatter(x,y,s=200,facecolor='#b4dce4',edgecolor='#287e96',alpha=.8,zorder=4);ax.annotate(label,(x,y),xytext=(0,12),textcoords='offset points',ha='center',fontsize=8,color='#28677a')
 ax.set_xlim(2500000,9100000);ax.set_ylim(380000,3800000);ax.set_axis_off();ax.set_title('Canada transport and terrestrial-feedstock system | candidate regions',loc='left',fontweight='bold',fontsize=14)
 handles,labels=ax.get_legend_handles_labels();handles += [Line2D([0],[0],marker='^',color='none',markerfacecolor='#145c35',markeredgecolor='white',markersize=9,label='Hemp candidate (symbol scales with cap)'),Line2D([0],[0],marker='s',color='none',markerfacecolor='#8dc49a',markeredgecolor='#377c4d',markersize=10,label='Indicative residue collection belt'),Line2D([0],[0],color='#bd4c49',lw=2,label='Legacy modeled highway route')];ax.legend(handles=handles,loc='lower left',ncol=3,fontsize=8,frameon=True,framealpha=.95)
 fig.text(.01,.01,'Regional screening only: symbols are not approved sites; collection belts are schematic, not GIS suitability polygons. Marine zones are indicative.',fontsize=8,color='#555555');save(fig,'Fig11_system_map')
if __name__=='__main__':main()
