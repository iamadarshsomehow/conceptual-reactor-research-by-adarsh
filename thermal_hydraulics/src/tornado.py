"""tornado.py - which thermal-hydraulic assumption matters most?

One-at-a-time sensitivity of the channel model around a base configuration. Each assumption is set to a low and a
high value while every other input keeps its base value. For every setting the channel power is scanned
(0.05-0.50 MW in 0.025 MW steps) and the script records, at the assumed 0.2 MW, the peak fuel centreline
temperature, the peak clad inner temperature, the minimum derated CHF margin, the mass flux and the liquid
Reynolds-number range, and, from the scan, the power at which each limit is reached (linear interpolation, as in
power_scan.py).

Usage (from the repository root):
    python thermal_hydraulics/src/tornado.py --config data/derived/thermal_L035_endcorr/config.yaml \
        --out data/derived/thermal_tornado [--workers 8] [--only base,gap_low]

Writes <out>/tornado.csv (one row per setting), <out>/scan_all.csv (every run) and <out>/variants.yaml (the
settings). The individual runs go to a temporary folder and are not kept.
"""
import argparse
import concurrent.futures as cf
import copy
import csv
import json
import os
import subprocess
import sys
import tempfile

import numpy as np
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
POWERS = [round(float(p), 3) for p in np.arange(0.05, 0.501, 0.025)]
P_REF = 0.2  # MW, the assumed channel power

# name: (config section, key, low, high, label). None for low or high = that side is the base value.
VARIANTS = {
    "gap": ("geometry", "gap_conductance_W_m2K", 5000, 25000, "Gap conductance (W/m$^2$K)"),
    "k_fuel": ("materials", "fuel_conductivity_W_mK", 22.5, 37.5, "Fuel conductivity (W/m K)"),
    "k_clad": ("materials", "clad_conductivity_W_mK", 15, 25, "Clad conductivity (W/m K)"),
    "frac": ("power_shape", "fraction_to_coolant", 0.8, 1.0, "Heat share kept by the coolant"),
    "x_exit": ("operating_point", "target_exit_quality", 0.03, 0.12, "Exit quality"),
    "T_in": ("operating_point", "inlet_temp_C", 60.0, 280.0, "Inlet temperature (C)"),
    "pressure": ("operating_point", "pressure_MPa", 7.0, 12.0, "Pressure (MPa)"),
    "chf_derate": ("limits", "chf_derating_factor", 0.4, 0.7, "CHF derating factor"),
    "peaking": ("power_shape", "radial_peaking", None, 1.2, "Hot-channel factor"),
    "shape": ("power_shape", "axial_shape", None, "cosine", "Axial shape (OpenMC / cosine)"),
}


def cross(x, y, target, rising=True):
    """x where y first crosses target (linear interpolation); None if never (same rule as power_scan.py)."""
    for i in range(len(x) - 1):
        a, b = y[i], y[i + 1]
        if (rising and a <= target < b) or ((not rising) and a >= target > b):
            return x[i] + (target - a) * (x[i + 1] - x[i]) / (b - a)
    if (rising and y[0] > target) or ((not rising) and y[0] < target):
        return float(x[0])
    return None


def run_one(cfg, folder):
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, "config.yaml")
    with open(path, "w") as fh:
        yaml.safe_dump(cfg, fh, sort_keys=False)
    env = {**os.environ, "CHANNEL_NOPLOT": "1", "PYTHONPATH": HERE + os.pathsep + os.environ.get("PYTHONPATH", "")}
    r = subprocess.run([sys.executable, os.path.join(HERE, "channel.py"), path], cwd=folder, capture_output=True,
                       text=True, env=env)
    if r.returncode != 0:
        raise RuntimeError(f"channel.py failed in {folder}: {r.stderr[-400:]}")
    with open(os.path.join(folder, "summary.json")) as fh:
        s = json.load(fh)
    with open(os.path.join(folder, "channel_results.csv")) as fh:
        re_ = [float(row["Re_liquid"]) for row in csv.DictReader(fh)]
    s["Re_min"], s["Re_max"] = min(re_), max(re_)
    return s


def settings(base):
    out = {"base": ("base", None, None)}
    for name, (sec, key, lo, hi, _) in VARIANTS.items():
        for side, v in (("low", lo), ("high", hi)):
            if v is not None:
                out[f"{name}_{side}"] = (name, side, v)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    ap.add_argument("--config", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) // 2))
    ap.add_argument("--only", default="", help="comma-separated setting names (default: all)")
    ap.add_argument("--powers", default="", help="comma-separated powers in MW (default: the full scan)")
    a = ap.parse_args()
    cfg_path = os.path.abspath(a.config)
    with open(cfg_path) as fh:
        base = yaml.safe_load(fh)
    base["power_shape"]["power_map_csv"] = os.path.normpath(
        os.path.join(os.path.dirname(cfg_path), base["power_shape"]["power_map_csv"]))
    lim = base["limits"]
    powers = [float(p) for p in a.powers.split(",")] if a.powers else POWERS
    sets = settings(base)
    if a.only:
        sets = {k: v for k, v in sets.items() if k in a.only.split(",")}
    os.makedirs(a.out, exist_ok=True)

    jobs = {}
    with tempfile.TemporaryDirectory() as tmp, cf.ThreadPoolExecutor(a.workers) as ex:
        for tag, (name, side, v) in sets.items():
            for p in powers:
                c = copy.deepcopy(base)
                if name != "base":
                    sec, key = VARIANTS[name][:2]
                    c[sec][key] = v
                c["operating_point"]["channel_power_MW"] = p
                jobs[(tag, p)] = ex.submit(run_one, c, os.path.join(tmp, f"{tag}_{p}"))
        res = {k: f.result() for k, f in jobs.items()}

    scan = []
    for (tag, p), s in sorted(res.items(), key=lambda kv: (list(sets).index(kv[0][0]), kv[0][1])):
        scan.append(dict(setting=tag, power_MW=p, T_fuel_centre_C=s["T_fuel_centre_max_C"],
                         T_clad_inner_C=s["T_clad_inner_max_C"], chf_derated=s["chf_margin_derated_min"],
                         G_kg_m2s=s["G_kg_m2s"], exit_quality=s["exit_quality"], dp_total_kPa=s["dp_total_kPa"],
                         Re_min=s["Re_min"], Re_max=s["Re_max"]))
    with open(os.path.join(a.out, "scan_all.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(scan[0]))
        w.writeheader()
        w.writerows(scan)

    rows = []
    for tag, (name, side, v) in sets.items():
        d = sorted((r for r in scan if r["setting"] == tag), key=lambda r: r["power_MW"])
        x = [r["power_MW"] for r in d]
        ref = next((r for r in d if abs(r["power_MW"] - P_REF) < 1e-9), None)
        row = dict(setting=tag, parameter=name, side=side or "", value=v if v is not None else "",
                   label=VARIANTS[name][4] if name in VARIANTS else "Base")
        if ref is not None:
            row.update(T_fuel_0p2_C=ref["T_fuel_centre_C"], T_clad_inner_0p2_C=ref["T_clad_inner_C"],
                       chf_derated_0p2=ref["chf_derated"], G_0p2_kg_m2s=ref["G_kg_m2s"], Re_min_0p2=ref["Re_min"],
                       Re_max_0p2=ref["Re_max"], dp_0p2_kPa=ref["dp_total_kPa"])
        if len(x) > 1:
            row.update(P_fuel_650C=cross(x, [r["T_fuel_centre_C"] for r in d], lim["fuel_temp_limit_C"]),
                       P_fuel_600C=cross(x, [r["T_fuel_centre_C"] for r in d], lim["fuel_temp_limit_strict_C"]),
                       P_interface=cross(x, [r["T_clad_inner_C"] for r in d], lim["interface_temp_limit_C"]),
                       P_chf=cross(x, [r["chf_derated"] for r in d], lim["min_chf_margin"], rising=False))
        rows.append(row)
    keys = []
    for r in rows:
        keys += [k for k in r if k not in keys]
    with open(os.path.join(a.out, "tornado.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)
    with open(os.path.join(a.out, "variants.yaml"), "w") as fh:
        yaml.safe_dump(dict(base_config=os.path.relpath(cfg_path, os.path.abspath(a.out)), powers_MW=powers,
                            reference_power_MW=P_REF,
                            variants={k: dict(section=s_, key=k_, low=lo, high=hi, label=lb)
                                      for k, (s_, k_, lo, hi, lb) in VARIANTS.items()}), fh, sort_keys=False)
    print(f"wrote {len(rows)} settings, {len(scan)} runs to {a.out}")


if __name__ == "__main__":
    main()
