"""
Phase 3: publication figures. Reads ONLY paper/extracted_metrics.json and the retained
thermal-hydraulic CSV outputs in /root/thermal (no simulation is run here).

Palette: validated categorical slots 1-3 (blue, orange, aqua) + neutral grey; every series
also carries a distinct marker / line style so identity never depends on colour alone.
Run with: /root/nuclear-env/bin/python make_figures.py
"""
import csv
import json
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

_REPO_RAW = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data", "raw"))
DATA = os.environ.get("DATA_ROOT", _REPO_RAW if os.path.isdir(_REPO_RAW) else "/root")  # holds somuv4/, rbmkagain/, thermal/
PAPER = os.environ.get("PAPER_DIR", os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FIG = f"{PAPER}/figures"
TH = f"{DATA}/thermal"
M = json.load(open(f"{PAPER}/extracted_metrics.json"))

C1, C2, C3 = "#257de0", "#f47230", "#00b894"  # categorical slots 1-3
GREY, INK, INK2 = "#8a8a8a", "#191919", "#555555"
plt.rcParams.update({
    "font.size": 10, "axes.labelsize": 10, "axes.titlesize": 10, "legend.fontsize": 8.5,
    "xtick.labelsize": 9, "ytick.labelsize": 9, "font.family": "serif",
    "mathtext.fontset": "cm", "axes.edgecolor": INK2, "axes.labelcolor": INK, "text.color": INK,
    "xtick.color": INK2, "ytick.color": INK2, "axes.grid": True, "grid.color": "#e3e3e3",
    "grid.linewidth": 0.6, "axes.axisbelow": True, "lines.linewidth": 1.8, "lines.markersize": 6,
    "errorbar.capsize": 2.5, "legend.frameon": False, "savefig.bbox": "tight", "savefig.pad_inches": 0.03,
    "axes.spines.top": False, "axes.spines.right": False,
})


def save(fig, name):
    fig.savefig(f"{FIG}/{name}.pdf")
    fig.savefig(f"{FIG}/{name}.png", dpi=300)
    plt.close(fig)


def panel(ax, s):
    ax.text(-0.13, 1.04, s, transform=ax.transAxes, fontweight="bold", fontsize=11, va="bottom")


def rd(path):
    with open(path, encoding="utf-8-sig") as f:
        return [{k: (v if k in ("wall_regime", "case") else float(v)) for k, v in r.items()} for r in csv.DictReader(f)]


# ---------------------------------------------------------------- Fig: D2O drain and LOCA
dr, lo = M["drain_hex"], M["loca_hex"]
box = M["box_model"]
kc = 1 / 0.97
fig, axs = plt.subplots(1, 3, figsize=(10.2, 3.3))
ax = axs[0]
x = [r["level_pct"] for r in dr]
ax.errorbar(x, [r["k"] for r in dr], [r["sd"] for r in dr], color=C1, marker="o", label="D$_2$O drained")
ax.errorbar(x, [r["k"] for r in lo], [r["sd"] for r in lo], color=C2, marker="s", ls="--",
            label="D$_2$O + H$_2$O drained (LOCA)")
ax.errorbar([0] + [r["drained_pct"] for r in box["d2o_drain"]],
            [box["baseline_hi"]["k"]] + [r["k"] for r in box["d2o_drain"]],
            [box["baseline_hi"]["sd"]] + [r["sd"] for r in box["d2o_drain"]],
            color=C3, marker="^", mfc="white", ls=":", label="D$_2$O drained, box model")
ax.axhline(1.0, color=GREY, lw=1)
ax.axhline(kc, color=GREY, lw=1, ls="--")
ax.text(100, 1.0 + 0.002, r"$k_\infty=1$", ha="right", va="bottom", fontsize=8.5, color=INK2)
ax.text(100, kc + 0.002, r"$k_\infty=1/0.97$", ha="right", va="bottom", fontsize=8.5, color=INK2)
ax.set_xlabel("D$_2$O inventory removed (%)")
ax.set_ylabel(r"$k_\infty$")
ax.legend(loc="lower left")
panel(ax, "(a)")
ax = axs[1]
ax.errorbar(x, [r["drho_pcm"] for r in dr], [r["drho_err_pcm"] for r in dr], color=C1, marker="o")
ax.errorbar(x, [r["drho_pcm"] for r in lo], [r["drho_err_pcm"] for r in lo], color=C2, marker="s", ls="--")
ax.errorbar([r["drained_pct"] for r in box["d2o_drain"]], [r["drho_pcm"] for r in box["d2o_drain"]],
            [r["err_pcm"] for r in box["d2o_drain"]], color=C3, marker="^", mfc="white", ls=":")
ax.axhline(0, color=GREY, lw=1)
ax.set_xlabel("D$_2$O inventory removed (%)")
ax.set_ylabel(r"$\Delta\rho$ relative to 0 % (pcm)")
panel(ax, "(b)")
ax = axs[2]
lm = M["loca_minus_drain_pcm"]
ax.errorbar([r["level_pct"] for r in lm], [r["diff_pcm"] for r in lm], [r["err_pcm"] for r in lm],
            color=INK2, marker="D", ms=5)
ax.axhline(0, color=GREY, lw=1)
ax.set_xlabel("Fraction removed (%)")
ax.set_ylabel(r"$\rho_{\mathrm{LOCA}}-\rho_{\mathrm{drain}}$ (pcm)")
ax.text(0.04, 0.06, "positive: removing H$_2$O\nadds reactivity", transform=ax.transAxes, fontsize=8.5,
        color=INK2)
panel(ax, "(c)")
fig.tight_layout(w_pad=1.6)
save(fig, "fig_drain_loca")

# ---------------------------------------------------------------- Fig: coolant void, proposed vs RBMK-type
fig, ax = plt.subplots(figsize=(5.6, 3.6))
vs = box["void_sweep"]
vx = [0] + [r["void_pct"] for r in vs]
ax.errorbar(vx, [0] + [r["drho_vs_hi_baseline_pcm"] for r in vs], [0] + [r["err_vs_hi_baseline_pcm"] for r in vs],
            color=C1, marker="o", label="Proposed cell (natural U metal, 10 MPa)")
rq = M["rbmk"]["quick_sweep"]
ax.errorbar([r["void_pct"] for r in rq], [r["drho_pcm"] for r in rq], [r["err_pcm"] for r in rq],
            color=C2, marker="s", ls="--", label="RBMK-type cell (2 wt% UO$_2$, 7 MPa)")
ax.errorbar([20], [box["void020_hi_drho_pcm"]], [box["void020_hi_drho_err_pcm"]], color=C1, marker="*", ms=11,
            ls="none", mfc="white", label="Higher-statistics reruns at 20 % void")
hi = M["rbmk"]["hi_stats"]
ax.errorbar([20], [hi["drho_pcm"]], [hi["err_pcm"]], color=C2, marker="*", ms=11, ls="none", mfc="white")
ax.axhline(0, color=GREY, lw=1)
ax.axhline(650, color=GREY, lw=1, ls=":")
ax.text(1, 650 + 40, r"$\beta(^{235}\mathrm{U})\approx 650$ pcm", fontsize=8.5, color=INK2, va="bottom")
ax.set_xlabel("Coolant void fraction (%)")
ax.set_ylabel(r"$\Delta\rho$ relative to 0 % void (pcm)")
ax.legend(loc="upper left", bbox_to_anchor=(0.0, 0.93))
save(fig, "fig_void")

# ---------------------------------------------------------------- Fig: Shannon entropy (sequential = drained fraction)
import matplotlib.colors as mcolors  # noqa: E402

def entropy_csv(mode):
    with open(f"{DATA}/somuv4/entropy_{mode}.csv") as f:
        rows = list(csv.DictReader(f))
    return {c: [float(r[c]) for r in rows] for c in rows[0] if c != "batch"}

ramp = mcolors.LinearSegmentedColormap.from_list("b", ["#a8cdf5", "#0b3d7a"])
fig, axs = plt.subplots(1, 2, figsize=(9.0, 3.1), sharey=True)
for ax, mode, title, lab in ((axs[0], "drain", "D$_2$O drain", "(a)"), (axs[1], "loca", "LOCA (D$_2$O + H$_2$O)", "(b)")):
    E = entropy_csv(mode)
    for i, (name, e) in enumerate(E.items()):
        pct = int(name.split("_")[-1])
        ax.plot(range(1, len(e) + 1), e, color=ramp(i / 4), lw=1.3, label=f"{pct} % removed")
    ax.axvline(15.5, color=GREY, lw=1, ls="--")
    ax.text(16.2, 4.935, "active batches", fontsize=8.5, color=INK2)
    ax.set_xlabel("Batch")
    ax.set_title(title, loc="left")
    panel(ax, lab)
axs[0].set_ylabel("Shannon entropy (bits)")
axs[1].legend(ncol=1, loc="lower right")
fig.tight_layout()
save(fig, "fig_entropy")

# ---------------------------------------------------------------- Fig: thermal-hydraulic base-case profiles
ch = rd(f"{TH}/cases/base/channel_results.csv")
z = np.array([r["z_m"] for r in ch]) * 1e3
fig, axs = plt.subplots(2, 2, figsize=(9.0, 6.2))
ax = axs[0, 0]
ax.plot(z, [r["rel_power"] for r in ch], color=C1, marker="o", ms=3.5, label="Axial shape used (OpenMC, 50 nodes)")
cos = rd(f"{TH}/cases/cosine_axial/channel_results.csv")
ax.plot([r["z_m"] * 1e3 for r in cos], [r["rel_power"] for r in cos], color=C2, ls="--", label="Cosine alternative")
ax.axhline(1, color=GREY, lw=1)
ax.set_xlabel("Distance from channel inlet (mm)")
ax.set_ylabel("Relative linear power")
ax.legend(loc="lower center")
panel(ax, "(a)")
ax = axs[0, 1]
seq = ["#fbc6a4", "#f47230", "#b8461a", "#6e2508"]  # one hue, light->dark = coolant -> fuel centre
for key, lab, c in (("T_water_C", "Bulk coolant", seq[0]), ("T_wall_C", "Clad outer surface", seq[1]),
                    ("T_clad_inner_C", "Clad inner surface", seq[2]), ("T_fuel_centre_C", "Fuel centreline", seq[3])):
    ax.plot(z, [r[key] for r in ch], color=c, label=lab)
for t, xx, yy, va in (("Fuel centreline", 200, 478, "bottom"), ("Clad inner surface", 200, 358, "bottom"),
                      ("Clad outer surface", 15, 310, "top"), ("Bulk coolant", 270, 228, "top")):
    ax.text(xx, yy, t, fontsize=8.5, color=INK, va=va)
for v, ls, t in ((650, "--", "650 °C fuel limit"), (600, ":", "600 °C fuel limit"), (550, "-.", "550 °C interface limit")):
    ax.axhline(v, color=GREY, lw=1, ls=ls)
    ax.text(398, v + 4, t, ha="right", va="bottom", fontsize=8, color=INK2)
ax.set_ylim(80, 700)
ax.set_xlabel("Distance from channel inlet (mm)")
ax.set_ylabel("Temperature (°C)")
panel(ax, "(b)")
ax = axs[1, 0]
ax.plot(z, [max(r["quality"], 0) for r in ch], color=C1, label="Equilibrium quality $x$")
ax.plot(z, [r["void_fraction"] for r in ch], color=C3, ls="--", label=r"Void fraction $\alpha$ (drift flux)")
ax.set_xlabel("Distance from channel inlet (mm)")
ax.set_ylabel("Quality or void fraction (–)")
ax.legend(loc="upper left")
panel(ax, "(c)")
ax = axs[1, 1]
ax.semilogy(z, [r["CHF_margin_raw"] for r in ch], color=C1, label="Biasi, raw")
ax.semilogy(z, [r["CHF_margin_derated"] for r in ch], color=C2, ls="--", label="Biasi × 0.5 (derated)")
ax.legend(loc="center left", bbox_to_anchor=(0.0, 0.45))
ax.axhline(1.35, color=GREY, lw=1, ls=":")
ax.text(395, 1.45, "required 1.35", fontsize=8.5, color=INK2, va="bottom", ha="right")
ax.set_ylim(1, 60)
ax.set_xlabel("Distance from channel inlet (mm)")
ax.set_ylabel("CHF margin (–)")
panel(ax, "(d)")
fig.tight_layout()
save(fig, "fig_th_profiles")

# ---------------------------------------------------------------- Fig: TH sensitivity + power scan
cases = M["thermal"]["cases"]
lab = {"base": "Base", "nodes_100": "100 nodes", "gap_10000": "Gap 10,000", "gap_5000": "Gap 5,000",
       "hot_1.2": "Hot channel ×1.2", "cosine_axial": "Cosine shape", "cosine_hot1.2": "Cosine + hot ×1.2"}
order = ["base", "nodes_100", "gap_10000", "hot_1.2", "cosine_axial", "gap_5000", "cosine_hot1.2"]
cd = {c["case"]: c for c in cases}
fig, axs = plt.subplots(1, 2, figsize=(10.0, 3.6), gridspec_kw=dict(width_ratios=[1, 1.15]))
ax = axs[0]
y = np.arange(len(order))[::-1]
ax.hlines(y, [float(cd[c]["T_clad_in_max_C"]) for c in order], [float(cd[c]["T_fuel_centre_max_C"]) for c in order],
          color="#d0d0d0", lw=2)
ax.plot([float(cd[c]["T_clad_in_max_C"]) for c in order], y, "s", color=C3, ms=7, mec="white", label="Peak clad inner")
ax.plot([float(cd[c]["T_fuel_centre_max_C"]) for c in order], y, "o", color=C2, ms=7, mec="white", label="Peak fuel centreline")
for v, ls in ((650, "--"), (600, ":"), (550, "-.")):
    ax.axvline(v, color=GREY, lw=1, ls=ls)
ax.set_yticks(y)
ax.set_yticklabels([lab[c] for c in order])
ax.set_xlabel("Temperature at 0.2 MW per channel (°C)")
ax.set_xlim(320, 680)
ax.grid(axis="y", visible=False)
ax.legend(loc="lower center", bbox_to_anchor=(0.45, 1.0), ncol=2)
panel(ax, "(a)")
ax = axs[1]
scan = {}
for r in M["thermal"]["power_scan"]:
    scan.setdefault(r["case"], []).append((float(r["power_MW"]), float(r["T_fuel_centre_C"])))
hl = {"base (openmc axial, gap 15000)": (C1, "-", "o", "Base"), "gap 5000": (C3, "--", "^", "Gap 5,000"),
      "cosine + hot x1.2": (C2, "-.", "s", "Cosine + hot ×1.2")}
for name, pts in scan.items():
    pts.sort()
    p, t = zip(*pts)
    if name in hl:
        c, ls, mk, lb = hl[name]
        ax.plot(p, t, color=c, ls=ls, marker=mk, ms=4, label=lb)
    else:
        ax.plot(p, t, color="#c4c4c4", lw=1.1)
ax.plot([], [], color="#c4c4c4", lw=1.1, label="Other cases")
for v, ls in ((650, "--"), (600, ":")):
    ax.axhline(v, color=GREY, lw=1, ls=ls)
    ax.text(0.102, v + 5, f"{v} °C", fontsize=8.5, color=INK2, va="bottom")
ax.axvline(0.2, color=GREY, lw=1)
ax.text(0.204, 905, "design point", fontsize=8.5, color=INK2, va="top")
ax.set_xlabel("Channel power (MW)")
ax.set_ylabel("Peak fuel centreline (°C)")
ax.legend(loc="upper left", bbox_to_anchor=(0.0, 0.92))
panel(ax, "(b)")
fig.tight_layout(w_pad=2.0)
save(fig, "fig_th_sensitivity")
print("figures written:", sorted(os.listdir(FIG)))
