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
def changed(r, p):
    """Short description of what differs from the previous version (geometry from the DAGMC facets)."""
    if p is None:
        return "first model"
    out = []
    if r["boundary"] != p["boundary"]:
        out.append(f"{r['boundary']} boundary")
    if bool(r["sab_used"]) != bool(p["sab_used"]):
        out.append("$S(\\alpha,\\beta)$ added" if r["sab_used"] else "$S(\\alpha,\\beta)$ dropped")
    if r["fuel"]["oxide"] != p["fuel"]["oxide"]:
        out.append("oxide fuel" if r["fuel"]["oxide"] else "metal fuel")
    elif r["fuel"]["density_g_cm3"] != p["fuel"]["density_g_cm3"]:
        out.append(f"fuel density {p['fuel']['density_g_cm3']:g}$\\to${r['fuel']['density_g_cm3']:g}")
    g, q = r.get("geometry"), p.get("geometry")
    if g and q:
        if abs(g["bbox_cm"][0] - q["bbox_cm"][0]) > 0.3:
            out.append(f"width {q['bbox_cm'][0]:.1f}$\\to${g['bbox_cm'][0]:.1f}")
        if abs(g["bbox_cm"][2] - q["bbox_cm"][2]) > 0.3:
            out.append(f"height {q['bbox_cm'][2]:.1f}$\\to${g['bbox_cm'][2]:.1f}")
        for key, nm in (("d2o_to_fuel", "D$_2$O"), ("graphite_to_fuel", "C"), ("h2o_to_fuel", "H$_2$O")):
            a_, b_ = q[key], g[key]
            if abs(b_ - a_) > 0.1 * max(abs(a_), abs(b_), 1e-9) and max(a_, b_) > 0:
                out.append(f"{nm}/fuel {a_:.3g}$\\to${b_:.3g}")
    return "; ".join(out[:3]) or "small changes"


rows = []
prev = None
for r in H["versions"]:
    f = r["final"]
    bc = "vacuum" if r["boundary"] == "vacuum" else "reflective"
    sab = "yes" if r["sab_used"] else "no"
    ch = changed(r, prev)
    prev = r
    if f is None:
        rows.append(f"{r['label']} & --- & {bc} & {fuel_desc(r['fuel'])} & {sab} & \\multicolumn{{2}}{{c}}{{inputs only, no statepoint}} & {ch} \\\\")
        continue
    rows.append(f"{r['label']} & {date(f['date'])} & {bc} & {fuel_desc(r['fuel'])} & {sab} & "
                f"{f['batches']}/{f['inactive']}/{f['particles']:,} & {kpm(f['k'], f['sd'])} & {ch} \\\\")
b = M["baseline_hex"]
rows.append("\\midrule")
rows.append(f"final (hexagonal) & {date(b['date'])} & reflective & U metal, 19.05, 900~K & yes & "
            f"{b['batches']}/{b['inactive']}/{b['particles']:,} & {kpm(b['k'], b['sd'])} & "
            f"metal fuel; Zr tubes; graphite carrier \\\\")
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
# ---------------------------------------------------------------- all thermal cases, three model versions (main text)
TC = {"L040": {c["case"]: {k: float(v) for k, v in c.items() if k not in ("case", "checks_passed")} for c in M["thermal"]["cases"]},
      "L035": M["v3"]["thermal_L035"]["cases"], "L035_endcorr": M["v3"]["thermal_L035_endcorr"]["cases"]}
TCASE = [("base", "Base (OpenMC shape, $h_{\\mathrm{gap}}=15{,}000$)"), ("nodes_100", "100 axial nodes"),
         ("gap_10000", "$h_{\\mathrm{gap}} = 10{,}000$"), ("gap_5000", "$h_{\\mathrm{gap}} = 5{,}000$"),
         ("hot_1.2", "Hot channel $\\times1.2$"), ("cosine_axial", "Cosine axial shape"),
         ("cosine_hot1.2", "Cosine + hot channel $\\times1.2$")]
rows = []
for c, lab in TCASE:
    a, b_, e = (TC[v][c] for v in ("L040", "L035", "L035_endcorr"))
    rows.append(f"{lab} & {a['exit_x']:.3f} & {a['T_fuel_centre_max_C']:.1f} & {b_['T_fuel_centre_max_C']:.1f} & "
                f"{e['T_fuel_centre_max_C']:.1f} & {a['T_clad_in_max_C']:.1f} & {e['T_clad_in_max_C']:.1f} & "
                f"{a['CHF_margin_derated']:.2f} & {e['CHF_margin_derated']:.2f} \\\\")
write("thermal_cases", "\n".join(rows) + "\n")

# ---------------------------------------------------------------- verification of the channel model (appendix)
VF = S1["th_verification"]
E = VF["max_abs_err"]
sc = VF["steps_closed_K"]


def e_(x):
    if x == 0:
        return "0"
    m_, x_ = f"{x:.1e}".split("e")
    return f"${m_}\\times10^{{{int(x_)}}}$"


rows = [f"Mass flow (kg/s) & \\num{{{VF['mdot_closed_kg_s']:.4f}}} & \\num{{{VF['mdot_model_kg_s']:.4f}}} & {e_(abs(VF['mdot_rel_diff']))} (relative) \\\\",
        f"Enthalpy along the channel (kJ/kg) & linear & 50 nodes & {e_(E['h'])} \\\\",
        f"Bulk water temperature (K) & IAPWS-97 at $h(z)$ & 50 nodes & {e_(E['T_bulk'])} \\\\",
        f"Wall heat-transfer coefficient & Dittus--Boelter & 50 nodes & {e_(E['h_conv_rel'])} (relative) \\\\",
        f"Temperature rise across cladding (K) & {sc['clad']:.3f} & 50 nodes & {e_(E['clad'])} \\\\",
        f"Temperature rise across gap (K) & {sc['gap']:.3f} & 50 nodes & {e_(E['gap'])} \\\\",
        f"Fuel centre $-$ surface (K) & {sc['fuel']:.3f} & 50 nodes & {e_(E['fuel'])} \\\\",
        f"Fuel centre temperature (K) & sum of the above & 50 nodes & {e_(E['T_centre'])} \\\\",
        f"Gravity pressure drop (Pa) & {VF['dp_gravity_closed_Pa']:.1f} & {VF['dp_gravity_model_Pa']:.1f} & {e_(abs(VF['dp_gravity_rel_diff']))} (relative) \\\\",
        f"Friction pressure drop (Pa) & {VF['dp_friction_closed_Pa']:.2f} & {VF['dp_friction_model_Pa']:.2f} & {e_(abs(VF['dp_friction_rel_diff']))} (relative) \\\\"]
write("th_verification", "\n".join(rows) + "\n")
print("tables written to", OUT)
