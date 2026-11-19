"""Figure 3 of the integrated article: candidate kelp-farm waters, farm siting, farm area and biomass cost by region.

Restores the national kelp-siting map of the earlier model paper, redrawn from the current committed outputs:
  a  candidate waters, least-cost farm cells, the electric-or-biofuel case (Supplementary Table 2), lakes, hubs, highway and rail
  b  farm area available at the area caps and used, by region
  c  cheapest kelp biomass at port, by region

Requires the marine GIS layers: run fetch_data.py and spatial.py first (they need shapely, pyshp and pyproj).
In a flat repository run `python3 flat_layout.py setup` once beforehand (run_all.sh does both).
Writes article_figures/Figure_3_kelp_siting_map.png/.pdf and, as source data, a farm-cell coordinate table and a
regional area and biomass-cost table in outputs/current_figure_source_data/.
"""
import csv
import json
import pickle

import numpy as np
import shapely
import shapefile as shp
from shapely.geometry import shape as shp_shape, box as sbox
from shapely.ops import transform as stf

# Geometry, colours and farm placement are taken unchanged from the original map (figures.py, fig1).
from figures import (HWY1, RAIL, HUB_LABELS, LAKE_LL, REG_COL, LOW, R, LKJ, OUT, HERE, C as FC, INK, INK2,
                     _national_proj, _place_farms)
from spatial import PORTS, free_mask, zone_of
import figures_integrated as FI      # article style (fonts, titles) and save() with plotted-value export
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

MM = 1 / 25.4
NAME = "Figure_3_kelp_siting_map"
BOX = dict(facecolor="white", edgecolor="none", alpha=0.78, pad=0.6)

# Label positions changed from the original only where labels collided with each other or covered farm cells.
HUBS = dict(HUB_LABELS, **{"Saint John": (-40, -9), "Halifax": (5, -11), "Sydney": (6, 4)})
REGION_LABELS = [(-134.6, 57.9, "British Columbia\ncoast"), (-61.0, 41.0, "Scotian Shelf and\nBay of Fundy"),
                 (-63.6, 48.8, "Gulf of\nSt Lawrence"), (-53.5, 56.5, "Labrador and\nNE Newfoundland"),
                 (-86.0, 60.6, "Hudson Bay"), (-79.6, 53.3, "James\nBay"), (-103.0, 55.0, "MANITOBA"), (-86.0, 50.6, "ONTARIO")]
REGS = ["pac", "atl", "gsl", "lab", "hb"]
NAMES = ["British Columbia", "Scotian Shelf, Fundy,\nsouth Newfoundland", "Gulf of St Lawrence", "Labrador and\nNE Newfoundland",
         "Hudson Bay"]


def main():
    LL = pickle.load(open(OUT / "_layers.pkl", "rb"))
    EB = R["eb"]
    SIT = json.load(open(OUT / "siting.json"))
    H1J = json.load(open(OUT / "highway1.json"))
    tf = _national_proj()

    fig = plt.figure(figsize=(180 * MM, 150 * MM))
    ax = fig.add_axes([0.0, 0.31, 1.0, 0.69])
    bb = sbox(-150, 30, -40, 75)
    rd = shp.Reader(str(HERE / "data/naturalearth/10m_cultural/ne_10m_admin_0_countries"))
    flds = [f[0] for f in rd.fields[1:]]
    for sr in rd.iterShapeRecords():
        rec = dict(zip(flds, sr.record))
        g = shp_shape(sr.shape.__geo_interface__)
        if not g.intersects(bb):
            continue
        g = stf(tf.transform, g.intersection(bb).simplify(0.03))
        fc = "#ece8de" if rec["ADM0_A3"] == "CAN" else "#f4f3f0"
        for p in shapely.get_parts(g):
            if p.geom_type == "Polygon" and p.area > 2e8:
                xs, ys = p.exterior.xy
                ax.fill(xs, ys, color=fc, ec="#8c8273", lw=0.25, zorder=1)

    cells = []
    for L in LL:
        ok = free_mask(L)
        reg = np.array([z.split("_")[0] for z in zone_of(L)])
        X, Y = tf.transform(L["lon"], L["lat"])
        for r_ in np.unique(reg[ok]):
            m = ok & (reg == r_)
            ax.scatter(X[m], Y[m], s=0.7, marker="s", lw=0, color=REG_COL[r_], zorder=2, rasterized=True)
        cen = _place_farms(L, dict(LOW["kelp_by_zone_band_km2"]))
        ebf = _place_farms(L, {k: max(v - LOW["kelp_by_zone_band_km2"].get(k, 0.0), 0.0)
                               for k, v in EB["kelp_by_zone_band_km2"].items()}, taken=cen) & ~cen
        ax.scatter(X[ebf], Y[ebf], s=0.8, marker="s", lw=0, color="#4f9a5e", zorder=3, rasterized=True)
        ax.scatter(X[cen], Y[cen], s=0.8, marker="s", lw=0, color="#145a32", zorder=4, rasterized=True)
        for lab, m in (("least-cost", cen), ("electric-or-biofuel, added", ebf)):
            for lo, la, a in zip(L["lon"][m], L["lat"][m], L["cell"][m]):
                cells.append((L["region"], lab, round(float(la), 4), round(float(lo), 4), round(float(a), 3)))

    lkp = {r_["key"]: r_ for r_ in LKJ["all_lakes"]}
    for k, (lo, la) in LAKE_LL.items():
        r_ = lkp[k]
        x_, y_ = tf.transform(lo, la)
        if r_["p_removed_t"] > 1:
            ax.scatter(x_, y_, s=8 + 40 * np.sqrt(r_["p_removed_t"] / 1000), color=FC["violet"], ec="white", lw=0.5, zorder=6)
        elif r_["trophic"] == "eutrophic":
            ax.scatter(x_, y_, s=10, facecolor="white", ec=FC["violet"], lw=0.8, zorder=6)
        else:
            ax.scatter(x_, y_, s=10, facecolor="white", ec=FC["blue"], lw=0.8, zorder=6)
    for seg in HWY1:
        xs, ys = tf.transform(*zip(*seg))
        ax.plot(xs, ys, color=FC["red"], lw=1.6, zorder=5, solid_capstyle="round")
    for seg in RAIL.values():
        xs, ys = tf.transform(*zip(*seg))
        ax.plot(xs, ys, color=INK2, lw=0.8, ls=(0, (2, 1.2)), zorder=5)
    for nm, (dx, dy) in HUBS.items():
        la, lo, _ = PORTS[nm]
        x_, y_ = tf.transform(lo, la)
        ax.plot(x_, y_, "o", ms=3.0, mfc="white", mec=INK, mew=0.8, zorder=6)
        ax.annotate(nm.split(" /")[0].replace("Sept-Iles", "Sept-Îles"), (x_, y_), xytext=(dx, dy), textcoords="offset points",
                    fontsize=5.4, color=INK, zorder=7, bbox=BOX)
    for lo, la, t in REGION_LABELS:
        x_, y_ = tf.transform(lo, la)
        up = t.isupper()
        ax.text(x_, y_, t, fontsize=5.8 if up else 6.0, color=INK2, ha="center", va="center", zorder=7,
                weight="bold" if up else "normal", style="normal" if up else "italic", bbox=None if up else BOX)
    pts = [(-137, 48), (-138, 56), (-48.5, 46.5), (-55, 60.5), (-82, 41.3), (-70, 41.0), (-91, 64.5), (-121, 67.0), (-64, 61.5)]
    bx, by_ = tf.transform([p[0] for p in pts], [p[1] for p in pts])
    ax.set_xlim(min(bx) - 1e5, max(bx) + 1e5); ax.set_ylim(min(by_) - 1e5, max(by_) + 1e5)
    ax.set_aspect("equal"); ax.axis("off")
    route_km = H1J["eb"]["ers"]["route_km"]
    leg = [Patch(fc="#145a32", label=f"Farms, least-cost case ({LOW['kelp_total_km2']:,.0f} km²)"),
           Patch(fc="#4f9a5e", label=f"Added in the electric-or-biofuel case (total {EB['kelp_total_km2']:,.0f} km²; Supplementary Table 2)"),
           Patch(fc=REG_COL["pac"], label="Primary candidate waters (ice-free)"),
           Patch(fc=REG_COL["gsl"], label="Seasonal-ice candidate waters (Gulf, Labrador)"),
           Patch(fc=REG_COL["hb"], label="Hudson Bay candidate waters (Manitoba, Ontario)"),
           plt.Line2D([], [], color=FC["red"], lw=1.6, label=f"Electrified Trans-Canada Highway ({route_km:,.0f} km catenary)"),
           plt.Line2D([], [], color=INK2, lw=0.8, ls=(0, (2, 1.2)), label="Rail to Churchill and Moosonee"),
           plt.Line2D([], [], marker="o", ls="", mfc="white", mec=INK, ms=3.5, label="Biorefinery hubs"),
           plt.Line2D([], [], marker="o", ls="", mfc=FC["violet"], mec="white", ms=5, label="Lakes harvested by Grid Harvesters (size: P removed)"),
           plt.Line2D([], [], marker="o", ls="", mfc="white", mec=FC["violet"], ms=3.5, label="Eutrophic lakes, harvest not least-cost"),
           plt.Line2D([], [], marker="o", ls="", mfc="white", mec=FC["blue"], ms=3.5, label="Oligotrophic lakes (no harvest)")]
    ax.legend(handles=leg, loc="lower left", bbox_to_anchor=(0.0, 0.0), fontsize=5.0, frameon=True, framealpha=0.9,
              edgecolor="none", ncol=1)
    ax.text(0.01, 0.985, "a", transform=ax.transAxes, fontsize=9, weight="bold", va="top")
    ax.text(0.035, 0.983, "Candidate kelp-farm waters and farm sites", transform=ax.transAxes, fontsize=8, weight="bold",
            va="top")

    y = np.arange(len(REGS))
    ax2 = fig.add_axes([0.17, 0.06, 0.31, 0.20])
    av = [SIT["available_km2"].get(r_, 0) / 1000 for r_ in REGS]
    uc = [SIT["solutions"]["central"]["by_region_km2"].get(r_, 0) / 1000 for r_ in REGS]
    ue = [SIT["solutions"]["eb"]["by_region_km2"].get(r_, 0) / 1000 for r_ in REGS]
    ax2.barh(y, av, 0.75, color="#e3e3e3", label="Available at the area caps")
    ax2.barh(y + 0.15, ue, 0.3, color="#4f9a5e", label="Used, electric-or-biofuel")
    ax2.barh(y - 0.15, uc, 0.3, color="#145a32", label="Used, least-cost")
    for i in range(len(REGS)):
        ax2.text(av[i] + 0.8, i, f"{av[i]:.0f}", va="center", fontsize=5.6, color=INK2)
    ax2.set_yticks(y); ax2.set_yticklabels(NAMES, fontsize=5.8); ax2.invert_yaxis()
    ax2.set_xlabel("Farm area (thousand km²)", fontsize=6); ax2.tick_params(labelsize=6)
    ax2.legend(fontsize=5.3, loc="lower right"); ax2.set_xlim(0, max(av) * 1.75)
    FI.letter(ax2, "b"); ax2.set_title("Farm area by region")

    ax3 = fig.add_axes([0.62, 0.06, 0.34, 0.20])
    cb = SIT["cheapest_biomass_cad_t"]
    vals = [min(v for k, v in cb.items() if k.startswith(r_ + "_")) for r_ in REGS]
    ax3.barh(y, vals, 0.6, color=[REG_COL[r_] for r_ in REGS], ec=INK2, lw=0.4)
    for i, v in enumerate(vals):
        ax3.text(v + 60, i, f"{v:,.0f}", va="center", fontsize=5.6, color=INK2)
    ax3.set_yticks(y); ax3.set_yticklabels([n.replace("\n", " ") if len(n) < 22 else n for n in NAMES], fontsize=5.8)
    ax3.invert_yaxis(); ax3.set_xlim(0, max(vals) * 1.25)
    ax3.set_xlabel("Cheapest kelp at port (CAD per dry t)", fontsize=6); ax3.tick_params(labelsize=6)
    FI.letter(ax3, "c"); ax3.set_title("Biomass cost by region")

    # Map cells are exported as geographic coordinates below rather than as projected plot primitives.
    fig.savefig(FI.FIG / f"{NAME}.png", dpi=300, bbox_inches="tight"); fig.savefig(FI.FIG / f"{NAME}.pdf", bbox_inches="tight")
    plt.close(fig)
    out = FI.HERE / "outputs" / "current_figure_source_data"
    out.mkdir(parents=True, exist_ok=True)
    with open(out / f"{NAME}_farm_cells.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["study_area", "case", "latitude_deg_n", "longitude_deg_e", "cell_area_km2"])
        w.writerows(cells)
    with open(out / f"{NAME}_regions.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["region", "available_km2", "used_least_cost_km2", "used_electric_or_biofuel_km2", "cheapest_biomass_cad_per_dry_t"])
        for n, a, b, c_, v in zip(NAMES, av, uc, ue, vals):
            w.writerow([n.replace("\n", " "), round(a * 1000, 1), round(b * 1000, 1), round(c_ * 1000, 1), round(v, 1)])
    print("written", FI.FIG / f"{NAME}.png", "and source data in", out)


if __name__ == "__main__":
    main()
