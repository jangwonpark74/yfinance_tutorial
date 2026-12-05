.DEFAULT_GOAL := help
PYTHON ?= .venv/bin/python

.PHONY: help install run guide test check ml-research student-edition check-published-guide check-style check-style-strict
help:
	@echo 'make student-edition  Build the synthetic student ZIP with every numbered lab'
	@echo 'make check-published-guide  Compare rebuilt guide text with the Git index'
	@echo 'make check-style  Run Ruff and Black on all Python sources; reject new violations'
	@echo 'make check-style-strict  Report every existing Python style violation'
	@printf '%s\n' 'make install  Install the locked environment (uv)' 'make run      Replay all numbered labs in order; no network' 'make ml-research  Run the paper-based sector ML experiment offline' 'make guide    Rebuild the static HTML guide from saved samples' 'make test     Run the offline course checks' 'make check    Rebuild the guide and run all checks'
install:
	uv sync --locked
run:
	@set -e; for example in examples/[0-9][0-9]_*.py examples/[0-9][0-9][0-9]_*.py; do \
		printf '\n==> %s\n' "$$example"; \
		$(PYTHON) "$$example"; \
	done
guide:
	$(PYTHON) build_site.py
student-edition:
	$(PYTHON) student_edition/build.py
ml-research:
	$(PYTHON) examples/ml_research.py
test:
	PYTHONPATH=$(CURDIR):$(CURDIR)/examples $(PYTHON) -m unittest discover -s tests -v
check: guide
	$(MAKE) test

check-published-guide:
	$(PYTHON) check_published_guide.py

check-style:
	$(PYTHON) check_python_style.py

check-style-strict:
	$(PYTHON) check_python_style.py --strict
