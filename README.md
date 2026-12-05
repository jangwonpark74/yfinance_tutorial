# yfinance Field Guide

A local, executable course with **220 labs** for yfinance **1.8.0**. New here? [Read your first price bar](lessons/01_first_bars.html), then [change one input and check the result](student_edition/workbook.html#input-experiment). If you already work with market data, [choose labs by goal](index.html#shortlist), [compare SPY option IV with trailing RV](lessons/162_chain_iv_vs_rv.html), [study VIX and Korean volatility](lessons/158_vix_implied_move.html), or browse the [complete lesson index](index.html#course). The guide and [capability map](capabilities.html) open from disk without a server or API key.

Equations are authored in LaTeX and compiled to native MathML for both HTML editions, with no external scripts or fonts. See [authoring equations](docs/equation-authoring.md) for syntax and rebuilding.

## Which labs should I take?

| Goal | Recommended order | What you should be able to show |
|---|---|---|
| **Learn yfinance** | [01 Bars](lessons/01_first_bars.html) → [02 Dividends](lessons/02_prices_and_dividends.html) → [03 Batch downloads](lessons/03_batch_returns.html) → [47 Bar quality](lessons/47_bar_audit.html) → [151 Return labels](lessons/151_execution_labels.html) | Take a field-by-ticker download and explain which prices measure a holder’s return and which prices can stand in for an entry and exit. |
| **Backtest a quantitative rule** | [38 Drawdown](lessons/38_drawdown.html) → [42 Overnight vs session](lessons/42_overnight_session.html) → [84 Signal delay](lessons/84_trend_delay.html) → [95 Turnover](lessons/95_drift_turnover.html) → [152 Trend tickets](lessons/152_trend_tickets.html) | Reconcile one dated order to closing cash, including both fees. Compare the account with cash and a daily-entry account using identical execution. |
| **Evaluate ML for trading** | [93 Purged labels](lessons/93_purged_labels.html) → [107 Ridge vs a baseline](lessons/107_ridge_returns.html) → [111 Walk-forward scores](lessons/111_walkforward_probabilities.html) → [112 Fee hurdle](lessons/112_ridge_cost_hurdle.html) → [153 Forecast target audit](lessons/153_forecast_target_audit.html) | Using Lab 152’s execution convention, compare two forecasts against the *same* daytime outcomes, then check whether the more accurate forecast earned more after fees. |
| **Audit a portfolio risk model** | [154 Attribute ES](lessons/154_tail_contributions.html) → [155 Forecast losses](lessons/155_filtered_tail.html) → [156 Check breach clusters](lessons/156_breach_clusters.html) → [157 Score VaR and ES](lessons/157_joint_tail_score.html) | Explain which holding drives a 60/40 portfolio’s tail, then decide whether volatility filtering improves on raw history. Use the [worked risk-desk memo](docs/tail-risk-desk.md) to check your reasoning. |
| **Interpret VIX and Korean volatility** | [158 VIX implied move](lessons/158_vix_implied_move.html) → [159 KOSPI realized range](lessons/159_kospi_realized_range.html) → [160 VKOSPI vs subsequent variance](lessons/160_vkospi_forward_variance.html) → [161 VIX at the Seoul close](lessons/161_vix_at_seoul_close.html) | Translate a volatility quote into a move size, distinguish the KOSPI Composite from the KOSPI 200 underlying, and write a dated US–Korea comparison without using the later US close. See the [worked volatility note](docs/volatility-measures.md). |
| **Price an option strategy** | [162 Compare ATM IV and trailing RV](lessons/162_chain_iv_vs_rv.html) → [163 Long straddle](lessons/163_long_straddle.html) → [164 Short iron condor](lessons/164_credit_iron_condor.html) → [165 Protective collar](lessons/165_protective_collar.html) | Stress a straddle at an RV-sized move, find the worst condor wing and compare hedged with unhedged shares. Use the [ticket worksheet](docs/option-strategy-desk.md) to separate premiums, entry fees and hypothetical expiry P/L. |

**Why this shortlist?** The statements, estimates and option chains in Labs 05–46 are useful API references, but a snapshot retrieved today is not a record of what traders knew then. Lab 107 forecasts adjusted close-to-close returns; Lab 112’s orders can earn only the next open-to-close move. A good result in one does not imply a good result in the other. Labs 151–153 isolate that difference on SPY. Keep the 24 ML replays in 112–135 and 15 fixed rules in 136–150 as electives, not 39 independent tests from which to pick the best ending balance.

**New: [Institutional portfolio desk, Labs 166–200](docs/institutional-desk.md).** Start with a Treasury quote and finish with a funding memo. For a short route, take [166: yield moves](lessons/166_yield_changes.html) → [173: dollars per basis point](lessons/173_duration_dv01.html) → [180: a hedge that fails](lessons/180_key_rate_twist.html) → [200: the committee stress](lessons/200_committee_stress.html). For manager research, take 181–190 instead; the final attribution must explain the ending dollar gap, not just add daily percentages.

**[Modern portfolio theory, Labs 201–220](docs/modern-portfolio-theory.md).** Use three yfinance price layouts to build the same ETF return panel. Start with [201: weighted returns](lessons/201_weighted_returns.html), draw [207: the efficient frontier](lessons/207_efficient_frontier.html), then ask whether the fitted allocation [beat equal weighting after fees](lessons/220_portfolio_holdout.html). Each lab includes a worked example, a chart, an exercise and runnable Python.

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

The [quant curriculum review](docs/quant-curriculum-review.md) gives a keep, repair, or replace decision for the original 165 labs, with results from the saved replays. It explains why [Lab 62](lessons/62_vol_clustering.html) now scores next-session variance forecasts, why [87](lessons/87_rank_ic.html) and [89](lessons/89_event_study.html) export every eligible observation, and why beating the daily-entry benchmark can still mean losing money.

The [financial review of every lab](docs/financial-lab-review.md) pairs one actual saved result per lesson with a question that tests its interpretation. The same cross-check appears before the code in each lesson. See the [enhancement plan](docs/plans/financial-lab-enhancements.md) for the fixes, acceptance tests, and the research that would require new evidence.

- **No flags:** load the saved input in `samples/` and execute the real `explore()` calculation. The input names its provider(s); it is not a mock API or a canned stdout transcript.
- **`--practice`:** generate this lesson’s original classroom input and execute the same calculation. A CSV from this mode records the scenario version. In the student ZIP the default saved input is also synthetic.
- **`--input my-case.json`:** replay an edited **copy** of the lesson JSON without fetching or recording. Leave `samples/` alone. The terminal and CSV label the result **Local experiment** and identify the parent source, its declared capture time or scenario, and the SHA-256 of the exact bytes used. The hash identifies the file, not the truth of its contents. Use numbers for measurements, text for labels and JSON `null` for a missing cell. A boolean is not a price or a count. Wrong lesson IDs, ambiguous source labels, duplicate columns, nested cells and truncated rows are rejected.
- **`--live`:** execute that example’s `fetch()` against its named source(s), then run the same calculation. Most labs use Yahoo; Lab 160 pairs KRED’s published VKOSPI with Naver’s KOSPI 200, and Lab 161 pairs KRED with Yahoo VIX. Results can change and services can throttle. Failure exits nonzero; there is no silent fallback or overwrite of the sample. Local yfinance transport/cache state lives under `.cache/`.
- **`--csv PATH`:** export all result rows with the source information for the selected mode. An existing output file is replaced. Choose a destination outside `samples/` and different from the input file.
- **`--record`:** deliberately replace *only this lab’s* saved input after a successful live fetch and calculation. Rebuild the HTML with `make guide` to display the new result. Do not combine with `--live`.

```sh
uv run --offline --no-sync python examples/12_watchlist.py --csv output/watchlist.csv
uv run --offline --no-sync python examples/50_research_scorecard.py --csv output/research_scorecard.csv
uv run --offline --no-sync python examples/100_walkforward_audit.py --csv output/walkforward_audit.csv
uv run --offline --no-sync python examples/105_paper_trade_ticket.py --csv output/paper_trade_ticket.csv
uv run --offline --no-sync python examples/111_walkforward_probabilities.py --csv output/ml_probability_audit.csv
uv run --offline --no-sync python examples/135_execution_stress.py --csv output/135_execution_stress.csv
uv run --offline --no-sync python examples/136_mean_reversion_zscore.py --csv output/136_mean_reversion_zscore.csv
make check                             # rebuild all HTML; run offline tests
```

To change a calculation, edit `explore()` and run it on the same input. To change an observation, use `--input` instead: the [Lab 50 exercise](student_edition/workbook.html#input-experiment) shows exactly which cell to blank and which results should survive. Edit `fetch()` and use `--live` only to change the ticker, period or endpoint. A historical JSON sample has a lesson ID, provider, yfinance version when used, capture timestamp, column labels and rows. Samples are normalized inputs to the tutorial, **not full raw API responses**. A collection time is not a market timestamp, an earnings release date or a guarantee of final prices.

### Quick offline case studies

These short, synthetic experiments isolate one assumption at a time. From the source checkout after setup, run `uv run --offline --no-sync python` followed by the script and flag in the table. The flag selects a separate worked case; running without it still replays the saved sample. Each lesson explains what the case does and does not establish.

| Question to check | Script and flag |
|---|---|
| **Dividend settlement:** How can a dividend count toward return before it is spendable, without counting it again on payment day? [Lab 02](lessons/02_prices_and_dividends.html#theory) | `examples/02_prices_and_dividends.py --settlement-case` |
| **Paired return dates:** Can dropping unmatched prices first turn a two-session change into a mislabeled daily return? [Lab 03](lessons/03_batch_returns.html#theory) | `examples/03_batch_returns.py --alignment-case` |
| **Weekly bar timing:** When can a holiday-week aggregate be used if the final daily bar arrives late? [Lab 04](lessons/04_weekly_bars.html#theory) | `examples/04_weekly_bars.py --asof-case` |
| **Dividend screening:** Can a five-match page omit the highest observable trailing yield? [Lab 07](lessons/07_dividend_screen.html#theory) | `examples/07_dividend_screen.py --ranking-case` |
| **Option-chain marks:** Does a midpoint below intrinsic imply an offer below intrinsic? [Lab 11](lessons/11_option_chain.html#theory) | `examples/11_option_chain.py --intrinsic-case` |
| **Cash-flow timing:** Can two firms reconcile to the same free cash flow while one collected next period’s receipts early? [Lab 16](lessons/16_free_cash_flow.html#theory) | `examples/16_free_cash_flow.py --collection-case` |
| **Quarterly cash flows:** Can two positive year-to-date totals imply negative standalone Q3 cash flow after capex? [Lab 16](lessons/16_free_cash_flow.html#theory) | `examples/16_free_cash_flow.py --quarter-case` |
| **EPS revisions:** Can the same positive revision breadth accompany a rising or falling consensus? [Lab 21](lessons/21_revision_breadth.html#theory) | `examples/21_revision_breadth.py --magnitude-case` |
| **Korean closing marks:** Can the last-known marks value a portfolio for one specific session when a listing is missing? [Lab 31](lessons/31_korean_listings.html#theory) | `examples/31_korean_listings.py --mark-case` |
| **Currency and returns:** How can a local stock gain become a dollar loss, and where does the interaction enter? [Lab 32](lessons/32_fx_translation.html#theory) | `examples/32_fx_translation.py --return-case` |
| **Splits and dividends:** How do you reconcile a cash entitlement per new share with a pre-split close? [Lab 33](lessons/33_split_events.html#theory) | `examples/33_split_events.py --cash-basis-case` |
| **Intraday availability:** Could an apparently valid VWAP proxy include a bar that had not reached the desk? [Lab 34](lessons/34_intraday_vwap.html#theory) | `examples/34_intraday_vwap.py --availability-case` |
| **Closing-mark volatility:** Can bid–ask bounce create measured volatility with an unchanged midpoint? [Lab 37](lessons/37_realized_volatility.html#theory) | `examples/37_realized_volatility.py --mark-case` |
| **Missing sessions:** What changes when a bar audit uses a declared schedule rather than only observed dates? [Lab 47](lessons/47_bar_audit.html#theory) | `examples/47_bar_audit.py --calendar-case` |
| **Intraday volume pace:** Can the same volume look faster or slower than usual depending on the denominator? [Lab 49](lessons/49_lagged_volume.html#theory) | `examples/49_lagged_volume.py --pace-case` |
| **Benchmark tracking:** Can a fund have zero tracking error while falling behind every session? [Lab 50](lessons/50_research_scorecard.html#theory) | `examples/50_research_scorecard.py --tracking-case` |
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
| **Exposure overlap:** Can adding a ticker increase an exposure’s variance share without adding a new underlying exposure? [Lab 73](lessons/73_inverse_vol_weights.html#theory) | `examples/73_inverse_vol_weights.py --duplicate-case` |
| **Order sizing:** Can a one-point funded shift raise volatility even when the local estimate says it lowers it? [Lab 74](lessons/74_euler_risk.html#theory) | `examples/74_euler_risk.py --funded-case` |
| **Portfolio objective:** Do maximizing diversification ratio and minimizing variance give the same weights? [Lab 75](lessons/75_diversification_ratio.html#theory) | `examples/75_diversification_ratio.py --objective-case` |
| **PCA stability:** Can a small change flip the leading holdings in PC1 without changing the top-two subspace? [Lab 77](lessons/77_pca_concentration.html#theory) | `examples/77_pca_concentration.py --near-tie-case` |
| **Risk budgeting:** Can portfolio volatility rise even when weights and both risk shares stay unchanged? [Lab 79](lessons/79_equal_risk_budget.html#theory) | `examples/79_equal_risk_budget.py --correlation-case` |
| **Execution timing:** Which gains and losses change when a closing signal waits one more close? [Lab 84](lessons/84_trend_delay.html#theory) | `examples/84_trend_delay.py --delay-case` |
| **Factor attribution:** Can factor contributions sum to a positive arithmetic mean while compounded wealth is flat? [Lab 90](lessons/90_factor_attribution.html#theory) | `examples/90_factor_attribution.py --compounding-case` |
| **Trading costs:** How can the same fee produce a smaller final wealth gap after a loss? [Lab 96](lessons/96_cost_sensitivity.html#theory) | `examples/96_cost_sensitivity.py --terminal-case` |
| **VaR exception severity:** Can two samples have identical coverage but very different losses beyond the threshold? [Lab 98](lessons/98_var_exceptions.html#theory) | `examples/98_var_exceptions.py --severity-case` |
| **Backtest endpoints:** How does marked ending wealth differ from the cash left after selling at the final mark? [Lab 100](lessons/100_walkforward_audit.html#theory) | `examples/100_walkforward_audit.py --liquidation-case` |
| **Valuation timing:** Was the apparent P/E discount knowable at the close if the EPS revision arrived 30 minutes later? [Lab 101](lessons/101_peer_valuation.html#theory) | `examples/101_peer_valuation.py --vintage-case` |
| **Joint valuation scenarios:** Can the same EPS and P/E ranges imply different prices if the inputs move together rather than apart? [Lab 102](lessons/102_price_scenarios.html#theory) | `examples/102_price_scenarios.py --joint-case` |
| **Buyback value:** Can a repurchase raise earnings per share while lowering intrinsic value per share? [Lab 103](lessons/103_payout_funding.html#theory) | `examples/103_payout_funding.py --repurchase-value-case` |
| **Earnings gaps:** Can benchmark subtraction and a pre-event market model disagree on the sign of an earnings gap adjustment? [Lab 104](lessons/104_earnings_reaction.html#theory) | `examples/104_earnings_reaction.py --market-model-case` |
| **Gap-risk budgeting:** How does a lower assumed exit change position size, and can an even worse fill still exceed the budget? [Lab 105](lessons/105_paper_trade_ticket.html#theory) | `examples/105_paper_trade_ticket.py --gap-budget-case` |
| **Basic EPS timing:** Can the same ending share count give different annual basic EPS? [Lab 103](lessons/103_payout_funding.html#theory) · [AASB 133, paragraphs 19–21](https://standards.aasb.gov.au/node/822) | `examples/103_payout_funding.py --eps-timing-case` |
| **Move-size forecasts:** Why can the conditional mean win under squared error and lose under 95th-percentile pinball loss? [Lab 109](lessons/109_forest_move_size.html#theory) | `examples/109_forest_move_size.py --quantile-case` |
| **Historical analogues:** Can copying a feature reverse the nearest-neighbor forecast without adding information? [Lab 106](lessons/106_market_neighbors.html#theory) | `examples/106_market_neighbors.py --duplicate-case` |

## Route through the course

Start any lesson with **Financial meaning**. Before the chart or Python walkthrough, it explains why a reader might care about that particular financial question, how to interpret the answer, and what the answer cannot establish. For commands, see [First five minutes](#first-five-minutes) or the [workbook setup](student_edition/workbook.html#setup). The lesson-specific introductions live in [financial_meaning.py](financial_meaning.py).

Next, **How the example works** explains the calculation itself. For example, [Lab 41](lessons/41_benchmark_beta.html#theory) shows how two funds can move in perfect lockstep yet have a beta other than one; [Lab 154](lessons/154_tail_contributions.html#theory) explains why a holding’s own worst days need not drive the portfolio’s losses. The theory lives in each numbered Python file’s opening docstring and appears in both editions. Hypothetical numbers in these notes illustrate the reasoning; the result tables below them come from the lab’s input.

**New terminology** expands acronyms and explains the concepts and units used in that lab’s calculation. The definitions live in [terminology.py](terminology.py) or alongside the trading model in the lesson’s `TERMS` dictionary.

Choose **Visualization** in any lesson to see its saved observations as a chart, coverage grid, or listing/audit display. **Inspect visual data** reveals the values used. Some lessons offer a second view for quantities that need a different scale: the scorecard, for example, shows excess return separately from the number of usable closes.

Finish with **What this result cannot establish**. For example, [Lab 104’s limit](lessons/104_earnings_reaction.html#limits) explains why a next-open gap relative to QQQ does not isolate the effect of earnings. The student edition carries the same lesson-specific limit beside results calculated from its own invented data.

The Python panels highlight the runnable source and keep line numbers outside the code. Reading the static guide requires no server or charting package. `uv sync --locked` installs the runtime and the build tools for `make guide`, `make check` and `make student-edition`. If you use pip instead, follow the [manual setup](index.html#pip-setup): the runtime packages suffice for replay, but building either the HTML or the student ZIP also requires Matplotlib and Pygments.

| Track | Lessons |
|---|---|
| **01–04 · Price foundations** | Read OHLCV; understand dividends and adjusted close; align several tickers; build Friday-ended weekly bars. |
| **05–08 · Research tools** | Read valuation history; scope a sector by region; build a dividend screen; inspect exchange sessions. |
| **09–12 · Applied workflows** | Compare EPS methodologies; inspect watchlist events; interpret a call chain; export an auditable price watchlist. |
| **[13–18 · Financial statements](lessons/13_revenue_growth.html)** | Revenue growth, margin bridges, liquidity, signed capex and free cash flow, diluted shares, and cash conversion. |
| **[19–24 · Analyst expectations](lessons/19_sales_estimates.html)** | Sales dispersion, estimate vintages, revision breadth, earnings surprises, rating mix, and target ranges. |
| **[25–30 · Funds and discovery](lessons/25_asset_mix.html)** | Read fund allocation, holding concentration and sector tilts; resolve tickers; compare industry peers and fund overlap. |
| **[31–36 · Markets, currencies and sessions](lessons/31_korean_listings.html)** | Korean stock and ETF prices, FX translation, stock splits, intraday VWAP, distribution ledgers, and rebased series. |
| **[37–42 · Return and risk measurement](lessons/37_realized_volatility.html)** | Historical volatility, drawdown, true range, correlation with sample counts, benchmark beta, and overnight/session return attribution. |
| **[43–46 · Option-chain research](lessons/43_option_spreads.html)** | Relative spreads, volume vs open interest, matched-strike put/call IV, and listed-expiry term structure. |
| **[47–50 · Data quality and capstone](lessons/47_bar_audit.html)** | Audit OHLCV, align different market calendars, build a lagged volume baseline, and [export a coverage-gated ETF scorecard](lessons/50_research_scorecard.html). |
| **[51–60 · Return distributions and path risk](lessons/51_log_compounding.html)** | Reconcile log and simple returns, measure growth drag, payoff expectancy, downside deviation, expected shortfall, drawdown duration, and variance scaling. |
| **[61–70 · Risk estimation and inference](lessons/61_ewma_forecast.html)** | EWMA forecasts, robust scale, bipower variation, HAC standard errors, circular block bootstrap, tail co-exceedance, and holdout hedge diagnostics. |
| **[71–80 · Portfolio construction and attribution](lessons/71_weight_drift.html)** | Follow weight drift, reconcile Euler risk contributions, shrink covariance, interpret PCA, solve minimum-variance and equal-risk allocations, and attribute a historical stress day. |
| **[81–90 · Signals and factor research](lessons/81_skip_month.html)** | Skip-month and residual momentum, prior-only z-scores, execution delays, breakouts, rank IC, state transitions, event studies, and multi-factor attribution. |
| **[91–100 · Validation and execution](lessons/91_forecast_holdout.html)** | Rolling-origin errors, label purging, block placebos, turnover, cost sensitivity, volatility targeting, VaR exceptions, frozen model selection, and the [walk-forward allocation audit](lessons/100_walkforward_audit.html). |
| **[101–105 · Equity research desk](index.html#track-101)** | Study one MSFT thesis from five angles: [peer valuation](lessons/101_peer_valuation.html), [bear/base/bull prices](lessons/102_price_scenarios.html), [dividends and buybacks](lessons/103_payout_funding.html), [earnings-night reactions](lessons/104_earnings_reaction.html), and [cash-limited paper sizing](lessons/105_paper_trade_ticket.html). |
| **[106–111 · Financial machine learning](index.html#track-106)** | Find [nearest neighbors](lessons/106_market_neighbors.html), [predict returns with ridge](lessons/107_ridge_returns.html), [check probability calibration](lessons/108_direction_calibration.html), [forecast move sizes with a forest](lessons/109_forest_move_size.html), [cluster market states](lessons/110_frozen_market_states.html), and [audit an expanding-window classifier](lessons/111_walkforward_probabilities.html). |
| **[112–119 · Entry rules](index.html#track-112)** | Translate return estimates, neighbor votes and model agreement into pre-sized opening orders; inspect the trade that a second model vetoes. |
| **[120–127 · Probability and sizing](index.html#track-120)** | Compare calibrated win probability with payoff size; use conditional quantiles, residuals or losses among neighbors to decide how much cash to risk. |
| **[128–135 · Regimes, refits and costs](index.html#track-128)** | Veto unusual sessions, freeze a state policy, refresh models without future labels, select a gate in validation, then [replay identical allocations at two fee levels](lessons/135_execution_stress.html). |
| **[136–145 · Mean reversion](index.html#track-136)** | Prior-window z-score, simple RSI(2), three down closes, lower-band re-entry, weak range close, half-gap recovery, volume-weighted discount, failed breakdown, uptrend pullback and high-volume selloff. |
| **[146–150 · Trend and regime strategies](index.html#track-146)** | Prior-channel breakout, bullish EMA crossover, narrow-range release, dual-horizon momentum and a [reversion/breakout regime switch](lessons/150_regime_switch.html). |
| **[151–153 · From prices to a fair trading-model comparison](index.html#track-151)** | Build a label from SPY price fields, follow a fixed signal into a costed account, then change the ridge training label without changing the order convention. |
| **[154–157 · Risk desk: explain and test a portfolio loss limit](index.html#track-154)** | Reconcile component expected shortfall, forecast with filtered historical simulation, diagnose breach clustering and score competing VaR/ES pairs with uncertainty. |
| **[158–161 · VIX, VKOSPI and realized Korean equity risk](index.html#track-158)** | Convert a VIX level to a 30-day move scale, compare close- and range-based estimates for the KOSPI Composite, test a VKOSPI quote on the KOSPI 200 and align US and Korean closing marks. |
| **[162–165 · Option strategy desk](index.html#track-162)** | Compare a listed SPY ATM IV with earlier 10- and 20-return RV. Price straddle, iron-condor and collar tickets using bid/ask sides and entry fees. Each saved input is a separate capture, not a chain history; every expiry P/L is a scenario. |
| **[166–170 · Treasury curve](index.html#track-166)** | Read rate units before interpreting a slope, a belly residual or a parallel shock. |
| **[171–175 · Bond pricing](index.html#track-171)** | Price fixed payments, put a dollar value on one basis point, and test duration against full repricing. |
| **[176–180 · Liability hedging](index.html#track-176)** | Match the value and duration of two promises, then break the hedge with a twist. |
| **[181–185 · Manager evaluation](index.html#track-181)** | Compare an ETF mandate with policy in percentage points, relative growth, tracking risk and dollars. |
| **[186–190 · Performance attribution](index.html#track-186)** | Separate allocation, selection and interaction; link the daily effects to a terminal wealth difference. |
| **[191–195 · Spending policy](index.html#track-191)** | Distinguish asset performance from the checks it can support. Stress timing, return order, cash runway and cuts. |
| **[196–200 · Funding committee](index.html#track-196)** | Reserve the near payment, solve the distant hurdle and write a stressed funding memo. |
| **[201–205 · Portfolio inputs](index.html#track-201)** | From adjusted prices to expected returns, covariance and the two-fund opportunity set. |
| **[206–210 · Efficient portfolios](index.html#track-206)** | Expand the feasible set, draw the frontier, set a return floor, and compare utility and Sharpe objectives. |
| **[211–215 · Cash and pricing](index.html#track-211)** | Separate fund choice from sizing; test caps, implied risk premia and CAPM beta. |
| **[216–220 · Estimation and holdout](index.html#track-216)** | Shrink the means, quantify uncertainty and test frozen weights against equal weight after fees. |

**Run the connected case study offline:**

```sh
.venv/bin/python examples/151_execution_labels.py
.venv/bin/python examples/152_trend_tickets.py --csv output/152_trend_tickets.csv
.venv/bin/python examples/153_forecast_target_audit.py --csv output/153_forecast_target_audit.csv
```

The shipped inputs select `Open`, `Close` and `Adj Close` from [Lab 112’s saved SPY capture](samples/112_ridge_cost_hurdle.json), retaining its version and collection time. Lab 151 uses a short slice around year-end; 152 and 153 share the 2022–2025 bars. The [timing code](examples/holding_period.py) separates features available at the signal close from next-session labels. Lab 153 fits only on labels ending **before** the first evaluation signal. Its error metric includes every evaluation session; its net account includes fees only on fills. This is a comparison on the course’s familiar 2025 sample, not evidence about a genuinely unseen year.

**Strategy lab protocol (136–150).** Compare different entry hypotheses on the same instrument rather than different stocks picked after the fact. Each rule uses trailing SPY observations available at the signal close; none fits a model or optimizes thresholds on the 2025 replay. All 15 use the same cash sizing, next-session execution, costs and daily-entry benchmark as the ML replays below. The [side-by-side comparison](lessons/150_regime_switch.html#strategy-comparison) and [summary CSV](assets/strategy_trading_summary.csv) retain losing rules as well as winning ones. Each lesson has a [dated indicator and trade ledger](assets/strategy_ledgers/). Cash with zero interest is also a reference: beating a losing benchmark need not preserve the starting $10,000. Without an independent calendar the default replay uses the next observed bar. In Python, pass `expected_sessions` to any Lab 136–150 `explore` function to require a full, independently sourced exchange-session list (including lookback dates). The replay rejects missing or unexpected bars before calculating signals or matching orders. Do not derive the expected dates from the price bars being checked. The [Lab 146 auction case](lessons/146_channel_breakout.html) shows how a missing scheduled bar otherwise rolls an order to a later auction.

### Compare one trading method across sectors (Labs 112–150)

Open **Sector comparison** in any of the 39 trading lessons. Each runs its own `explore()` on all 11 [Select Sector SPDR ETFs](https://www.ssga.com/us/en/intermediary/capabilities/equities/sector-investing/select-sector-etfs): XLC communication services, XLY consumer discretionary, XLP consumer staples, XLE energy, XLF financials, XLV health care, XLI industrials, XLK information technology, XLB materials, XLRE real estate and XLU utilities. No sector is chosen or omitted based on performance. The single-ticker worked example is unchanged.

```sh
.venv/bin/python examples/136_mean_reversion_zscore.py --sectors
.venv/bin/python examples/132_validation_gate.py --sectors --csv output/132_sectors.csv
```

These commands use the [shared saved Yahoo daily bars](samples/sectors/us_sector_bars.json); no network is needed. Each sector gets a separate $10,000 account. A fixed rule keeps its parameters; a learned method fits separately to that ETF's own prior observations, with the original refit schedule. All methods trade the same observed 2025 sessions. The input requires the full 2022–2025 session history from the course's SPY calendar: gaps, invalid prices or omitted ETFs fail the comparison rather than being filled or silently dropped. To deliberately replace **only** the sector sample, run `.venv/bin/python examples/sector_replay.py --record` and then `make guide`.

Read three numbers together: **net return** (did the account make money?), **excess over daily entry** (did the rule beat trading that ETF every session under identical execution assumptions?), and **passive hold** (how did owning the ETF continuously compare, including nights and distributions but before investor trading costs?). Check filled trades and closing-equity drawdown before interpreting any lead. The [full comparison CSV](assets/sector_trading_summary.csv) and [per-method dated ledgers](assets/sector_ledgers/) retain losses and no-fill cases. All sectors share a market and a test year: this compares historical behavior, not independent confirmations or future performance.

**ML foundations (106–111).** Each lab has a Yahoo capture of SPY and TLT daily adjusted closes for 2023–2024. `--live` re-fetches this historical window; it does not issue a forecast for today. At close *t*, construct features using observations through *t*. The supervised outcome is SPY’s adjusted return from *t* to the next observed close. Train only on outcomes ending **before** the first evaluation close; never fit a scaler or cluster center on later rows. Labs 106–110 use the last quarter of eligible dates for evaluation; Lab 111 refits at successive block boundaries. Compare errors to the stated baseline on identical dates rather than interpreting an error reduction as a trading profit. [Shared feature and timing code](examples/ml_input.py).

**Advanced ML experiment: [sector forecasting in Lab 107](lessons/107_ridge_returns.html#paper-lab).** Does allowing predictors to interact improve forecasts, and does a lower forecast error translate into a better portfolio? Run `make ml-research` offline. Compare ridge, additive boosted stumps and depth-two boosting on the same 11 ETFs and future holding periods, alongside momentum and equal weight. The [research note](docs/ml-sector-research.md) maps three primary papers to the design, explains the paired uncertainty intervals, and shows how to audit a forecast against the dated CSVs written to `output/ml_research/`.

**Historical trading replays (112–135).** These use **observed Yahoo prices but simulated orders**. Each example studies one of SPY, QQQ, IWM, AAPL, MSFT or NVDA. It learns from daily bars starting in 2022 and evaluates the next observed session’s **open-to-close** return during 2025. The signal date, last eligible training outcome and trade date appear separately. A refit only uses outcomes that ended before the first signal close of its new block. These are later-retrieved, split-normalized data, not a point-in-time quote archive.

Each independent account starts with $10,000. After the signal close, size whole shares against a limit 2% above that close, rounded down to a cent, including entry costs. Skip the order if the next open exceeds the limit; otherwise assume a full fill at the published open and exit at the published close. The base cost is 5 bp on each side, assessed on the respective notionals. No overnight exposure, interest, taxes, partial fills or settlement delays are modeled. The benchmark submits a full-budget order every session under identical limits and costs; it is **not buy-and-hold**. See the [execution model](examples/trade_replay.py), [24-account summary](assets/ml_trading_summary.csv) and [full dated ledgers](assets/ml_ledgers/). The year and symbols are shared across many experiments: comparing the best balance afterward is not independent evidence of an edge.

**Research desk assignment.** Write a short thesis: “I would investigate MSFT at this price because ___; I would change my mind if ___.” Cite one observation from Labs 101–103 and label your own P/E assumption separately. Use Lab 104 to challenge the idea that a beat guarantees a positive open. Use Lab 105 to decide whether the hypothetical position survives a gap; skipping it is a valid conclusion. This is original, Seeking Alpha–inspired analysis using Yahoo data, not Seeking Alpha content, ratings, trade instructions or a performance record. The close date, fiscal period, earnings date and capture time are distinct; snapshot estimates are not a historical consensus archive.

**Quant sample and conventions.** Labs 51–100 use the relevant columns of one historical Yahoo adjusted-close capture for SPY, QQQ, TLT and GLD: 502 observations from January 3, 2023 through December 31, 2024. Each new JSON has its own lesson ID and retains the original capture time. `--live` requests the same historical window, not the latest two years; `--record` replaces only the selected lab’s copy. The shared [quant helper](examples/quant_input.py) rejects duplicate dates and incomplete/nonpositive prices rather than silently bridging gaps; the dates are observed panel dates, not an independently audited exchange calendar. Percent means ×100, a basis point means 0.01%, and annualized daily estimates use 252 observations. Full-sample descriptive estimates are not out-of-sample strategy results.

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
