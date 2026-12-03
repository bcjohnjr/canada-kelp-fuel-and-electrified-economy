"""Reprice the pinned national comparator on the same demand with period-specific gasoline tax treatment.
Non-contemporaneous peak-component sensitivity, not observed aggregate expenditure.
"""
from pathlib import Path
import csv,json
R=Path(__file__).resolve().parent
a=json.loads((R/"ca_ext_assumptions.json").read_text())
base=a["petroleum_oct2026_bn"]
base2025=a["petroleum_2025_bn"]
with (R/"ca_ext_scenarios.csv").open() as f:
 central=next(row for row in csv.DictReader(f) if row["case"]=="central")
winter=float(central["conditional_winter_bn"])
annual=float(central["conditional_annual_bn"])
# gasoline-equivalent demand includes propane as in original economy.py
vol=43.7+(12.4/3.6)/(34/3.6)
# The May peak includes Alberta's 13 c/L tax; the October reference removes it.
# Apply tax to actual gasoline litres, not the propane-equivalent energy proxy.
# Preserve the pinned baseline's 14.5% Alberta sales share and all other inputs.
alberta_gasoline_share=0.145
alberta_may_tax_cad_l=0.13
alberta_tax_delta_bn=43.7*alberta_gasoline_share*alberta_may_tax_cad_l
gas_delta=vol*(198.4-187.6)/1.1254/100-alberta_tax_delta_bn
# Original marine HFO conversion: CAD/MWh = 0.9*Brent*FX/1.78
hfo_delta=(27.3/3.6)*0.9*(124-107.29)*1.4249/1.78/1000
rows=[('2025 annual reference',base2025,147.5,157.9,90,69),('2026 mixed Sep-Oct reference',base,187.6,260.7,190.18,107.29),('2026 May gasoline peak, other inputs fixed',base+gas_delta,198.4,260.7,190.18,107.29),('2026 peak-component stress (May gasoline, October Brent monthly)',base+gas_delta+hfo_delta,198.4,260.7,190.18,124)]
with (R/'ca_ext_petroleum_comparison.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['case','petroleum_CAD_bn_yr','gasoline_cents_L','diesel_cents_L','jet_USD_bbl','Brent_USD_bbl','extension_annual_CAD_bn','extension_winter_CAD_bn','winter_saving_CAD_bn','winter_saving_pct']);
 for name,c,g,d,j,b in rows:w.writerow([name,c,g,d,j,b,annual,winter,c-winter,100*(1-winter/c)])
assert abs(rows[2][1]-147.46877070670647)<1e-8
assert abs(rows[-1][1]-147.56006497028794)<1e-8
assert abs(alberta_tax_delta_bn-0.823745)<1e-9
print('Peak-component stress:',rows[-1][1], 'winter saving:',100*(1-winter/rows[-1][1]))
