"""Run the model from a flat GitHub repository (no sub-directories).

The model scripts read and write committed results in sub-folders (outputs/, data/shiplanes/, illustrations/).
GitHub's web uploader in this repository holds every file at the top level, so this helper rebuilds the expected
working layout before a run and, optionally, copies fresh results back to the top level afterwards.

    python3 flat_layout.py setup      # once after cloning or downloading the repository (run_all.sh calls it)
    python3 flat_layout.py collect    # after a run: copy regenerated results and figures back to the top level

Only copies are made; no file in the repository is moved or deleted. Standard library only.
"""
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

# Top-level files that are model outputs (the scripts expect them in outputs/).
# Everything with these suffixes is an output except the files listed in NOT_OUTPUTS and the plotted-value tables.
OUTPUT_SUFFIXES = (".json", ".csv")
NOT_OUTPUTS = {"requirements.txt", "requirements-lock.txt"}
PLOTTED = "_plotted_values.csv"
LEGACY_PREFIXES = ("Fig", "Source_Data_")  # retired source-data files of an earlier paper; never copied


def _is_output(p: Path) -> bool:
    if p.suffix not in OUTPUT_SUFFIXES or p.name in NOT_OUTPUTS or p.name.startswith("."):
        return False
    if p.name.startswith(LEGACY_PREFIXES) and not p.name.startswith("Figure_"):
        return False
    return not p.name.endswith(PLOTTED) and not p.name.startswith("Figure_")


def _copy(src: Path, dst: Path) -> bool:
    if dst.exists() and dst.stat().st_size == src.stat().st_size and dst.read_bytes() == src.read_bytes():
        return False
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)
    return True


def setup() -> None:
    out = HERE / "outputs"
    plotted = out / "current_figure_source_data"
    for d in (out, plotted, HERE / "data" / "shiplanes", HERE / "illustrations", HERE / "article_figures",
              HERE / "paper_figures"):
        d.mkdir(parents=True, exist_ok=True)
    n = 0
    for p in sorted(HERE.iterdir()):
        if not p.is_file():
            continue
        if _is_output(p):
            n += _copy(p, out / p.name)
        elif p.name.endswith(PLOTTED):
            n += _copy(p, plotted / p.name)
        elif p.suffix == ".jpg":
            n += _copy(p, HERE / "illustrations" / p.name)
        elif p.name == "shipping_lanes_canada.geojson":
            n += _copy(p, HERE / "data" / "shiplanes" / p.name)
    print(f"flat_layout setup: {n} files copied into outputs/, illustrations/ and data/shiplanes/")


def collect() -> None:
    n = 0
    for sub in ("outputs", "outputs/current_figure_source_data", "article_figures"):
        d = HERE / sub
        if not d.is_dir():
            continue
        for p in sorted(d.iterdir()):
            if p.is_file() and not p.name.startswith("_") and p.suffix in (".json", ".csv", ".png", ".pdf"):
                n += _copy(p, HERE / p.name)
    print(f"flat_layout collect: {n} changed files copied to the top level")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "setup"
    {"setup": setup, "collect": collect}.get(cmd, lambda: sys.exit("usage: python3 flat_layout.py setup|collect"))()
