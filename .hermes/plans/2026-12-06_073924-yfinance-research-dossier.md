# Minimal Research Dossier Enhancement Implementation Plan

> **For Hermes:** Implemented locally on 2026-12-06 under the end-to-end architecture plan. The sections below preserve the original acceptance contract; see the execution record in the linked plan for actual verification and release caveats.

**End-to-end architecture review:** [2026-12-06_080042-yfinance-architecture-enhancements.md](2026-12-06_080042-yfinance-architecture-enhancements.md). This file remains the narrow practicum task; the broader review identifies a Python 3.14/CI mismatch, order-dependent focused-test imports, and a separate sector snapshot provenance gap. Fix the runtime contract before claiming a release, and use the explicit test path below for isolated ZIP tests.

**Goal:** Give a learner one reproducible decision memo from the *existing* synthetic desk practicum, without a new lab, research engine, data source, or machine-readable schema.

**Architecture:** Write `output/desk_practicum/decision_memo.md` beside the four unchanged CSVs. Format the same four in-memory tables the existing command exports; do not rerun selection, rebuild accounts, or manufacture `Ticker` and `Benchmark USD` columns for `account_summary`. The later ledger already contains all three balances the decision needs.

**Tech Stack:** Existing pandas, Python standard library, `unittest`, uv/Make; no dependency or CLI option.

---

## Review baseline · 2026-12-06 · `0977069`

Step 8 already publishes the worked answer (`student_edition/trading_path.html:35-39`), and the extracted-ZIP test already reconciles it to the packaged calculation (`tests/test_student_edition.py:2997-3027`). What is missing is a **portable answer for the learner’s actual run**, not another analysis. Step 12 deliberately withholds the conclusion from the independent reviewer.

Replayed `strategy_drill(practice_frame(136))` and `execution_drill()` locally. These are spot checks for the stock `classroom-v1` inputs, **not constants to put in the renderer**:

| Evidence | What the run actually shows |
|---|---|
| Search | Of Labs 136–138, Lab 138 wins 18 of 25 development weeks. Raw p = 0.022; Holm p = 0.065. Selected for replay does not mean it passed 0.05. |
| One development week | Lab 138, Jan 6–10, 2025: rule $10,000.00 → $10,000.00; daily entry $10,000.00 → $9,737.50. The rule gained **262.502 bp relative**, not dollars of profit. |
| One funded decision | July 18 signal → July 21 trade: 177 shares requested and filled; gross +$97.35, costs $9.82, net +$87.53, closing equity $10,087.53. |
| Later comparison | Dec 31, 2025: rule $9,490.44, daily entry $7,771.47, idle cash $10,000.00. The rule beat daily entry by $1,718.97 but lost $509.56 against cash. |
| Operational controls | `Position break`: +1 share; `Cash break`: −$0.01 (local minus statement). Both HALTs are independent fictional auction cases, **not** dated events in the strategy ledger. |

**Verification this review:** Five desk tests and the extracted-ZIP replay test passed. `make check-style` passed (299 Python files, 37 unchanged exemptions, zero failures). The earlier plan recorded 701 tests passing on its last full run; this review did not rerun the full suite. No memo has been implemented.

## 1. Render the decision from the evidence

**Files:** `student_edition/desk_practicum.py`, `tests/test_desk_practicum.py`.

Start with a failing test for `render_memo(trials, weeks, later, tickets) -> str`. Use the actual drill outputs; then vary a copied input to prove the memo follows it rather than repeating the published answer. Assert in the same test that formatting does not mutate the four input tables. The formatter needs four short sections, each with a relative link to its sibling CSV:

- **Selection** (`trials.csv`): list every registered Lab, identify the single `Selected` row, its development trade dates, raw and Holm p-values and the decision at the prespecified 5% threshold. Compare unrounded p-values; display three decimals. Reject zero/multiple selections, an empty later ledger or a ledger whose `Lab` differs from the selection. Never pick a runner-up.
- **Weekly evidence** (`development_weeks.csv`): cite the selected lab’s first `Week start`/`Week end` row and its `Active bp`. The one-sided sign test concerns non-tied weekly wins against daily entry and assumes independent weekly signs. It is not a probability of profit.
- **Later account** (`later_ledger.csv`): state the later window and compare the final row’s `Equity USD` separately with `Cash USD` and `Daily entry USD`. Subtract before rounding; display dollars to cents. Trace one row by `Signal date` → `Trade date` with allocation, requested/filled shares, costs, net and ending equity. Prefer the first fill; if none, report the first missed request, otherwise the first idle row. Exercise the two fallbacks using slices of the existing ledger or a small in-memory variation; never describe a zero fill as a trade.
- **Controls and disposition** (`tickets.csv`): list HALTs by `Case` and signed share/cash discrepancy. Read the current tickets, including the possibility of no HALTs; do not charge these discrepancies to the strategy. Use `PROVIDER` and `SCENARIO` for origin. Conclude **collect new evidence; no live-trading approval** regardless of the classroom outcome. The later dates are public, not a sealed holdout; the separate vintage exercise supplies no input to this rule.

Run `.venv/bin/python -m unittest discover -s tests -p 'test_desk_practicum.py' -v` before and after the change. Keep the existing future-price and missing-session tests; the formatter does not need another strategy backtest.

## 2. Deliver the memo without giving away the independent exercise

**Files:** `student_edition/desk_practicum.py:105-117`, `tests/test_student_edition.py:2997-3027`, `student_edition/trading_path.html:16-19,59-63`, `README.md:30`.

1. Extend `test_practitioner_drills_run_from_the_extracted_course`. First observe it fail on the absent memo. From the extracted run, require the four original CSVs and the UTF-8 memo; reconcile its selected lab, dated transaction, closing balances and HALT cases to the **CSV rows read by the test**. Keep the existing published-answer checks. Do not snapshot the whole prose.
2. Render after both drills succeed, before replacing any outputs. Keep the CSV-writing loop intact; write the memo beside the CSVs and update the terminal inventory. The command, working directory and overwrite behavior stay the same. The ZIP already ships the script, inputs and worksheet: no `build.py` or archive allowlist change.
3. In the README and practicum setup, name `decision_memo.md` as a **generated worked answer**, not a pre-existing download (use a code path, not a static HTML link). Keep the worksheet blank. In step 12, hand the reviewer the four CSVs **without the memo**; compare conclusions only after independent reconciliation.

**Focused ZIP gate, from repo root:** `PYTHONPATH=.:examples .venv/bin/python -m unittest discover -s tests -p 'test_student_edition.py' -k test_practitioner_drills_run_from_the_extracted_course -v`. Isolated discovery without `examples` fails at the existing `practice_data` import before it tests the package. This gate already builds, extracts and runs the real student ZIP.

**Final gates:** `make check-style`, then `make check` (includes `make test`), `make check-published-guide`, `make student-edition` and `.venv/bin/python student_edition/verify.py output/quant-research-student.zip`. The current desk script and its unit test have hash-based Ruff/Black exemptions: bring those touched files into compliance, do not refresh the baseline or reformat unrelated files. Finish with `git diff --check` and `git status --short`; no commit.

**Done when:** A learner can use the unchanged offline command in an extracted ZIP, reproduce the memo’s week, trade, endpoint comparisons and independent account breaks from the four CSVs, and still give a peer a blind exercise. No new labs, historical data, schemas, runners or market-performance claims.
