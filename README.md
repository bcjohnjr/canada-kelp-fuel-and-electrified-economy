# Integrated optimization of Canadian transport decarbonization: SMR heat thresholds, renewable fuels and winter adequacy

Code and data for the article by Jonathan Karl Bily, Christoph Pahl and Patricia Valdés Bacallao, submitted to *Energy Conversion and Management*.

The national model is an annual least-cost linear programme (HiGHS, via SciPy) for all 814 TWh of fossil transport fuel sold in Canada in 2025: light-duty vehicles, heavy trucks and buses, rail, farm, mining and construction machinery, aviation including international flights, and shipping. It chooses end-use technologies, electricity (wind, solar, hydro, BWRX-300-class SMRs), refinery heat in four regional pools and fuel supply (Pacific and Atlantic kelp, residues, lake biomass, lipids, canola, biomethane, grain ethanol and electrofuels). A site screen values two-module SMR sites along the Trans-Canada Highway during the transition; winter stress tests add a renewable-methane reserve to the optimization; marine co-production (Grid Harvesters, shellfish, salmon, drones) is accounted for outside the energy cost.

## Repository layout

All files sit at the top level. The scripts work in sub-folders (`outputs/`, `data/`, `illustrations/`, `article_figures/`), so `flat_layout.py` rebuilds those folders from the top-level files by copying; `run_all.sh` does this automatically. No repository file is moved or deleted.

## Reproduce

```bash
python3 -m pip install -r requirements.txt     # numpy, scipy, matplotlib, openpyxl; shapely, pyshp, pyproj for maps; basemap for Figure 1
python3 fetch_data.py                          # optional: Natural Earth layers for the maps (needs internet)
bash run_all.sh                                # about 3.5 minutes
```

`run_all.sh` runs `python3 flat_layout.py setup`, regenerates every model output, draws the article figures and finishes with `python3 flat_layout.py collect`, which copies changed results and figures back to the top level. Without the GIS packages or the Natural Earth layers the numerical results and Figures 2 and 4–8 are still regenerated; the maps are skipped with a message. Figure 1 needs Basemap.

Reproduction check (19 November 2026): starting from a fresh copy of this flat repository, `run_all.sh` regenerated all 54 committed result files byte-for-byte, and Figures 2 and 4–8 with the same plotted values (Python 3, without the optional map packages).

## Article figures and their files

| Article | Script | Files (PNG, PDF, source data) |
|---|---|---|
| Figure 1, system map | `figures_integrated.py` | `Figure_1_system_map.*` |
| Figure 2, replacement of transport energy | `figures_integrated.py` | `Figure_2_complete_replacement.*` |
| Figure 3, kelp siting map | `figure_kelp_map.py` | `Figure_3_kelp_siting_map.*`, `..._farm_cells.csv`, `..._regions.csv` |
| Figure 4, heat pools and site output | `figures_integrated.py` | `Figure_4_heat_cascade.*` |
| Figure 5, SMR economics | `figures_integrated.py` | `Figure_5_smr_economics.*` |
| Figure 6, regional tests | `figures_integrated.py` | `Figure_6_regional_tests.*` |
| Figure 7, marine co-production | `figures_integrated.py` | `Figure_7_marine_coproduction.*` |
| Figure 8, winter adequacy | `figures_integrated.py` | `Figure_8_winter_adequacy.*` |

`*_plotted_values.csv` files hold the values drawn in each chart. Supplementary Figures are drawn by `figures.py`, `transition.py` and `figure_s12_ers.py`.

## Key outputs

`central_smr.json` (central case, current law), `central_no_smr.json`, `central_smr_itc_extended.json`, `smr_scenarios.json` (SMR, heat-pool and regional cases, capital sweep, break-even), `smr_canada_summary.json` and `smr_site_sensitivity.csv` (Trans-Canada Highway sites), `adequacy_stress.json` (winter reserve), `coproduction.json`, `results.json`, `siting.json`, `monte_carlo_summary.json`, `diagnostics.json` (`mc_skew`: Monte Carlo mode and mean diagnostics), `transition.json`, `input_provenance.csv` (source, date, units, conversion and range of each principal input).

## Main scripts

| File | Content |
|---|---|
| `optimise.py` | National linear programme with regional SMR fleets and four regional heat pools |
| `smr_scenarios.py` | Current-law and ITC-extended cases, whole-module enumeration, capital and finance sweeps, forced fleets and regions, break-even capital |
| `smr_canada_cascade.py`, `kelp_refinery_reference.py`, `test_smr_canada.py` | Trans-Canada Highway SMR site screen and its checks |
| `adequacy_stress.py` | 3–14 day winter low-wind stress tests; adds backup turbines and a renewable-methane reserve to the LP and re-optimizes |
| `coproduction.py` | Grid Harvester fleet and energy, shellfish, salmon, utility drones, ROVs, service rafts |
| `analyses.py` | Cases, levers, robustness and Monte Carlo analysis, siting by region, lakes |
| `spatial.py`, `farm.py`, `biorefinery.py`, `lakes.py` | Marine GIS, kelp farming and cost, wet biorefineries, lake harvesting |
| `figures_integrated.py`, `figure_kelp_map.py` | Article figures |
| `flat_layout.py` | Builds the working sub-folders from this flat repository |

`MODEL_NOTES.md` documents the underlying national model modules and its sensitivity studies. Files named `Fig1`–`Fig10`, `FigS1`–`FigS12`, `Figure1`–`Figure10`, `FigureS1`–`FigureS5` or `Source_Data_*`, if present, belong to an earlier version of the model paper and are not used by this article.

## Licence

Code: MIT. Outputs and figures: CC BY 4.0. Shipping lanes: Benden (2022), CC BY 4.0. Natural Earth: public domain. Landsat 8 images: NASA Earth Observatory/USGS.
