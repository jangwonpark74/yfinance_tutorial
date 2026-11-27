# yfinance Field Guide

A local, executable course with **150 labs**, including **30 financial machine-learning labs** and **15 rule-based trading strategy labs**, for yfinance **1.8.0**. Open [the start page](index.html), [the first ML trading replay](lessons/112_ridge_cost_hurdle.html), or [the mean-reversion lab](lessons/136_mean_reversion_zscore.html). The [capability map](capabilities.html), HTML lessons, styles, sample results and Python source are local files: no server, CDN, browser extension or API key is needed to read them.

## First five minutes

From a terminal on macOS or Linux, with Python 3.11–3.14 and [uv](https://docs.astral.sh/uv/) installed:

```sh
cd ~/Project/yfinance_tutorial
uv sync --locked
open index.html                         # macOS; elsewhere open it in a browser
uv run python examples/01_first_bars.py
```

Installation needs internet. After setup, use `.venv/bin/python examples/01_first_bars.py` to run entirely offline. Without uv, create a virtual environment with `python3 -m venv .venv` and install `yfinance==1.8.0`, `pandas>=2.2,<4` and `scikit-learn>=1.5,<2` into it. The checked-in uv lock is the reproducible environment.

Run `make run` to replay all numbered examples in order from their saved samples, without network access. Each example prints its filename and results; execution stops with an error if an example fails.

## How the labs work

The [financial review of all 150 labs](docs/financial-lab-review.md) pairs one actual saved result per lesson with a question that tests its interpretation. The same cross-check appears before the code in each lesson. See the [enhancement plan](docs/plans/financial-lab-enhancements.md) for the fixes, acceptance tests, and the research that would require new evidence.

- **No flags:** load the saved, small Yahoo input in `samples/` and execute the real `explore()` calculation. This is not a mock API or a canned stdout transcript.
- **`--live`:** execute that example’s `fetch()` against Yahoo, then run the same calculation. Results can change and the service can throttle. Failure exits nonzero; there is no silent fallback or overwrite of the sample. Local yfinance transport/cache state lives under `.cache/`.
- **`--csv PATH`:** export all result rows, source mode and UTC capture time. It works with either input mode; an existing destination file is replaced.
- **`--record`:** deliberately replace *only this lab’s* saved input after a successful live fetch and calculation. Rebuild the HTML with `make guide` to display the new result. Do not combine with `--live`.

```sh
uv run python examples/09_eps_basis.py --live
uv run python examples/12_watchlist.py --csv output/watchlist.csv
uv run python examples/50_research_scorecard.py --csv output/research_scorecard.csv
uv run python examples/100_walkforward_audit.py --csv output/walkforward_audit.csv
uv run python examples/105_paper_trade_ticket.py --csv output/paper_trade_ticket.csv
uv run python examples/111_walkforward_probabilities.py --csv output/ml_probability_audit.csv
uv run python examples/135_execution_stress.py --csv output/135_execution_stress.csv
uv run python examples/136_mean_reversion_zscore.py --csv output/136_mean_reversion_zscore.csv
make check                             # rebuild all HTML; run offline tests
```

Start by changing `explore()` and replaying the same input. Edit `fetch()` and use `--live` only when you want to change the ticker, period or endpoint. A JSON sample has a lesson ID, provider, library version, capture timestamp, column labels and rows. Samples are normalized inputs to the tutorial, **not full raw API responses**. A collection time is not a market timestamp, an earnings release date or a guarantee of final prices.

## Route through the course

Start any lesson with **Financial meaning**. Before the commands, chart or Python walkthrough, it explains why a reader might care about that particular financial question, how to interpret the answer, and what the answer cannot establish. The lesson-specific introductions live in [financial_meaning.py](financial_meaning.py).

Next, **New terminology** expands acronyms and explains the concepts and units used in that lab’s calculation. The definitions live in [terminology.py](terminology.py) or alongside the trading model in the lesson’s `TERMS` dictionary.

Choose **Visualization** in any lesson to see its saved observations as a chart, coverage grid, or listing/audit display. **Inspect visual data** reveals the values used. Some lessons offer a second view for quantities that need a different scale: the scorecard, for example, shows excess return separately from the number of usable closes.

The Python panels highlight the runnable source and keep line numbers outside the code. The visuals and colors are built into the static guide: reading requires no server or charting package. `uv sync --locked` installs the build tools (Matplotlib and Pygments) for `make guide` and `make check`. If installing manually, add `matplotlib`, `numpy`, and `pygments` before rebuilding the HTML.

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

**Strategy lab protocol (136–150).** Compare different entry hypotheses on the same instrument rather than different stocks picked after the fact. Each rule uses trailing SPY observations available at the signal close; none fits a model or optimizes thresholds on the 2025 replay. All 15 use the same cash sizing, next-session execution, costs and daily-entry benchmark as the ML replays below. The [side-by-side comparison](lessons/150_regime_switch.html#strategy-comparison) and [summary CSV](assets/strategy_trading_summary.csv) retain losing rules as well as winning ones. Each lesson has a [dated indicator and trade ledger](assets/strategy_ledgers/). Cash with zero interest is also a reference: beating a losing benchmark need not preserve the starting $10,000.

**ML foundations (106–111).** Each lab has a Yahoo capture of SPY and TLT daily adjusted closes for 2023–2024. `--live` re-fetches this historical window; it does not issue a forecast for today. At close *t*, construct features using observations through *t*. The supervised outcome is SPY’s adjusted return from *t* to the next observed close. Train only on outcomes ending **before** the first evaluation close; never fit a scaler or cluster center on later rows. Labs 106–110 use the last quarter of eligible dates for evaluation; Lab 111 refits at successive block boundaries. Compare errors to the stated baseline on identical dates rather than interpreting an error reduction as a trading profit. [Shared feature and timing code](examples/ml_input.py).

**Historical trading replays (112–135).** These use **observed Yahoo prices but simulated orders**. Each example studies one of SPY, QQQ, IWM, AAPL, MSFT or NVDA. It learns from daily bars starting in 2022 and evaluates the next observed session’s **open-to-close** return during 2025. The signal date, last eligible training outcome and trade date appear separately. A refit only uses outcomes that ended before the first signal close of its new block. These are later-retrieved, split-normalized data, not a point-in-time quote archive.

Each independent account starts with $10,000. After the signal close, size whole shares against a limit 2% above that close, rounded down to a cent, including entry costs. Skip the order if the next open exceeds the limit; otherwise assume a full fill at the published open and exit at the published close. The base cost is 5 bp on each side, assessed on the respective notionals. No overnight exposure, interest, taxes, partial fills or settlement delays are modeled. The benchmark submits a full-budget order every session under identical limits and costs; it is **not buy-and-hold**. See the [execution model](examples/trade_replay.py), [24-account summary](assets/ml_trading_summary.csv) and [full dated ledgers](assets/ml_ledgers/). The year and symbols are shared across many experiments: comparing the best balance afterward is not independent evidence of an edge.

**Research desk assignment.** Write a short thesis: “I would investigate MSFT at this price because ___; I would change my mind if ___.” Cite one observation from Labs 101–103 and label your own P/E assumption separately. Use Lab 104 to challenge the idea that a beat guarantees a positive open. Use Lab 105 to decide whether the hypothetical position survives a gap; skipping it is a valid conclusion. This is original, Seeking Alpha–inspired analysis using Yahoo data, not Seeking Alpha content, ratings, trade instructions or a performance record. The close date, fiscal period, earnings date and capture time are distinct; snapshot estimates are not a historical consensus archive.

**Quant sample and conventions.** Labs 51–100 use the relevant columns of one historical Yahoo adjusted-close capture for SPY, QQQ, TLT and GLD: 502 observations from January 3, 2023 through December 31, 2024. Each new JSON has its own lesson ID and retains the original capture time. `--live` requests the same historical window, not the latest two years; `--record` replaces only the selected lab’s copy. The shared [quant helper](examples/quant_input.py) rejects duplicate dates and incomplete/nonpositive prices rather than silently bridging gaps; the dates are observed panel dates, not an independently audited exchange calendar. Percent means ×100, a basis point means 0.01%, and annualized daily estimates use 252 observations. Full-sample descriptive estimates are not out-of-sample strategy results.

On any lesson page, choose **Code walkthrough** to trace the actual `fetch()` and `explore()` functions. Expand **Preview the input** to see the saved rows before the calculation, then use **Follow one result row** below the output table to check what the numbers mean. The walkthrough uses the runnable source and the result of replaying the sample, so rebuilding with `make guide` updates the snippets and worked values together.

Every HTML lesson links to its runnable `.py` file, the captured JSON input, upstream documentation, and the adjacent lessons. The capability map also connects the five release families (1.4.x–1.8.x) to concrete labs.

## Validation

`make check` rebuilds all 152 HTML pages and runs the offline tests, including a real CLI replay of all 150 examples in numeric order. The review regressions in [tests/test_review_regressions.py](tests/test_review_regressions.py) use small counterexamples to check ticker alignment, date and return validation, trade costs and allocations, the 2025 evaluation boundary, option quotes and counts, valuation inputs, and insufficient training histories.

Weekly OHLCV fields stay unknown when any supplied daily value for that field is missing. Quarterly distribution totals stay unknown when any supplied dividend field is missing; the ledger also shows how many fields were missing. Neither check detects sessions absent entirely from the input. Option activity remains separate by expiry and side, and nonfinite quotes, IV and activity counts are unavailable rather than usable observations.

Quant price panels require unique ISO date labels and unique asset columns. Return statistics require at least three closes, with longer warm-ups enforced where needed. Portfolio and trading ledgers reject invalid returns, execution prices, fees and allocation inputs. These offline checks validate the teaching calculations and saved captures; they do not verify current Yahoo endpoint availability or establish investment performance.

## Data and use limits

Personal educational use. The site does not contact Yahoo when opened. Captured data may be delayed, partial, revised, or missing; a live session can be incomplete. Today's screen, constituent list, calendar, valuation table and option chain are not point-in-time backtest datasets. The project does not grant redistribution or commercial market-data rights. Consult the [upstream data-use notice](https://ranaroussi.github.io/yfinance/) and the terms it links to before sharing market data. Reference: [pinned changelog](https://github.com/ranaroussi/yfinance/blob/1.8.0/CHANGELOG.rst).
