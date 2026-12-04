# Reproducibility

This guide records the software environment, geometry inputs, workflow commands, and outputs for the conceptual neutronics and thermal-hydraulics study. Full neutronics reproduction requires the committed DAGMC meshes (`data/raw/`) and the ENDF/B-VII.1 HDF5 cross-section library. Rebuilding the paper's numbers from the retained outputs needs neither (`make` in `paper/`).

## Software versions

| Component | Version or configuration |
|---|---|
| Operating system | Ubuntu 24.04 on WSL2 |
| Compiler and build tools | GCC 13.3.0, CMake 3.28.3, Git 2.43.0 |
| OpenMC | 0.16.1.dev8, commit `7ecd3a9613f06ed0dc22368c9540faf4aaacc65f`, built from source with DAGMC; Python API matches the binary |
| OpenMC build options | MPI, parallel HDF5, libMesh, and UWUW disabled |
| DAGMC | 3.2.4-62, commit `c968afb28812fe3fd61059ec8422fbc1a150793e` |
| MOAB | 5.6.0-139, commit `c5ca61ffe2e45a138790b0b5172954e98a3808d7` (with pymoab) |
| Python for neutronics | 3.12.3, virtual environment named `nuclear-env` |
| Python for CAD conversion | Python 3.11.15, separate environment named `cad-to-openmc-env` |
| Python packages | Exact versions: `requirements/neutronics-lock.txt` (OpenMC, thermal-hydraulics and paper scripts) and `requirements/cad-lock.txt` (CAD conversion). `requirements/neutronics.txt` and `thermal-hydraulics.txt` are the unpinned minimum lists |
| Nuclear data | ENDF/B-VII.1 HDF5 library from the [official OpenMC data page](https://openmc.org/data/); 444 files in the `neutron/` directory. SHA-256 of the downloaded `endfb71.tar.xz`: `5bc4b62a602d569e3a801c3499f03378192e83623c3eb39500804178706781f9`; of `cross_sections.xml`: `2789cb61537a56a14b555ca97f439ed14896bd6db9bfe6460e066db3c96843db`. Per-file checksums of `neutron/*.h5`: [`endfb71-neutron-files.sha256`](endfb71-neutron-files.sha256) (check with `sha256sum -c` from the library folder) |
| CAD | Onshape, exported as STEP |
| CAD-to-DAGMC conversion | `CAD_to_OpenMC` 1.0.1, STL2 backend; separate Python 3.11 environment. Recovered command and tag rules: [`geometry-conversion.md`](geometry-conversion.md) |

## Environment setup

Activate the Python environment and point OpenMC to the cross-section index file:

```bash
source ~/nuclear-env/bin/activate
export OPENMC_CROSS_SECTIONS=/path/to/endfb-vii.1-hdf5/cross_sections.xml
```

Install the native OpenMC, DAGMC, and MOAB stack from the commits above, then the Python packages with `pip install -r requirements/neutronics-lock.txt` (the OpenMC line is commented out there because it was a source build).

The CAD conversion environment is separate from the OpenMC environment:

```bash
python3.11 -m venv cad-to-openmc-env
source cad-to-openmc-env/bin/activate
pip install -r requirements/cad-lock.txt   # MOAB/pymoab from source, commit above
```

## Geometry and required inputs

The repository shares the CAD geometry as STEP files. The final design STEP is `development/versions/somuv4/somuv4.step`; the RBMK-type comparison STEP is `development/versions/rbmkagain/benchmark.step`. Earlier versions and other STEP exports are preserved under `development/versions/` and `development/geometry/`.

STL2 is used as the meshing tool, then the material-tagged mesh is converted to DAGMC `.h5m` through the standard CAD_to_OpenMC workflow. OpenMC consumes those `.h5m` files. The generated `somuv4.h5m` and comparison `benchmark.h5m` meshes used for all retained runs are committed in `data/raw/somuv4/` and `data/raw/rbmkagain/`. The conversion command (`CAD_to_OpenMC.assembly.Assembly(["somuv4.step"])`, STL2 backend, tolerances 1e-2, one thread) was recovered from the shell history and is recorded in [`geometry-conversion.md`](geometry-conversion.md), together with how the material tags follow from the STEP part names. Re-meshing with it has not been checked against the committed meshes, so use the committed meshes for any rerun. The design model expects the following DAGMC material tags to match the OpenMC material names exactly:

`air`, `carrier`, `clad`, `d20`, `fuel`, `graphite`, `h20`, `pressure`

The historical RBMK comparison script is archived at `development/versions/rbmkagain/rbmkv2.py`. It uses a hard-coded local geometry path and is not wired into the current workflows. The separate `normalized_void.py` script is not included. The RBMK run outputs (full 0-100% void sweep and the high-statistics 0%/20% cases) are retained in `data/raw/rbmkagain/`, and `paper/scripts/extract_metrics.py` reads them directly.

The thermal-hydraulics input power map is `thermal_hydraulics/data/power_map.csv`. The ENDF/B-VII.1 library requires `cross_sections.xml` plus the referenced HDF5 data files. The reported library has 444 files under `neutron/`. No checksum or fingerprint for that library is recorded in the files included here.

The neutronics scripts accept the design geometry path through `SOMUV4_H5M`. The default path is the committed mesh `data/raw/somuv4/somuv4.h5m`. Set `SOMUV4_H5M` to use a different `.h5m` file.

## Neutronics workflows

Run commands from the repository root:

| Script | Command | Full-run settings | Main outputs |
|---|---|---|---|
| Baseline transport model | `python neutronics/src/model.py` | 35 batches, 5 inactive, 50,000 particles per batch | OpenMC statepoint, `tallies.out`, XML model/settings files |
| Baseline, void and moderator-density sweep | `python neutronics/workflows/sweep_all.py` | 100 batches, 30 inactive, 50,000 particles per batch | `sweep_results.csv`, `void_results.png`, case folders and baseline mesh power map |
| Baseline, D₂O drain and LOCA cases | `python neutronics/workflows/drain_runs.py [baseline|drain|loca]` | 200 batches, 30 inactive, 100,000 particles per batch | `results_*.csv`, `results_*.md`, `results_*_table.png`, `results_*_plot.png`, `entropy_*.csv`, `entropy_*_plot.png` |
| Rebuild drain/LOCA reports from saved CSVs | `python neutronics/workflows/drain_runs.py plot` | No transport run | Tables and figures from existing CSV files |
| Void-effect chart | `python development/versions/somuv4/make_void_chart.py` | No transport run | `void_effect_chart.png` |

The two sweep workflows support `--quick` for short test runs. `sweep_all.py --quick` uses 60 batches, 15 inactive, and 20,000 particles per batch. `drain_runs.py --quick` uses the same settings. No random seed is set explicitly in these scripts, so OpenMC's default seed (1) applies; every retained statepoint records seed 1.

The retained runs in `data/raw/` record their own settings. The hexagonal drain/LOCA statepoints (`statepoint.60.h5`) and the box baseline used 60 batches, 15 inactive, 50,000 particles per batch; the void sweeps used 60/15/20,000; the high-statistics `statepoint.100.h5` files used 100/30/50,000 (75,000 for the RBMK-type cell). Each run folder keeps its `model.xml`.

The archived RBMK model is `development/versions/rbmkagain/rbmkv2.py`. It currently evaluates only 0% and 20% void and contains a hard-coded local geometry path. The `normalized_void.py` post-processing script is not included. The repository therefore does not contain a complete RBMK sweep and result-regeneration workflow.

## Thermal-hydraulics workflows

The thermal-hydraulics scripts are in `thermal_hydraulics/src/`; the configuration is in `thermal_hydraulics/config/config.yaml`, and the power map is in `thermal_hydraulics/data/power_map.csv`. `run_cases.py` and `power_scan.py` take `--config` (default `thermal_hydraulics/config/config.yaml`) and `--out` (default `thermal_hydraulics/output/`, ignored by Git). `channel.py` takes the configuration path as its argument and writes to the current folder. The power-map path in a configuration is resolved relative to that configuration file. With the repository config, the scripts reproduce `data/raw/thermal/` exactly (checked by `tests/test_thermal.py`).

| Script | Purpose | Main outputs |
|---|---|---|
| `channel.py` | `python thermal_hydraulics/src/channel.py thermal_hydraulics/config/config.yaml` | `channel_results.csv`, `channel_energy_balance.png`, `summary.json` |
| `run_cases.py` | `python thermal_hydraulics/src/run_cases.py [--config FILE] [--out DIR]` | `cases_summary.csv`, `cases_comparison.png`, per-case folders |
| `power_scan.py` | `python thermal_hydraulics/src/power_scan.py [--config FILE] [--out DIR]` | `scan_all.csv`, `allowable_power.csv`, `power_scan.png`, per-case scan folders |

The thermal workflow uses 50 axial nodes for the base configuration; `run_cases.py` also includes a 100-node sensitivity case. The neutronics power map is passed one way into the thermal model, with no temperature feedback into OpenMC.

The original runs used a 0.40 m heated length; the fuel in the CAD model is 0.35 m long. The reruns at 0.35 m, with and without the optional end-layer correction of the power tally (`power_shape.mesh_z_range_cm` / `fuel_z_range_cm`), are in `data/derived/` with their configs and commands (see `data/derived/README.md`).

## Tests

`python -m pytest tests` (packages: `requirements/ci.txt`, no OpenMC needed) checks the data manifests, that the thermal model reproduces the committed thermal outputs, that `extract_metrics.py` regenerates `paper/extracted_metrics.json`, and that every result number in the paper versions (v1, v2 draft, Season 1 report) is traced, and that the generated Season 1 tables are current. GitHub Actions runs the same checks on every push (`.github/workflows/check.yml`).

## Runtime

The approximate full-workflow runtime reported for a Ryzen 7 7735HS system with 16 GB LPDDR5X-6400 memory is 40 minutes to 1 hour. Runtime varies with the selected cases, build configuration, and system load.

## Regenerated outputs

New runs of the workflows write their statepoints, `summary.h5`, `tallies.out`, XML runtime files, VTK files and case/run folders locally; these are not committed by default. The outputs of the retained runs used in the paper are committed under `data/raw/` (statepoints, `summary.h5`, `model.xml`, `.h5m` meshes, thermal case outputs, with `MANIFEST.sha256`; VTK and `tallies.out` omitted). Compact result tables, selected plots, the final STEP models, and the version history are also included.

## Rebuilding the paper

`make` in `paper/` regenerates `extracted_metrics.json`, the figures, the numeric audit and the PDF from `data/raw/` without running OpenMC. See `paper/README.md`.

`make season1` in `paper/` does the same for the Season 1 report (`paper/season1/season1.pdf`): metrics, the generated tables, the `fig_s1_*` figures, the audit and the PDF. The geometry of the earlier design versions (`paper/season1/data/development_geometry.json`, `development_sections.npz`) is committed. It was computed from their DAGMC meshes, which are not in the repository (about 1 GB). To recompute it, regenerate the meshes from the STEP files in `development/versions/` and run `make devgeom` with pymoab available.
