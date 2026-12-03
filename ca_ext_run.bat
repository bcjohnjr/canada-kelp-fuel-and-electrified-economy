@echo off
cd /d "%~dp0"
for %%f in (model figures marine_v4 marine_figures_v4 stress petroleum graphical test_model test_marine_v4 test_stress) do (
  python ca_ext_%%f.py || exit /b 1
)
