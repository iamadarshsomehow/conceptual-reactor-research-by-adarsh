"""Thermal (0.0253 eV, 294 K) cross-sections of U-235 and U-238 from the ENDF/B-VII.1 HDF5 library used by the
OpenMC runs. Reads nuclear data only; no transport calculation.

Writes data/derived/nuclear_data/u_thermal_xs.json, which extract_metrics.py uses for the one-group estimate of
the effect of the model's 0.73 at.% U-235 against natural uranium (CI has no cross-section library, so the
values are committed).

    OPENMC_DATA_DIR=/root/openmc_data/endfb-vii.1-hdf5 python paper/scripts/thermal_xs.py
"""
import json
import os

import openmc.data

LIB = os.environ.get("OPENMC_DATA_DIR", "/root/openmc_data/endfb-vii.1-hdf5")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data", "derived", "nuclear_data")
E_TH = 0.0253  # eV, 2200 m/s

out = dict(library="ENDF/B-VII.1 (OpenMC HDF5)", energy_eV=E_TH, temperature="294K", nuclides={})
for nuc in ("U235", "U238"):
    d = openmc.data.IncidentNeutron.from_hdf5(f"{LIB}/neutron/{nuc}.h5")
    xs = {mt: float(d[mt].xs["294K"](E_TH)) for mt in (2, 18, 102) if mt in d}
    out["nuclides"][nuc] = dict(elastic_b=xs.get(2), fission_b=xs.get(18, 0.0), capture_b=xs[102],
                                absorption_b=xs.get(18, 0.0) + xs[102])
os.makedirs(OUT, exist_ok=True)
with open(f"{OUT}/u_thermal_xs.json", "w") as f:
    json.dump(out, f, indent=1)
print(json.dumps(out, indent=1))
