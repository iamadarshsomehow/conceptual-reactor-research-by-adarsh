# STEP to DAGMC conversion

The committed meshes `data/raw/somuv4/somuv4.h5m` and `data/raw/rbmkagain/benchmark.h5m` are the ones used for
every retained OpenMC run. This note records how they were made. The commands below were **recovered from the
shell history** of the machine that ran the study; they were not written down at the time.

## Environment

- CAD_to_OpenMC 1.0.1 with cadquery 2.8.0 / OCP 7.9.3, gmsh 4.15.2, Python 3.11.15
  (full list: [`requirements/cad-lock.txt`](../requirements/cad-lock.txt)).
- MOAB 5.6.0-139 (commit `c5ca61ff`) built from source with pymoab. Its library had to be preloaded:
  `export LD_PRELOAD=<moab>/lib/libMOAB.so`.

## Command (design cell)

Recovered verbatim apart from the folder; run in the folder that holds `somuv4.step`:

```python
import CAD_to_OpenMC.assembly as ab

A = ab.Assembly(["somuv4.step"])

ab.mesher_config["threads"] = 1
ab.mesher_config["tolerance"] = 1e-2
ab.mesher_config["angular_tolerance"] = 1e-2

A.run(h5m_filename="somuv4.h5m", backend="stl2")
```

The history shows this exact call on `somuv4.step`. The retained mesh was written on 2026-09-28 two minutes
after the STEP file was copied into its folder, consistent with the same call being repeated there.
No material-assignment step appears in the history.

## Material tags

No tags were assigned by hand. CAD_to_OpenMC takes the material tag from the **first word of each STEP part
name**. The part names in `somuv4.step` give exactly the eight tags the OpenMC scripts expect:

| STEP part names | DAGMC tag |
|---|---|
| `air gap outer d20 graphite` | `air` (helium gap; the OpenMC material is named `air`) |
| `carrier rod` | `carrier` |
| `clad 1 1` … `clad 18` | `clad` |
| `d20`, `d20 top`, `d20 bottom` | `d20` |
| `fuel 1 1` … `fuel 18` | `fuel` |
| `graphite`, `graphite top`, `graphite bottom` | `graphite` |
| `h20 1` | `h20` |
| `pressure`, `pressure tube outer d20` | `pressure` |

`benchmark.step` (RBMK-type cell) follows the same rule (`air gap`, `carrier rod`, `clad 1…18`, `fuel 1…18`,
`graphite`, `h20`, `press tube`). Its mesh was written on 2026-10-02, one minute after the STEP file; the command
itself is not in the history.

## Checks on the committed meshes

`paper/scripts/cell_volumes.py` reads each mesh with pymoab and integrates the faceted volumes. For the design cell
the eight tagged materials sum to 22304.2 cm³, the volume of the 25.37 cm flat-to-flat × 40 cm hexagonal prism,
and no volume is negative or untagged (`paper/volumes.json`).
