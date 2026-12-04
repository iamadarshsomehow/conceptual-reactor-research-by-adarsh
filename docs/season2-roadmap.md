# Season 2 roadmap

Season 1 ended with a characterised unit cell and a list of gaps; see `paper/season1/season1.pdf`, Sections 8–10.
Season 2 is meant to close those gaps. Unlike Season 1 it includes redesign and new OpenMC runs.

The order follows the Season 1 discussion: the void coefficient first, then the finite core, then the material
and thermal refinements.

| # | Gap left by Season 1 | Planned Season 2 work | Season 1 result it tests |
|---|---|---|---|
| 1 | Coolant-void reactivity is strongly positive (+22.8 ± 0.6 pcm per % void, +2432 ± 91 pcm at full void) and turns negative only once the lattice is subcritical | Redesign the lattice against the void coefficient (graphite pitch, coolant volume per channel, D2O annulus thickness), changing one thing per run | Void slope; sign change near 66 % D2O removed |
| 2 | Leakage is assumed (3 %), not calculated | Full-core three-dimensional OpenMC model with control-rod channels and a reflector; void reactivity in the core | k∞ = 1.05892, break-even leakage 5.6 % |
| 3 | Material idealisations | Rerun with Zr at about 6.5 g/cm³ and E110 composition, graphite at nuclear-grade density with an impurity allowance, heated D2O | k∞ = 1.05892 |
| 4 | Axial D2O/graphite end plates (artefact of the reflected single cell) | Continuous fuel strings or several stacked cells | End power peak 1.29 × mean; 16 % of the D2O in the end plates |
| 5 | One-dimensional, lumped thermal model | Three-dimensional subchannel or CFD model of the 18-rod channel, with the inlet region resolved (the OpenFOAM route tried in Season 1) | Peak fuel 550 °C; allowable 0.176–0.285 MW per channel |
| 6 | One-way coupling | Iterate OpenMC temperatures and densities with the thermal model until they agree | Temperature consistency table |
| 7 | No feedback coefficients | Fuel, graphite, D2O and power coefficients from paired runs | — |
| 8 | No validation | Benchmark the CAD → DAGMC → OpenMC workflow on published critical experiments with graphite and heavy water | All k values |
| 9 | Void sweep used the box model | Repeat the void sweep on the hexagonal model at 50,000 neutrons per batch | Box-model void results |
| 10 | D2O drain is static only | Drain dynamics: time to drain against a voiding transient; partial, top-down drain | −11529 ± 70 pcm worth |
| 11 | Fresh fuel only | Depletion, with burnup-dependent void reactivity | Fresh-fuel results |

## Ground rules carried over from Season 1

- Keep every input, statepoint and thermal output in `data/` with a SHA-256 manifest.
- Report every number through `paper/extracted_metrics.json` and keep `audit_numbers.py` passing.
- Change one design parameter per run, so each decision has its own measured worth. In the Season 1 design history
  several changes were made at once, and their separate effects are unknown.
- Use at least 50,000 neutrons per batch for any result quoted in pcm, and check source convergence (Shannon
  entropy) for every run.
