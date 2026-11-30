.DEFAULT_GOAL := help
PYTHON ?= .venv/bin/python

.PHONY: help install run guide test check ml-research student-edition check-published-guide
help:
	@echo 'make student-edition  Build the synthetic student ZIP with every numbered lab'
	@echo 'make check-published-guide  Compare rebuilt guide text with the Git index'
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
	$(PYTHON) -m unittest discover -s tests -v
check: guide
	$(MAKE) test

# Full-precision CSV/CSV.GZ exports are intentionally not byte-compared.
check-published-guide:
	@set -e; set -- index.html capabilities.html lessons/ docs/financial-lab-review.md; \
		changed="$$(git diff --name-only -- "$$@")"; \
		new="$$(git ls-files --others --exclude-standard -- "$$@")"; \
		if [ -n "$$changed$$new" ]; then \
			printf '%s\n' 'Generated guide text differs from the Git index. Rebuild with make guide and stage the listed files.' >&2; \
			printf '%s\n' "$$changed" "$$new" | sed '/^$$/d' >&2; \
			exit 1; \
		fi
