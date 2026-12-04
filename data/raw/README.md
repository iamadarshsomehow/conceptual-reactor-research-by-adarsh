# Retained raw run data

This folder holds the OpenMC and thermal-hydraulics outputs that the paper in `../../paper/` is built from.
No simulation was rerun for the paper: these are the original run folders, copied unchanged.
`MANIFEST.sha256` lists a checksum for every file (`sha256sum -c MANIFEST.sha256` from this folder).

The layout mirrors the original working folders (`somuv4/`, `rbmkagain/`, `thermal/`), so the scripts in
`../../paper/scripts/` read it directly with `DATA_ROOT=data/raw`.

## `somuv4/` — proposed design (graphite + D2O + H2O pressure-tube cell)

| Folder / file | Model | Content |
|---|---|---|
| `d2o_drain_000` … `d2o_drain_100` | hexagonal prism, reflective | D2O drain series (0/25/50/75/100 % drained) |
| `loca_000` … `loca_100` | hexagonal prism, reflective | LOCA series (D2O and coolant removed together) |
| `baseline/` | rectangular box, reflective | box-model baseline; `statepoint.100.h5` carries the 20×20×20 `power_map` mesh tally |
| `void_020` … `void_100` | rectangular box, reflective | coolant void sweep; `void_020/statepoint.100.h5` is the high-statistics 20 % case |
| `d2o_025pct`, `d2o_050pct`, `d2o_075pct`, `d2o_drained_air`, `d2o_replaced_by_h2o` | rectangular box, reflective | early D2O-inventory cases |
| `somuv4.h5m`, `somuv4.step` | — | DAGMC geometry and the source CAD |
| `entropy_*.csv`, `results_*.csv/.md`, `sweep_results.csv`, `axial_power_profile.csv`, `openfoam_power_input.txt` | — | post-processed outputs written by the run scripts |
| `drain_runs.py`, `sweep_all.py`, `somuv4.py`, `make_void_chart.py` | — | the scripts exactly as they were run (they use the original absolute paths) |
| `cba.py`, `abc.py` | early `model.py` | post-processing of the exploratory `statepoint.35.h5`: `cba.py` wrote `axial_power_profile.csv` and `openfoam_power_input.txt`, `abc.py` a VTK flux/power export. Not used by the paper |
| `statepoint.25.h5`, `statepoint.35.h5`, `summary.h5`, `model.xml` (top level) | early `model.py` | exploratory runs only; not used for any result in the paper |

Every run folder has `model.xml` (the complete model, including materials and settings) and `summary.h5`.
All statepoints use seed 1. `statepoint.60.h5`: 60 batches, 15 inactive; 50,000 particles per batch for the hexagonal drain/LOCA runs and the box baseline, 20,000 for the void sweeps (both cells) and the early box D2O cases. `statepoint.100.h5`: 100 batches, 30 inactive; 50,000 particles (proposed cell) or 75,000 (RBMK-type cell).

## `rbmkagain/` — RBMK-type reference cell

`rbmk_7MPa_2pct_void000` … `void100`: void sweep for a 2 wt% UO2 cell at 7 MPa (25 × 25 × 60 cm). The 0 % and 20 %
folders also hold a high-statistics `statepoint.100.h5`. `benchmark.h5m` / `benchmark.step` are the geometry;
`rbmkv2.py` is the run script.

## `thermal/` — one-dimensional channel model

**Power-map provenance.** `thermal/power_map.csv` is a 20×20×20 flux and kappa-fission mesh tally of the box-model baseline, but it is not the tally in the retained `somuv4/baseline/statepoint.100.h5` (`somuv4/baseline/power_map.csv`): the values differ slightly, so it came from another box-baseline run whose statepoint was not kept. The two axial shapes agree to within 1% of the mean at every layer, and `data/derived/thermal_map_check/` reruns the thermal base case with the retained tally. Both meshes span z = -2.5 to 37.5 cm in 2 cm layers, while the fuel spans 0 to 35 cm.

`config.yaml`, `channel.py`, `props.py`, `run_cases.py`, `power_scan.py` are the model. `cases/` holds the eight
sensitivity cases, `scan_runs/` the 78 power-scan runs, and `cases_summary.csv`, `allowable_power.csv`,
`scan_all.csv`, `summary.json` the summaries used in the paper.

## Not included

VTK exports and `tallies.out` text dumps were left out. They are derived from the statepoints above and can be
regenerated from them. `__pycache__` folders were also left out.
