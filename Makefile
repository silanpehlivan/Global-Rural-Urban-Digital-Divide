# Global Rural-Urban Digital Divide - task runner
# Windows (no make): run the python commands shown under each target in PowerShell.

ifeq ($(OS),Windows_NT)
PY ?= .venv/Scripts/python.exe
else
PY ?= .venv/bin/python
endif

.PHONY: setup test test-fast run-sample run-full notebooks build-deliverables license-audit clean all

setup:
	python -m venv .venv
	$(PY) -m pip install --upgrade pip
	$(PY) -m pip install -r requirements.txt

test:
	$(PY) -m pytest -q

test-fast:
	$(PY) -m pytest -q -m "not slow"

run-sample:
	$(PY) -m src.pipeline --mode sample

run-full:
	$(PY) -m src.pipeline --mode full

notebooks:
	$(PY) scripts/build_notebooks.py --execute

build-deliverables:
	$(PY) scripts/build_deliverables.py

license-audit:
	$(PY) -m src.utils.license_guard --audit outputs deliverables/canva_assets

all: test run-sample notebooks build-deliverables license-audit

clean:
	rm -rf data/processed outputs spark-warehouse .pytest_cache
