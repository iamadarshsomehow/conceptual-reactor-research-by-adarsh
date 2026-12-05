"""
Numeric audit: every number in a paper's LaTeX source (with its \\input sections and \\tabinput tables) is matched
against extracted_metrics.json: any value, at the precision written, directly or after a sign change or a
pcm/percent/kilo/milli, K-C, s-min or complement (1-v) conversion. Unmatched numbers are printed with context for
manual review.

    python3 audit_numbers.py [paper.tex] [--weak] [--provenance out.csv]

--weak        also list, on stderr, numbers of two or fewer significant figures that matched only through a
              conversion, so that chance matches can be reviewed by hand
--provenance  write a CSV with, for every number, the JSON path and conversion that matched it
"""
import argparse
import bisect
import csv
import json
import os
import re
import sys

PAPER = os.environ.get("PAPER_DIR", os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
M = json.load(open(f"{PAPER}/extracted_metrics.json"))

ap = argparse.ArgumentParser(description="numeric audit of a paper against extracted_metrics.json")
ap.add_argument("tex", nargs="?", default="main.tex")
ap.add_argument("--weak", action="store_true")
ap.add_argument("--provenance", default="")
args = ap.parse_args()

vals = []  # (value, json path)


def walk(x, path):
    if isinstance(x, bool):
        return
    if isinstance(x, (int, float)):
        vals.append((float(x), path))
    elif isinstance(x, str):
        for t in re.findall(r"-?\d+\.?\d*(?:e-?\d+)?", x):
            try:
                vals.append((float(t), path + "[str]"))
            except ValueError:
                pass
    elif isinstance(x, dict):
        for k, v in x.items():
            walk(v, f"{path}.{k}" if path else str(k))
    elif isinstance(x, list):
        for i, v in enumerate(x):
            walk(v, f"{path}[{i}]")


walk(M, "")
# conversions: direct (rank 0), scaling (1), K/C and s/min (2), complements (3); the lowest rank wins
CONV = [("", 0, lambda v: v), ("neg", 0, lambda v: -v), ("x100", 1, lambda v: v * 100), ("/100", 1, lambda v: v / 100),
        ("x1e3", 1, lambda v: v * 1e3), ("/1e3", 1, lambda v: v / 1e3), ("x1e5", 1, lambda v: v * 1e5),
        ("/1e6", 1, lambda v: v / 1e6), ("K->C", 2, lambda v: v - 273.15), ("C->K", 2, lambda v: v + 273.15),
        ("s->min", 2, lambda v: v / 60), ("1-v", 3, lambda v: 1 - v), ("100(1-v)", 3, lambda v: 100 * (1 - v))]
cand = sorted((f(v), rank, name, p) for v, p in vals for name, rank, f in CONV)
keys = [c[0] for c in cand]


def best_match(x, tol):
    lo, hi = bisect.bisect_left(keys, x - tol), bisect.bisect_right(keys, x + tol)
    if lo >= hi:
        return None
    return min(cand[lo:hi], key=lambda c: (c[1], abs(c[0] - x), len(c[3])))


TEX = f"{PAPER}/{args.tex}"
tex = open(TEX).read()
# inline \input{...} and \tabinput{...} files (relative to the .tex file), recursively; main.tex has none
pat = re.compile(r"\\(?:tab)?input\{([^}]*)\}")
for _ in range(5):
    tex, n = pat.subn(lambda m: open(os.path.join(os.path.dirname(TEX), m.group(1) + (
        "" if m.group(1).endswith(".tex") else ".tex"))).read(), tex)
    if not n:
        break
body = tex[tex.index(r"\begin{abstract}"):tex.index(r"\bibliographystyle")]
# drop labels, refs, cites, file names, urls and comment lines
body = re.sub(r"(?<!\\)%.*", "", body)
body = re.sub(r"\\(label|ref|eqref|citep?|url|includegraphics(\[[^\]]*\])?|begin|end)\{[^}]*\}", " ", body)
body = re.sub(r"\[width=[^\]]*\]", " ", body)
# a\times10^{n} -> aEn (an exact power of ten, checked at the precision of the mantissa)
body = re.sub(r"(\d+\.?\d*)\s*\\times\s*10\^\{?(-?\d+)\}?", r"\1E\2", body)


def sigfigs(txt):
    d = re.split("[eE]", txt.lstrip("-"))[0].replace(".", "").lstrip("0")
    return max(len(d), 1)


ok, bad, prov, weak = 0, [], [], []
for m in re.finditer(r"(?<![A-Za-z_\\])-?\d[\d,{}]*\.?\d*(?:[eE]-?\d+)?", body):
    raw = m.group(0)
    # \SIrange{a}{b} and \frac{a}{b}: check each number on its own
    parts = [p for p in raw.split("}{")] if "}{" in raw else [raw]
    for part in parts:
        txt = part.replace("{,}", "").replace(",", "").replace("{", "").replace("}", "")
        if not txt or txt == "-":
            continue
        try:
            x = float(txt)
        except ValueError:
            continue
        if "E" in txt:  # from a\times10^{n}: half a unit in the last digit of the mantissa
            man, ex = txt.split("E")
            dec = len(man.split(".")[1]) if "." in man else 0
            tol = 0.5 * 10 ** (int(ex) - dec) * (1 + 1e-9)
        else:
            dec = len(txt.split(".")[1]) if "." in txt and "e" not in txt else 0
            tol = 0.5 * 10 ** (-dec) + 1e-12
            if "e" in txt:
                tol = abs(x) * 0.05
        hit = best_match(x, tol)
        ctx = body[max(0, m.start() - 50):m.end() + 30].replace("\n", " ")
        if hit:
            ok += 1
            prov.append((txt, hit[3], hit[2] or "direct", ctx[35:95].strip()))
            if hit[1] > 0 and sigfigs(txt) <= 2:
                weak.append((txt, hit[3], hit[2], ctx))
        else:
            bad.append((txt, ctx))

print(f"matched {ok} numbers; {len(bad)} unmatched (review below)")
seen = set()
for raw, ctx in bad:
    key = (raw, ctx[40:70])
    if key in seen:
        continue
    seen.add(key)
    print(f"  {raw:>10}  ...{ctx}...")

if args.weak:
    print(f"\n{len(weak)} numbers of <=2 significant figures matched only through a conversion:", file=sys.stderr)
    for txt, path, conv, ctx in weak:
        print(f"  {txt:>8}  {conv:>8}  {path:<60}  ...{ctx[30:100]}...", file=sys.stderr)
if args.provenance:
    with open(os.path.join(PAPER, args.provenance), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["number", "json_path", "conversion", "context"])
        w.writerows(prov)
