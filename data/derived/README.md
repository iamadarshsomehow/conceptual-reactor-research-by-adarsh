# Derived runs (thermal-hydraulics only)

Reruns of the one-dimensional thermal-hydraulic model (`thermal_hydraulics/src/`) made after the paper's v1.
No OpenMC calculation was rerun: every folder uses an OpenMC tally already in `../raw/`.
`MANIFEST.sha256` lists a checksum for every file.

| Folder | What changed relative to `../raw/thermal/config.yaml` | Command (from the repository root) |
|---|---|---|
| `thermal_L035/` | `heated_length_m` 0.40 → 0.35 m (the fuel length in the CAD/DAGMC model) | `python thermal_hydraulics/src/run_cases.py --config data/derived/thermal_L035/config.yaml --out data/derived/thermal_L035` and the same with `power_scan.py` |
| `thermal_L035_endcorr/` | as above, plus the end-layer correction (`mesh_z_range_cm`, `fuel_z_range_cm`) | as above with `thermal_L035_endcorr` |
| `thermal_map_check/L035`, `thermal_map_check/L035_endcorr` | base case only, with the retained baseline tally `../raw/somuv4/baseline/power_map.csv` instead of `../raw/thermal/power_map.csv` | `python ../../../../thermal_hydraulics/src/channel.py config.yaml` inside the folder |
| `thermal_tornado/` | one-at-a-time sensitivity around `thermal_L035_endcorr/config.yaml`: ten assumptions at a low and a high value (`variants.yaml`), each scanned over 0.05-0.50 MW | `python thermal_hydraulics/src/tornado.py --config data/derived/thermal_L035_endcorr/config.yaml --out data/derived/thermal_tornado` |
| `thermal_verification/` | verification case: uniform axial power (`power_map_uniform.csv`), 0.05 MW, all heat to the coolant, subcooled outlet, so every node is single-phase and the results can be checked against closed forms | `python ../../../thermal_hydraulics/src/channel.py config.yaml` inside the folder (with `CHANNEL_NOPLOT=1`) |
| `nuclear_data/` | thermal (0.0253 eV, 294 K) cross-sections of U-235 and U-238 read from the ENDF/B-VII.1 HDF5 library, for the enrichment estimate in the Season 1 report (no transport run) | `python paper/scripts/thermal_xs.py` |

**End-layer correction.** The power tally has 20 layers of 2 cm from z = -2.5 to 37.5 cm, while the fuel spans
0 to 35 cm. The first and last fuel-bearing layers hold only 1.5 cm of fuel. The original model spreads the 18
fuel-bearing layers evenly over the heated length; with the correction each layer is placed at its fuel position and
its power is divided by the fuel length inside it (`channel.axial_layers_fuel_overlap`). The linear power at the fuel
ends becomes 1.29 times the mean instead of 1.00.

The case configs written by `run_cases.py` / `power_scan.py` hold the absolute path of the power map on the machine
that ran them; the tests in `../../tests/` map it back to this repository.
