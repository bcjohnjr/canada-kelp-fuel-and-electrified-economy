#!/bin/sh
set -eu
cd "$(dirname "$0")"
python ca_ext_model.py
python ca_ext_figures.py
python ca_ext_marine_v4.py
python ca_ext_marine_figures_v4.py
python ca_ext_stress.py
python ca_ext_petroleum.py
python ca_ext_graphical.py
python ca_ext_test_model.py
python ca_ext_test_marine_v4.py
python ca_ext_test_stress.py
