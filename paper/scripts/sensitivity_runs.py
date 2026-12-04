"""
NOT EXECUTED - prepared sensitivity runs (future work (iii) in the paper). No results from this
script appear in the manuscript. Kept so the cases can be run later.

Re-uses the EXACT model definition of somuv4/drain_runs.py (hexagonal-prism reflective
boundary, ENDF/B-VII.1, same DAGMC file, same nominal materials) and perturbs one thing
at a time, so every case is directly comparable with the retained 0 % baseline
(somuv4/d2o_drain_000/statepoint.60.h5, k = 1.05892 +/- 0.00053).

Cases
  void_020, void_050, void_100   coolant as homogeneous saturated water/steam mixture at 10 MPa
                                 (same definition as somuv4/sweep_all.py) but on the hex model
  zr65                           clad + pressure tubes at 6.5 g/cm3 (solid Zr) instead of 4.0
  gr170                          bulk graphite at 1.70 g/cm3 (typical nuclear grade) instead of 2.0
  zr65_gr170                     both corrections together ("realistic densities")
  zr65_gr170_void100             realistic densities + 100 % void
  d2o_343K                       D2O at 343 K (70 C, CANDU-like moderator temperature),
                                 density 1.1 x rho_H2O(343 K)/rho_H2O(294 K)

Usage:  python sensitivity_runs.py [case ...]       (no args = all, in priority order)
Writes: ../runs/<case>/statepoint.60.h5 and ../runs/sensitivity_results.csv (appended per case)
"""
import csv
import os
import sys
from math import sqrt

import openmc

HERE = os.path.dirname(os.path.abspath(__file__))
RUNS = os.path.join(HERE, "..", "runs")
H5M = os.path.join(os.environ.get("DATA_ROOT", "/root"), "somuv4", "somuv4.h5m")
BATCHES, INACTIVE, PARTICLES = 60, 15, 30000

# Saturated water at 10 MPa: values read from the retained model.xml files written by
# drain_runs.py / sweep_all.py (CoolProp): liquid 0.6884 g/cm3, steam 0.05546 g/cm3, Tsat 584.147 K
RHO_F, RHO_G, T_SAT = 0.68841, 0.055463, 584.147146966515
# Light-water densities (IAPWS-IF97, 0.1 MPa) used only to scale D2O density with temperature
RHO_H2O_294, RHO_H2O_343 = 0.99797, 0.97776

NOMINAL = dict(fuel_rho=19.05, zr_rho=4.0, gr_rho=2.0, carrier_rho=2.0, d2o_rho=1.1, d2o_T=294,
               alpha=0.0, fuel_T=900, clad_T=600, gr_T=700, he_T=900)

CASES = {
    "void_100": dict(alpha=1.0),
    "void_020": dict(alpha=0.2),
    "zr65_gr170": dict(zr_rho=6.5, gr_rho=1.70),
    "zr65": dict(zr_rho=6.5),
    "gr170": dict(gr_rho=1.70),
    "d2o_343K": dict(d2o_T=343, d2o_rho=1.1 * RHO_H2O_343 / RHO_H2O_294),
    "zr65_gr170_void100": dict(zr_rho=6.5, gr_rho=1.70, alpha=1.0),
    "void_050": dict(alpha=0.5),
}


def build(p):
    he = openmc.Material(name="air")
    he.set_density("g/cm3", 0.00016); he.add_nuclide("He4", 1.0); he.temperature = p["he_T"]
    carrier = openmc.Material(name="carrier")
    carrier.set_density("g/cm3", p["carrier_rho"]); carrier.add_element("C", 1.0)
    carrier.add_s_alpha_beta("c_Graphite"); carrier.temperature = p["gr_T"]
    clad = openmc.Material(name="clad")
    clad.set_density("g/cm3", p["zr_rho"]); clad.add_element("Zr", 1); clad.temperature = p["clad_T"]
    d2o = openmc.Material(name="d20")
    d2o.set_density("g/cm3", p["d2o_rho"]); d2o.add_nuclide("H2", 2.0); d2o.add_nuclide("O16", 1.0)
    d2o.add_s_alpha_beta("c_D_in_D2O"); d2o.temperature = p["d2o_T"]
    fuel = openmc.Material(name="fuel")
    fuel.set_density("g/cm3", p["fuel_rho"]); fuel.add_nuclide("U235", 0.0073); fuel.add_nuclide("U238", 0.9927)
    fuel.temperature = p["fuel_T"]
    gr = openmc.Material(name="graphite")
    gr.set_density("g/cm3", p["gr_rho"]); gr.add_element("C", 1.0); gr.add_s_alpha_beta("c_Graphite")
    gr.temperature = p["gr_T"]
    h2o = openmc.Material(name="h20")
    h2o.set_density("g/cm3", p["alpha"] * RHO_G + (1.0 - p["alpha"]) * RHO_F)
    h2o.add_nuclide("H1", 2.0); h2o.add_nuclide("O16", 1.0); h2o.add_s_alpha_beta("c_H_in_H2O")
    h2o.temperature = T_SAT
    pt = openmc.Material(name="pressure")
    pt.set_density("g/cm3", p["zr_rho"]); pt.add_element("Zr", 1); pt.temperature = p["clad_T"]
    mats = openmc.Materials([he, carrier, clad, d2o, fuel, gr, h2o, pt])

    dag = openmc.DAGMCUniverse(H5M, auto_geom_ids=True)
    ll, ur = dag.bounding_box
    c = 0.5 * (ll + ur)
    dx, dy = ur[0] - ll[0], ur[1] - ll[1]
    prism = openmc.model.HexagonalPrism(edge_length=min(dx, dy) / sqrt(3.0),
                                        orientation="y" if dx < dy else "x",
                                        origin=(c[0], c[1]), boundary_type="reflective")
    zlo = openmc.ZPlane(z0=ll[2], boundary_type="reflective")
    zhi = openmc.ZPlane(z0=ur[2], boundary_type="reflective")
    geom = openmc.Geometry([openmc.Cell(cell_id=99999, fill=dag, region=-prism & +zlo & -zhi)])

    s = openmc.Settings()
    s.run_mode = "eigenvalue"; s.batches = BATCHES; s.inactive = INACTIVE; s.particles = PARTICLES
    s.temperature = {"method": "interpolation"}
    s.source = openmc.IndependentSource(space=openmc.stats.Point(c), angle=openmc.stats.Isotropic(),
                                        energy=openmc.stats.Discrete([2.0e6], [1.0]))
    em = openmc.RegularMesh(); em.dimension = (8, 8, 8); em.lower_left = ll; em.upper_right = ur
    s.entropy_mesh = em
    return openmc.model.Model(geometry=geom, materials=mats, settings=s)


def main():
    names = sys.argv[1:] or list(CASES)
    os.makedirs(RUNS, exist_ok=True)
    out = os.path.join(RUNS, "sensitivity_results.csv")
    new = not os.path.exists(out)
    for name in names:
        p = dict(NOMINAL, **CASES[name])
        folder = os.path.join(RUNS, name)
        os.makedirs(folder, exist_ok=True)
        print(f"--- {name}: {CASES[name]}", flush=True)
        sp_path = build(p).run(cwd=folder)
        with openmc.StatePoint(sp_path) as sp:
            k, sd = sp.keff.nominal_value, sp.keff.std_dev
        print(f"{name}: k = {k:.5f} +/- {sd:.5f}", flush=True)
        with open(out, "a", newline="") as f:
            w = csv.writer(f)
            if new:
                w.writerow(["case", "k_inf", "k_std", "batches", "inactive", "particles", "params"]); new = False
            w.writerow([name, k, sd, BATCHES, INACTIVE, PARTICLES, CASES[name]])


if __name__ == "__main__":
    if os.environ.get("SMOKE"):
        BATCHES, INACTIVE, PARTICLES = 4, 2, 500
        RUNS = os.path.join(RUNS, "_smoke")
    main()
