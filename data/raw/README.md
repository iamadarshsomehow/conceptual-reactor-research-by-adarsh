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
| `baseline/` | box (`statepoint.100.h5`) and hexagonal prism (`statepoint.60.h5`) | `statepoint.100.h5` is the high-statistics box baseline and carries the 20×20×20 `power_map` mesh tally; `statepoint.60.h5` is a hexagonal baseline run by `drain_runs.py baseline` (identical k to `d2o_drain_000` and `loca_000`). `model.xml` and `summary.h5` in this folder belong to a later hexagonal start whose statepoint was not kept (200 batches, 100,000 particles), so they do not describe the box run |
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

## `development/` — earlier design versions

The statepoints and inputs of the design versions that came before `somuv4`, copied unchanged from their run folders
(`*.h5`, `*.xml`, the run scripts and a few plots). The DAGMC meshes (`.h5m`, 17–64 MB each) and VTK exports are not
included; every mesh can be rebuilt from the STEP file in `development/versions/<folder>/`, and
`paper/season1/data/development_geometry.json` / `development_sections.npz` hold the volumes and cross-sections read
from them. The mesh file names inside the inputs are the informal working names and are kept as they were.

| Folder | Label in the paper | Boundary | Fuel in the input | Statepoint(s) kept | Notes |
|---|---|---|---|---|---|
| `reactor_test` | test | vacuum | natural U metal, 19.1 g/cm³, in a graphite block | `statepoint.10.h5` (10/2/1,000) | first OpenMC + DAGMC test (2026-09-11) |
| `reactor_v1` | v1 | vacuum | UO2, 10.5 g/cm³ | `statepoint.30.h5` (30/0/10,000) | three hexagonal graphite blocks (one 18-rod channel and three D2O tubes each) in a helium-filled vessel with a BeO reflector ring; separate XML files |
| `reactor_v2` | v2 | vacuum | UO2, 10.5 g/cm³ | `statepoint.5.h5` (no k), `statepoint.100.h5` (100/30/20,000) | one 18-rod channel surrounded by three D2O tubes in a hexagonal graphite block |
| `reactor_v3` | v3 | vacuum | UO2, 10.5 g/cm³ | `statepoint.5.h5`, `statepoint.200.h5` (200/60/40,000) | single 18-rod channel in a large D2O tank |
| `reactor_v5` … `reactor_v9`, `reactor_v8_5` | v5–v9, v8.5 | vacuum | UO2, 10.5 or 20 g/cm³ | one each | single-channel variants (sizes, moderator volumes, reflector) |
| `reactor_v11`, `reactor_v12` | v11, v12 | vacuum | UO2, 20 g/cm³ | one each | run before the reflective `v10` run |
| `reactor_v10` | v10 | reflective | UO2, 20 g/cm³ | `statepoint.30.h5` | first reflective (k-infinity) run, 2026-09-27 |
| `reactor_v10_v2`, `v10plus` | v10-2, v10+ | reflective | UO2, 20 g/cm³ | one each | v10 with axial graphite reflector plates |
| `reactor_v10_somum`, `somux` | v10-m, x | reflective | UO2, 20 g/cm³ | none (inputs only) | variants whose runs were not kept |
| `reactor_v10_v3` | v10-3 | reflective | UO2, 20 g/cm³, 900 K | `statepoint.20/25/30/40.h5` (10,000 per batch) | same outer dimensions as `somuv4`; Be carrier, SiC tube |

Batches/inactive/particles per batch are given in brackets. "UO2" means the input lists O16 at twice the uranium
atom fraction; the 20 g/cm³ value given to it in several inputs is above the theoretical density of UO2 and was
replaced by uranium metal at 19.05 g/cm³ in `somuv4`. The labels and the full table are generated by
`paper/scripts/extract_metrics.py` (key `season1.design_history`).

## Not included

VTK exports and `tallies.out` text dumps were left out. They are derived from the statepoints above and can be
regenerated from them. `__pycache__` folders were also left out.
