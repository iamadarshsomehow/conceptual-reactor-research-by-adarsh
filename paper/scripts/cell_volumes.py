"""
Material volumes of the DAGMC cells, computed from the faceted geometry itself (no transport run).

Each DAGMC volume is bounded by triangulated surfaces. Its volume follows from the divergence theorem,
  V = sum_surfaces s * sum_triangles (v0 . (v1 x v2)) / 6,
where s = +1 if the volume is the surface's forward sense volume and -1 if it is the reverse one
(GEOM_SENSE_2 tag). Volumes are grouped by their "mat:<name>" group.

Run with:  /root/cad-to-openmc-env/bin/python cell_volumes.py
Writes:    <paper>/volumes.json   (env DATA_ROOT selects the data folder; default /root)
"""
import json
import os

import numpy as np
from pymoab import core, types

_REPO_RAW = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data", "raw"))
DATA = os.environ.get("DATA_ROOT", _REPO_RAW if os.path.isdir(_REPO_RAW) else "/root")  # holds somuv4/, rbmkagain/, thermal/
PAPER = os.environ.get("PAPER_DIR", os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FILES = {"proposed": f"{DATA}/somuv4/somuv4.h5m", "rbmk": f"{DATA}/rbmkagain/benchmark.h5m"}


def analyse(path):
    mb = core.Core()
    mb.load_file(path)
    root = mb.get_root_set()
    t_dim = mb.tag_get_handle("GEOM_DIMENSION")
    t_cat = mb.tag_get_handle("CATEGORY")
    t_name = mb.tag_get_handle("NAME")
    t_sense = mb.tag_get_handle("GEOM_SENSE_2")
    t_id = mb.tag_get_handle("GLOBAL_ID")

    vols = mb.get_entities_by_type_and_tag(root, types.MBENTITYSET, [t_dim], [np.array([3])])
    surfs = mb.get_entities_by_type_and_tag(root, types.MBENTITYSET, [t_dim], [np.array([2])])

    def surf_integral(s):
        tris = mb.get_entities_by_type(s, types.MBTRI)
        if len(tris) == 0:
            return 0.0
        conn = mb.get_connectivity(tris)
        xyz = mb.get_coords(conn).reshape(-1, 3, 3)
        return float(np.einsum("ij,ij->i", xyz[:, 0], np.cross(xyz[:, 1], xyz[:, 2])).sum() / 6.0)

    sint = {s: surf_integral(s) for s in surfs}
    vol_of = {}
    for v in vols:
        total = 0.0
        for s in mb.get_child_meshsets(v):
            fwd, rev = mb.tag_get_data(t_sense, s, flat=True)[:2]
            if fwd == v:
                total += sint[s]
            if rev == v:
                total -= sint[s]
        vol_of[v] = total

    groups = mb.get_entities_by_type_and_tag(root, types.MBENTITYSET, [t_cat], [np.array(["Group"], dtype="S32")])
    by_mat, assigned = {}, set()
    for g in groups:
        try:
            name = mb.tag_get_data(t_name, g, flat=True)[0]
        except RuntimeError:
            continue
        name = name.decode() if isinstance(name, bytes) else str(name)
        name = name.rstrip("\x00")
        if not name.startswith("mat:"):
            continue
        mat = name[4:]
        members = [m for m in mb.get_entities_by_type(g, types.MBENTITYSET) if m in vol_of]
        if mat.lower() == "graveyard":
            continue
        by_mat.setdefault(mat, dict(volume_cm3=0.0, n_volumes=0, parts=[]))
        for m in members:
            by_mat[mat]["volume_cm3"] += vol_of[m]
            by_mat[mat]["n_volumes"] += 1
            assigned.add(m)
            P = np.vstack([mb.get_coords(mb.get_connectivity(mb.get_entities_by_type(c, types.MBTRI))).reshape(-1, 3)
                           for c in mb.get_child_meshsets(m) if len(mb.get_entities_by_type(c, types.MBTRI))])
            cxy = P[:, :2].mean(0)
            r = np.hypot(*(P[:, :2] - cxy).T)
            by_mat[mat]["parts"].append(dict(volume_cm3=vol_of[m], z_min=float(P[:, 2].min()), z_max=float(P[:, 2].max()),
                                             r_min=float(r.min()), r_max=float(r.max()),
                                             r_centre=float(np.hypot(*cxy))))
    unassigned = [float(vol_of[v]) for v in vols if v not in assigned]
    coords = mb.get_coords(mb.get_entities_by_type(root, types.MBVERTEX)).reshape(-1, 3)
    lo, hi = coords.min(0), coords.max(0)
    return dict(file=path, n_volumes=len(vols), n_surfaces=len(surfs), materials=by_mat,
                total_assigned_cm3=sum(m["volume_cm3"] for m in by_mat.values()),
                unassigned_volumes_cm3=unassigned, bbox_cm=[float(x) for x in (hi - lo)],
                negative_volumes=[float(x) for x in vol_of.values() if x < 0])


out = {k: analyse(p) for k, p in FILES.items()}
json.dump(out, open(f"{PAPER}/volumes.json", "w"), indent=1)
for k, r in out.items():
    print(k, r["n_volumes"], "vols", r["bbox_cm"], "total", round(r["total_assigned_cm3"], 1),
          "unassigned", [round(x, 1) for x in r["unassigned_volumes_cm3"]], "neg", r["negative_volumes"][:3])
    for m, d in sorted(r["materials"].items()):
        print(f"   {m:10s} {d['volume_cm3']:10.2f} cm3  ({d['n_volumes']} vols)")
