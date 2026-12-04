"""
Figures for season1/season1.tex (written to paper/season1/figures/; no other figure is touched).

Reads extracted_metrics.json (keys "season1", "v2", "v3" and the v1 keys), the committed section images
season1/data/development_sections.npz, and the retained statepoints / thermal CSVs in data/ for the per-batch and
per-node plots. No transport calculation is run.

Run with: /root/nuclear-env/bin/python make_figures_season1.py
"""
import csv
import glob
import json
import os
import shutil

import h5py
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.colors import ListedColormap  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
PAPER = os.environ.get("PAPER_DIR", os.path.dirname(HERE))
REPO = os.path.dirname(PAPER)
RAW = os.environ.get("DATA_ROOT", f"{REPO}/data/raw")
DER = f"{REPO}/data/derived"
FIG = f"{PAPER}/season1/figures"
os.makedirs(FIG, exist_ok=True)

plt.rcParams.update({
    "font.size": 9.5, "axes.labelsize": 9.5, "axes.titlesize": 9.5, "legend.fontsize": 8, "xtick.labelsize": 8.5,
    "ytick.labelsize": 8.5, "font.family": "serif", "mathtext.fontset": "cm", "axes.edgecolor": "#555555",
    "axes.grid": True, "grid.color": "#e3e3e3", "grid.linewidth": 0.6, "axes.axisbelow": True,
    "legend.frameon": False, "savefig.bbox": "tight", "savefig.pad_inches": 0.03,
    "axes.spines.top": False, "axes.spines.right": False, "lines.linewidth": 1.6})

BLUE, ORANGE, GREEN, PURPLE, RED, BROWN = "#257de0", "#f47230", "#00b894", "#9b59d0", "#d64560", "#8a6d3b"
GREY, INK, INK2 = "#8a8a8a", "#222222", "#555555"
CASE_STYLE = [(BLUE, "o", "-"), (ORANGE, "s", "--"), (GREEN, "^", "-."), (PURPLE, "D", ":"), (RED, "v", "-"),
              (BROWN, "P", "--")]
VARIANT = {"L040": ("0.40 m (original)", BLUE, "-"), "L035": ("0.35 m", ORANGE, "--"),
           "L035_endcorr": ("0.35 m, end layers corrected", GREEN, "-.")}
# material colours of the section images (index = position in development_geometry.json "materials")
MAT_COL = {"outside": "#ffffff", "fuel": "#d1495b", "clad": "#b8bcc2", "h20": "#4a90e2", "pressure": "#2f3e4e",
           "air": "#f2c94c", "d20": "#2bb5a0", "graphite": "#5b5b5b", "carrier": "#8e6cc4", "ref": "#c98b4a",
           "part": "#e98fb5", "other": "#ff00ff"}
MAT_LABEL = {"fuel": "fuel", "clad": "Zr cladding", "h20": "H$_2$O coolant", "pressure": "pressure tube",
             "air": "He gap", "d20": "D$_2$O", "graphite": "graphite", "carrier": "carrier rod",
             "ref": "reflector (graphite or BeO)", "part": "unassigned CAD part"}


def save(fig, name):
    fig.savefig(f"{FIG}/{name}.pdf")
    fig.savefig(f"{FIG}/{name}.png", dpi=250)
    plt.close(fig)


def panel(ax, s, x=-0.14, y=1.03):
    ax.text(x, y, s, transform=ax.transAxes, fontweight="bold", fontsize=10.5, va="bottom")


M = json.load(open(f"{PAPER}/extracted_metrics.json"))
S1 = M["season1"]
H = S1["design_history"]
GEO = json.load(open(f"{PAPER}/season1/data/development_geometry.json"))
SEC = np.load(f"{PAPER}/season1/data/development_sections.npz")
MATS = GEO["materials"]
CMAP = ListedColormap([MAT_COL[m] for m in MATS])


def section(ax, label, key, title=None, scale=True):
    g = GEO["versions"][label]
    e = g[f"{key}_extent_cm"]
    ax.imshow(SEC[f"{label}__{key}"], origin="lower", cmap=CMAP, vmin=0, vmax=len(MATS) - 1, extent=e,
              interpolation="nearest")
    ax.set_xticks([]); ax.set_yticks([]); ax.grid(False)
    for sp in ax.spines.values():
        sp.set_visible(False)
    if title:
        ax.set_title(title, fontsize=8.5, pad=2)
    if scale:
        w = e[1] - e[0]
        bar = max(c for c in (1, 2, 5, 10, 20, 50, 100, 200, 500) if c <= w / 3)
        x0, y0 = e[0] + 0.04 * w, e[2] - 0.07 * (e[3] - e[2])
        ax.plot([x0, x0 + bar], [y0, y0], color=INK, lw=1.4, clip_on=False)
        ax.text(x0 + bar / 2, y0 - 0.02 * (e[3] - e[2]), f"{bar:g} cm", ha="center", va="top", fontsize=6.5)
        ax.set_ylim(e[2] - 0.16 * (e[3] - e[2]), e[3])


def mat_legend(fig, used, ncol=5, y=0.0):
    hs = [Patch(facecolor=MAT_COL[m], edgecolor="#999999", lw=0.4, label=MAT_LABEL[m]) for m in MAT_LABEL if m in used]
    fig.legend(handles=hs, loc="lower center", ncol=ncol, bbox_to_anchor=(0.5, y), fontsize=7.5, handlelength=1.2,
               columnspacing=1.0)


def used_materials(labels, keys=("xy", "xz")):
    u = set()
    for l in labels:
        for k in keys:
            u |= {MATS[i] for i in np.unique(SEC[f"{l}__{k}"])}
    return u


VERS = [r["label"] for r in H["versions"]]
ORDER = VERS + ["final"]
TITLE = {"test": "test", "final": "final design", "rbmk": "RBMK-type cell"}

# ------------------------------------------------------------------ 1. cross-section galleries (xy and xz)
for key, fname, rows in (("xy", "fig_s1_gallery_xy", 4), ("xz", "fig_s1_gallery_xz", 4)):
    labels = ORDER + ["rbmk"]
    fig, axs = plt.subplots(rows, 5, figsize=(7.2, 6.6 if key == "xy" else 7.4))
    for ax, l in zip(axs.flat, labels):
        section(ax, l, key, TITLE.get(l, l))
    for ax in axs.flat[len(labels):]:
        ax.axis("off")
    fig.subplots_adjust(wspace=0.08, hspace=0.32, bottom=0.08)
    mat_legend(fig, used_materials(labels, (key,)), ncol=5, y=-0.01)
    save(fig, fname)

# ------------------------------------------------------------------ 2. final design and RBMK sections, large
fig, axs = plt.subplots(1, 4, figsize=(7.2, 2.9), gridspec_kw=dict(width_ratios=[1.0, 0.75, 1.0, 1.3]))
section(axs[0], "final", "xy", "(a) final design\nmid-height section")
section(axs[1], "final", "xz", "(b) final design\nx–z section")
section(axs[2], "rbmk", "xy", "(c) RBMK-type cell\nmid-height section")
section(axs[3], "rbmk", "xz", "(d) RBMK-type cell\nx–z section")
fig.subplots_adjust(wspace=0.12, bottom=0.18)
mat_legend(fig, used_materials(["final", "rbmk"]), ncol=5, y=-0.02)
save(fig, "fig_s1_sections_final")

# ------------------------------------------------------------------ 3. design-history multiplication factors
fig, axs = plt.subplots(1, 2, figsize=(7.2, 3.0), gridspec_kw=dict(width_ratios=[1.45, 1]))
ax = axs[0]
xs, labs = [], []
for i, r in enumerate(H["versions"]):
    labs.append(r["label"])
    f = r["final"]
    if f is None:
        ax.plot(i, 0.02, marker="x", color=GREY, ms=6, ls="none")
        continue
    vac = r["boundary"] == "vacuum"
    ax.errorbar(i, f["k"], yerr=f["sd"], marker="o" if vac else "s", color=GREY if vac else ORANGE,
                mfc="white" if vac else ORANGE, ms=5.5, ls="none", capsize=2)
i_fin = len(H["versions"])
ax.errorbar(i_fin, M["baseline_hex"]["k"], yerr=M["baseline_hex"]["sd"], marker="*", color=GREEN, ms=10, ls="none")
labs.append("final")
ax.axhline(1.0, color=INK2, lw=0.8, ls=":")
ax.set_xticks(range(len(labs)))
ax.set_xticklabels(labs, rotation=60, fontsize=7.5)
ax.set_ylabel("$k$ (combined estimator)")
ax.set_ylim(0, 1.12)
ax.legend(handles=[plt.Line2D([], [], marker="o", mfc="white", color=GREY, ls="none", label="vacuum boundary ($k_{\\mathrm{eff}}$ of a bare module)"),
                   plt.Line2D([], [], marker="s", color=ORANGE, ls="none", label="reflective boundary ($k_\\infty$)"),
                   plt.Line2D([], [], marker="*", color=GREEN, ms=9, ls="none", label="final design (hexagonal model)"),
                   plt.Line2D([], [], marker="x", color=GREY, ls="none", label="inputs only, no statepoint kept")],
          loc="center left", fontsize=7, bbox_to_anchor=(0.0, 0.62))
panel(ax, "(a)", x=-0.12)
ax = axs[1]
ref = [r for r in H["versions"] if r["boundary"] == "reflective" and r["final"]]
pts = [(r["label"], r["final"]["k"], r["final"]["sd"]) for r in ref] + [("final", M["baseline_hex"]["k"], M["baseline_hex"]["sd"])]
for j, (l, k, s) in enumerate(pts):
    c = GREEN if l == "final" else ORANGE
    ax.errorbar(j, k, yerr=s, marker="*" if l == "final" else "s", color=c, ms=9 if l == "final" else 5.5, capsize=2.5, ls="none")
ax.plot(range(len(pts)), [p[1] for p in pts], color=GREY, lw=0.8, zorder=0)
need = 1 / (1 - 0.03)
ax.axhline(need, color=RED, lw=0.9, ls="--")
ax.text(-0.1, need + 0.0015, "$k_\\infty$ needed for $k_{\\mathrm{eff}}=1$ at 3% leakage", ha="left", fontsize=7, color=INK2)
ax.axhline(1.0, color=INK2, lw=0.8, ls=":")
ax.set_xticks(range(len(pts)))
ax.set_xticklabels([p[0] for p in pts], fontsize=8)
ax.set_ylabel("$k_\\infty$")
ax.set_ylim(0.99, 1.066)
panel(ax, "(b)", x=-0.2)
fig.tight_layout()
save(fig, "fig_s1_design_k")

# ------------------------------------------------------------------ 4. design-history moderation ratios
fig, ax = plt.subplots(figsize=(7.2, 2.6))
lab2 = [r["label"] for r in H["versions"] if r.get("geometry")] + ["final"]
g_all = [r["geometry"] for r in H["versions"] if r.get("geometry")] + [H["final_geometry"]]
for key, c, m, name in (("graphite_to_fuel", INK2, "o", "graphite (incl. graphite/BeO reflector)"), ("d2o_to_fuel", GREEN, "s", "D$_2$O"),
                        ("h2o_to_fuel", BLUE, "^", "H$_2$O coolant")):
    y = [max(g[key], 1e-3) if g[key] > 0 else np.nan for g in g_all]
    ax.plot(range(len(lab2)), y, marker=m, color=c, label=name, ms=4.5, lw=1.1)
ax.set_yscale("log")
ax.set_xticks(range(len(lab2)))
ax.set_xticklabels(lab2, rotation=60, fontsize=7.5)
ax.set_ylabel("volume / fuel volume")
ax.legend(ncol=3, loc="upper right", fontsize=7.5)
ax.set_ylim(0.2, 3000)
fig.tight_layout()
save(fig, "fig_s1_design_ratios")

# ------------------------------------------------------------------ 5. development flux maps (mid-plane of each flux mesh tally)


def flux_mid(path):
    with h5py.File(path, "r") as f:
        tl = f["tallies"]
        for k in [k for k in tl if k.startswith("tally ")]:
            g = tl[k]
            sc = [x.decode() for x in g["score_bins"][()]]
            if "flux" not in sc or "filters" not in g or len(g["filters"][()]) != 1:
                continue
            flt = tl["filters"][f"filter {int(g['filters'][()][0])}"]
            if flt["type"][()].decode() != "mesh":
                continue
            mesh = tl["meshes"][f"mesh {int(flt['bins'][()])}"]
            nx, ny, nz = (int(x) for x in mesh["dimension"][()])
            ll, ur = mesh["lower_left"][()], mesh["upper_right"][()]
            phi = (g["results"][()][:, sc.index("flux"), 0]).reshape(nz, ny, nx)
            return phi[int(phi.sum(axis=(1, 2)).argmax())], (ll[0], ur[0], ll[1], ur[1])
    return None, None


with_sp = [r for r in H["versions"] if r["final"]]
fig, axs = plt.subplots(3, 6, figsize=(7.2, 4.1))
for ax, r in zip(axs.flat, with_sp + [None]):
    if r is None:
        break
    mid, ext = flux_mid(f"{RAW}/development/{r['folder']}/{r['final']['file']}")
    mid = np.ma.masked_less_equal(mid, 0)
    ax.imshow(mid / mid.max(), origin="lower", extent=ext, cmap="viridis", vmin=0, vmax=1, interpolation="nearest")
    ax.set_title(f"{r['label']} ({'refl.' if r['boundary'] == 'reflective' else 'vac.'})", fontsize=7.5, pad=2)
    ax.set_xticks([]); ax.set_yticks([]); ax.grid(False)
    ax.set_aspect("equal")
fin, ext = flux_mid(f"{RAW}/somuv4/baseline/statepoint.100.h5")
ax = axs.flat[len(with_sp)]
ax.imshow(np.ma.masked_less_equal(fin, 0) / fin.max(), origin="lower", extent=ext, cmap="viridis", vmin=0, vmax=1)
ax.set_title("final (box, refl.)", fontsize=7.5, pad=2)
ax.set_xticks([]); ax.set_yticks([]); ax.grid(False)
for ax in axs.flat[len(with_sp) + 1:]:
    ax.axis("off")
sm = plt.cm.ScalarMappable(cmap="viridis", norm=plt.Normalize(0, 1))
cax = fig.add_axes([0.3, 0.03, 0.4, 0.018])
fig.colorbar(sm, cax=cax, orientation="horizontal", label="flux / maximum of the panel (axial layer of highest flux)")
fig.subplots_adjust(wspace=0.08, hspace=0.3, bottom=0.11)
save(fig, "fig_s1_dev_flux")

# ------------------------------------------------------------------ 6. volumes of the final cell and the RBMK-type cell
vp = M["v2"]["volumes"]
order = ["graphite", "d20", "air", "h20", "pressure", "fuel", "clad", "carrier"]
fig, axs = plt.subplots(1, 2, figsize=(7.2, 2.7), gridspec_kw=dict(width_ratios=[1.25, 1]))
ax = axs[0]
y = np.arange(len(order))
ax.barh(y + 0.2, [vp["proposed_fraction"].get(m, 0) * 100 for m in order], height=0.38, color=BLUE, label="final design")
rb = {("pressure" if k == "press" else k): v for k, v in vp["rbmk_fraction"].items()}
ax.barh(y - 0.2, [rb.get(m, 0) * 100 for m in order], height=0.38, color=ORANGE, label="RBMK-type cell")
ax.set_yticks(y)
ax.set_yticklabels([MAT_LABEL[m] for m in order], fontsize=8)
ax.invert_yaxis()
ax.set_xscale("log")
ax.set_xlim(0.05, 100)
ax.set_xlabel("share of cell volume (%)")
ax.legend(loc="lower right", fontsize=7.5)
panel(ax, "(a)", x=-0.36)
ax = axs[1]
names = ["graphite", "D$_2$O", "H$_2$O"]
a = [vp["ratio_graphite_to_fuel"], vp["ratio_d2o_to_fuel"], vp["ratio_h2o_to_fuel"]]
b = [vp["rbmk_ratio_graphite_to_fuel"], 0, vp["rbmk_ratio_h2o_to_fuel"]]
xx = np.arange(3)
ax.bar(xx - 0.2, a, width=0.38, color=BLUE, label="final design")
ax.bar(xx + 0.2, b, width=0.38, color=ORANGE, label="RBMK-type cell")
for i_, (p, q) in enumerate(zip(a, b)):
    ax.text(i_ - 0.2, p * 1.08, f"{p:.1f}", ha="center", fontsize=7)
    if q > 0:
        ax.text(i_ + 0.2, q * 1.08, f"{q:.1f}", ha="center", fontsize=7)
ax.set_yscale("log")
ax.set_ylim(0.1, 60)
ax.set_xticks(xx)
ax.set_xticklabels(names)
ax.set_ylabel("volume / fuel volume")
panel(ax, "(b)", x=-0.2)
fig.tight_layout()
save(fig, "fig_s1_volumes")

# ------------------------------------------------------------------ 7. Shannon entropy, every drain and LOCA case
fig, axs = plt.subplots(1, 2, figsize=(7.2, 2.7), sharey=True)
for ax, pref, title, tag in ((axs[0], "d2o_drain", "D$_2$O drain", "(a)"), (axs[1], "loca", "LOCA (D$_2$O and coolant)", "(b)")):
    for j, lev in enumerate((0, 25, 50, 75, 100)):
        with h5py.File(f"{RAW}/somuv4/{pref}_{lev:03d}/statepoint.60.h5", "r") as f:
            e = f["entropy"][()]
            ina = int(f["n_inactive"][()])
        c, m, ls = CASE_STYLE[j]
        ax.plot(np.arange(1, len(e) + 1), e, color=c, ls=ls, lw=1.0, label=f"{lev}% removed")
    ax.axvline(ina + 0.5, color=INK2, lw=0.8, ls=":")
    ax.text(ina + 1.5, 4.94, "active batches →", fontsize=7, color=INK2)
    ax.set_xlabel("batch")
    ax.set_title(title)
    panel(ax, tag, x=-0.12 if tag == "(a)" else -0.05)
axs[0].set_ylabel("Shannon entropy (bits)")
axs[0].set_ylim(4.93, 4.996)
fig.tight_layout()
h_, l_ = axs[0].get_legend_handles_labels()
fig.legend(h_, l_, loc="lower center", ncol=5, fontsize=7.5, bbox_to_anchor=(0.5, -0.06))
save(fig, "fig_s1_entropy_all")

# ------------------------------------------------------------------ 8. x-z flux and power maps of the box baseline
xz = S1["xz_map"]
rm = M["v2"]["radial_map"]
ext = (rm["lower_left"][0], rm["upper_right"][0], rm["lower_left"][2], rm["upper_right"][2])
fig, axs = plt.subplots(1, 3, figsize=(7.2, 3.3), gridspec_kw=dict(width_ratios=[1, 1, 0.8]))
fl = np.array(xz["flux_xz"])
pw = np.ma.masked_less_equal(np.array(xz["power_xz"]), 0)
im0 = axs[0].imshow(fl, origin="lower", extent=ext, cmap="Blues", vmin=fl[fl > 0].min(), vmax=1, aspect="auto")
fig.colorbar(im0, ax=axs[0], fraction=0.05, pad=0.03).set_label("flux / maximum", fontsize=8)
im1 = axs[1].imshow(pw, origin="lower", extent=ext, cmap="Oranges", aspect="auto")
fig.colorbar(im1, ax=axs[1], fraction=0.05, pad=0.03).set_label("power / mean of fuel cells", fontsize=8)
for ax, tag in ((axs[0], "(a)"), (axs[1], "(b)")):
    ax.set_xlabel("x (cm)")
    ax.set_ylabel("z (cm)")
    ax.grid(False)
    for zz in (0, 35):
        ax.axhline(zz, color=INK2, lw=0.6, ls=":")
    panel(ax, tag, x=-0.3)
ax = axs[2]
lay = np.array(xz["layer_power_rel"])
sd = np.array(xz["layer_power_rel_sd"])
zc = np.linspace(rm["lower_left"][2], rm["upper_right"][2], len(lay) + 1)
zc = 0.5 * (zc[1:] + zc[:-1])
on = lay > 0
ax.errorbar(lay[on], zc[on], xerr=2 * sd[on], color=ORANGE, marker="o", ms=3.5, capsize=1.5, lw=1.0)
for zz in (0, 35):
    ax.axhline(zz, color=INK2, lw=0.6, ls=":")
ax.set_xlabel("layer power / mean")
ax.set_ylabel("z (cm)")
ax.set_ylim(ext[2], ext[3])
panel(ax, "(c)", x=-0.3)
fig.tight_layout()
save(fig, "fig_s1_xz_map")

# ------------------------------------------------------------------ 9. thermal: per-node profiles of the three variants
TH_DIRS = {"L040": f"{RAW}/thermal/cases/base", "L035": f"{DER}/thermal_L035/cases/base",
           "L035_endcorr": f"{DER}/thermal_L035_endcorr/cases/base"}


def load_nodes(d):
    rows = list(csv.DictReader(open(f"{d}/channel_results.csv", encoding="utf-8-sig")))
    return {k: np.array([float(r[k]) if k != "wall_regime" else 0.0 for r in rows]) for k in rows[0]}


NODES = {k: load_nodes(d) for k, d in TH_DIRS.items()}
fig, axs = plt.subplots(2, 3, figsize=(7.2, 5.4), sharey=True)
spec = [("T_fuel_centre_C", "fuel centre temperature (°C)"), ("T_clad_inner_C", "clad inner temperature (°C)"),
        ("q_lin_W_m_per_rod", "linear power per rod (kW/m)"), ("CHF_margin_derated", "CHF ratio (Biasi × 0.5)"),
        ("void_fraction", "void fraction"), ("h_conv_W_m2K", "wall heat-transfer coefficient (kW/m$^2$K)")]
for ax, (col, xl), tag in zip(axs.flat, spec, "abcdef"):
    for k, (name, c, ls) in VARIANT.items():
        n = NODES[k]
        x = n[col] / (1e3 if col in ("q_lin_W_m_per_rod", "h_conv_W_m2K") else 1)
        ax.plot(x, n["z_m"] * 1e3, color=c, ls=ls, label=name)
    ax.set_xlabel(xl, fontsize=8.5)
    panel(ax, f"({tag})", x=-0.1 if tag in "bcef" else -0.25)
for ax in axs[:, 0]:
    ax.set_ylabel("height (mm)")
axs[0, 0].axvline(650, color=RED, lw=0.8, ls="--")
axs[0, 0].axvline(600, color=RED, lw=0.8, ls=":")
fig.tight_layout()
h_, l_ = axs[0, 0].get_legend_handles_labels()
fig.legend(h_, l_, loc="lower center", ncol=3, fontsize=7.5, bbox_to_anchor=(0.5, -0.035))
save(fig, "fig_s1_th_nodes")

# ------------------------------------------------------------------ 10. thermal: temperature chain at the hottest node
fig, ax = plt.subplots(figsize=(7.2, 2.2))
parts = [("coolant", "coolant heat-up", BLUE), ("wall_minus_water", "wall − bulk (boiling)", "#7fb3ef"),
         ("clad", "across cladding", GREY), ("gap", "across gap", ORANGE), ("fuel", "fuel centre − surface", RED)]
names = []
for j, (k, (name, _, _)) in enumerate(VARIANT.items()):
    td = S1["thermal_detail"][k]
    left = td["chain_at_peak_C"]["T_inlet"]
    for key, lab, c in parts:
        w = td["rise_at_peak_K"][key]
        ax.barh(j, w, left=left, color=c, height=0.6, label=lab if j == 0 else None, edgecolor="white", lw=0.6)
        if w > 30:
            ax.text(left + w / 2, j, f"{w:.0f}", ha="center", va="center", fontsize=7, color="white" if c in (BLUE, RED, GREY) else INK)
        left += w
    ax.text(left + 6, j, f"{left:.0f} °C (z = {td['z_peak_mm']:.0f} mm)", va="center", fontsize=7.5)
    names.append(name)
ax.set_yticks(range(3))
ax.set_yticklabels(names, fontsize=8)
ax.invert_yaxis()
ax.set_xlim(100, 720)
ax.set_xlabel("temperature (°C), inlet 100 °C at left")
ax.legend(ncol=5, loc="upper center", bbox_to_anchor=(0.45, -0.32), fontsize=7.2)
fig.tight_layout()
save(fig, "fig_s1_th_chain")

# ------------------------------------------------------------------ 11. thermal: pressure-drop components and flow
fig, axs = plt.subplots(1, 3, figsize=(7.2, 2.6))
ax = axs[0]
comp = [("gravity", "gravity", GREY), ("friction", "friction", BLUE), ("acceleration", "acceleration", ORANGE)]
for j, k in enumerate(VARIANT):
    d = S1["thermal_detail"][k]["dp_Pa"]
    left = 0
    for key, lab, c in comp:
        ax.barh(j, d[key] / 1e3, left=left, color=c, height=0.6, label=lab if j == 0 else None)
        left += d[key] / 1e3
ax.set_yticks(range(3))
ax.set_yticklabels(["0.40 m", "0.35 m", "0.35 m corr."], fontsize=8)
ax.invert_yaxis()
ax.set_xlabel("channel pressure drop (kPa)")
ax.legend(fontsize=7, loc="upper center", bbox_to_anchor=(0.5, -0.3), ncol=3, handlelength=1.0, columnspacing=0.6)
panel(ax, "(a)", x=-0.3)
ax = axs[1]
for k, (name, c, ls) in VARIANT.items():
    n = NODES[k]
    ax.plot(n["Re_liquid"], n["z_m"] * 1e3, color=c, ls=ls, label=name)
ax.axvline(1e4, color=RED, lw=0.8, ls="--")
ax.text(1e4 * 0.97, 15, "Dittus–Boelter\nvalidity (Re > 10$^4$)", ha="right", fontsize=6.5, color=INK2)
ax.set_xlabel("liquid Reynolds number")
ax.set_ylabel("height (mm)")
panel(ax, "(b)", x=-0.3)
ax = axs[2]
for k, (name, c, ls) in VARIANT.items():
    n = NODES[k]
    ax.plot(n["T_water_C"], n["z_m"] * 1e3, color=c, ls=ls, label=name)
ax.set_xlabel("bulk water temperature (°C)")
panel(ax, "(c)", x=-0.2)
axs[2].legend(fontsize=6.5, loc="upper left")
fig.tight_layout()
save(fig, "fig_s1_th_flow")

# ------------------------------------------------------------------ 12. power scans: peak fuel temperature and CHF ratio
PS = S1["power_scan"]
cases = sorted({r["case"] for r in PS["L040"]}, key=lambda s: [r["case"] for r in PS["L040"]].index(s))
fig, axs = plt.subplots(2, 3, figsize=(7.2, 5.2), sharex=True)
for col, (k, (name, _, _)) in enumerate(VARIANT.items()):
    for j, cname in enumerate(cases):
        rr = sorted([r for r in PS[k] if r["case"] == cname], key=lambda r: r["power_MW"])
        P = [r["power_MW"] for r in rr]
        c, m, ls = CASE_STYLE[j]
        axs[0, col].plot(P, [r["T_fuel_centre_C"] for r in rr], color=c, marker=m, ms=3, ls=ls, lw=1.0, label=cname)
        axs[1, col].plot(P, [r["chf_derated"] for r in rr], color=c, marker=m, ms=3, ls=ls, lw=1.0)
    axs[0, col].axhline(650, color=RED, lw=0.8, ls="--")
    axs[0, col].axhline(600, color=RED, lw=0.8, ls=":")
    axs[0, col].axvline(0.2, color=INK2, lw=0.6, ls=":")
    axs[1, col].axvline(0.2, color=INK2, lw=0.6, ls=":")
    axs[1, col].axhline(1.35, color=RED, lw=0.8, ls="--")
    axs[0, col].set_title({"L040": "0.40 m", "L035": "0.35 m", "L035_endcorr": "0.35 m, corrected"}[k], fontsize=8.5)
    axs[1, col].set_xlabel("channel power (MW)")
    axs[1, col].set_yscale("log")
    axs[1, col].set_yticks([1.35, 2, 3, 5, 10, 20, 30])
    axs[1, col].set_yticklabels(["1.35", "2", "3", "5", "10", "20", "30"])
    axs[1, col].minorticks_off()
    axs[0, col].set_ylim(380, 1000)
    panel(axs[0, col], f"({'abc'[col]})", x=-0.2)
    panel(axs[1, col], f"({'def'[col]})", x=-0.2)
axs[0, 0].set_ylabel("peak fuel centre temperature (°C)")
axs[1, 0].set_ylabel("minimum CHF ratio (derated)")
h, l_ = axs[0, 0].get_legend_handles_labels()
fig.legend(h, l_, loc="lower center", ncol=3, fontsize=7.2, bbox_to_anchor=(0.5, -0.06))
fig.tight_layout()
save(fig, "fig_s1_power_scans")

# ------------------------------------------------------------------ 13. allowable channel power, all variants
AL = S1["allowable"]
fig, axs = plt.subplots(1, 2, figsize=(7.2, 2.9), sharey=True)
for ax, col, lim, tag in ((axs[0], "allowable_MW_(650C)", 650, "(a)"), (axs[1], "allowable_MW_(600C)", 600, "(b)")):
    for j, (k, (name, c, _)) in enumerate(VARIANT.items()):
        vals = [AL[k][cn][col] for cn in cases]
        ax.barh(np.arange(len(cases)) + (j - 1) * 0.27, vals, height=0.26, color=c, label=name)
    ax.axvline(0.2, color=INK2, lw=0.8, ls=":")
    ax.set_xlabel(f"allowable power, {lim} °C limit (MW)")
    panel(ax, tag, x=-0.05 if tag == "(b)" else -0.55)
axs[0].set_yticks(range(len(cases)))
axs[0].set_yticklabels(cases, fontsize=7.5)
axs[0].invert_yaxis()
fig.tight_layout()
h_, l_ = axs[0].get_legend_handles_labels()
fig.legend(h_, l_, loc="lower center", ncol=3, fontsize=7.5, bbox_to_anchor=(0.5, -0.07))
save(fig, "fig_s1_allowable")

# ------------------------------------------------------------------ 14. LOCA minus drain, and box versus hexagonal drain
fig, axs = plt.subplots(1, 2, figsize=(7.2, 2.7))
ax = axs[0]
ld = M["loca_minus_drain_pcm"]
ax.bar([r["level_pct"] for r in ld], [r["diff_pcm"] for r in ld], width=12, color=[BLUE if r["diff_pcm"] > 0 else ORANGE for r in ld],
       yerr=[r["err_pcm"] for r in ld], capsize=3)
ax.axhline(0, color=INK2, lw=0.8)
ax.set_xlabel("fraction removed (%)")
ax.set_ylabel("$\\rho_{\\mathrm{LOCA}}-\\rho_{\\mathrm{drain}}$ (pcm)")
ax.set_xticks([25, 50, 75, 100])
panel(ax, "(a)", x=-0.22)
ax = axs[1]
dh = M["drain_hex"][1:]
db = M["box_model"]["d2o_drain"]
ax.errorbar([r["level_pct"] for r in dh], [r["drho_pcm"] for r in dh], yerr=[r["drho_err_pcm"] for r in dh], color=BLUE,
            marker="o", ms=4, capsize=2, label="hexagonal prism (50,000 per batch)")
ax.errorbar([r["drained_pct"] for r in db], [r["drho_pcm"] for r in db], yerr=[r["err_pcm"] for r in db], color=ORANGE,
            marker="s", ms=4, ls="--", capsize=2, label="rectangular box (20,000 per batch)")
ax.axhline(0, color=INK2, lw=0.8)
ax.set_xlabel("D$_2$O drained (%)")
ax.set_ylabel("$\\Delta\\rho$ (pcm)")
ax.legend(fontsize=7, loc="lower left")
panel(ax, "(b)", x=-0.22)
fig.tight_layout()
save(fig, "fig_s1_loca_box")

# ------------------------------------------------------------------ 15. exploratory run of the early model (appendix)
with h5py.File(f"{RAW}/somuv4/statepoint.35.h5", "r") as f:
    tl = f["tallies"]
    by = {tl[k]["name"][()].decode(): tl[k] for k in tl if k.startswith("tally ")}
    E = tl["filters"]["filter 4"]["bins"][()]
    nrz = int(by["energy_spectrum"]["n_realizations"][()])
    sp = by["energy_spectrum"]["results"][()][:, 0, 0] / nrz
    ax_ = by["axial_profile"]["results"][()][:, :, 0] / nrz
    rd_ = by["radial_profile"]["results"][()][:, :, 0] / nrz
    m2, m3 = tl["meshes"]["mesh 2"], tl["meshes"]["mesh 3"]
    z_e = np.linspace(m2["lower_left"][()][2], m2["upper_right"][()][2], int(m2["dimension"][()][2]) + 1)
    x_e = np.linspace(m3["lower_left"][()][0], m3["upper_right"][()][0], int(m3["dimension"][()][0]) + 1)
fig, axs = plt.subplots(1, 3, figsize=(7.2, 2.6), gridspec_kw=dict(width_ratios=[1.4, 1, 1]))
ax = axs[0]
leth = sp / np.log(E[1:] / E[:-1])
ax.step(E[:-1], leth / leth.max(), where="post", color=BLUE, lw=1.1)
ex = S1["exploratory"]
ax.axvspan(E[0], ex["thermal_cutoff_eV"], color=BLUE, alpha=0.07)
ax.axvspan(ex["fast_cutoff_eV"], E[-1], color=ORANGE, alpha=0.08)
ax.text(0.03, 0.55, f"thermal\n{100 * ex['flux_fraction_thermal']:.0f}%", fontsize=7, transform=ax.transAxes)
ax.text(0.42, 0.3, f"epithermal {100 * ex['flux_fraction_epithermal']:.0f}%", fontsize=7, transform=ax.transAxes)
ax.text(0.8, 0.55, f"fast\n{100 * ex['flux_fraction_fast']:.0f}%", fontsize=7, transform=ax.transAxes)
ax.set_xscale("log")
ax.set_xlabel("neutron energy (eV)")
ax.set_ylabel("flux per unit lethargy / max.")
panel(ax, "(a)", x=-0.16)
ax = axs[1]
zc = 0.5 * (z_e[1:] + z_e[:-1])
for i, (lab, c) in enumerate((("kappa-fission", ORANGE), ("flux", BLUE))):
    v = ax_[:, i]
    ax.plot(v / v[v > 0].mean(), zc, color=c, label=lab)
ax.set_xlabel("axial profile / mean")
ax.set_ylabel("z (cm)")
ax.legend(fontsize=7, loc="center left")
panel(ax, "(b)", x=-0.3)
ax = axs[2]
xc = 0.5 * (x_e[1:] + x_e[:-1])
for i, (lab, c) in enumerate((("kappa-fission", ORANGE), ("flux", BLUE))):
    v = rd_[:, i]
    ax.plot(xc, v / v[v > 0].mean(), color=c, marker="o" if i == 0 else None, ms=2.5)
ax.set_xlabel("x (cm)")
ax.set_ylabel("profile / mean")
panel(ax, "(c)", x=-0.3)
fig.tight_layout()
save(fig, "fig_s1_exploratory")

# ------------------------------------------------------------------ 16. run inventory: every retained statepoint
from datetime import datetime  # noqa: E402

runs = S1["run_inventory"]["runs"]
fig, ax = plt.subplots(figsize=(7.2, 2.7))
grp = {"development": ("earlier design versions", GREY, "o"), "somuv4": ("final design (hex and box)", BLUE, "s"),
       "rbmkagain": ("RBMK-type cell", ORANGE, "^")}
for g_, (lab, c, m) in grp.items():
    rr = [r for r in runs if r["group"] == g_]
    t = [datetime.strptime(r["date"], "%Y-%m-%d %H:%M:%S") for r in rr]
    ax.scatter(t, [r["runtime_s"] / 60 for r in rr], s=[8 + r["active_histories"] / 1.2e5 for r in rr], color=c, marker=m,
               alpha=0.75, label=lab, edgecolor="white", lw=0.4)
ax.set_yscale("log")
ax.set_ylabel("wall-clock time (min)")
ax.set_xlabel("date of run (2026)")
import matplotlib.dates as mdates  # noqa: E402
ax.set_xticks([datetime(2026, 9, d) for d in (11, 15, 19, 23, 27)] + [datetime(2026, 10, d) for d in (1, 5)])
ax.xaxis.set_major_formatter(mdates.DateFormatter("%d %b"))
ax.legend(fontsize=7.5, loc="upper left")
ax.text(0.99, 0.04, "marker area ∝ active histories", transform=ax.transAxes, ha="right", fontsize=7, color=INK2)
fig.tight_layout()
save(fig, "fig_s1_runs")

# ------------------------------------------------------------------ 17. graphical abstract
fig = plt.figure(figsize=(7.2, 2.6))
gs = fig.add_gridspec(1, 3, width_ratios=[0.8, 1, 1], wspace=0.55)
ax = fig.add_subplot(gs[0])
section(ax, "final", "xy", "18-rod channel in graphite\nwith D$_2$O annulus", scale=False)
ax = fig.add_subplot(gs[1])
for key, lab, c, m in (("drain_hex", "D$_2$O drained", BLUE, "o"), ("loca_hex", "D$_2$O + coolant (LOCA)", ORANGE, "s")):
    s_ = M[key]
    ax.errorbar([r["level_pct"] for r in s_], [r["k"] for r in s_], yerr=[r["sd"] for r in s_], color=c, marker=m, ms=4, label=lab, capsize=2)
ax.axhline(1, color=INK2, lw=0.8, ls=":")
ax.set_xlabel("fraction removed (%)")
ax.set_ylabel("$k_\\infty$")
ax.legend(fontsize=6.5, loc="upper center", bbox_to_anchor=(0.5, -0.25), ncol=1)
ax.set_title("loss of D$_2$O shuts the lattice down", fontsize=8.5)
ax = fig.add_subplot(gs[2])
for j, (k, (name, c, _)) in enumerate(VARIANT.items()):
    vals = [AL[k][cn]["allowable_MW_(650C)"] for cn in cases]
    ax.plot(vals, np.arange(len(cases)) + (j - 1) * 0.18, ls="none", marker="o", color=c, ms=4.5, label=name)
ax.axvline(0.2, color=INK2, lw=0.8, ls=":")
ax.set_yticks(range(len(cases)))
ax.set_yticklabels(["base", "gap 10000", "gap 5000", "hot ×1.2", "cosine", "cosine+hot"], fontsize=7)
ax.invert_yaxis()
ax.set_xlabel("allowable power at 650 °C (MW)")
ax.set_title("thermal margin of one channel", fontsize=8.5)
ax.legend(fontsize=6.3, loc="upper center", bbox_to_anchor=(0.45, -0.25), ncol=1)
save(fig, "fig_s1_graphical_abstract")

# ------------------------------------------------------------------ author diagrams from the project draft
DRAFT = os.environ.get("DRAFT_MEDIA")
if DRAFT and os.path.isdir(DRAFT):
    for src, dst in (("7b6687ec64a65e4be6854b8361498a8bd1eed92a.png", "author_methodology.png"),
                     ("e07a065f1ab02dc6cf06140dddbfd62861d1b486.png", "author_workflow.png")):
        shutil.copy(f"{DRAFT}/{src}", f"{FIG}/{dst}")
print("figures written to", FIG, len(glob.glob(f"{FIG}/*.pdf")), "pdf")
