"""ECO346 Assignment 4 - Umair Abdullah, FA24-BED-075.
Run from the repository root:  python code/assignment4.py
"""
from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd
import mapclassify
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
from matplotlib.colors import ListedColormap, BoundaryNorm

BASE = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/"
FIG = Path("figures"); FIG.mkdir(exist_ok=True)
REG_NO = 75

dmap = gpd.read_file(BASE + "geo/pak_districts_pslm2019.gpkg")
hh = pd.read_csv(BASE + "pslm_hh_subset.csv", low_memory=False)
codes = pd.read_csv(BASE + "geo/pslm2019_district_codes.csv")

focus = codes.iloc[(REG_NO - 1) % 126]
print("Focus district:", focus.pslm_name, focus.dist_code)

valid = hh[hh.fies_raw.notna()].copy()
valid["insecure"] = (valid.fies_raw >= 4).astype(float)
valid["wx"] = valid.hhweight * valid.insecure

def share(by):
    g = valid.groupby(by)[["wx", "hhweight"]].sum()
    return 100 * g.wx / g.hhweight

# Q1
d = pd.DataFrame({"share": share("dist_code"),
                  "n": hh.groupby("dist_code").size(),
                  "n_valid": valid.groupby("dist_code").size()}).reset_index()
m = dmap.merge(d, on="dist_code", how="left")
print("Q1 districts:", len(d), "| map units with value:", m.share.notna().sum(), "of", len(m))
print("Q1 districts with n<50:", (d.n < 50).sum(), "| using non-missing FIES:", (d.n_valid < 50).sum(),
      "| missing fies:", len(hh) - len(valid))
print(d[d.n < 50].merge(codes[["dist_code", "pslm_name"]]).to_string())

# Q2 breaks
q = mapclassify.Quantiles(d.share, k=5).bins
f = mapclassify.FisherJenks(d.share, k=5).bins
lo = d.share.min()
print("Q2 min", round(lo, 2), "\n quantile", np.round(q, 2), mapclassify.Quantiles(d.share, k=5).counts,
      "\n fisher", np.round(f, 2), mapclassify.FisherJenks(d.share, k=5).counts)

CRS = "+proj=aea +lat_1=26 +lat_2=35 +lat_0=30 +lon_0=69 +datum=WGS84 +units=m"
PROJ = "Albers equal-area conic (standard parallels 26N, 35N)"
SOURCE = "Source: PSLM 2019-20 households (FIES, 4+ of 8 items); course district boundaries."
COLORS = ["#ffffd4", "#fed98e", "#fe9929", "#d95f0e", "#993404"]
CMAP = ListedColormap(COLORS)
GREY = "#bdbdbd"
mp = m.to_crs(CRS)

def class_map(ax, bins, title):
    mm = mp.copy()
    mm["cls"] = np.where(mm.share.notna(), np.searchsorted(bins, mm.share.fillna(0)), np.nan)
    mm[mm.share.isna()].plot(ax=ax, color=GREY, edgecolor="#555", linewidth=0.4)
    for c in range(5):
        sub = mm[mm.cls == c]
        if len(sub):
            sub.plot(ax=ax, color=COLORS[c], edgecolor="#555", linewidth=0.4)
    small = mm[mm.n < 50]
    if len(small):
        small.plot(ax=ax, facecolor="none", edgecolor="#08306b", hatch="////", linewidth=0.9)
    edges = [lo, *bins]
    handles = [Patch(facecolor=COLORS[i], edgecolor="#555",
                     label=f"{i+1}: {edges[i]:.1f} to {edges[i+1]:.1f}%") for i in range(5)]
    handles += [Patch(color=GREY, label="not surveyed"),
                Patch(facecolor="white", edgecolor="#08306b", hatch="////", label="fewer than 50 households")]
    ax.legend(handles=handles, loc="upper left", fontsize=8, frameon=False,
              title="Food-insecure households (%)")
    ax.set_title(title, fontsize=11); ax.set_axis_off()

head = "Share of food-insecure households, PSLM 2019-20\n"
fig, axes = plt.subplots(1, 2, figsize=(16, 8.5), layout="constrained")
class_map(axes[0], q, head + "Quantile breaks")
class_map(axes[1], f, head + "Fisher-Jenks breaks")
fig.suptitle("Projection: " + PROJ, fontsize=10)
fig.text(0.01, 0.005, SOURCE, fontsize=8)
fig.savefig(FIG / "q2_quantile_vs_jenks.svg"); fig.savefig("/tmp/a4_q2.png", dpi=85); plt.close(fig)

# Q3
lookup = dmap.dropna(subset=["dist_code"]).set_index("dist_code").pslm_prov
valid["pslm_prov"] = valid.dist_code.map(lookup)
prov = share("pslm_prov")
NAMES = {1: "Khyber Pakhtunkhwa", 2: "Punjab (incl. Islamabad)", 3: "Sindh", 4: "Balochistan"}
for k, v in prov.items():
    print(f"Q3 {NAMES[int(k)]}: {v:.1f}")
r = d.merge(codes[["dist_code", "pslm_name"]]); r["prov"] = r.dist_code.map(lookup)
for k, g in r.groupby("prov"):
    g = g.sort_values("share")
    print(NAMES[int(k)], "low", g.head(3)[["pslm_name", "share", "n"]].values.tolist(),
          "high", g.tail(3)[["pslm_name", "share", "n"]].values.tolist())

pm = mp[mp.pslm_prov.notna()].dissolve("pslm_prov")[["geometry"]]
pm["share"] = prov
vmax = np.ceil(d.share.max() / 10) * 10
fig, axes = plt.subplots(1, 2, figsize=(15, 8.5), layout="constrained")
for ax, layer, title in [(axes[0], mp[mp.share.notna()], "Districts"), (axes[1], pm, "Provinces")]:
    mp[mp.share.isna()].plot(ax=ax, color=GREY, edgecolor="#555", linewidth=0.4)
    layer.plot(ax=ax, column="share", cmap="YlOrBr", vmin=0, vmax=vmax, edgecolor="#555", linewidth=0.4)
    ax.set_title(f"Food-insecure households, PSLM 2019-20: {title}", fontsize=11); ax.set_axis_off()
for k, row in pm.iterrows():
    p = row.geometry.representative_point()
    axes[1].text(p.x, p.y, f"{row.share:.1f}%", ha="center", fontsize=10,
                 bbox=dict(facecolor="white", alpha=0.8, linewidth=0))
cb = fig.colorbar(plt.cm.ScalarMappable(norm=plt.Normalize(0, vmax), cmap="YlOrBr"), ax=axes,
                  orientation="horizontal", shrink=0.5, pad=0.02)
cb.set_label("Food-insecure households (%), survey weighted")
fig.legend(handles=[Patch(color=GREY, label="not surveyed")], loc="lower right", frameon=False)
fig.suptitle("Projection: " + PROJ, fontsize=10)
fig.text(0.01, 0.005, SOURCE, fontsize=8)
fig.savefig(FIG / "q3_province_vs_district.svg"); fig.savefig("/tmp/a4_q3.png", dpi=85); plt.close(fig)

# Standard errors: Taylor linearisation, PSUs as clusters (strata not used)
def se(g):
    W = g.hhweight.sum(); p = g.wx.sum() / W
    z = (g.hhweight * (g.insecure - p)).groupby(g.psu).sum() / W
    k = len(z)
    return 100 * np.sqrt(k / (k - 1) * (z ** 2).sum()) if k > 1 else np.nan
r["se"] = r.dist_code.map({c: se(g) for c, g in valid.groupby("dist_code")})
r["lo"] = (r.share - 1.96 * r.se).clip(0); r["hi"] = (r.share + 1.96 * r.se).clip(upper=100)
r["q_class"] = np.searchsorted(q, r.share) + 1
r["j_class"] = np.searchsorted(f, r.share) + 1

# Q4
fr = r[r.dist_code == focus.dist_code].iloc[0]
print("Q4", fr[["share", "n", "n_valid", "se", "lo", "hi", "q_class", "j_class"]].to_dict())
print("Q4 PSUs:", valid[valid.dist_code == focus.dist_code].psu.nunique())
crosses = sum((np.searchsorted(q, a) != np.searchsorted(q, b)) for a, b in zip(r.lo, r.hi))
print("Q5 districts whose 95% CI spans >1 quantile class:", crosses, "of", len(r))
r.sort_values("share")[["dist_code", "pslm_name", "share", "n", "n_valid", "se", "lo", "hi",
                        "q_class", "j_class"]].round(2).to_csv("district_results.csv", index=False)

# Q5 redesign: ranked dot plot with 95% intervals
s = r.sort_values("share", ascending=False).reset_index(drop=True)
fig, axes = plt.subplots(1, 2, figsize=(14, 13), layout="constrained", sharex=True)
for ax, part in zip(axes, [s.iloc[:63], s.iloc[63:]]):
    part = part.reset_index(drop=True)
    y = np.arange(len(part))
    ax.hlines(y, part.lo, part.hi, color="#888", linewidth=1.4)
    for i, row in part.iterrows():
        small = row.n < 50
        ax.plot(row.share, i, marker="D" if small else "o", ms=6 if small else 5.5,
                mfc=COLORS[row.q_class - 1], mec="#08306b" if small else "#666", mew=1.6 if small else 0.6)
    labels = [f"{n.title()} (n={c})" for n, c in zip(part.pslm_name, part.n)]
    ax.set_yticks(y, labels, fontsize=7.5); ax.invert_yaxis(); ax.set_ylim(len(part) - 0.5, -0.5)
    for t, c in zip(ax.get_yticklabels(), part.dist_code):
        if c == focus.dist_code:
            t.set_fontweight("bold"); t.set_color("#08306b")
    for b in q[:-1]:
        ax.axvline(b, color="#bbb", linestyle=":", linewidth=0.8, zorder=0)
    ax.set_xlabel("Food-insecure households (%)"); ax.spines[["top", "right"]].set_visible(False)
    ax.tick_params(axis="x", labelbottom=True)
fig.suptitle("Food insecurity by district with 95% confidence intervals, PSLM 2019-20\n"
             "Dot color = quantile class; dotted lines = quantile breaks", fontsize=12)
fig.legend(handles=[Line2D([], [], marker="D", color="none", mec="#08306b", mew=1.6, mfc="white",
                           label="diamond = fewer than 50 households")],
           loc="outside lower right", frameon=False)
fig.text(0.01, 0.004, SOURCE + " Intervals cluster on PSU.", fontsize=8)
fig.savefig(FIG / "q5_redesign.svg"); fig.savefig("/tmp/a4_q5.png", dpi=75); plt.close(fig)
