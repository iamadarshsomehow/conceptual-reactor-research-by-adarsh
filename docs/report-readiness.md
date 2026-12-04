# Report Readiness Notes

This note reconciles the report's conclusions and run details with the models and files currently included in this repository.

## 1. Interpret the results within the model scope

The neutronics calculation reports `k-infinity = 1.05892 ± 0.00053` for a reflected single block. Applying the project's assumed 3% leakage fraction gives the arithmetic estimate `k-effective ≈ 1.027`. The 3% leakage is an assumption, not a value calculated by OpenMC. Accordingly, this repository characterizes `1.027` as a leakage-corrected screening estimate; it does not demonstrate criticality of a complete finite reactor core.

The heavy-water drain calculations show reduced reactivity in the modeled cases. They do not establish that a real passive drainage or shutdown system would operate as intended. The thermal-hydraulics calculations are one-dimensional estimates for stated assumptions, and the power map is passed one way from neutronics without temperature feedback. These results are not a validated safety analysis or proof of reactor performance.

The RBMK comparison uses simplified single-cell models. Its trends should not be presented as a full-core comparison or code-validation benchmark.

## 2. Run settings and result provenance

The report states that its single-block runs used 60 batches, 15 inactive batches, and 50,000 particles per batch. The current repository scripts document different settings:

| Current script or run mode | Batches | Inactive batches | Particles per batch |
|---|---:|---:|---:|
| `neutronics/src/model.py` baseline | 35 | 5 | 50,000 |
| `neutronics/workflows/sweep_all.py` full run | 100 | 30 | 50,000 |
| `neutronics/workflows/sweep_all.py --quick` | 60 | 15 | 20,000 |
| `neutronics/workflows/drain_runs.py` full run | 200 | 30 | 100,000 |
| `neutronics/workflows/drain_runs.py --quick` | 60 | 15 | 20,000 |

The report's stated combination of 60 batches, 15 inactive batches, and 50,000 particles does not match these current scripts, but it does match the retained statepoints. The hexagonal baseline `data/raw/somuv4/d2o_drain_000/statepoint.60.h5` records 60 batches, 15 inactive, 50,000 particles per batch and seed 1, and gives `k-infinity = 1.05892 ± 0.00053`, the report's quoted value. The drain and LOCA statepoints use the same settings. The current scripts' defaults were changed after those runs; the retained statepoints and their `model.xml` files are the record of what was run.

## 3. Reproduction limits

The repository includes STEP geometry, source scripts, compact result tables, selected figures and, under `data/raw/`, the DAGMC `.h5m` meshes and the retained OpenMC statepoints with their `model.xml` and `summary.h5` files. The CAD conversion command was recovered from the shell history ([`geometry-conversion.md`](geometry-conversion.md)) but re-meshing with it has not been compared with the committed meshes; the committed meshes are the ones used for every retained run.

The thermal-hydraulics scripts run from the repository layout (`--config`, `--out`) and reproduce the retained thermal outputs exactly. The RBMK script is archived, but uses a hard-coded local geometry path; its post-processing script is not included, although its full sweep outputs are retained in `data/raw/rbmkagain/`. Exact package versions are in `requirements/*-lock.txt`, and the ENDF/B-VII.1 library checksums are in `docs/reproducibility.md` and `docs/endfb71-neutron-files.sha256`.

As currently packaged, the repository supports review of the methods and saved results, and every number in the paper can be regenerated from the retained outputs (`make` in `paper/`). It is not a turnkey package for rerunning the transport calculations, and the results have not been independently verified.
