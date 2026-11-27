# Financial lab review and enhancement plan

**Goal:** Make each runnable lesson defensible as an educational measurement, without presenting a saved snapshot as a live quote, a model score as an order, or a historical simulation as a proven edge.

**Baseline:** `make test` passed 66 tests before changes. Reviewed the executable `explore()`/`decide()` paths for Labs 01–150, their offline replay outputs, and the shared data, timing, and account helpers. The [lab-by-lab review](../financial-lab-review.md) records the financial interpretation and a specific challenge for each lab. A replay is not independent verification of the vendor's observations. No inputs should be re-recorded for this work.

## Implementation sequence

| Step | Evidence and risk | Change and acceptance check |
|---|---|---|
| 1. Observation clocks | `04_weekly_bars.py` counts valid closes as sessions: a week with known highs and all closes missing disappears. `trade_replay.checked_bars` sorts strings before lagging or comparing to the evaluation-year bounds; an unpadded or impossible date can distort training or execution. | Count unique observed daily bars, not closes or expected exchange days. Reject duplicate/invalid daily labels and sort canonical dates at the common input boundary for the quant/trading panels. Prove that an observed week lacking closes survives; an empty calendar bucket does not. Test malformed dates and reversed valid input. |
| 2. Option-IV quality | In the saved Lab 45 first strike, the reported call IV is 0.001% and the put IV is 20.545%. A finite-positive check admits a very precise-looking gap from a suspect input. There is no evidence that the put is mispriced. | Share one small quality rule among Labs 11, 45 and 46. Retain reported positive values for inspection; flag a near-zero reading and withhold the derived pair gap if either leg is missing or flagged. Check both sides, the threshold boundary, an absent leg and a clean positive control. Update the chart and walkthrough. This is a teaching screen, not a universal IV floor. |
| 3. Horizon and risk estimates | `86_path_efficiency.py` silently accepts less than the advertised 63 returns. `97_capped_vol_target.py` can return policy rows with no estimable realized volatility; a passive benchmark is displayed with the same target as the managed policy. | Require the full path window and at least two eligible lagged returns for a sample standard deviation. Show evaluation count, applied target only where applicable, and identical evaluation dates/counts across the two policies. Preserve genuine zero-volatility cases. |
| 4. Economic benchmark | In 2025, some replays finished ahead of the daily-entry comparator but below starting cash. Lab 129 never filled an order. Neither relative outperformance nor zero losses alone shows forecasting skill. | Show return versus zero-interest cash, excess return over the matched intraday comparator in percentage points, and percentage of sessions with a fill. Use actual shares and start/end balances; no-fill is 0% participation, not a winning trade. Reconcile both exported summary files against all dated ledgers; keep losing rules and their original assumptions. |
| 5. Course-wide interpretation | Different labs measure accounting stocks/flows, historical risks, scores or hypothetical dollars. One generic caution does not teach how to challenge each result. | Supply a separate review entry for every actual lesson: link the implementation and lesson, identify its evidence, and give a lab-specific countercheck. Verify 150 unique entries against the example inventory. Link the review and roadmap in the README. |

**Delivery discipline:** For each behavioral step, add or extend a focused offline regression, observe it fail, make the smallest fix, rerun the focused tests, and sample the actual output. Then run `make check` (site build, local links, all 150 CLI replays and full test suite). No new dependency, live request, commit, portfolio allocation or optimized trading threshold is required.

## Delivered and verified

Steps 1–5 are implemented. `make check` rebuilds 152 HTML pages and the lab-by-lab Markdown review; its 72 offline tests include all 150 command-line replays, the missing-data and risk-window regressions, local link checks, and reconciliation of both summary CSVs against all 39 dated trade ledgers. No sample was refreshed.

Two useful instructor demonstrations from the saved replays:

- **Lab 45:** At strike 720 the vendor reports call IV of 0.001% and put IV of 20.545%. Both observations remain in the table; the derived gap is withheld. At strike 722 both legs clear the screen and the 14.245 percentage-point gap is shown. Passing the screen does not establish quote freshness or an arbitrage.
- **Lab 129:** The rule filled no orders, returned 0% on starting cash, and beat the same-ticker daily-entry account by 7.491 percentage points. Seven of the 39 simulated accounts actually lost money while beating their own comparator. The examples are not independent experiments and should not be combined into a track record.

## Subsequent research, not part of this implementation

1. **Timestamped evidence before expanding the universe.** For Labs 19–24 and 101–104, archive dated consensus observations before releases; for 11 and 43–46 retain separate underlying/option quote timestamps. Acceptance: reject a vintage later than the hypothetical decision and show missing history without filling it from a current snapshot.
2. **Uncertainty before ranking.** For the 106–111 forecast labs, build a paired time-block error comparison on identical dates, set the block policy before looking at outcomes, report effective blocks, and suppress intervals when the test has too little history. For the trading labs, do not pool different instruments or treat 39 correlated replays as 39 independent confirmations.
3. **A genuinely new evaluation before claiming an edge.** Freeze rules, fees, benchmark, instruments and dates first; collect a later, unseen interval. Compare net return, participation and drawdown with cash and the matched daily-entry policy. Keep a separately labeled dividend-adjusted passive baseline if a different overnight exposure is of interest. A poor or inconclusive result is publishable; do not retune on the same interval and call it a holdout.
