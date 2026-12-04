"""Shared helpers for the regression tests."""
import json
import math
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


def diff_json(a, b, rtol=1e-9, path=""):
    """List of differences between two JSON trees. Floats compare with a relative tolerance;
    strings holding absolute paths (machine-specific) are ignored."""
    out = []
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a or k not in b:
                out.append(f"{path}/{k}: missing on one side")
            else:
                out += diff_json(a[k], b[k], rtol, f"{path}/{k}")
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            out.append(f"{path}: length {len(a)} vs {len(b)}")
        else:
            for i, (x, y) in enumerate(zip(a, b)):
                out += diff_json(x, y, rtol, f"{path}[{i}]")
    elif isinstance(a, float) or isinstance(b, float):
        if not (isinstance(a, (int, float)) and isinstance(b, (int, float))):
            out.append(f"{path}: {a!r} vs {b!r}")
        elif not (math.isclose(a, b, rel_tol=rtol, abs_tol=1e-12) or (math.isnan(a) and math.isnan(b))):
            out.append(f"{path}: {a!r} vs {b!r}")
    elif isinstance(a, str) and isinstance(b, str) and ("/" in a and a.startswith(("/", "C:"))):
        pass
    elif a != b:
        out.append(f"{path}: {a!r} vs {b!r}")
    return out


def load(p):
    with open(p) as f:
        return json.load(f)
