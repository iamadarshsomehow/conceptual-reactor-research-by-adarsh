# Computational Synthesis of a Next Generation Reactor Core Architecture

Student research project exploring a conceptual natural-uranium reactor core that combines nuclear-grade graphite and heavy-water moderation with light-water cooling.

## Author

Adarsh Hazra — 10th-grade student and nuclear-engineering enthusiast.

## Acknowledgment

I would like to thank Md Sifath for converting my reactor blueprints into STEP CAD geometry. After I shared the drawings and explained how the design was intended to fit together, he used his CAD skills to create the 3D model files. His work helped carry the project from paper sketches into CAD geometry for the later modelling work. Read the [full acknowledgment](docs/acknowledgments.md).

## Season 1 complete

Season 1, everything done from the first sketch to the analysed unit cell, is written up in one report:
**[`paper/season1/season1.pdf`](paper/season1/season1.pdf)** (60 pages; Adarsh Hazra and Md Sifath).
It covers the 18 earlier design versions and the final cell, the full equation set, every neutronics case, the
thermal model in three versions, the development record and the reproducibility record. Every number in it is
traced to `paper/extracted_metrics.json`. Season 2 will redesign the lattice, rerun OpenMC and move from the
one-dimensional channel model to three-dimensional and full-core models; see the
[Season 2 roadmap](docs/season2-roadmap.md).

## Project overview

The study explores whether a graphite-moderated core with a smaller heavy-water inventory could support a natural-uranium fuel cycle. It examines neutronics, heavy-water removal, coolant voiding, loss-of-coolant cases, and a one-dimensional thermal-hydraulics model for a fuel channel.

The work began with paper sketches and STEP CAD geometry. The geometry was converted through a meshing and DAGMC workflow for OpenMC simulations. Neutronics results supplied an axial power distribution to the thermal-hydraulics model. This coupling is one-way: thermal results are not fed back into OpenMC.

## Selected results reported in the study

- A reflected single-block neutronics model gave `k-infinity = 1.05892 ± 0.00053`. Applying the project's assumed 3% leakage correction gives an estimated `k-effective ≈ 1.027`. This is the project's screening estimate, not a full-core calculation or a calculated leakage result.
- In the modeled heavy-water drain cases, `k-infinity` decreased to `0.94371 ± 0.00046` at full drain. This indicates a reactivity reduction in the model; it does not demonstrate a practical passive shutdown system.
- The coolant void responses of the two simplified single-cell models differ. In the proposed cell, reactivity rises almost linearly with void, to `+2432 ± 91 pcm` at full void (fit: `+22.8 ± 0.6 pcm` per % void). The RBMK-type reference cell shows no trend (`-0.2 ± 0.5 pcm` per % void). At 20% void, the higher-statistics runs give `+284 ± 64 pcm` (proposed) and `+131 ± 29 pcm` (RBMK-type). The void sweep of the proposed cell used a rectangular-box variant of the model. These are fresh-fuel single-cell results; they do not establish full-core feedback behavior.
- For the thermal-hydraulics base case (10 MPa and 0.2 MW per channel), the one-dimensional model with its original 0.40 m heated length reported a peak fuel-centre temperature of about 486 °C and a peak inner-cladding temperature of about 354 °C. The CAD fuel is 0.35 m long, and the end layers of the OpenMC power tally only partly contain fuel. Rerun at 0.35 m with that corrected (`data/derived/`), the base case reaches about 550 °C, the low-gap-conductance case about 696 °C (above the 650 °C line), and the fuel limit allows 0.176–0.285 MW per channel. These are estimates under assumed inputs, not validated reactor performance predictions.
- Computed from the DAGMC mesh, one cell (22.3 L) holds 5.94 L of D2O (6.53 kg, including 2.5 cm D2O end plates), 0.71 L of fuel and 0.31 L of light water. That is about 32.7 kg of D2O per MW(th) at 0.2 MW per cell.

See [the neutronics results](neutronics/results/tables/) and [the thermal-hydraulics results](thermal_hydraulics/results/tables/) for saved tables. The RBMK-type model is a simplified reference comparison.

## Paper and raw data

- [`paper/`](paper/) holds the research paper: `main.pdf` (v1), `main_v2_draft.pdf` (an intermediate v2 draft with the cell volume inventory, the fuel-length correction, the radial power map and other additions) and the complete Season 1 report `season1/season1.pdf`. Every number in all three is traced to `paper/extracted_metrics.json`; `make` (v2 draft) and `make season1` in `paper/` rebuild metrics, figures, audit and PDF. See [paper/README.md](paper/README.md).
- [`data/raw/`](data/raw/) holds the retained run outputs the paper is built from: all OpenMC statepoints, `summary.h5` and `model.xml` files for the proposed and RBMK-type cells, both DAGMC `.h5m` meshes with their STEP sources, and the thermal-hydraulics case outputs, with a SHA-256 manifest. `data/raw/development/` adds the statepoints and XML inputs of the earlier design versions. See [data/raw/README.md](data/raw/README.md).

## Figures

![Modeled k-infinity and reactivity change as heavy water is drained, comparing the D2O-drain case with a case that also drains light water.](neutronics/results/figures/results_compare_plot.png)

![Thermal-hydraulics channel profiles for the modeled base case.](thermal_hydraulics/results/figures/channel_energy_balance.png)

![Maximum fuel-centre and inner-cladding temperatures across the thermal-hydraulics sensitivity cases, shown with the study's stated temperature limits.](thermal_hydraulics/results/figures/cases_comparison.png)

## Repository contents

```text
paper/                 Research paper (v1, v2 draft, Season 1 report), metrics JSON, figures, and the scripts that build them
data/raw/              Retained OpenMC statepoints, DAGMC meshes, thermal-hydraulics outputs and earlier design runs used by the paper
neutronics/            OpenMC model source, workflows, saved result tables, and figures
thermal_hydraulics/    One-dimensional channel model, configuration, results, and figures
development/           Development history, version source files, and historical STEP geometry
docs/                  Methods, assumptions, benchmark scope, and reproducibility notes
requirements/          Python package lists for the neutronics and thermal-hydraulics workflows
data/derived/          Thermal-hydraulics reruns at the 0.35 m CAD fuel length (no OpenMC reruns)
tests/                 Regression tests run by GitHub Actions on every push (no OpenMC needed)
```

The development progression is summarized in [the development history](development/DEVELOPMENT_HISTORY.md).

## Reproducibility and limitations

The repository preserves source code, STEP geometry, the generated DAGMC `.h5m` meshes, the retained OpenMC statepoints and run folders (in `data/raw/`), compact result tables, and selected figures. VTK exports and `tallies.out` dumps are not included; they can be regenerated from the statepoints. The STEP-to-DAGMC conversion command was recovered from the shell history ([docs/geometry-conversion.md](docs/geometry-conversion.md)); use the committed meshes for any rerun. Exact package versions are in `requirements/*-lock.txt`. `python -m pytest tests` checks that the committed scripts reproduce the committed outputs and the paper's numbers; GitHub Actions runs it on every push.

This is an exploratory conceptual study, not a validated reactor design, safety analysis, engineering specification, or full-core calculation. The 3% leakage value is an assumption. Thermal-hydraulics results depend on the stated model and assumed inputs. Nothing in this repository should be used for reactor design, licensing, construction, or operation.

See the [report readiness notes](docs/report-readiness.md), [reproducibility guide](docs/reproducibility.md), [neutronics benchmark scope](docs/neutronics-benchmark.md), [assumptions and limitations](docs/assumptions-and-limitations.md), and [publication scope](docs/publication-scope.md) for details.
