"""
Additional figures for main_v2_draft.tex (new filenames only; v1 figures are not touched).
Reads extracted_metrics.json (key "v2") only.
Run with: /root/nuclear-env/bin/python make_figures_v2.py
"""
import json
import os
import shutil

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from types import SimpleNamespace  # noqa: E402

PAPER = os.environ.get("PAPER_DIR", os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FIG = f"{PAPER}/figures"
plt.rcParams.update({
    "font.size": 10, "axes.labelsize": 10, "axes.titlesize": 10, "legend.fontsize": 8.5, "xtick.labelsize": 9,
    "ytick.labelsize": 9, "font.family": "serif", "mathtext.fontset": "cm", "axes.edgecolor": "#555555",
    "axes.grid": True, "grid.color": "#e3e3e3", "grid.linewidth": 0.6, "axes.axisbelow": True,
    "legend.frameon": False, "savefig.bbox": "tight", "savefig.pad_inches": 0.03,
    "axes.spines.top": False, "axes.spines.right": False})


def _save(fig, name):
    fig.savefig(f"{FIG}/{name}.pdf")
    fig.savefig(f"{FIG}/{name}.png", dpi=300)
    plt.close(fig)


def _panel(ax, s):
    ax.text(-0.13, 1.04, s, transform=ax.transAxes, fontweight="bold", fontsize=11, va="bottom")


base = SimpleNamespace(C1="#257de0", GREY="#8a8a8a", INK2="#555555", save=_save, panel=_panel)
M = json.load(open(f"{PAPER}/extracted_metrics.json"))
V = M["v2"]

# ---- radial flux and power maps (box-model baseline mesh tally, summed over height)
r = V["radial_map"]
ext = (r["lower_left"][0], r["upper_right"][0], r["lower_left"][1], r["upper_right"][1])
fig, axs = plt.subplots(1, 2, figsize=(8.4, 4.0))
fl = np.array(r["flux_xy"])
pw = np.ma.masked_less_equal(np.array(r["power_xy"]), 0)
im0 = axs[0].imshow(fl, origin="lower", extent=ext, cmap="Blues", vmin=fl[fl > 0].min(), vmax=1)
fig.colorbar(im0, ax=axs[0], fraction=0.046, pad=0.03, label="Total flux / maximum")
im1 = axs[1].imshow(pw, origin="lower", extent=ext, cmap="Oranges")
fig.colorbar(im1, ax=axs[1], fraction=0.046, pad=0.03, label="Power per mesh cell / mean (fuel-bearing cells)")
for ax, t, lab in ((axs[0], "Neutron flux (all energies)", "(a)"), (axs[1], "Fission power (kappa-fission)", "(b)")):
    th = np.linspace(0, 2 * np.pi, 7) + np.pi / 6
    R = 14.65
    ax.plot(R * np.cos(th), R * np.sin(th), color=base.INK2, lw=0.8)
    for rr in (3.409, 7.70, 9.0):
        c = plt.Circle((0, 0), rr, fill=False, color=base.INK2, lw=0.6, ls=":")
        ax.add_patch(c)
    ax.set_xlabel("x (cm)")
    ax.set_ylabel("y (cm)")
    ax.set_title(t, loc="left")
    ax.grid(False)
    base.panel(ax, lab)
axs[1].set_xlim(-6, 6)
axs[1].set_ylim(-6, 6)
fig.tight_layout(w_pad=2.5)
base.save(fig, "fig_v2_radial_map")

# ---- generation-wise k for the hexagonal baseline
kg = V["k_generation"]
k = np.array(kg["values"])
n_in = M["baseline_hex"]["inactive"]
fig, ax = plt.subplots(figsize=(6.2, 3.2))
ax.plot(np.arange(1, len(k) + 1), k, color=base.GREY, marker="o", ms=3, lw=0.8, label="Single-generation $k$")
xa = np.arange(n_in + 1, len(k) + 1)
rm = np.array(kg["running_mean"])
ax.plot(xa, rm, color=base.C1, lw=1.8, label="Running mean of active generations")
kc, sd = M["baseline_hex"]["k"], M["baseline_hex"]["sd"]
ax.axhspan(kc - sd, kc + sd, color=base.C1, alpha=0.15, lw=0, label=r"Combined estimate $\pm1\sigma$")
ax.axvline(n_in + 0.5, color=base.GREY, ls="--", lw=1)
ax.set_xlabel("Batch")
ax.set_ylabel(r"$k_\infty$")
ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=3, fontsize=8)
base.save(fig, "fig_v2_kgen")

# ---- plant schematic from the authors' draft (illustrative)
# figures/plant_schematic.png is the authors' plant schematic (from their Word draft); copied once, kept in figures/
if not os.path.exists(f"{FIG}/plant_schematic.png"):
    print("note: figures/plant_schematic.png missing (author-supplied image)")
print("v2 figures written")
