"""
Geometry of every earlier design version, read from its DAGMC mesh (no transport run).

For each version this writes
  * bounding box, number of volumes and surfaces, and the volume of each tagged material
    (divergence theorem over the facets, as in cell_volumes.py);
  * two section images, built by slicing the facets of every volume with a plane and filling each volume by an
    even-odd scanline rule: a horizontal section at mid-height and a vertical (x-z) section through the axis.
    Each pixel holds the index of its material in MATERIALS (0 = outside every volume).

The .h5m files are not in the repository (about 1 GB in total; each can be regenerated from the STEP file in
development/versions/<version>/). This script was run once on the machine that holds them, and its outputs are
committed: paper/season1/data/development_geometry.json and development_sections.npz.

Run with:  LD_PRELOAD=<moab>/lib/libMOAB.so /root/cad-to-openmc-env/bin/python development_geometry.py [H5M_ROOT]
H5M_ROOT holds the original run folders (default /root).
"""
import json
import os
import sys

import numpy as np
from pymoab import core, types

H5M_ROOT = sys.argv[1] if len(sys.argv) > 1 else "/root"
PAPER = os.environ.get("PAPER_DIR", os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = f"{PAPER}/season1/data"

# version label -> run folder (file name of the mesh is read from the folder's model/geometry XML)
VERSIONS = [("test", "reactor_test"), ("v1", "reactor_v1"), ("v2", "reactor_v2"), ("v3", "reactor_v3"),
            ("v5", "reactor_v5"), ("v6", "reactor_v6"), ("v7", "reactor_v7"), ("v8", "reactor_v8"),
            ("v8.5", "reactor_v8_5"), ("v9", "reactor_v9"), ("v10", "reactor_v10"), ("v10-2", "reactor_v10_v2"),
            ("v10+", "v10plus"), ("v10-3", "reactor_v10_v3"), ("v10-m", "reactor_v10_somum"), ("x", "somux"),
            ("v11", "reactor_v11"), ("v12", "reactor_v12"), ("final", "somuv4"), ("rbmk", "rbmkagain")]
MATERIALS = ["outside", "fuel", "clad", "h20", "pressure", "air", "d20", "graphite", "carrier", "ref", "part", "other"]
NPIX = 360


def mesh_file(folder):
    import glob
    import xml.etree.ElementTree as ET
    for x in ("model.xml", "geometry.xml"):
        p = f"{H5M_ROOT}/{folder}/{x}"
        if os.path.exists(p):
            for u in ET.parse(p).getroot().iter("dagmc_universe"):
                return f"{H5M_ROOT}/{folder}/{os.path.basename(u.get('filename'))}"
    for name in ("somuv4.h5m", "benchmark.h5m"):
        if os.path.exists(f"{H5M_ROOT}/{folder}/{name}"):
            return f"{H5M_ROOT}/{folder}/{name}"
    return sorted(glob.glob(f"{H5M_ROOT}/{folder}/*.h5m"))[0]


def mat_index(name):
    n = {"reflector": "ref", "press": "pressure"}.get(name.lower(), name.lower())
    if n.startswith("natural uranium") or n.startswith("uranium"):
        return MATERIALS.index("fuel")
    return MATERIALS.index(n) if n in MATERIALS else MATERIALS.index("other")


def slice_segments(tri, axis, c):
    """Segments where triangles (n,3,3) cross the plane x[axis] = c; returned as (m,2,2) in the other two axes."""
    d = tri[:, :, axis] - c
    s = np.sign(d)
    cross = (s.max(1) > 0) & (s.min(1) < 0)
    tri, d = tri[cross], d[cross]
    keep = [i for i in range(3) if i != axis]
    segs = []
    for a, b in ((0, 1), (1, 2), (2, 0)):
        da, db = d[:, a], d[:, b]
        m = (da * db) < 0
        t = np.where(m, da / np.where(m, da - db, 1.0), 0.0)
        p = tri[:, a] + t[:, None] * (tri[:, b] - tri[:, a])
        segs.append((m, p[:, keep]))
    pts = []
    for i in range(len(tri)):
        q = [sp[i] for m, sp in segs if m[i]]
        if len(q) == 2:
            pts.append(q)
    return np.array(pts).reshape(-1, 2, 2)


def scanline_fill(segs, u, v):
    """Even-odd fill of the closed outline `segs` on the pixel-centre grid u (columns) x v (rows)."""
    img = np.zeros((len(v), len(u)), dtype=bool)
    if len(segs) == 0:
        return img
    y0, y1 = segs[:, 0, 1], segs[:, 1, 1]
    x0, x1 = segs[:, 0, 0], segs[:, 1, 0]
    for j, y in enumerate(v):
        m = (np.minimum(y0, y1) <= y) & (np.maximum(y0, y1) > y)
        if not m.any():
            continue
        xs = np.sort(x0[m] + (y - y0[m]) * (x1[m] - x0[m]) / (y1[m] - y0[m]))
        for a, b in zip(xs[0::2], xs[1::2]):
            img[j, (u >= a) & (u < b)] = True
    return img


def analyse(path):
    mb = core.Core()
    mb.load_file(path)
    root = mb.get_root_set()
    t_dim = mb.tag_get_handle("GEOM_DIMENSION")
    t_cat = mb.tag_get_handle("CATEGORY")
    t_name = mb.tag_get_handle("NAME")
    t_sense = mb.tag_get_handle("GEOM_SENSE_2")
    vols = mb.get_entities_by_type_and_tag(root, types.MBENTITYSET, [t_dim], [np.array([3])])
    surfs = mb.get_entities_by_type_and_tag(root, types.MBENTITYSET, [t_dim], [np.array([2])])
    tris_of = {}
    for s in surfs:
        t = mb.get_entities_by_type(s, types.MBTRI)
        tris_of[s] = mb.get_coords(mb.get_connectivity(t)).reshape(-1, 3, 3) if len(t) else np.zeros((0, 3, 3))
    sint = {s: float(np.einsum("ij,ij->i", x[:, 0], np.cross(x[:, 1], x[:, 2])).sum() / 6.0) for s, x in tris_of.items()}
    mat_of = {}
    for g in mb.get_entities_by_type_and_tag(root, types.MBENTITYSET, [t_cat], [np.array(["Group"], dtype="S32")]):
        try:
            name = mb.tag_get_data(t_name, g, flat=True)[0]
        except RuntimeError:
            continue
        name = (name.decode() if isinstance(name, bytes) else str(name)).rstrip("\x00")
        if name.startswith("mat:") and name[4:].lower() != "graveyard":
            for m in mb.get_entities_by_type(g, types.MBENTITYSET):
                mat_of[m] = name[4:]
    vol, tri_v = {}, {}
    for v in vols:
        total, parts = 0.0, []
        for s in mb.get_child_meshsets(v):
            fwd, rev = mb.tag_get_data(t_sense, s, flat=True)[:2]
            total += sint[s] * (int(fwd == v) - int(rev == v))
            parts.append(tris_of[s])
        vol[v], tri_v[v] = total, np.vstack(parts)
    coords = mb.get_coords(mb.get_entities_by_type(root, types.MBVERTEX)).reshape(-1, 3)
    lo, hi = coords.min(0), coords.max(0)
    # sections
    zc = 0.5 * (lo[2] + hi[2]) + 0.0137
    yc = 0.5 * (lo[1] + hi[1]) + 0.0113
    pad = 0.02 * (hi - lo)
    secs = {}
    for key, axis, c, (ia, ib) in (("xy", 2, zc, (0, 1)), ("xz", 1, yc, (0, 2))):
        ext = [lo[ia] - pad[ia], hi[ia] + pad[ia], lo[ib] - pad[ib], hi[ib] + pad[ib]]
        span = max(ext[1] - ext[0], ext[3] - ext[2])
        nu = int(round(NPIX * (ext[1] - ext[0]) / span))
        nv = int(round(NPIX * (ext[3] - ext[2]) / span))
        u = np.linspace(ext[0], ext[1], nu, endpoint=False) + (ext[1] - ext[0]) / (2 * nu)
        w = np.linspace(ext[2], ext[3], nv, endpoint=False) + (ext[3] - ext[2]) / (2 * nv)
        img = np.zeros((nv, nu), dtype=np.uint8)
        for v in sorted(vols, key=lambda x: -abs(vol[x])):     # large volumes first, nested ones paint on top
            if v not in mat_of:
                continue
            fill = scanline_fill(slice_segments(tri_v[v], axis, c), u, w)
            img[fill] = mat_index(mat_of[v])
        secs[key] = dict(img=img, extent=[float(x) for x in ext], plane=float(c))
    by_mat = {}
    for v in vols:
        if v in mat_of:
            d = by_mat.setdefault(mat_of[v], dict(volume_cm3=0.0, n_volumes=0))
            d["volume_cm3"] += vol[v]
            d["n_volumes"] += 1
    return dict(n_volumes=len(vols), n_surfaces=len(surfs), n_triangles=int(sum(len(x) for x in tris_of.values())),
                bbox_lo_cm=[float(x) for x in lo], bbox_hi_cm=[float(x) for x in hi],
                bbox_cm=[float(x) for x in hi - lo], materials=by_mat,
                total_assigned_cm3=sum(d["volume_cm3"] for d in by_mat.values()),
                untagged_volumes=int(sum(1 for v in vols if v not in mat_of)),
                negative_volumes=int(sum(1 for v in vols if vol[v] < 0))), secs


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    meta, arrays = {}, {}
    for label, folder in VERSIONS:
        path = mesh_file(folder)
        info, secs = analyse(path)
        info.update(folder=folder, mesh_bytes=os.path.getsize(path))
        for key, s in secs.items():
            arrays[f"{label}__{key}"] = s["img"]
            info[f"{key}_extent_cm"] = s["extent"]
            info[f"{key}_plane_cm"] = s["plane"]
        meta[label] = info
        print(f"{label:6s} {info['n_volumes']:3d} vols {info['n_triangles']:7d} tris bbox "
              f"{[round(x, 2) for x in info['bbox_cm']]} mats {sorted(info['materials'])}")
    json.dump(dict(materials=MATERIALS, versions=meta), open(f"{OUT}/development_geometry.json", "w"), indent=1)
    np.savez_compressed(f"{OUT}/development_sections.npz", **arrays)
