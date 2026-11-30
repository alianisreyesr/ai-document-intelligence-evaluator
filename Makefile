.PHONY: run test lint typecheck report

PYTHON ?= python3

run:
	docker compose up --build

test:
	$(PYTHON) -m pytest -q --cov=app --cov-report=term-missing --cov-fail-under=90

lint:
	$(PYTHON) -m ruff check .

typecheck:
	$(PYTHON) -m mypy

report:
	$(PYTHON) -m app.report --input data/evaluation_cases.json --output reports/evaluation-dashboard.html
