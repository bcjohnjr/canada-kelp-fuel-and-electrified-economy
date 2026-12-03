from ca_ext_figures import save
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
fig,ax=plt.subplots(figsize=(11,4.2),layout='constrained');ax.set(xlim=(0,12),ylim=(0,5));ax.axis('off')
for x,y,w,h,title,body,color in [(0.15,1.15,3.2,2.9,'National reference','814 TWh fossil demand\nDirect electricity + renewables\nWind, solar, biofuels, e-fuels','#e3edf2'),(4.4,1.15,3.2,2.9,'Incremental screen','Residue HTL + kelp\nHTGR / hydrogen options\nShared 51.53 TWh fuel cap','#e4eee6'),(8.65,1.15,3.2,2.9,'Conditional cost','CAD 87.23 bn/year\nwith winter reserve premium\n2025 petroleum: CAD 84.21 bn\n3.6% above 2025 petroleum','#f1e8dc')]:
 ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=.03',facecolor=color,edgecolor='#526777'));ax.text(x+w/2,y+h-.55,title,ha='center',va='center',fontsize=12,fontweight='bold');ax.text(x+w/2,y+1.25,body,ha='center',va='center',fontsize=9.4,linespacing=1.45)
for x in [3.4,7.65]:ax.annotate('',xy=(x+.95,2.6),xytext=(x+.05,2.6),arrowprops={'arrowstyle':'->','lw':1.5,'color':'#526777'})
ax.text(6,.55,'National annual-balance Monte Carlo: median CAD 101.3 bn; 20/1,000 below 2025 petroleum  |  Extension: 64 conditional draws',ha='center',fontsize=9);save(fig,'Graphical_Abstract')
