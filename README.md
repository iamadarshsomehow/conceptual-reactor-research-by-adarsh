# A natural-uranium, graphite–heavy-water reactor lattice

[![check](https://github.com/iamadarshsomehow/conceptual-reactor-research-by-adarsh/actions/workflows/check.yml/badge.svg)](https://github.com/iamadarshsomehow/conceptual-reactor-research-by-adarsh/actions/workflows/check.yml)
[![Season 1 report](https://img.shields.io/badge/report-Season%201%20v1.1-1f6feb)](paper/season1/season1.pdf)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

Can a reactor run on **unenriched natural uranium** with only a **small amount of heavy water**?

This project designs and simulates a pressure-tube lattice that answers that question to first order. Each fuel
channel holds 18 natural-uranium metal rods cooled by boiling light water at 10 MPa. The channel sits inside a
hexagonal graphite block, and a thin annulus of heavy water (D₂O) surrounds it. The heavy water does the moderating
work close to the fuel, where it matters most, and the cheap graphite does the rest.

**Author:** Adarsh Hazra (concept, design, all simulations and analysis, report).
**Co-author:** Md Sifath (STEP CAD geometry built from the author's drawings).

![Graphical abstract: the final cell, its reactivity as the heavy water and coolant are removed, and the thermal margin of one channel](paper/season1/figures/fig_s1_graphical_abstract.png)

## Read the report

📄 **[Season 1 report (PDF, 72 pages)](paper/season1/season1.pdf)**, revision 1, tag
[`season-1.1`](https://github.com/iamadarshsomehow/conceptual-reactor-research-by-adarsh/releases/tag/season-1.1).

It is the complete record of the first phase, from the first sketch to the analysed unit cell:

- 18 design versions, reconstructed from their DAGMC meshes and retained runs;
- every neutronics case, with the full equation set and its uncertainty analysis;
- the thermal-hydraulic channel model in three versions, with a sensitivity scan and a verification case;
- the known modelling biases, estimated where the data allow;
- the reproducibility record and the Season 2 programme.

## Key results

| Quantity | Result |
|---|---|
| Infinite-lattice multiplication factor, final cell | k∞ = 1.05892 ± 0.00053 (OpenMC/DAGMC, ENDF/B-VII.1) |
| After the two estimated input biases | k∞ ≈ 1.0485; the lattice tolerates up to about 4.6% leakage |
| Heavy water fully drained | −11,529 ± 70 pcm (k∞ = 0.944): a strong static reactivity lever |
| Heavy water replaced by light water | k∞ = 0.463 |
| Coolant-void reactivity | +23.4 ± 0.8 pcm per % void; +2,432 ± 91 pcm at full void |
| Same calculation, RBMK-type reference cell | no clear trend; at least 14 times smaller |
| Peak fuel temperature, 0.2 MW per channel | 550 °C (0.35 m fuel length, end layers corrected) |
| Allowable channel power | 0.176–0.285 MW, set by fuel temperature, not critical heat flux |
| What controls the fuel temperature | gap conductance and fuel conductivity; flow-side inputs have no effect |

**What this means.** The lattice reaches criticality on natural uranium with a thin margin. Draining the heavy
water shuts it down strongly. The coolant-void reactivity, however, is clearly positive: that is the main problem a
redesign has to solve.

These are single-cell, fresh-fuel results with one-way coupling, and they are not validated against experiments.
They screen a concept; they are not a reactor design or a safety case.

## How the work was done

```text
paper sketches ─▶ STEP CAD ─▶ CAD_to_OpenMC (STL2) ─▶ DAGMC mesh ─▶ OpenMC eigenvalue runs
                                                                         │
                       1-D channel model (IAPWS-IF97, Thom, Biasi) ◀─────┘ axial power shape
                                     │
          extract_metrics.py ─▶ extracted_metrics.json ─▶ tables, figures, numeric audit ─▶ report
```

| | |
|---|---|
| Monte Carlo transport | OpenMC 0.16.1-dev8 with DAGMC, ENDF/B-VII.1 with S(α,β) for graphite, H₂O and D₂O |
| Statistics | 54 retained statepoints, 79.7 million active neutron histories |
| Thermal hydraulics | Python channel model: Dittus–Boelter and Thom wall temperature, drift-flux void, Biasi CHF |
| Uncertainty | generalised least squares for the void slope, resampled 95% intervals for the drain crossings, a 361-run one-at-a-time sensitivity scan |

## Built to be checked

- **Every number is traced.** `paper/scripts/audit_numbers.py` matches all 3,246 numbers in the report, tables
  included, against `paper/extracted_metrics.json`. `paper/season1/provenance.csv` records the source of each one.
- **The data are frozen.** All retained run outputs are in [`data/raw/`](data/raw/), with a SHA-256 manifest.
- **Tests run on every push.** The tests in [`tests/`](tests/) run on GitHub Actions without OpenMC. They check
  the checksums, that the metrics regenerate exactly from the raw data, that the thermal model reproduces its
  committed outputs and closed-form solutions, and that the numeric audit passes.

## Reproduce

```bash
pip install -r requirements/ci.txt
python -m pytest tests
```

```bash
cd paper && make season1   # metrics -> tables -> figures -> audit -> season1/season1.pdf (needs LaTeX)
```

Rerunning the transport calculations needs OpenMC with DAGMC and the ENDF/B-VII.1 library; see
[docs/reproducibility.md](docs/reproducibility.md). Exact package versions are in `requirements/*-lock.txt`.

## Repository map

```text
paper/                 Reports (Season 1 report, v1 paper, v2 draft), metrics JSON, and the scripts that build them
data/raw/              Retained OpenMC statepoints, inputs, DAGMC meshes and thermal outputs, with checksums
data/derived/          Thermal reruns, sensitivity scan, verification case and nuclear-data values (no OpenMC reruns)
neutronics/            OpenMC model source, run workflows, result tables and figures
thermal_hydraulics/    One-dimensional channel model, sensitivity scan, configurations and results
development/           The 18 earlier design versions and their history
docs/                  Methods, assumptions, benchmark scope, reproducibility and the Season 2 roadmap
tests/                 Regression tests run by GitHub Actions
```

## What comes next: Season 2

Season 2 will redesign the lattice to reduce the void coefficient and rerun OpenMC with the corrected inputs
(natural enrichment, the thermal model's coolant density, realistic zirconium and graphite). It will also move from
a single reflected cell to three-dimensional and full-core models. See the [Season 2 roadmap](docs/season2-roadmap.md).

## Earlier versions

- [`paper/main.pdf`](paper/main.pdf): the first paper (v1).
- [`paper/main_v2_draft.pdf`](paper/main_v2_draft.pdf): an intermediate draft.
- Tag `season-1`: the first edition of the Season 1 report.

All of them are kept unchanged as a record.

## Acknowledgements

Thanks to Md Sifath for turning the reactor blueprints into STEP CAD geometry, which carried the project from paper
sketches to the simulated model ([full acknowledgement](docs/acknowledgments.md)). Thanks also to Linus Torvalds for
Linux, and to the developers of STL2, OpenMC, DAGMC, MOAB, CAD_to_OpenMC, OpenFOAM and the Python scientific stack.

## Citation and licence

Cite with [`CITATION.cff`](CITATION.cff) (GitHub's "Cite this repository" button). Code and data are under the
[MIT licence](LICENSE).

> This is an exploratory computational study, not a validated reactor design, safety analysis or engineering
> specification. Nothing here should be used for reactor design, licensing, construction or operation.
