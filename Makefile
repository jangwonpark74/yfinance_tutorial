.DEFAULT_GOAL := help
PYTHON ?= .venv/bin/python
TEST_WORKERS ?= 3
TEST_PATH = $(CURDIR):$(CURDIR)/examples:$(CURDIR)/tests
OTHER_TESTS := $(patsubst tests/%.py,%,$(filter-out tests/test_makefile.py tests/test_student_edition.py,$(wildcard tests/test*.py)))

.PHONY: help install run run-all guide test test-serial test-makefile test-student-edition test-rest check ml-research llm-news-practice llm-news-live student-edition check-published-guide check-style check-style-strict
help:
	@echo 'make student-edition  Build the synthetic student ZIP with every numbered lab'
	@echo 'make check-published-guide  Compare rebuilt guide text with the Git index'
	@echo 'make check-style  Run Ruff and Black on all Python sources; reject new violations'
	@echo 'make check-style-strict  Report every existing Python style violation'
	@echo 'make llm-news-practice  Run fictional LLM-to-paper-ticket examples offline'
	@echo 'make llm-news-live      Fetch MSFT news and call OpenAI (OPENAI_API_KEY required)'
	@printf '%s\n' 'make install      Install the locked environment (uv)' 'make run          Replay the 179 guided labs offline' 'make run-all      Replay all 223 labs, including archived comparisons' 'make ml-research  Run the paper-based sector ML experiment offline' 'make guide        Rebuild the static HTML guide and 22 essential guides' 'make test         Run offline course checks (3 independent suites in parallel)' 'make test-serial  Run the original single-process unittest discovery' 'make check        Rebuild the guide, then run parallel offline checks'
install:
	uv sync --locked
run:
	PYTHONPATH=$(CURDIR) $(PYTHON) -m examples.run_primary
run-all:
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
llm-news-practice:
	$(PYTHON) examples/llm_news_trading.py --practice --csv output/llm_news_practice.csv --ticket-csv output/llm_paper_ticket_practice.csv
llm-news-live:
	$(PYTHON) examples/llm_news_trading.py --live
test:
	@$(MAKE) --no-print-directory -j$(TEST_WORKERS) test-makefile test-student-edition test-rest
test-serial:
	PYTHONPATH=$(CURDIR):$(CURDIR)/examples $(PYTHON) -m unittest discover -s tests -v
test-makefile:
	PYTHONPATH=$(TEST_PATH) $(PYTHON) -m unittest -q test_makefile
test-student-edition:
	PYTHONPATH=$(TEST_PATH) $(PYTHON) -m unittest -q test_student_edition
test-rest:
	PYTHONPATH=$(TEST_PATH) $(PYTHON) -m unittest -q $(OTHER_TESTS)
check: guide
	$(MAKE) test

check-published-guide:
	$(PYTHON) check_published_guide.py

check-style:
	$(PYTHON) check_python_style.py

check-style-strict:
	$(PYTHON) check_python_style.py --strict
