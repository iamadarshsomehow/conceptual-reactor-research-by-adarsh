# Manuscript package

| File | What it is |
|---|---|
| `main.tex` / `main.pdf` | **v1** of the paper (15 pages). Frozen; not edited after release. |
| `main_v2_draft.tex` / `main_v2_draft.pdf` | **v2 intermediate draft** (19 pages): v1 plus the additions listed below. Not a separate paper. |
| `references.bib` | bibliography (shared) |
| `extracted_metrics.json` | every number quoted in either version (v2 additions are under the key `v2`) |
| `volumes.json` | per-material cell volumes computed from the DAGMC meshes |
| `exports/` | CSV tables generated from the JSON (also copied to `neutronics/results/tables/`) |
| `figures/`, `scripts/` | figures and the scripts that make them |

## Traceability

Every number in both `.tex` files comes from `extracted_metrics.json`. That file is generated from the
retained raw outputs in `../data/raw/` (statepoints, DAGMC meshes, thermal case outputs). **No new OpenMC
simulations were run for the paper.**

Rebuild everything with `make` from this folder (see `Makefile`; set `PY=` / `MOAB_PY=` to your Python environments):

| Target | Script | Reads |
|---|---|---|
| `make check-data` | `sha256sum -c` | `../data/raw/MANIFEST.sha256` |
| `make volumes` (optional) | `scripts/cell_volumes.py` (needs pymoab) | `somuv4/somuv4.h5m`, `rbmkagain/benchmark.h5m` |
| `make metrics` | `scripts/extract_metrics.py` (h5py, numpy, PyYAML; no OpenMC import) | statepoints, entropy CSVs, `thermal/*`, `volumes.json`, `../data/derived/` |
| `make figures` | `scripts/make_figures.py`, `scripts/make_figures_v2.py` | `extracted_metrics.json`, `thermal/cases/*` |
| `make audit` / `make audit-v1` | `scripts/audit_numbers.py` | the `.tex` file vs `extracted_metrics.json` |
| `make pdf` / `make pdf-v1` | `pdflatex` + `bibtex` | |

The scripts take the data folder from `DATA_ROOT` (the Makefile sets it to `../data/raw`).
The audit matches 577 numbers in v1 and 815 in the v2 draft. The few unmatched tokens are isotope labels,
literature constants (Thom 22.65/87, U alpha-beta 668 C, graphite density range), software versions and 2.25e6 histories.

`scripts/sensitivity_runs.py` was prepared but **not executed**. It defines the material-density, hot-D2O and
hexagonal-model void cases listed as future work (iii) in the paper. None of its results appear in the paper.

## Additions in the v2 draft (existing data only)

1. **Cell volume inventory** from the DAGMC mesh (divergence theorem over the facets): graphite 55.9 %, D2O 26.6 %
   (incl. 2.5 cm D2O end plates), fuel 3.2 %, H2O 1.4 % of the 22.3 L cell. D2O is 6.53 kg per cell, 32.7 kg/MW(th),
   0.485 kg per kg U. The mesh gives 311.7 cm3 of light water per cell, not the 534 cm3 in the Word draft.
2. **Fuel length vs heated length**: the CAD fuel is 35 cm, the thermal model assumed 0.40 m. Rescaled to 35 cm, the base
   case peak fuel temperature is 511 C and the most pessimistic combined case 657 C (above the 650 C limit used).
3. **Radial flux/power map** from the retained mesh tally (flux at the block edge 1.20x the centre) and the
   **generation-wise k** plot (lag-1 autocorrelation -0.02).
4. Plant schematic, highlights, plain-language summary, nomenclature, a qualitative reactor-type table and a
   known-bias table; corrected geometry entries in Table 1; data availability pointing to `data/raw/`.
5. **Thermal model rerun at the 0.35 m fuel length** (new Sect. 4.7, Table 8, Fig. 11; JSON key `v3`). Only the
   thermal model was rerun; outputs are in `../data/derived/`. The rerun confirms the earlier rescale estimate
   (within 0.04 K). It also exposes that the two end layers of the OpenMC power tally hold only 1.5 of 2 cm of fuel;
   corrected, the linear power at the fuel ends is 1.29x the mean (was 1.00). Base case 550 C, low gap conductance
   696 C, allowable power 0.176-0.285 MW per channel. The thermal power map is from a box run whose statepoint was
   not kept; the retained tally gives the same shape within 1% and peak temperatures within 1.7 K.

Tests: `python -m pytest ../tests` from here (or `tests` from the repository root) reruns the metrics and the
audit and checks them against the committed files; GitHub Actions runs it on every push.

## What changed relative to the two Word drafts

1. **Run provenance resolved.** The statepoints show 60 batches, 15 inactive, 50,000 neutrons and seed 1 for all
   hex-model runs. Three executions of the baseline agree to 2e-14.
2. **Full void sweeps reported** (0-100 %). The proposed cell reaches +2432 +/- 91 pcm at full void
   (+22.8 pcm per % void). The RBMK-type cell is flat (-0.2 +/- 0.5 pcm per %). The drafts' framing that both are
   "similarly positive" was wrong and has been corrected.
3. **New derived results from existing data:** the sign of the coolant effect reverses with D2O inventory (LOCA minus
   drain); D2O replaced by H2O gives k_inf = 0.463; the box model reproduces the hex D2O worth within 7-13 %.
4. **Model differences made explicit:** the void sweep and the power shape come from the "box" model (rectangular
   boundary, fuel 20 g/cm3, graphite 294 K), not the hexagonal model.
5. **New limitations flagged:** Zr at 4.0 g/cm3 (solid ~6.5), graphite at 2.0 g/cm3 (nuclear grade ~1.6-1.85),
   coolant Reynolds number 2.4e3-8.2e3 (Dittus-Boelter range is >1e4).

## Before submission (author action)

- Verify the `cad_to_openmc` reference, which is marked `[CITATION NEEDED]` in `references.bib`.
- Add a corresponding-author e-mail and confirm the author list and affiliations.
- Optional: archive a tagged release of this repository on Zenodo to get a DOI, and cite it in the Data availability section.
- Decide which version to submit (v1 or the v2 draft) and rename it to `main.tex` at that point.
