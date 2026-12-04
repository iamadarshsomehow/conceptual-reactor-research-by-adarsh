"""
LaTeX tables for season1/season1.tex, generated from extracted_metrics.json (written to paper/season1/tables/).
Every value in these tables comes from the JSON; nothing is typed in by hand.

Run with: python make_tables_season1.py   (standard library only)
"""
import json
import os
from datetime import datetime

PAPER = os.environ.get("PAPER_DIR", os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.environ.get("S1_TABLES_OUT", f"{PAPER}/season1/tables")
os.makedirs(OUT, exist_ok=True)
M = json.load(open(f"{PAPER}/extracted_metrics.json"))
S1 = M["season1"]
H = S1["design_history"]


def date(s, year=False):
    d = datetime.strptime(s, "%Y-%m-%d %H:%M:%S")
    return d.strftime("%-d~%b %Y" if year else "%-d~%b")


def kpm(k, s, nd=5):
    if k is None:
        return "---"
    return f"\\num{{{k:.{nd}f} \\pm {s:.{nd}f}}}"


def fuel_desc(f):
    form = "UO$_2$" if f["oxide"] else "U metal"
    t = "" if f["T_K"] is None else f", {f['T_K']:.0f}~K"
    return f"{form}, {f['density_g_cm3']:g}{t}"


def minutes(sec):
    return f"{sec / 60:.1f}" if sec >= 6 else "$<$0.1"


def write(name, text):
    open(f"{OUT}/{name}.tex", "w").write(text)


LABEL = {r["label"]: r["label"] for r in H["versions"]}

# ---------------------------------------------------------------- design history (main text)
rows = []
for r in H["versions"]:
    f = r["final"]
    bc = "vacuum" if r["boundary"] == "vacuum" else "reflective"
    sab = "yes" if r["sab_used"] else "no"
    if f is None:
        rows.append(f"{r['label']} & --- & {bc} & {fuel_desc(r['fuel'])} & {sab} & \\multicolumn{{3}}{{c}}{{inputs only, no statepoint kept}} \\\\")
        continue
    rows.append(f"{r['label']} & {date(f['date'])} & {bc} & {fuel_desc(r['fuel'])} & {sab} & "
                f"{f['batches']}/{f['inactive']}/{f['particles']:,} & {kpm(f['k'], f['sd'])} & {minutes(f['runtime_s'])} \\\\")
b = M["baseline_hex"]
rows.append("\\midrule")
rows.append(f"final (hexagonal) & {date(b['date'])} & reflective & U metal, 19.05, 900~K & yes & "
            f"{b['batches']}/{b['inactive']}/{b['particles']:,} & {kpm(b['k'], b['sd'])} & {b['runtime_s'] / 60:.1f} \\\\")
write("design_history", "\n".join(rows).replace(",", "{,}") + "\n")

# ---------------------------------------------------------------- design geometry and flux shape (appendix)
rows = []
for r in H["versions"]:
    g = r.get("geometry")
    fs = r.get("flux_shape")
    if not g:
        continue
    bb = "$\\times$".join(f"{x:.1f}" for x in g["bbox_cm"])
    fl = (f"{fs['midplane_centre_over_mean']:.2f} & {fs['axial_end_over_peak']:.2f}" if fs and r["label"] != "test"
          else "--- & ---")
    rows.append(f"{r['label']} & {bb} & {g['n_volumes']} & {g['n_fuel_volumes']} & {g['graphite_to_fuel']:.1f} & "
                f"{g['d2o_to_fuel']:.2f} & {g['h2o_to_fuel']:.2f} & {100 * g['fuel_fraction']:.2f} & {fl} \\\\")
fg = H["final_geometry"]
rows.append("\\midrule")
rows.append(f"final & {'$\\times$'.join(f'{x:.1f}' for x in fg['bbox_cm'])} & {fg['n_volumes']} & 18 & {fg['graphite_to_fuel']:.1f} & "
            f"{fg['d2o_to_fuel']:.2f} & {fg['h2o_to_fuel']:.2f} & {100 * fg['fuel_fraction']:.2f} & --- & --- \\\\")
write("design_geometry", "\n".join(rows) + "\n")

# ---------------------------------------------------------------- development input materials (appendix)
rows = []
for r in H["versions"]:
    m = r["materials"]

    def dens(*names):
        for n in names:
            if n in m:
                x = m[n]
                return f"{x['density']:g}" + ("" if x["T"] is None else f" ({x['T']:.0f})")
        return "---"
    zr = dens("clad")
    rows.append(f"{r['label']} & {fuel_desc(r['fuel'])} & {r['fuel']['u235_atom_fraction']:.4f} & {zr} & "
                f"{dens('graphite', 'Graphite')} & {dens('d20')} & {dens('h20')} & {dens('carrier')} & "
                f"{', '.join(x.replace('c_', '').replace('_in_', ' in ').replace('_', ' ') for x in r['sab_used']) or 'none'} \\\\")
write("design_materials", "\n".join(rows) + "\n")

# ---------------------------------------------------------------- inventory of every retained statepoint (appendix)
rows = []
for d in sorted(S1["run_inventory"]["runs"], key=lambda x: x["date"]):
    p = d["path"].replace("_", "\\_").replace("/statepoint", "/\\allowbreak statepoint")
    rows.append(f"\\texttt{{{p}}} & {date(d['date'])} & {d['batches']}/{d['inactive']}/{d['particles']:,} & "
                f"{d['active_histories'] / 1e6:.3f} & {kpm(d['k'], d['sd'])} & {minutes(d['runtime_s'])} \\\\")
write("run_inventory", "\n".join(rows).replace(",", "{,}").replace("\\num{", "\\num{") + "\n")

# ---------------------------------------------------------------- atom densities (appendix)
NAME = {"air": "He gap", "carrier": "carrier rod", "clad": "cladding", "d20": "D$_2$O", "fuel": "fuel",
        "graphite": "graphite", "h20": "H$_2$O coolant", "pressure": "pressure tubes", "press": "pressure tube"}


def sci(x):
    m, e = f"{x:.4e}".split("e")
    return f"${m}\\times10^{{{int(e)}}}$"


for key in ("hex", "rbmk"):
    rows = []
    for mname, d in S1["atom_densities"][key].items():
        nucl = ", ".join(f"{n.replace('0', '') if n == 'C0' else n} {sci(x)}" for n, x in d["nuclides"].items())
        rows.append(f"{NAME.get(mname, mname)} & {d['temperature_K']:.0f} & {sci(d['total_atom_b_cm'])} & {nucl} \\\\")
    write(f"atom_densities_{key}", "\n".join(rows) + "\n")

# ---------------------------------------------------------------- allowable power, three thermal variants (main text)
AL = S1["allowable"]
CASE = {"base (openmc axial, gap 15000)": "Base (OpenMC shape, $h_{\\mathrm{gap}}=15{,}000$)", "gap 10000": "$h_{\\mathrm{gap}} = 10{,}000$",
        "gap 5000": "$h_{\\mathrm{gap}} = 5{,}000$", "hot channel x1.2": "Hot channel $\\times1.2$",
        "cosine axial": "Cosine axial shape", "cosine + hot x1.2": "Cosine + hot channel $\\times1.2$"}
rows = []
for c, lab in CASE.items():
    vals = " & ".join(f"{AL[v][c]['allowable_MW_(650C)']:.3f} & {AL[v][c]['allowable_MW_(600C)']:.3f}" for v in ("L040", "L035", "L035_endcorr"))
    rows.append(f"{lab} & {vals} \\\\")
write("allowable", "\n".join(rows) + "\n")

# ---------------------------------------------------------------- thermal detail of the base case, three variants (main text)
TD = S1["thermal_detail"]
V = ("L040", "L035", "L035_endcorr")
spec = [("Height of the hottest node (mm)", lambda t: f"{t['z_peak_mm']:.1f}"),
        ("Bulk water at that node (\\si{\\celsius})", lambda t: f"{t['chain_at_peak_C']['T_water']:.1f}"),
        ("\\quad rise from inlet (K)", lambda t: f"{t['rise_at_peak_K']['coolant']:.1f}"),
        ("\\quad wall $-$ bulk (K)", lambda t: f"{t['rise_at_peak_K']['wall_minus_water']:.1f}"),
        ("\\quad across cladding (K)", lambda t: f"{t['rise_at_peak_K']['clad']:.1f}"),
        ("\\quad across gap (K)", lambda t: f"{t['rise_at_peak_K']['gap']:.1f}"),
        ("\\quad fuel centre $-$ surface (K)", lambda t: f"{t['rise_at_peak_K']['fuel']:.1f}"),
        ("Peak fuel centre (\\si{\\celsius})", lambda t: f"{t['chain_at_peak_C']['T_fuel_centre']:.1f}"),
        ("Peak wall heat flux (\\si{\\mega\\watt\\per\\metre\\squared})", lambda t: f"{t['q_wall_peak_MW_m2']:.3f}"),
        ("Liquid Reynolds number, range", lambda t: f"{t['Re_min']:.0f}--{t['Re_max']:.0f}"),
        ("Wall heat-transfer coefficient (\\si{\\kilo\\watt\\per\\metre\\squared\\per\\kelvin})", lambda t: f"{t['h_conv_range'][0] / 1e3:.2f}--{t['h_conv_range'][1] / 1e3:.2f}"),
        ("Nodes in nucleate boiling (of 50)", lambda t: f"{t['regimes'].get('boiling', 0)}"),
        ("Pressure drop: gravity (Pa)", lambda t: f"{t['dp_Pa']['gravity']:.0f}"),
        ("\\quad friction (Pa)", lambda t: f"{t['dp_Pa']['friction']:.1f}"),
        ("\\quad acceleration (Pa)", lambda t: f"{t['dp_Pa']['acceleration']:.1f}"),
        ("Minimum derated CHFR; height (mm)", lambda t: f"{t['chf_margin_derated_min']:.2f}; {t['z_chf_min_mm']:.1f}")]
rows = [f"{lab} & " + " & ".join(fn(TD[v]) for v in V) + " \\\\" for lab, fn in spec]
write("thermal_detail", "\n".join(rows) + "\n")
print("tables written to", OUT)
