"""Verification of the channel model against closed-form solutions, and reproduction of the sensitivity scan."""
import csv
import os
import subprocess
import sys

from helpers import REPO, load

TORNADO = REPO / "thermal_hydraulics" / "src" / "tornado.py"
TDIR = REPO / "data" / "derived" / "thermal_tornado"


def test_closed_form_agreement():
    """Uniform power, all-liquid channel: every computed quantity matches its closed form."""
    v = load(REPO / "paper" / "extracted_metrics.json")["season1"]["th_verification"]
    assert v["all_liquid"]
    assert abs(v["mdot_rel_diff"]) < 1e-12
    e = v["max_abs_err"]
    assert e["h"] < 1e-9 and e["clad"] < 1e-9 and e["gap"] < 1e-9 and e["fuel"] < 1e-9
    # bulk and centre temperatures use the local (slightly lower) pressure in the model: allow 0.01 K
    assert e["T_bulk"] < 0.01 and e["T_centre"] < 0.01 and e["h_conv_rel"] < 1e-4
    assert abs(v["dp_gravity_rel_diff"]) < 1e-4 and abs(v["dp_friction_rel_diff"]) < 1e-4


def test_tornado_reproduces(tmp_path):
    """Two settings of the committed sensitivity scan are reproduced at 0.2 MW."""
    r = subprocess.run([sys.executable, str(TORNADO), "--config", str(REPO / "data/derived/thermal_L035_endcorr/config.yaml"),
                        "--out", str(tmp_path), "--only", "base,gap_low", "--powers", "0.2", "--workers", "2"],
                       capture_output=True, text=True, env={**os.environ})
    assert r.returncode == 0, r.stderr[-2000:]
    new = {row["setting"]: row for row in csv.DictReader(open(tmp_path / "tornado.csv"))}
    old = {row["setting"]: row for row in csv.DictReader(open(TDIR / "tornado.csv"))}
    for s in ("base", "gap_low"):
        for k in ("T_fuel_0p2_C", "T_clad_inner_0p2_C", "chf_derated_0p2", "G_0p2_kg_m2s"):
            assert abs(float(new[s][k]) / float(old[s][k]) - 1) < 1e-6, (s, k)


def test_tornado_base_matches_power_scan():
    """The base setting of the sensitivity scan equals the committed power scan of the same configuration."""
    t = {row["setting"]: row for row in csv.DictReader(open(TDIR / "tornado.csv"))}
    a = {row["case"]: row for row in csv.DictReader(open(REPO / "data/derived/thermal_L035_endcorr/allowable_power.csv"))}
    base = next(v for k, v in a.items() if k.startswith("base"))
    assert abs(float(t["base"]["P_fuel_650C"]) - float(base["P_fuel_650C"])) < 0.0015
