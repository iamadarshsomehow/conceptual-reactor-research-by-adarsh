# Rebuild chain for the paper. Run from paper/.  Reads only retained outputs in ../data/raw (no OpenMC runs).
#   make            metrics -> figures -> audit -> pdf (v2 draft)
#   make volumes    DAGMC cell volumes (needs pymoab; volumes.json is committed, so this is optional)
#   make pdf-v1     rebuild the frozen v1 paper (main.pdf)
# Override the interpreters if your environments live elsewhere, e.g. make PY=python3

PY      ?= /root/nuclear-env/bin/python
MOAB_PY ?= /root/cad-to-openmc-env/bin/python
export DATA_ROOT ?= $(abspath ../data/raw)
export PAPER_DIR := $(CURDIR)
DRAFT   ?= main_v2_draft

.PHONY: all metrics volumes figures audit audit-v1 pdf pdf-v1 check-data clean

all: metrics figures audit pdf

check-data:
	cd $(DATA_ROOT) && sha256sum -c --quiet MANIFEST.sha256 && echo "data/raw checksums OK"

volumes:
	$(MOAB_PY) scripts/cell_volumes.py

metrics:
	$(PY) scripts/extract_metrics.py

figures:
	$(PY) scripts/make_figures.py
	$(PY) scripts/make_figures_v2.py

audit:
	python3 -I scripts/audit_numbers.py $(DRAFT).tex

audit-v1:
	python3 -I scripts/audit_numbers.py main.tex

pdf:
	pdflatex -interaction=nonstopmode $(DRAFT) >/dev/null; bibtex $(DRAFT) >/dev/null; \
	pdflatex -interaction=nonstopmode $(DRAFT) >/dev/null; pdflatex -interaction=nonstopmode $(DRAFT) | grep -E "Output written|Warning.*undefined" || true

pdf-v1:
	$(MAKE) pdf DRAFT=main

clean:
	rm -f *.aux *.log *.bbl *.blg *.out *.toc *.synctex.gz *.fls *.fdb_latexmk
