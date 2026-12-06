# yfinance Quant Research Labs

A local, executable course with **220 labs** for yfinance **1.8.0**. New here? [Read your first price bar](lessons/01_first_bars.html), then [change one input and check the result](student_edition/workbook.html#input-experiment). If you already work with market data, [choose labs by goal](index.html#shortlist), [compare SPY option IV with trailing RV](lessons/182_chain_iv_vs_rv.html), [study VIX and Korean volatility](lessons/76_vix_implied_move.html), or browse the [complete lesson index](index.html#course). The labs and [capability map](capabilities.html) open from disk without a server or API key.

Equations are authored in LaTeX and compiled to native MathML for both HTML editions, with no external scripts or fonts. See [authoring equations](docs/equation-authoring.md) for syntax and rebuilding.

## Which labs should I take?

| Goal | Recommended order | What you should be able to show |
|---|---|---|
| **Learn yfinance** | [01 Bars](lessons/01_first_bars.html) → [02 Dividends](lessons/02_prices_and_dividends.html) → [03 Batch downloads](lessons/03_batch_returns.html) → [15 Bar quality](lessons/15_bar_audit.html) → [125 Return labels](lessons/125_execution_labels.html) | Take a field-by-ticker download and explain which prices measure a holder’s return and which prices can stand in for an entry and exit. |
| **Backtest a quantitative rule** | [47 Drawdown](lessons/47_drawdown.html) → [08 Overnight vs session](lessons/08_overnight_session.html) → [113 Signal delay](lessons/113_trend_delay.html) → [126 Turnover](lessons/126_drift_turnover.html) → [130 Trend tickets](lessons/130_trend_tickets.html) | Reconcile one dated order to closing cash, including both fees. Compare the account with cash and a daily-entry account using identical execution. |
| **Evaluate ML for trading** | [122 Purged labels](lessons/122_purged_labels.html) → [132 Ridge vs a baseline](lessons/132_ridge_returns.html) → [136 Walk-forward scores](lessons/136_walkforward_probabilities.html) → [138 Fee hurdle](lessons/138_ridge_cost_hurdle.html) → [137 Forecast target audit](lessons/137_forecast_target_audit.html) | Using Lab 130’s execution convention, compare two forecasts against the *same* daytime outcomes, then check whether the more accurate forecast earned more after fees. |
| **Audit a portfolio risk model** | [72 Attribute ES](lessons/72_tail_contributions.html) → [73 Forecast losses](lessons/73_filtered_tail.html) → [74 Check breach clusters](lessons/74_breach_clusters.html) → [75 Score VaR and ES](lessons/75_joint_tail_score.html) | Explain which holding drives a 60/40 portfolio’s tail, then decide whether volatility filtering improves on raw history. Use the [worked risk-desk memo](docs/tail-risk-desk.md) to check your reasoning. |
| **Interpret VIX and Korean volatility** | [76 VIX implied move](lessons/76_vix_implied_move.html) → [77 KOSPI realized range](lessons/77_kospi_realized_range.html) → [78 VKOSPI vs subsequent variance](lessons/78_vkospi_forward_variance.html) → [79 VIX at the Seoul close](lessons/79_vix_at_seoul_close.html) | Translate a volatility quote into a move size, distinguish the KOSPI Composite from the KOSPI 200 underlying, and write a dated US–Korea comparison without using the later US close. See the [worked volatility note](docs/volatility-measures.md). |
| **Price an option strategy** | [182 Compare ATM IV and trailing RV](lessons/182_chain_iv_vs_rv.html) → [183 Long straddle](lessons/183_long_straddle.html) → [184 Short iron condor](lessons/184_credit_iron_condor.html) → [185 Protective collar](lessons/185_protective_collar.html) | Stress a straddle at an RV-sized move, find the worst condor wing and compare hedged with unhedged shares. Use the [ticket worksheet](docs/option-strategy-desk.md) to separate premiums, entry fees and hypothetical expiry P/L. |

**Why this shortlist?** Company statements and estimates in Labs 19–45, and option chains in Labs 177–181, are useful API references, but a snapshot retrieved today is not a record of what traders knew then. Lab 132 forecasts adjusted close-to-close returns; Lab 138’s orders can earn only the next open-to-close move. A good result in one does not imply a good result in the other. Labs 125–137 isolate that difference on SPY. Keep the 24 ML replays in 138–161 and 15 fixed rules in 162–176 as electives, not 39 independent tests from which to pick the best ending balance.

**[Institutional portfolio desk, Labs 186–220](docs/institutional-desk.md).** Start with a Treasury quote and finish with a funding memo. For a short route, take [186: yield moves](lessons/186_yield_changes.html) → [193: dollars per basis point](lessons/193_duration_dv01.html) → [200: a hedge that fails](lessons/200_key_rate_twist.html) → [220: the committee stress](lessons/220_committee_stress.html). For manager research, take 201–210 instead; the final attribution must explain the ending dollar gap, not just add daily percentages.

**[Modern portfolio theory, Labs 80–109](docs/modern-portfolio-theory.md).** Use three yfinance price layouts to build the same ETF return panel. Start with [80: weighted returns](lessons/80_weighted_returns.html), draw [96: the efficient frontier](lessons/96_efficient_frontier.html), then ask whether the fitted allocation [beat equal weighting after fees](lessons/109_portfolio_holdout.html). Each lab includes a worked example, a chart, an exercise and runnable Python.

## Student edition and teaching workbook

Use the [mastery workbook](student_edition/workbook.html) to work from one price bar to a graded research memo. Its five assignments use original synthetic observations. Every numbered example supports `--practice` to reproduce them. After setup, `uv run --offline --no-sync python examples/01_first_bars.py --practice` gives a first-session range of $8 per share. The [capstone solution](student_edition/capstone.py) reconciles simulated accounts, stresses costs and estimates paired uncertainty.

**From backtest to paper trading desk:** Continue with the [quant trading practicum (steps 6–12)](student_edition/trading_path.html). The short routes above teach calculations; the workbook checks one frozen strategy. Neither asks you to account for *how many* ideas you tried or what happened to the shares you wanted but never bought. The practicum connects seven assignments: point-in-time data → falsifiable alpha hypothesis → multiple testing and later replay → portfolio loss budget → execution and capacity → paper-account controls → independent replication. Use the placement checks if you already know the basics. The numbered labs remain a reference library, not a completion requirement.

Copy the [research record](student_edition/research_record.md) **before** opening the answers. Run `uv run --offline --no-sync python student_edition/desk_practicum.py` after setup, from either the checkout or the extracted ZIP. `output/desk_practicum/` gets four CSVs—weekly evidence for all three candidates, the trial register, the selected rule’s later ledger and fictional auction tickets—plus a generated worked answer, `decision_memo.md`. Withhold the memo from an independent reviewer until they have reconstructed the decision. Every output is synthetic; a defensible rejection or halt earns full credit.

**Professional reporting case:** In the [KRW performance audit](student_edition/fx_performance.html), reconcile a USD portfolio and its benchmark in won, trace the FX quote available at the cutoff, and decide whether the report can be released. The exercise ships in the synthetic student ZIP.

After installing the locked environment, run `make student-edition` to create **`output/quant-research-student.zip`**. Verify the archive with `python student_edition/verify.py output/quant-research-student.zip`. The extracted ZIP includes its own illustrated lesson index, all 220 runnable labs, editable synthetic inputs and the workbook. The historical guide in this checkout has a separate data-use scope. See the [publisher’s review and product description](docs/student-edition-review.md) and [six reusable authoring prompts](docs/course-author-prompts.md).

Before sharing a locally built ZIP, run `python student_edition/smoke.py output/quant-research-student.zip --python 3.14` from the source checkout. This verifies and extracts the exact archive into a temporary folder, installs only its locked runtime dependencies, then checks that both first-lab modes produce the expected $8 range from synthetic data. Setup can use the internet; the two replays run with uv offline. Add `--offline-install` when the dependencies and interpreter are already cached. Record the printed ZIP SHA-256 with the tested platform and Python version. For another run, add `--expected-sha256 YOUR_RECORDED_DIGEST` to confirm it uses those same ZIP bytes before setting up the runtime. Passing this smoke check confirms the first-lab setup on that environment, not every lab or live data access.

## First five minutes

Open `index.html` in your browser to read the course. To run the labs on macOS, Windows or Linux, open a terminal in the directory containing `pyproject.toml`, with Python 3.14 and [uv](https://docs.astral.sh/uv/) installed:

```sh
uv sync --locked
uv run --offline --no-sync python examples/01_first_bars.py
```

Installation needs internet. The second command runs entirely offline and prints a source label, row count and price ranges in dollars per share. The checked-in uv lock is the reproducible environment. If you are using the extracted student ZIP rather than the source checkout, follow its [workbook setup](student_edition/workbook.html#setup) instead.

Run `make run` to replay all numbered examples in order from their saved samples, without network access. Each example prints its filename and results; execution stops with an error if an example fails.

## How the labs work

The [quant curriculum review](docs/quant-curriculum-review.md) gives a keep, repair, or replace decision for the original 165 labs, with results from the saved replays. It explains why [Lab 62](lessons/62_vol_clustering.html) now scores next-session variance forecasts, why [116](lessons/116_rank_ic.html) and [118](lessons/118_event_study.html) export every eligible observation, and why beating the daily-entry benchmark can still mean losing money.

The [financial review of every lab](docs/financial-lab-review.md) pairs one actual saved result per lesson with a question that tests its interpretation. The same cross-check appears before the code in each lesson. See the [enhancement plan](docs/plans/financial-lab-enhancements.md) for the fixes, acceptance tests, and the research that would require new evidence.

- **No flags:** load the saved input in `samples/` and execute the real `explore()` calculation. The input names its provider(s); it is not a mock API or a canned stdout transcript.
- **`--practice`:** generate this lesson’s original classroom input and execute the same calculation. A CSV from this mode records the scenario version. In the student ZIP the default saved input is also synthetic.
- **`--input my-case.json`:** replay an edited **copy** of the lesson JSON without fetching or recording. Leave `samples/` alone. The terminal and CSV label the result **Local experiment** and identify the parent source, its declared capture time or scenario, and the SHA-256 of the exact bytes used. The hash identifies the file, not the truth of its contents. Use numbers for measurements, text for labels and JSON `null` for a missing cell. A boolean is not a price or a count. Wrong lesson IDs, ambiguous source labels, duplicate columns, nested cells and truncated rows are rejected.
- **`--live`:** execute that example’s `fetch()` against its named source(s), then run the same calculation. Most labs use Yahoo; Lab 78 pairs KRED’s published VKOSPI with Naver’s KOSPI 200, and Lab 79 pairs KRED with Yahoo VIX. Results can change and services can throttle. Failure exits nonzero; there is no silent fallback or overwrite of the sample. Local yfinance transport/cache state lives under `.cache/`.
- **`--csv PATH`:** export all result rows with the source information for the selected mode. An existing output file is replaced. Choose a destination outside `samples/` and different from the input file.
- **`--record`:** deliberately replace *only this lab’s* saved input after a successful live fetch and calculation. Rebuild the HTML with `make guide` to display the new result. Do not combine with `--live`.

```sh
uv run --offline --no-sync python examples/17_watchlist.py --csv output/watchlist.csv
uv run --offline --no-sync python examples/18_research_scorecard.py --csv output/research_scorecard.csv
uv run --offline --no-sync python examples/129_walkforward_audit.py --csv output/walkforward_audit.csv
uv run --offline --no-sync python examples/45_paper_trade_ticket.py --csv output/paper_trade_ticket.csv
uv run --offline --no-sync python examples/136_walkforward_probabilities.py --csv output/ml_probability_audit.csv
uv run --offline --no-sync python examples/161_execution_stress.py --csv output/161_execution_stress.csv
uv run --offline --no-sync python examples/162_mean_reversion_zscore.py --csv output/162_mean_reversion_zscore.csv
make check                             # rebuild all HTML; run offline tests
```

To change a calculation, edit `explore()` and run it on the same input. To change an observation, use `--input` instead: the [Lab 18 exercise](student_edition/workbook.html#input-experiment) shows exactly which cell to blank and which results should survive. Edit `fetch()` and use `--live` only to change the ticker, period or endpoint. A historical JSON sample has a lesson ID, provider, yfinance version when used, capture timestamp, column labels and rows. Samples are normalized inputs to the tutorial, **not full raw API responses**. A collection time is not a market timestamp, an earnings release date or a guarantee of final prices.

### Quick offline case studies

These short, synthetic experiments isolate one assumption at a time. From the source checkout after setup, run `uv run --offline --no-sync python` followed by the script and flag in the table. The flag selects a separate worked case; running without it still replays the saved sample. Each lesson explains what the case does and does not establish.

| Question to check | Script and flag |
|---|---|
| **Dividend settlement:** How can a dividend count toward return before it is spendable, without counting it again on payment day? [Lab 02](lessons/02_prices_and_dividends.html#theory) | `examples/02_prices_and_dividends.py --settlement-case` |
| **Paired return dates:** Can dropping unmatched prices first turn a two-session change into a mislabeled daily return? [Lab 03](lessons/03_batch_returns.html#theory) | `examples/03_batch_returns.py --alignment-case` |
| **Weekly bar timing:** When can a holiday-week aggregate be used if the final daily bar arrives late? [Lab 04](lessons/04_weekly_bars.html#theory) | `examples/04_weekly_bars.py --asof-case` |
| **Dividend screening:** Can a five-match page omit the highest observable trailing yield? [Lab 21](lessons/21_dividend_screen.html#theory) | `examples/21_dividend_screen.py --ranking-case` |
| **Option-chain marks:** Does a midpoint below intrinsic imply an offer below intrinsic? [Lab 177](lessons/177_option_chain.html#theory) | `examples/177_option_chain.py --intrinsic-case` |
| **Cash-flow timing:** Can two firms reconcile to the same free cash flow while one collected next period’s receipts early? [Lab 27](lessons/27_free_cash_flow.html#theory) | `examples/27_free_cash_flow.py --collection-case` |
| **Quarterly cash flows:** Can two positive year-to-date totals imply negative standalone Q3 cash flow after capex? [Lab 27](lessons/27_free_cash_flow.html#theory) | `examples/27_free_cash_flow.py --quarter-case` |
| **EPS revisions:** Can the same positive revision breadth accompany a rising or falling consensus? [Lab 32](lessons/32_revision_breadth.html#theory) | `examples/32_revision_breadth.py --magnitude-case` |
| **Korean closing marks:** Can the last-known marks value a portfolio for one specific session when a listing is missing? [Lab 11](lessons/11_korean_listings.html#theory) | `examples/11_korean_listings.py --mark-case` |
| **Currency and returns:** How can a local stock gain become a dollar loss, and where does the interaction enter? [Lab 12](lessons/12_fx_translation.html#theory) | `examples/12_fx_translation.py --return-case` |
| **Splits and dividends:** How do you reconcile a cash entitlement per new share with a pre-split close? [Lab 05](lessons/05_split_events.html#theory) | `examples/05_split_events.py --cash-basis-case` |
| **Intraday availability:** Could an apparently valid VWAP proxy include a bar that had not reached the desk? [Lab 13](lessons/13_intraday_vwap.html#theory) | `examples/13_intraday_vwap.py --availability-case` |
| **Closing-mark volatility:** Can bid–ask bounce create measured volatility with an unchanged midpoint? [Lab 46](lessons/46_realized_volatility.html#theory) | `examples/46_realized_volatility.py --mark-case` |
| **Missing sessions:** What changes when a bar audit uses a declared schedule rather than only observed dates? [Lab 15](lessons/15_bar_audit.html#theory) | `examples/15_bar_audit.py --calendar-case` |
| **Intraday volume pace:** Can the same volume look faster or slower than usual depending on the denominator? [Lab 16](lessons/16_lagged_volume.html#theory) | `examples/16_lagged_volume.py --pace-case` |
| **Benchmark tracking:** Can a fund have zero tracking error while falling behind every session? [Lab 18](lessons/18_research_scorecard.html#theory) | `examples/18_research_scorecard.py --tracking-case` |
| **Compounded growth:** Can identical arithmetic means and variances hide different ending wealth? [Lab 52](lessons/52_growth_drag.html#theory) | `examples/52_growth_drag.py --skew-case` |
| **Downside frequency:** Can a path with a worse single loss have lower downside deviation? [Lab 54](lessons/54_downside_deviation.html#theory) | `examples/54_downside_deviation.py --frequency-case` |
| **Historical expected shortfall:** When does the worst observed loss get all the tail weight? [Lab 55](lessons/55_tail_losses.html#theory) | `examples/55_tail_losses.py --sample-size-case` |
| **Multiday stress:** Can disjoint blocks hide the full loss of a single selloff? [Lab 56](lessons/56_multiday_loss.html#theory) | `examples/56_multiday_loss.py --boundary-case` |
| **Time underwater:** Can restarting at the reporting window turn an open drawdown into a false recovery? [Lab 57](lessons/57_underwater_duration.html#theory) | `examples/57_underwater_duration.py --history-case` |
| **Volatility clustering:** Can identical clustering in move sizes conceal opposite patterns in signed returns? [Lab 59](lessons/59_serial_dependence.html#theory) | `examples/59_serial_dependence.py --sign-case` |
| **EWMA initialization:** After 20 returns, how much can the starting variance still affect a risk forecast? [Lab 61](lessons/61_ewma_forecast.html#theory) | `examples/61_ewma_forecast.py --seed-case` |
| **Robust volatility:** Can an unchanged MAD conceal a much deeper single-session loss? [Lab 63](lessons/63_robust_scale.html#theory) | `examples/63_robust_scale.py --tail-case` |
| **Tail risk:** Do four joint tail days still look unusual once calm and stressed sessions are evaluated separately? [Lab 68](lessons/68_tail_dependence.html#theory) | `examples/68_tail_dependence.py --regime-case` |
| **Conditional beta:** Can both conditional market slopes be positive while the pooled slope is negative? [Lab 69](lessons/69_downside_beta.html#theory) | `examples/69_downside_beta.py --pooling-case` |
| **Exposure overlap:** Can adding a ticker increase an exposure’s variance share without adding a new underlying exposure? [Lab 86](lessons/86_inverse_vol_weights.html#theory) | `examples/86_inverse_vol_weights.py --duplicate-case` |
| **Order sizing:** Can a one-point funded shift raise volatility even when the local estimate says it lowers it? [Lab 87](lessons/87_euler_risk.html#theory) | `examples/87_euler_risk.py --funded-case` |
| **Portfolio objective:** Do maximizing diversification ratio and minimizing variance give the same weights? [Lab 88](lessons/88_diversification_ratio.html#theory) | `examples/88_diversification_ratio.py --objective-case` |
| **PCA stability:** Can a small change flip the leading holdings in PC1 without changing the top-two subspace? [Lab 90](lessons/90_pca_concentration.html#theory) | `examples/90_pca_concentration.py --near-tie-case` |
| **Risk budgeting:** Can portfolio volatility rise even when weights and both risk shares stay unchanged? [Lab 92](lessons/92_equal_risk_budget.html#theory) | `examples/92_equal_risk_budget.py --correlation-case` |
| **Execution timing:** Which gains and losses change when a closing signal waits one more close? [Lab 113](lessons/113_trend_delay.html#theory) | `examples/113_trend_delay.py --delay-case` |
| **Factor attribution:** Can factor contributions sum to a positive arithmetic mean while compounded wealth is flat? [Lab 119](lessons/119_factor_attribution.html#theory) | `examples/119_factor_attribution.py --compounding-case` |
| **Trading costs:** How can the same fee produce a smaller final wealth gap after a loss? [Lab 127](lessons/127_cost_sensitivity.html#theory) | `examples/127_cost_sensitivity.py --terminal-case` |
| **VaR exception severity:** Can two samples have identical coverage but very different losses beyond the threshold? [Lab 71](lessons/71_var_exceptions.html#theory) | `examples/71_var_exceptions.py --severity-case` |
| **Backtest endpoints:** How does marked ending wealth differ from the cash left after selling at the final mark? [Lab 129](lessons/129_walkforward_audit.html#theory) | `examples/129_walkforward_audit.py --liquidation-case` |
| **Valuation timing:** Was the apparent P/E discount knowable at the close if the EPS revision arrived 30 minutes later? [Lab 41](lessons/41_peer_valuation.html#theory) | `examples/41_peer_valuation.py --vintage-case` |
| **Joint valuation scenarios:** Can the same EPS and P/E ranges imply different prices if the inputs move together rather than apart? [Lab 42](lessons/42_price_scenarios.html#theory) | `examples/42_price_scenarios.py --joint-case` |
| **Buyback value:** Can a repurchase raise earnings per share while lowering intrinsic value per share? [Lab 43](lessons/43_payout_funding.html#theory) | `examples/43_payout_funding.py --repurchase-value-case` |
| **Earnings gaps:** Can benchmark subtraction and a pre-event market model disagree on the sign of an earnings gap adjustment? [Lab 44](lessons/44_earnings_reaction.html#theory) | `examples/44_earnings_reaction.py --market-model-case` |
| **Gap-risk budgeting:** How does a lower assumed exit change position size, and can an even worse fill still exceed the budget? [Lab 45](lessons/45_paper_trade_ticket.html#theory) | `examples/45_paper_trade_ticket.py --gap-budget-case` |
| **Basic EPS timing:** Can the same ending share count give different annual basic EPS? [Lab 43](lessons/43_payout_funding.html#theory) · [AASB 133, paragraphs 19–21](https://standards.aasb.gov.au/node/822) | `examples/43_payout_funding.py --eps-timing-case` |
| **Move-size forecasts:** Why can the conditional mean win under squared error and lose under 95th-percentile pinball loss? [Lab 134](lessons/134_forest_move_size.html#theory) | `examples/134_forest_move_size.py --quantile-case` |
| **Historical analogues:** Can copying a feature reverse the nearest-neighbor forecast without adding information? [Lab 131](lessons/131_market_neighbors.html#theory) | `examples/131_market_neighbors.py --duplicate-case` |

## Route through the course

Start any lesson with **Financial meaning**. Before the chart or Python walkthrough, it explains why a reader might care about that particular financial question, how to interpret the answer, and what the answer cannot establish. For commands, see [First five minutes](#first-five-minutes) or the [workbook setup](student_edition/workbook.html#setup). The lesson-specific introductions live in [financial_meaning.py](financial_meaning.py).

Next, **How the example works** explains the calculation itself. For example, [Lab 50](lessons/50_benchmark_beta.html#theory) shows how two funds can move in perfect lockstep yet have a beta other than one; [Lab 72](lessons/72_tail_contributions.html#theory) explains why a holding’s own worst days need not drive the portfolio’s losses. The theory lives in each numbered Python file’s opening docstring and appears in both editions. Hypothetical numbers in these notes illustrate the reasoning; the result tables below them come from the lab’s input.

**New terminology** expands acronyms and explains the concepts and units used in that lab’s calculation. The definitions live in [terminology.py](terminology.py) or alongside the trading model in the lesson’s `TERMS` dictionary.

Choose **Visualization** in any lesson to see its saved observations as a chart, coverage grid, or listing/audit display. **Inspect visual data** reveals the values used. Some lessons offer a second view for quantities that need a different scale: the scorecard, for example, shows excess return separately from the number of usable closes.

Finish with **What this result cannot establish**. For example, [Lab 44’s limit](lessons/44_earnings_reaction.html#limits) explains why a next-open gap relative to QQQ does not isolate the effect of earnings. The student edition carries the same lesson-specific limit beside results calculated from its own invented data.

The Python panels highlight the runnable source and keep line numbers outside the code. Reading the static guide requires no server or charting package. `uv sync --locked` installs the runtime and the build tools for `make guide`, `make check` and `make student-edition`. If you use pip instead, follow the [manual setup](index.html#pip-setup): the runtime packages suffice for replay, but building either the HTML or the student ZIP also requires Matplotlib and Pygments.

The [lesson index](index.html#course) and [capability map](capabilities.html#capability-graph) group **all 220 lessons** by the skill they teach. This is a suggested reading path, not 220 prerequisites. Lab numbers now follow the reading order in scripts, samples, CSV ledgers, links and Previous/Next navigation; the original identities are retained in [the ID mapping](examples/lab_ids.py) for auditing older research. `make run` replays every script in this new numeric order. The editable title and hierarchy registry is [curriculum.py](curriculum.py).

| Learning stage | Start with | Continue toward |
|---|---|---|
| [Market data and timing](index.html#stage-data) | [01 · Inspect an OHLCV bar](lessons/01_first_bars.html) | [09 · Exchange hours](lessons/09_exchange_sessions.html), [15 · Bar checks](lessons/15_bar_audit.html), [18 · Coverage-gated scorecard](lessons/18_research_scorecard.html) |
| [Companies, funds and research](index.html#stage-research) | [19 · Valuation snapshots](lessons/19_valuations.html) | [24 · Financial statements](lessons/24_revenue_growth.html), [36 · Fund composition](lessons/36_asset_mix.html), [41 · Equity thesis](lessons/41_peer_valuation.html) |
| [Returns, uncertainty and risk](index.html#stage-risk) | [46 · Realized volatility](lessons/46_realized_volatility.html) | [55 · Tail loss](lessons/55_tail_losses.html), [72 · Portfolio ES](lessons/72_tail_contributions.html), [76 · VIX](lessons/76_vix_implied_move.html) |
| [Portfolio design and holdout](index.html#stage-portfolio) | [80 · Portfolio return](lessons/80_weighted_returns.html) | [84 · Weight drift](lessons/84_weight_drift.html), [96 · Frontier](lessons/96_efficient_frontier.html), [109 · Holdout](lessons/109_portfolio_holdout.html) |
| [Signals, validation and execution](index.html#stage-inference) | [110 · Signal research](lessons/110_skip_month.html) | [122 · Purging](lessons/122_purged_labels.html), [125 · Tradeable labels](lessons/125_execution_labels.html), [130 · Funded tickets](lessons/130_trend_tickets.html), [132 · ML baseline](lessons/132_ridge_returns.html), [137 · Forecast target comparison](lessons/137_forecast_target_audit.html) |
| [Trading methods as electives](index.html#stage-strategies) | [138 · ML order](lessons/138_ridge_cost_hurdle.html) | [162 · Reversion rule](lessons/162_mean_reversion_zscore.html), [176 · Regime switch](lessons/176_regime_switch.html) |
| [Options: quotes to payoff](index.html#stage-options) | [177 · Option-chain quality](lessons/177_option_chain.html) | [178 · Spread](lessons/178_option_spreads.html), [182 · IV vs RV](lessons/182_chain_iv_vs_rv.html), [185 · Collar](lessons/185_protective_collar.html) |
| [Rates and institutional decisions](index.html#stage-institutional) | [186 · Treasury quotes](lessons/186_yield_changes.html) | [196 · Liabilities](lessons/196_liability_strip.html), [206 · Attribution](lessons/206_allocation_effect.html), [220 · Funding memo](lessons/220_committee_stress.html) |

The 24 ML and 15 fixed-rule replays are **comparative electives**, not a ranked strategy contest or independent evidence of alpha. Study [125 · return labels](lessons/125_execution_labels.html) and [130 · funded tickets](lessons/130_trend_tickets.html), then [137 · forecast target audit](lessons/137_forecast_target_audit.html), before treating any of their order outcomes as a forecast test. Script names and saved input IDs use the new numbering; the original lesson identities remain in the mapping for provenance.

**Run the connected case study offline:**

```sh
.venv/bin/python examples/125_execution_labels.py
.venv/bin/python examples/130_trend_tickets.py --csv output/130_trend_tickets.csv
.venv/bin/python examples/137_forecast_target_audit.py --csv output/137_forecast_target_audit.csv
```

The shipped inputs select `Open`, `Close` and `Adj Close` from [Lab 138’s saved SPY capture](samples/138_ridge_cost_hurdle.json), retaining its version and collection time. Lab 125 uses a short slice around year-end; Labs 130 and 137 share the 2022–2025 bars. The [timing code](examples/holding_period.py) separates features available at the signal close from next-session labels. Lab 137 fits only on labels ending **before** the first evaluation signal. Its error metric includes every evaluation session; its net account includes fees only on fills. This is a comparison on the course’s familiar 2025 sample, not evidence about a genuinely unseen year.

**Strategy lab protocol (162–176).** Compare different entry hypotheses on the same instrument rather than different stocks picked after the fact. Each rule uses trailing SPY observations available at the signal close; none fits a model or optimizes thresholds on the 2025 replay. All 15 use the same cash sizing, next-session execution, costs and daily-entry benchmark as the ML replays above. The [side-by-side comparison](lessons/176_regime_switch.html#strategy-comparison) and [summary CSV](assets/strategy_trading_summary.csv) retain losing rules as well as winning ones. Each lesson has a [dated indicator and trade ledger](assets/strategy_ledgers/). Cash with zero interest is also a reference: beating a losing benchmark need not preserve the starting $10,000. Without an independent calendar the default replay uses the next observed bar. In Python, pass `expected_sessions` to any Lab 162–176 `explore` function to require a full, independently sourced exchange-session list (including lookback dates). The replay rejects missing or unexpected bars before calculating signals or matching orders. Do not derive the expected dates from the price bars being checked. The [Lab 172 auction case](lessons/172_channel_breakout.html) shows how a missing scheduled bar otherwise rolls an order to a later auction.

### Compare one trading method across sectors (Labs 138–176)

Open **Sector comparison** in any of the 39 trading lessons. Each runs its own `explore()` on all 11 [Select Sector SPDR ETFs](https://www.ssga.com/us/en/intermediary/capabilities/equities/sector-investing/select-sector-etfs): XLC communication services, XLY consumer discretionary, XLP consumer staples, XLE energy, XLF financials, XLV health care, XLI industrials, XLK information technology, XLB materials, XLRE real estate and XLU utilities. No sector is chosen or omitted based on performance. The single-ticker worked example is unchanged.

```sh
.venv/bin/python examples/162_mean_reversion_zscore.py --sectors
.venv/bin/python examples/158_validation_gate.py --sectors --csv output/158_sectors.csv
```

These commands use the [shared saved Yahoo daily bars](samples/sectors/us_sector_bars.json); no network is needed. Each sector gets a separate $10,000 account. A fixed rule keeps its parameters; a learned method fits separately to that ETF's own prior observations, with the original refit schedule. All methods trade the same observed 2025 sessions. The input requires the full 2022–2025 session history from the course's SPY calendar: gaps, invalid prices or omitted ETFs fail the comparison rather than being filled or silently dropped. To deliberately replace **only** the sector sample, run `.venv/bin/python examples/sector_replay.py --record` and then `make guide`.

Read three numbers together: **net return** (did the account make money?), **excess over daily entry** (did the rule beat trading that ETF every session under identical execution assumptions?), and **passive hold** (how did owning the ETF continuously compare, including nights and distributions but before investor trading costs?). Check filled trades and closing-equity drawdown before interpreting any lead. The [full comparison CSV](assets/sector_trading_summary.csv) and [per-method dated ledgers](assets/sector_ledgers/) retain losses and no-fill cases. All sectors share a market and a test year: this compares historical behavior, not independent confirmations or future performance.

**ML foundations (131–136).** Each lab has a Yahoo capture of SPY and TLT daily adjusted closes for 2023–2024. `--live` re-fetches this historical window; it does not issue a forecast for today. At close *t*, construct features using observations through *t*. The supervised outcome is SPY’s adjusted return from *t* to the next observed close. Train only on outcomes ending **before** the first evaluation close; never fit a scaler or cluster center on later rows. Labs 131–135 use the last quarter of eligible dates for evaluation; Lab 136 refits at successive block boundaries. Compare errors to the stated baseline on identical dates rather than interpreting an error reduction as a trading profit. [Shared feature and timing code](examples/ml_input.py).

**Advanced ML experiment: [sector forecasting in Lab 132](lessons/132_ridge_returns.html#paper-lab).** Does allowing predictors to interact improve forecasts, and does a lower forecast error translate into a better portfolio? Run `make ml-research` offline. Compare ridge, additive boosted stumps and depth-two boosting on the same 11 ETFs and future holding periods, alongside momentum and equal weight. The [research note](docs/ml-sector-research.md) maps three primary papers to the design, explains the paired uncertainty intervals, and shows how to audit a forecast against the dated CSVs written to `output/ml_research/`.

**Historical trading replays (138–161).** These use **observed Yahoo prices but simulated orders**. Each example studies one of SPY, QQQ, IWM, AAPL, MSFT or NVDA. It learns from daily bars starting in 2022 and evaluates the next observed session’s **open-to-close** return during 2025. The signal date, last eligible training outcome and trade date appear separately. A refit only uses outcomes that ended before the first signal close of its new block. These are later-retrieved, split-normalized data, not a point-in-time quote archive.

Each independent account starts with $10,000. After the signal close, size whole shares against a limit 2% above that close, rounded down to a cent, including entry costs. Skip the order if the next open exceeds the limit; otherwise assume a full fill at the published open and exit at the published close. The base cost is 5 bp on each side, assessed on the respective notionals. No overnight exposure, interest, taxes, partial fills or settlement delays are modeled. The benchmark submits a full-budget order every session under identical limits and costs; it is **not buy-and-hold**. See the [execution model](examples/trade_replay.py), [24-account summary](assets/ml_trading_summary.csv) and [full dated ledgers](assets/ml_ledgers/). The year and symbols are shared across many experiments: comparing the best balance afterward is not independent evidence of an edge.

**Research desk assignment.** Write a short thesis: “I would investigate MSFT at this price because ___; I would change my mind if ___.” Cite one observation from Labs 41–45 and label your own P/E assumption separately. Use Lab 44 to challenge the idea that a beat guarantees a positive open. Use Lab 45 to decide whether the hypothetical position survives a gap; skipping it is a valid conclusion. This is original, Seeking Alpha–inspired analysis using Yahoo data, not Seeking Alpha content, ratings, trade instructions or a performance record. The close date, fiscal period, earnings date and capture time are distinct; snapshot estimates are not a historical consensus archive.

**Quant sample and conventions.** Many risk, portfolio and signal labs use the relevant columns of one historical Yahoo adjusted-close capture for SPY, QQQ, TLT and GLD: 502 observations from January 3, 2023 through December 31, 2024. Each JSON has its own lesson ID and retains the original capture time. `--live` requests the same historical window, not the latest two years; `--record` replaces only the selected lab’s copy. The shared [quant helper](examples/quant_input.py) rejects duplicate dates and incomplete/nonpositive prices rather than silently bridging gaps; the dates are observed panel dates, not an independently audited exchange calendar. Percent means ×100, a basis point means 0.01%, and annualized daily estimates use 252 observations. Full-sample descriptive estimates are not out-of-sample strategy results.

On any lesson page, choose **Code walkthrough** to trace the actual `fetch()` and `explore()` functions. Expand **Preview the input** to see the saved rows before the calculation, then use **Follow one result row** below the output table to check what the numbers mean. The walkthrough uses the runnable source and the result of replaying the sample, so rebuilding with `make guide` updates the snippets and worked values together.

Every HTML lesson links to its runnable `.py` file, the captured JSON input, upstream documentation, and the adjacent lessons. The capability map includes a keyboard-friendly stage → track → lab graph and a complete task/API/output table. The graph works offline in the guide and the student download. The guide also connects five release families (1.4.x–1.8.x) to concrete labs.

## Validation

**Python style.** After `uv sync --locked`, run `make check-style`. Ruff checks lint
and imports; Black checks formatting. The same non-mutating check runs in GitHub
Actions and scans every tracked Python file plus new, nonignored Python files.
The [legacy baseline](python-style-baseline.json) allows an existing finding
only while the file's contents and failing tools match the snapshot. All new
or edited Python files must pass both tools. Use `make check-style-strict` to
include every baseline finding in the report. To prepare a change, run
`uv run --offline --no-sync ruff check --fix PATH.py`, then
`uv run --offline --no-sync black PATH.py`. Review the diff and rebuild the
guide if lesson code or an embedded helper changed. Do not add new baseline
entries to make a check pass.

`make check` rebuilds all 222 historical-guide HTML pages and runs the offline tests, including a real CLI replay of all 220 examples in numeric order. CI also runs `make check-published-guide` after rebuilding. It fails if the rebuilt HTML or financial review differs from the committed version, so a green replay cannot mask a stale page. After an intentional lesson change, run `make guide`, stage the affected guide text, then run `make check-published-guide` locally. The check includes chart captions and data tables but excludes embedded SVG bytes and standalone numerical exports, which can differ across machines without changing the displayed lesson. The review regressions in [tests/test_review_regressions.py](tests/test_review_regressions.py) use small counterexamples to check ticker alignment, date and return validation, trade costs and allocations, the 2025 evaluation boundary, option quotes and counts, valuation inputs, and insufficient training histories. The [holding-period cases](tests/test_holding_period_labs.py) include an overnight-only gain that an opening buyer cannot collect. The [risk-desk cases](tests/test_tail_risk_labs.py) distinguish identical breach counts from identical risk forecasts. The [volatility cases](tests/test_volatility_labs.py) check units, window endpoints, source identity, stale marks and look-ahead across time zones. The [option-ticket cases](tests/test_option_strategy_labs.py) check both quote sides, fee-adjusted break-evens, asymmetric wings, signed hedge costs and strictly prior RV.

To run one test independently from the project root, use `PYTHONPATH=.:examples .venv/bin/python -m unittest discover -s tests -p 'test_student_edition.py' -k test_practitioner_drills_run_from_the_extracted_course -v`. `make test` sets these import paths itself; neither command depends on another test module importing first.

Weekly OHLCV fields stay unknown when any supplied daily value for that field is missing. Quarterly distribution totals stay unknown when any supplied dividend field is missing; the ledger also shows how many fields were missing. Neither check detects sessions absent entirely from the input. Option activity remains separate by expiry and side, and nonfinite quotes, IV and activity counts are unavailable rather than usable observations.

Quant price panels require unique ISO date labels and unique asset columns. Return statistics require at least three closes, with longer warm-ups enforced where needed. Portfolio and trading ledgers reject invalid returns, execution prices, fees and allocation inputs. These offline checks validate the teaching calculations and saved captures; they do not verify current Yahoo endpoint availability or establish investment performance.

## Data and use limits

The historical Yahoo, KRED and Naver captures and the pages built from them are for personal educational use. The site does not contact the providers when opened. Captured data may be delayed, partial, revised, or missing; a live session can be incomplete. Today's screen, constituent list, calendar, valuation table and option chain are not point-in-time backtest datasets. The project does not grant redistribution or commercial market-data rights. Consult the [upstream data-use notice](https://ranaroussi.github.io/yfinance/) and the terms it links to before sharing market data. Reference: [pinned changelog](https://github.com/ranaroussi/yfinance/blob/1.8.0/CHANGELOG.rst).
