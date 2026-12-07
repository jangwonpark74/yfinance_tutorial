# Publisher’s review and release notes

## What a buyer receives

**yfinance Quant Research Labs** is an offline Python course for independent learners who know basic arithmetic and want to evaluate a strategy from the underlying observations. Students can start with a two-row price table, or use the workbook checkpoints to enter at portfolio analysis or machine learning. They finish by reviewing a trading hypothesis, reconciling a simulated order to the cent and explaining their decision in a one-page memo.

The student ZIP contains 179 guided lessons, 44 optional comparison replays (223 numbered references in total), and 22 new cross-lab essential guides, with runnable Python and editable original inputs. The five-assignment workbook ends with a strategy audit and a ten-point rubric. The [quant trading practicum](../student_edition/trading_path.html) continues with seven assignments, two offline desk exercises and an editable research record. A learner can earn full marks for rejecting the strategy or halting a paper account. Reading the HTML requires only a browser. Running the examples requires Python 3.14 with the supplied environment. Internet access is needed for the initial dependency installation.

## Findings and changes

| Evidence from the teaching material | Consequence for a learner or publisher | Delivered change |
|---|---|---|
| The source course had topic tracks, a question and practical exercise per lab, with detailed financial cross-checks. It had no assessed sequence that connects those separate results into a single research decision. | Finishing 150 scripts is easy to count. It gives little evidence that a learner can spot a contaminated split or an unfair benchmark. | The workbook moves through price reading, missing data, portfolio accounting, forecast timing and strategy validation. Each assignment specifies an artifact, an observable check and a worked answer. |
| The first-run instructions assumed the author’s home folder. Introductory exercises sometimes required changing a live query, even for a learner who only wanted to practice a data concept. | A customer could follow the instructions correctly and still have the wrong path, different tickers or unavailable data. | The student starts from the extracted directory, replays original synthetic inputs, and passes an edited **copy** to `--input` without changing the answer key. `--practice` regenerates the classroom baseline. The [worked missing-price exercise](../student_edition/workbook.html#input-experiment) identifies exactly which outputs should change. |
| Lab 18 took the last 21 rows before validating uniqueness. Duplicating the first of exactly 21 distinct dates still yielded a complete scorecard. | An ambiguity in the input could disappear before coverage was measured. | The scorecard validates the full dated panel before selecting the window. A regression test reproduces the duplicate on the boundary. |
| Existing HTML, charts, CSVs and the instructor’s financial review contain values computed from Yahoo captures. Removing the samples directory alone would leave those values in the product. | The original source tree is unsuitable as the customer download without separate rights review. | The release builds every numbered lesson from original synthetic scenarios. The packager includes only named supporting files, reviewed numbered scripts, and newly generated student pages and fixtures. |
| The later labs repeatedly inspect related tickers, windows and strategies. Their results can be ranked after the fact. | A buyer could mistake a selected result or cash-heavy strategy for forecasting skill. | The capstone freezes one rule, compares cash and matched daily entry, stresses both trading accounts, and estimates uncertainty on paired session differences. The worked memo must decide whether the result warrants collecting new evidence. |

The [financial review](financial-lab-review.md) contains an interpretation check for every historical lab. The student edition instead computes the lessons on manufactured inputs. Its [goal-based routes](../index.html#shortlist) cover price bases, order reconciliation, forecast targets, portfolio tail risk, US–Korean volatility comparisons and [option-strategy tickets](option-strategy-desk.md). Replaying an example does not independently validate a risk model or establish a trading edge.

## Build and inspect the product

From the checkout, run:

```sh
uv sync --locked
make check
make student-edition
python student_edition/verify.py output/quant-research-student.zip
```

The verifier checks every packaged file against `CONTENTS.sha256.json` while
leaving the ZIP unextracted. It also prints the ZIP’s SHA-256; keep that value
separately when recording a release candidate. The embedded manifest is a
consistency check, not a signature: someone who can replace the ZIP can
replace its manifest too. The independent student-edition inventory tests
still establish which course files belong in the package. The offline checks also rebuild the same source in a fresh Python process with a different hash seed and require the two ZIPs to have identical SHA-256 digests. This checks reproducibility within a single locked runtime, not byte identity across Python versions or compression libraries.

To compare a candidate with a trusted release record, run
`python student_edition/verify.py output/quant-research-student.zip --expected-sha256 YOUR_RECORDED_DIGEST`
and substitute the 64 hexadecimal digits recorded separately. This fails if the
ZIP bytes differ even when the archive's own manifest is internally consistent.
The comparison does not authenticate an untrusted digest supplied alongside the ZIP.

Use **`output/quant-research-student.zip`** as the distribution candidate. Extract it to an empty folder, open `index.html` and follow the mastery workbook. The opening chart comes from the synthetic $106 high and $98 low. A build that displays historical prices in that exercise needs investigation.

| Component | Origin and publication scope |
|---|---|
| Lesson prose, Python examples, markup, styles and assignments | Selected from the course source or authored for the student edition. Confirm the publisher controls these works and choose the customer license and support terms before listing. |
| Classroom observations and results | Invented hand-checkable cases and seeded simulations in [practice_data.py](../examples/practice_data.py); the practicum also ships a separate [fictional auction and statement tape](../student_edition/auction_cases.csv). No parameters were fitted to vendor histories. Real symbol names serve as API/schema examples. Every distributed sample JSON identifies the scenario; synthetic CSV exports identify their source without a capture timestamp. |
| Dependencies | The ZIP contains project metadata and the lockfile. The learner installs third-party libraries from their distribution sources. Their respective licenses apply. |
| Historical captures and appendices | The local historical guide, sector comparisons, paper-based sector research, exports, screenshots and historical review are outside the student ZIP. Including these in another offering calls for separate evidence of distribution rights. |
| Optional live API examples | The course teaches the interface. Live service access and commercial market-data rights require the applicable provider permissions. See the [yfinance data-use notice](https://ranaroussi.github.io/yfinance/) and [Yahoo Terms of Service, Use of Services and Ownership and Reuse](https://legal.yahoo.com/us/en/yahoo/terms/otos/index.html?.intl=us&.lang=en). |

Use the [authoring and release prompts](course-author-prompts.md) to revise a lesson, audit timing, grade a capstone or prepare a future edition. Marketing claims can describe the delivered learning outcomes and reproducible exercises. Learner outcomes, sales conversion and superiority over other courses would require separate evidence.

## How to check the current 223-lab edition

- Compare both editions of [Lab 44](../lessons/44_earnings_reaction.html#limits). The prices and opening gaps differ; the warning about release timing and QQQ as a benchmark must not. Every numbered page links to its author's explanation of what the result cannot establish.
- Run [Lab 220](../lessons/220_committee_stress.html) from the extracted ZIP. Reconcile its cash call to the excess of stressed liability value over stressed assets, floored at zero. Use the synthetic marks in that edition; the [historical desk worksheet](institutional-desk.md) has a different set of observations and is not packaged.
- Run [Labs 221–223](../lessons/221_ticker_news.html) on the synthetic inputs. Check ticker-tagged publication times, abstentions in negated headlines, exact-title duplicates and the scored-coverage denominator; no historical Yahoo news is packaged.
- Run the [optional LLM-to-paper-ticket exercise](llm-news-trading.md) with `--practice` and `--practice-veto`. It ships only fictional news, labels and prices; its optional live path needs a separately configured API key and does not place orders.
- Run the [edited-input assignment](../student_edition/workbook.html#input-experiment) from the extracted ZIP. With a QQQ gap, three peers still have an excess return; with an SPY gap, none do. The CSV must say **Local experiment**, identify `classroom-v1` as its parent scenario and retain the input digest. The checkout's version instead identifies the parent capture. Neither exercise alters the answer key.
- `make check` checks the archive inventory, the local links and the published limits. Extraction is a separate release check: run the numbered scripts from the extracted directory, not the checkout, and look for **Original synthetic teaching data** in each result. The [earlier release records below](#verification-record-for-the-earlier-150-lab-release) are not fingerprints of the current ZIP.

## Risk-desk extension (154–157)

The student package runs the same attribution, forecast and backtest code on the classroom stock–bond panel. The historical research memo and the Yahoo captures are not packaged. [Numerical counterexamples](../tests/test_tail_risk_labs.py) cover tied losses, a hedging sleeve, shock timing, clustered hits and forecast severity.

## Checks for the earlier 153-lab edition

`make check` exercises the saved-data CLI for every numbered lesson and checks the exact synthetic archive inventory and its local links. The [new counterexamples](../tests/test_holding_period_labs.py) include a market in which every gain occurs overnight: a close-to-close forecast can be right about that gain and still lose the opening buyer both trading fees. The three new scripts also run from the extracted ZIP with **Original synthetic teaching data** as the source, without access to the checkout’s Yahoo samples.

## Verification record for the earlier 150-lab release

- The repository check passed 85 tests, including the historical replays, the new scorecard boundary case, archive member and link checks, source labels, and capstone arithmetic.
- All 150 numbered student scripts and the capstone ran from an independent extraction. A fresh locked runtime install on macOS with Python 3.14 also ran the printed beginner and capstone commands offline.
- Chromium opened the extracted files directly at 320, 390 and 1440 pixels. The lesson search, charts, lesson navigation and expandable worked memo completed at each width.
- Two builds with the same locked build environment produced byte-identical ZIPs. SHA-256 for the tested edition is `4607402794007b2feb8039e3fc163aba65eb9efa770b0d251549cc9645aed602`.
