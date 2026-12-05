"""The committed thermal scripts reproduce the committed thermal outputs (no OpenMC involved)."""
import json
import os
import subprocess
import sys

import pytest
import yaml

from helpers import REPO, diff_json, load

CHANNEL = REPO / "thermal_hydraulics" / "src" / "channel.py"
RUNS = [
    "data/raw/thermal",                              # original base case, 0.40 m (summary.json at the top level)
    "data/raw/thermal/cases/hot_1.2",
    "data/derived/thermal_L035/cases/base",           # rerun at the 35 cm fuel length
    "data/derived/thermal_L035_endcorr/cases/base",   # plus end-layer correction
    "data/derived/thermal_map_check/L035_endcorr",    # with the retained baseline tally
    "data/derived/thermal_verification",              # uniform power, single phase (closed-form check)
]


def _local(path, cfg_dir):
    """Resolve a power-map path from a committed config on this machine."""
    if not os.path.isabs(path):
        return str((cfg_dir / path).resolve())
    if os.path.exists(path):
        return path
    for marker, base in (("/data/", REPO / "data"), ("/thermal/", REPO / "data" / "raw" / "thermal")):
        if marker in path:
            return str(base / path.split(marker, 1)[1])
    return path


@pytest.mark.parametrize("folder", RUNS)
def test_channel_reproduces_summary(folder, tmp_path):
    src = REPO / folder
    cfg = yaml.safe_load(open(src / "config.yaml"))
    cfg["power_shape"]["power_map_csv"] = _local(cfg["power_shape"]["power_map_csv"], src)
    (tmp_path / "config.yaml").write_text(yaml.safe_dump(cfg, sort_keys=False))
    r = subprocess.run([sys.executable, str(CHANNEL), "config.yaml"], cwd=tmp_path, capture_output=True, text=True,
                       env={**os.environ, "CHANNEL_NOPLOT": "1"})
    assert r.returncode == 0, r.stderr[-2000:]
    diffs = diff_json(load(tmp_path / "summary.json"), load(src / "summary.json"), rtol=1e-6)
    assert not diffs, diffs[:10]


def test_end_layer_correction_is_opt_in():
    """Without the two optional keys the original layer mapping is used (the 0.40 m results depend on it)."""
    sys.path.insert(0, str(CHANNEL.parent))
    import channel  # noqa: E402
    cfg = yaml.safe_load(open(REPO / "thermal_hydraulics" / "config" / "config.yaml"))
    assert "fuel_z_range_cm" not in cfg["power_shape"] and "mesh_z_range_cm" not in cfg["power_shape"]
    q, pos = channel.axial_layers_fuel_overlap(str(REPO / "data/raw/thermal/power_map.csv"), [-2.5, 37.5], [0.0, 35.0])
    assert len(q) == 18 and abs(q.mean() - 1) < 1e-12 and pos[0] > 0 and pos[-1] < 1
