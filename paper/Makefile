# Rebuild chain for the paper. Run from paper/.  Reads only retained outputs in ../data/raw (no OpenMC runs).
#   make            metrics -> figures -> audit -> pdf (v2 draft)
#   make volumes    DAGMC cell volumes (needs pymoab; volumes.json is committed, so this is optional)
#   make pdf-v1     rebuild the frozen v1 paper (main.pdf)
#   make season1    metrics -> Season 1 tables and figures -> audit -> season1/season1.pdf
#   make devgeom    sections and volumes of the earlier design versions (needs pymoab and the .h5m meshes;
#                   season1/data/development_geometry.json is committed, so this is optional)
# Override the interpreters if your environments live elsewhere, e.g. make PY=python3

PY      ?= /root/nuclear-env/bin/python
MOAB_PY ?= /root/cad-to-openmc-env/bin/python
export DATA_ROOT ?= $(abspath ../data/raw)
export PAPER_DIR := $(CURDIR)
DRAFT   ?= main_v2_draft

.PHONY: all metrics volumes figures audit audit-v1 pdf pdf-v1 check-data clean \
        season1 season1-tables season1-figures season1-audit season1-pdf devgeom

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

devgeom:
	LD_PRELOAD=$${MOAB_LIB:-/usr/local/lib/libMOAB.so} $(MOAB_PY) scripts/development_geometry.py $${DEV_ROOT:-/root}

season1: metrics season1-tables season1-figures season1-audit season1-pdf

season1-tables:
	$(PY) scripts/make_tables_season1.py

season1-figures:
	$(PY) scripts/make_figures_season1.py

season1-audit:
	python3 -I scripts/audit_numbers.py season1/season1.tex --weak --provenance season1/provenance.csv

season1-pdf:
	cd season1 && pdflatex -interaction=nonstopmode season1 >/dev/null; bibtex season1 >/dev/null; \
	pdflatex -interaction=nonstopmode season1 >/dev/null; pdflatex -interaction=nonstopmode season1 | grep -E "Output written|Warning.*undefined" || true

clean:
	rm -f *.aux *.log *.bbl *.blg *.out *.toc *.synctex.gz *.fls *.fdb_latexmk
	cd season1 && rm -f *.aux *.log *.bbl *.blg *.out *.toc *.lof *.lot *.synctex.gz build.log
