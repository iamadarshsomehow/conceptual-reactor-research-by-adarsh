"""
Phase 5 numeric audit: every number in main.tex is matched against extracted_metrics.json
(any value, at the precision written, allowing sign and pcm/percent/K-C conversions).
Unmatched numbers are printed with context for manual review.
Run with: python3 audit_numbers.py
"""
import json
import os
import re
import sys

PAPER = os.environ.get("PAPER_DIR", os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
M = json.load(open(f"{PAPER}/extracted_metrics.json"))

vals = []


def walk(x):
    if isinstance(x, bool):
        return
    if isinstance(x, (int, float)):
        vals.append(float(x))
    elif isinstance(x, str):
        for t in re.findall(r"-?\d+\.?\d*(?:e-?\d+)?", x):
            try:
                vals.append(float(t))
            except ValueError:
                pass
    elif isinstance(x, dict):
        for v in x.values():
            walk(v)
    elif isinstance(x, list):
        for v in x:
            walk(v)


walk(M)
cand = set()
for v in vals:
    for w in (v, -v, v * 100, v / 100, v * 1e3, v / 1e3, v * 1e5, v - 273.15, v + 273.15, v / 60, 1 - v, 100 * (1 - v)):
        cand.add(w)
cand = sorted(cand)

TEX = f"{PAPER}/{sys.argv[1] if len(sys.argv) > 1 else 'main.tex'}"
tex = open(TEX).read()
# inline \input{...} files (relative to the .tex file); main.tex and main_v2_draft.tex have none
tex = re.sub(r"\\(?:tab)?input\{([^}]*)\}", lambda m: open(os.path.join(os.path.dirname(TEX), m.group(1) + ("" if m.group(1).endswith(".tex") else ".tex"))).read(), tex)
body = tex[tex.index(r"\begin{abstract}"):tex.index(r"\bibliographystyle")]
# drop labels, refs, cites, file names, urls and comment lines
body = re.sub(r"%.*", "", body)
body = re.sub(r"\\(label|ref|eqref|citep?|url|includegraphics(\[[^\]]*\])?|begin|end)\{[^}]*\}", " ", body)
body = re.sub(r"\[width=[^\]]*\]", " ", body)

ok, bad = 0, []
for m in re.finditer(r"(?<![A-Za-z_\\])-?\d[\d,{}]*\.?\d*(?:e-?\d+)?", body):
    raw = m.group(0)
    txt = raw.replace("{,}", "").replace(",", "").replace("{", "").replace("}", "")
    try:
        x = float(txt)
    except ValueError:
        continue
    dec = len(txt.split(".")[1]) if "." in txt and "e" not in txt else 0
    tol = 0.5 * 10 ** (-dec) + 1e-12
    if "e" in txt:
        tol = abs(x) * 0.05
    if any(abs(c - x) <= tol for c in cand):
        ok += 1
    else:
        ctx = body[max(0, m.start() - 50):m.end() + 30].replace("\n", " ")
        bad.append((raw, ctx))

print(f"matched {ok} numbers; {len(bad)} unmatched (review below)")
seen = set()
for raw, ctx in bad:
    key = (raw, ctx[40:70])
    if key in seen:
        continue
    seen.add(key)
    print(f"  {raw:>10}  ...{ctx}...")
