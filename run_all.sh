#!/usr/bin/env bash
# Reproduce the model outputs and figures of the Energy Conversion and Management article from a flat repository.
# Results-only steps need numpy, scipy and matplotlib; the marine maps (Figure 3, legacy maps and SI figures drawn by
# figures.py) also need shapely, pyshp and pyproj and the public Natural Earth layers (python3 fetch_data.py);
# Figure 1 needs Basemap. See requirements.txt.
set -euo pipefail
cd "$(dirname "$0")"
python3 flat_layout.py setup               # rebuild outputs/, data/shiplanes/ and illustrations/ from the flat files

NE="${NATURAL_EARTH_DIR:-data/naturalearth}"
GIS=0
if [[ -f "$NE/10m_physical/ne_10m_land.shp" ]] && python3 -c "import shapely, shapefile, pyproj" 2>/dev/null; then
  GIS=1
  python3 spatial.py > /dev/null          # marine GIS -> outputs/marine_space.json, outputs/_layers.pkl
else
  echo "Natural Earth layers or GIS packages not found: using the committed outputs/marine_space.json; maps are skipped"
  echo "(install shapely, pyshp and pyproj, then run python3 fetch_data.py, to rebuild the maps)"
fi
python3 farm.py
python3 biorefinery.py > /dev/null
python3 preprocess.py > /dev/null
python3 lakes.py > /dev/null              # lakes: Grid Harvester duties, conversion, P exported
python3 economy.py
python3 grid_harvester.py
python3 analyses.py                        # cases, levers, exports, robustness, Monte Carlo (about 2.5 minutes)
python3 jobs_fiscal_balance.py
python3 consumer_fiscal_scenarios.py
python3 carbon_reduction.py > /dev/null
python3 transition.py > /dev/null          # fleet turnover 2025-2050
python3 kelp_productivity_sensitivity.py   # yield cases of Supplementary Table 2
python3 species_yield_sensitivity.py
python3 northern_willow_sensitivity.py
python3 giant_kelp_trim_sensitivity.py
python3 binding_caps_check.py > /dev/null

# SMR cogeneration, regional heat pools, Trans-Canada Highway site cascade, marine co-production and winter adequacy
python3 smr_scenarios.py
python3 smr_canada_cascade.py > /dev/null
python3 test_smr_canada.py
python3 coproduction.py > /dev/null
python3 adequacy_stress.py > /dev/null
python3 provenance_inputs.py

# Article Figures 1, 2 and 4-8 (Figure 1 is skipped with a message if Basemap is not installed)
python3 figures_integrated.py
if [[ $GIS == 1 ]]; then
  python3 figure_kelp_map.py               # article Figure 3, kelp siting map
  python3 figures.py                       # Supplementary Figures and legacy figures of the earlier model paper
  python3 source_data.py
fi
python3 figure_s6.py; python3 figure_s7.py; python3 figure_s9_s10.py; python3 figure_s11_fiscal.py
python3 figure_s12_ers.py                  # electric road system schematic (no model inputs)

python3 flat_layout.py collect             # copy regenerated results and article figures back to the top level
