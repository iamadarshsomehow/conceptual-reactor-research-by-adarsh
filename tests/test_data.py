"""Every committed data file matches its SHA-256 manifest."""
import hashlib

import pytest

from helpers import REPO


@pytest.mark.parametrize("folder", ["data/raw", "data/derived"])
def test_manifest(folder):
    root = REPO / folder
    entries = [ln.split(None, 1) for ln in (root / "MANIFEST.sha256").read_text().splitlines() if ln.strip()]
    assert entries
    bad = []
    for digest, name in entries:
        h = hashlib.sha256()
        with open(root / name.strip().lstrip("*"), "rb") as f:
            for chunk in iter(lambda: f.read(1 << 20), b""):
                h.update(chunk)
        if h.hexdigest() != digest:
            bad.append(name)
    assert not bad, bad
