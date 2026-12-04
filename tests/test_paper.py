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


def test_metrics_regenerate(tmp_path):
    shutil.copy(PAPER / "volumes.json", tmp_path / "volumes.json")
    r = subprocess.run([sys.executable, str(PAPER / "scripts" / "extract_metrics.py")], capture_output=True, text=True,
                       env={**os.environ, "PAPER_DIR": str(tmp_path)})
    assert r.returncode == 0, r.stderr[-2000:]
    diffs = diff_json(load(tmp_path / "extracted_metrics.json"), load(PAPER / "extracted_metrics.json"))
    assert not diffs, diffs[:10]


@pytest.mark.parametrize("tex", ["main.tex", "main_v2_draft.tex"])
def test_audit(tex):
    r = subprocess.run([sys.executable, str(PAPER / "scripts" / "audit_numbers.py"), tex], capture_output=True,
                       text=True, env={**os.environ, "PAPER_DIR": str(PAPER)})
    assert r.returncode == 0, r.stderr
    lines = r.stdout.splitlines()
    assert re.match(r"matched \d+ numbers", lines[0])
    unmatched = {ln.split()[0] for ln in lines[1:] if ln.strip()}
    assert unmatched <= AUDIT_ALLOWED, unmatched - AUDIT_ALLOWED


def test_volumes_close_the_cell():
    m = load(PAPER / "extracted_metrics.json")
    v = load(PAPER / "volumes.json")["proposed"]
    assert abs(v["total_assigned_cm3"] / m["geometry"]["cell_volume_cm3"] - 1) < 1e-4
    assert not v["negative_volumes"] and not v["unassigned_volumes_cm3"]
    assert sorted(v["materials"]) == m["geometry"]["material_tags"]
