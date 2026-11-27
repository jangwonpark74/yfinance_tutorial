.DEFAULT_GOAL := help
PYTHON ?= .venv/bin/python

.PHONY: help install run guide test check
help:
	@printf '%s\n' 'make install  Install the locked environment (uv)' 'make run      Replay all numbered labs in order; no network' 'make guide    Rebuild the static HTML guide from saved samples' 'make test     Run the offline course checks' 'make check    Rebuild the guide and run all checks'
install:
	uv sync --locked
run:
	@set -e; for example in examples/[0-9][0-9]_*.py examples/[0-9][0-9][0-9]_*.py; do \
		printf '\n==> %s\n' "$$example"; \
		$(PYTHON) "$$example"; \
	done
guide:
	$(PYTHON) build_site.py
test:
	$(PYTHON) -m unittest discover -s tests -v
check: guide
	$(MAKE) test
