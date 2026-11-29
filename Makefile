PYTHON := .venv/bin/python
PYTEST := $(PYTHON) -m pytest

.PHONY: validate test test-core

validate:
	$(PYTHON) scripts/validate.py

test:
	$(PYTEST) tests/ -v --tb=short

test-core:
	$(PYTEST) tests/ -v --tb=short -m "not integration"
