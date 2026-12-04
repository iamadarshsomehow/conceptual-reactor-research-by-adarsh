"""Paper numbers: metrics regenerate identically from data/, and every result number in the .tex files is traced."""
import os
import re
import shutil
import subprocess
import sys

import pytest

from helpers import REPO, diff_json, load

PAPER = REPO / "paper"
# numbers in the text that are not results: literature constants, software/OS versions, CPU model, history count
AUDIT_ALLOWED = {"1.85", "2.25", "22.65", "668}{", "24.04", "7735"}
# the Season 1 report also prints the constants of the Biasi correlation and the ISO number of STEP
AUDIT_ALLOWED_SEASON1 = AUDIT_ALLOWED | {"0.7249", "1883}{", "3780", "10303"}


def test_metrics_regenerate(tmp_path):
    shutil.copy(PAPER / "volumes.json", tmp_path / "volumes.json")
    r = subprocess.run([sys.executable, str(PAPER / "scripts" / "extract_metrics.py")], capture_output=True, text=True,
                       env={**os.environ, "PAPER_DIR": str(tmp_path)})
    assert r.returncode == 0, r.stderr[-2000:]
    diffs = diff_json(load(tmp_path / "extracted_metrics.json"), load(PAPER / "extracted_metrics.json"))
    assert not diffs, diffs[:10]


@pytest.mark.parametrize("tex", ["main.tex", "main_v2_draft.tex", "season1/season1.tex"])
def test_audit(tex):
    r = subprocess.run([sys.executable, str(PAPER / "scripts" / "audit_numbers.py"), tex], capture_output=True,
                       text=True, env={**os.environ, "PAPER_DIR": str(PAPER)})
    assert r.returncode == 0, r.stderr
    lines = r.stdout.splitlines()
    assert re.match(r"matched \d+ numbers", lines[0])
    unmatched = {ln.split()[0] for ln in lines[1:] if ln.strip()}
    allowed = AUDIT_ALLOWED_SEASON1 if tex.startswith("season1") else AUDIT_ALLOWED
    assert unmatched <= allowed, unmatched - allowed


def test_volumes_close_the_cell():
    m = load(PAPER / "extracted_metrics.json")
    v = load(PAPER / "volumes.json")["proposed"]
    assert abs(v["total_assigned_cm3"] / m["geometry"]["cell_volume_cm3"] - 1) < 1e-4
    assert not v["negative_volumes"] and not v["unassigned_volumes_cm3"]
    assert sorted(v["materials"]) == m["geometry"]["material_tags"]


def test_season1_design_history():
    """The design history and run inventory quoted in the Season 1 report."""
    s1 = load(PAPER / "extracted_metrics.json")["season1"]
    h = s1["design_history"]
    assert (h["n_versions"], h["n_with_statepoint"], h["n_statepoints"]) == (18, 16, 21)
    assert (h["n_vacuum"], h["n_reflective"]) == (12, 4)
    assert max(h["k_vacuum_range"]) < 0.4 < 0.99 < min(h["k_reflective_range"])
    assert abs(h["final_design_k"] - load(PAPER / "extracted_metrics.json")["baseline_hex"]["k"]) < 1e-12
    inv = s1["run_inventory"]
    assert (inv["n_statepoints"], inv["n_main"], inv["n_development"]) == (54, 33, 21)
    assert inv["active_histories_total"] == sum(r["active_histories"] for r in inv["runs"])
    # every development statepoint listed in the inventory is in the design history
    dev = {r["path"] for r in inv["runs"] if r["group"] == "development"}
    hist = {f"development/{v['folder']}/{sp['file']}" for v in h["versions"] for sp in v["statepoints"]}
    assert dev == hist


def test_season1_tables_current(tmp_path):
    """The generated Season 1 tables match what make_tables_season1.py writes from the committed JSON."""
    out = tmp_path / "tables"
    r = subprocess.run([sys.executable, str(PAPER / "scripts" / "make_tables_season1.py")], capture_output=True,
                       text=True, env={**os.environ, "PAPER_DIR": str(PAPER), "S1_TABLES_OUT": str(out)})
    assert r.returncode == 0, r.stderr[-2000:]
    for f in sorted((PAPER / "season1" / "tables").glob("*.tex")):
        assert (out / f.name).read_text() == f.read_text(), f.name
