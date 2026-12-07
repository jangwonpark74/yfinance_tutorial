# Which yfinance labs belong on a quant desk syllabus?

**Decision:** Keep the course as a measurement and research curriculum, not a catalogue of trading strategies. Replace the main exercise in **62**, repair the evidence exports in **116** and **118**, and keep the **39** trading replays as comparative electives rather than independent discoveries. Preserve their losses and idle accounts. Public lesson URLs now follow the learning-order numbers; [the identity map](../examples/lab_ids.py) retains the original IDs.

**Earlier editorial cut:** [22 overlapping trading variants](#the-22-lab-pruning-decision) were pruned from the **guided path**. The [whole-course essential-guide review](essential-guides-review.md) documents a second 22-lab archive decision and 22 new cross-lab guides: 179 guided labs and 44 optional references out of 223 numbered labs. All remain accessible with their original scripts, samples, URLs and losing or no-fill results. `make run` follows the guided path; `make run-all` replays the complete reference library. This is a curriculum reduction, not deletion of cited evidence.

## The 22-lab pruning decision

Selection rule: retain an API/timing foundation, a distinct economic question, or an adverse control; move a model-implementation variant or closely related entry pattern out of the main route when a surviving lab demonstrates the inference boundary. These comparisons are **optional**, not evidence that the omitted method is inferior or that a retained method is profitable. The prior 165-lab table below still describes what each script teaches; its “Keep · elective” classification does not imply every elective belongs in the guided path.

| Moved to the optional archive | Why it is not a prerequisite | Main-path substitute or control |
|---|---|---|
| [139 · sparse entry](../lessons/139_sparse_entry.html) | One more fitted regression variant. | [132](../lessons/132_ridge_returns.html) for forecast versus baseline, [138](../lessons/138_ridge_cost_hurdle.html) for an order. |
| [140 · robust entry](../lessons/140_robust_entry.html) | Outlier-resistant fit is an advanced estimator choice, not a new execution contract. | [138](../lessons/138_ridge_cost_hurdle.html) and the risk forecast check in [62](../lessons/62_vol_clustering.html). |
| [143 · randomized splits](../lessons/143_random_splits.html) | Forest averaging extends a tree without changing the funded comparison. | [141 · tree leaf](../lessons/141_tree_leaf.html). |
| [144 · boosted residuals](../lessons/144_boosted_residuals.html) | Another ensemble mechanism on the same fee and calendar. | [141](../lessons/141_tree_leaf.html) and [138](../lessons/138_ridge_cost_hurdle.html). |
| [145 · consensus entry](../lessons/145_consensus_entry.html) | Agreement between two correlated forecasts is not independent validation. | [149 · calibration](../lessons/149_calibrated_margin.html) and [158 · frozen gate](../lessons/158_validation_gate.html). |
| [146 · logistic budget](../lessons/146_logistic_budget.html) | Probability-to-size mapping requires payoff and risk assumptions taught elsewhere. | [150 · payoff](../lessons/150_payoff_asymmetry.html) and [151 · tail sizing](../lessons/151_quantile_sizing.html). |
| [147 · Bayes evidence](../lessons/147_bayes_evidence.html) | Conditional-independence modeling is a specialist classification exercise. | [149](../lessons/149_calibrated_margin.html) keeps the probability audit. |
| [148 · covariance boundary](../lessons/148_covariance_boundary.html) | A second classification geometry without a new return target. | [149](../lessons/149_calibrated_margin.html). |
| [152 · residual buffer](../lessons/152_residual_buffer.html) | A second adverse-move sizing estimator. | [151](../lessons/151_quantile_sizing.html) keeps the loss-budget caveat. |
| [153 · neighbor tail](../lessons/153_neighbor_tail.html) | Local tail sizing combines already separated questions. | [142 · neighbor vote](../lessons/142_neighbor_vote.html) and [151](../lessons/151_quantile_sizing.html). |
| [154 · novelty veto](../lessons/154_novelty_veto.html) | Distance from training data is not a return sign. | [155 · zero-fill control](../lessons/155_state_policy.html) and [158](../lessons/158_validation_gate.html). |
| [156 · component forecast](../lessons/156_component_forecast.html) | PCA is another feature representation, not independent market evidence. | [132](../lessons/132_ridge_returns.html) and [89 · covariance conditioning](../lessons/89_covariance_shrinkage.html). |
| [157 · rolling refresh](../lessons/157_rolling_refresh.html) | A refit schedule is a specialist policy choice. | [136 · chronological scores](../lessons/136_walkforward_probabilities.html). |
| [159 · decay weighting](../lessons/159_decay_weighted.html) | A recency half-life is an additional modeling hypothesis. | [136](../lessons/136_walkforward_probabilities.html) and [158](../lessons/158_validation_gate.html). |
| [160 · two-model budget](../lessons/160_two_model_budget.html) | Direction/risk separation can follow after payoff and tail sizing, not before. | [150](../lessons/150_payoff_asymmetry.html) and [151](../lessons/151_quantile_sizing.html). |
| [164 · three down closes](../lessons/164_three_down_closes.html) | Another adjacent-session dip pattern. | [162 · prior z-score](../lessons/162_mean_reversion_zscore.html) and [163 · RSI](../lessons/163_rsi2_reversal.html). |
| [166 · weak range close](../lessons/166_weak_range_close.html) | Closing-location variation of a next-open reversal. | [165 · band re-entry](../lessons/165_lower_band_reentry.html). |
| [168 · volume-weighted anchor](../lessons/168_volume_weighted_anchor.html) | A weighted daily-close anchor is easily mistaken for transaction VWAP. | [13 · intraday VWAP proxy](../lessons/13_intraday_vwap.html) and [162](../lessons/162_mean_reversion_zscore.html). |
| [169 · failed breakdown](../lessons/169_failed_breakdown.html) | Another rejection/re-entry pattern. | [165](../lessons/165_lower_band_reentry.html) and [172 · breakout](../lessons/172_channel_breakout.html). |
| [170 · uptrend pullback](../lessons/170_uptrend_pullback.html) | Trend-gated dip is a composite of two retained families. | [162](../lessons/162_mean_reversion_zscore.html) and [175](../lessons/175_dual_horizon_momentum.html). |
| [171 · volume flush](../lessons/171_volume_flush.html) | An abnormal-volume dip combines prior-volume and reversal checks. | [16 · lagged volume](../lessons/16_lagged_volume.html) and [162](../lessons/162_mean_reversion_zscore.html). |
| [174 · narrow range release](../lessons/174_narrow_range_release.html) | A second breakout confirmation on the same historical tape. | [172](../lessons/172_channel_breakout.html) and [173 · crossover event](../lessons/173_ema_cross_event.html). |

The guided trading electives deliberately **retain** the cash-only/no-fill counterexample [155](../lessons/155_state_policy.html), the negative neighbor-vote account [142](../lessons/142_neighbor_vote.html), the calibrated-but-losing [149](../lessons/149_calibrated_margin.html), validation gate [158](../lessons/158_validation_gate.html), and fee stress [161](../lessons/161_execution_stress.html). Selecting only profitable replays would be a biased prune. The 20 modern-portfolio, 35 institutional and three news labs address distinct data/API, optimization, liability, attribution or timestamp questions; none was deleted to reach a numerical target. No new numbered lab is justified without a new, point-in-time historical news source: the current yfinance feed cannot support a defensible historical sentiment trading backtest. The optional [LLM paper worksheet](llm-news-trading.md) remains explicitly prospective and non-executing.

## Findings that changed the curriculum

| Lab | What was wrong | What the revised lab establishes |
|---|---|---|
| [62 · Variance forecasts](../lessons/62_vol_clustering.html) | Its main task repeated 59's signed-versus-absolute lag correlation across more ETFs. Neither correlation tests whether adapting yesterday's risk estimate improves tomorrow's forecast. | Compare a fixed 0.94 EWMA with an expanding mean of prior squared returns on the **same 481 later outcomes per ETF**. Across SPY, QQQ, TLT and GLD the EWMA had a lower mean loss, but each paired five-session block interval included zero. For SPY the loss difference was **−0.002**, interval **[−0.067, +0.075]**. That is an inconclusive comparison, not a reason to deploy EWMA. |
| [116 · Rank IC](../lessons/116_rank_ic.html) | The calculation kept only its last 24 completed anchors, including in CSV. A reader averaging that export found **−0.017** mean IC; all eligible anchors give **+0.0475**. The choice of display window changed even the sign. | Export **80/80** dated anchors. Keep ties, use the next close for entry, and retain the deliberately premature label as a timing control. Four assets and one historical path cannot establish alpha. |
| [118 · Selloff event study](../lessons/118_event_study.html) | The study reported full counts but exported only its last 12 retained events. Their mean five-session return was **+0.414%**, not the full retained mean of **+0.608%**. | Export **27/27** retained events. Of **45** completed triggers, **18** were excluded by spacing; **2** additional triggers lacked a completed outcome. This describes priced outcomes after the specified delay, not excess return or a causal rebound. |

**Why not replace losing trading labs?** On the saved 2025 single-instrument ledgers, **24** accounts gained, **14** lost and **one** never filled. **Seven** of the losses still beat the matched daily-entry comparator. Lab 155 is the sharpest control: sitting entirely in cash produced **0.000%** yet beat daily entry by **7.491 percentage points**. Fewer trips also pay fewer fees. Excess over daily entry mixes timing, participation and avoided costs; it is not risk-adjusted alpha. The 15 fixed-rule accounts all use SPY; the 24 ML examples use several different instruments. Neither cross-ticker rankings nor the 11-sector reruns supply independent years of evidence.

The [sector accounts](../assets/sector_trading_summary.csv) show how often that distinction matters. Of 429 rule–ETF replays, **376** beat daily entry, yet **147 of those 376 lost money**. Only **46 of 429** beat passive holding before its fees. Passive holding includes nights and distributions; it measures an opportunity cost, not like-for-like timing skill. All 429 rows reuse the same trading year and each ETF appears under many rules. Do not treat them as 429 independent tests. To investigate timing skill, freeze one rule and instrument, compare against signal-blind entries matched for exposure and trading frequency, and score both on a later, untouched period with the same fill and cost assumptions.

**Suggested order:** For a first research assignment, take **03 → 15 → 18** to establish which returns are measurable. For signal research, take **116 → 122 → 124 → 125 → 130 → 137** to distinguish a rank, a knowable label and a funded trade. For risk research, take **55 → 61 → 62 → 72–75** to connect a loss measure, a forecast, a benchmark and a scoring rule. Leave the individual estimator and entry-rule variants for a specific question, not as 39 successive prerequisites.

## Reading the decisions

- **Keep · core:** a transferable measurement or research control. Core means worth teaching, not that every learner needs every specialization.
- **Keep · reference:** useful API, identity or snapshot semantics; not a point-in-time factor or standalone research conclusion.
- **Keep · elective:** a specialized method, diagnostic or strategy illustration. The last column specifies the inference it can support and the one it cannot.
- **Replace / Repair → core:** the actual exercise or calculation changed, not just its description. Counts are mutually exclusive: **71** unchanged core, **15** reference, **76** electives, **1** replacement and **2** repairs.

## Evidence and scope

Reviewed the numbered Python scripts, saved input and exercise, shared calculation or decision path, returned results, and their use in the historical guide and synthetic teaching edition. The table gives one editorial decision per actual script. **Rows (H/S)** are *output* rows in the historical and synthetic replays, not independent observations. Except where noted, the evidence is the **first nonmissing value of the named field in output order**; row numbers start at one. It is a way to find a result, not a selection of the best case or necessarily an evaluation statistic. For **138–176**, evidence instead reads **filled round trips; net return on starting cash; excess over matched daily entry in percentage points**, calculated over the whole historical ledger. Signal precedes trade and, where applicable, last training outcome precedes signal; cumulative net P/L reconciles to closing equity.

Historical snapshots are later-retrieved data. The student edition's invented observations can falsify arithmetic or timing logic but cannot corroborate market performance. No provider refresh, independent exchange-calendar certification, quote synchronization, capacity study, or genuinely new investment holdout is implied. The [instructor's replay review](financial-lab-review.md) links each lesson to its source, capture time and countercheck. The [full single-instrument ledgers](../assets/ml_ledgers/) and [fixed-rule ledgers](../assets/strategy_ledgers/) preserve the daily account evidence.


### Price foundations

| Lab | Decision | Rows (H/S) | Saved evidence | Desk judgment |
|---|---|---:|---|---|
| [01 · Read your first price bars](../lessons/01_first_bars.html) | Keep · core | 5 / 2 | row 1: Range USD = 31.540 | Start here: high minus low measures the width of the session's price range, not the path travelled or a return an investor could have earned. |
| [02 · See what a dividend changes](../lessons/02_prices_and_dividends.html) | Keep · core | 6 / 5 | row 2: Adj Close change % = 1.089 | Reconcile the ordinary price move, cash entitlement and adjusted move on the same share basis. Entitlement is not spendable cash on the ex-date. |
| [03 · Compare two tickers on the same dates](../lessons/03_batch_returns.html) | Keep · core | 5 / 5 | row 2: SPY change % = 4.709 | Difference each ticker before aligning returns. Otherwise dropping a missing intermediate close manufactures a comparable-looking daily return. |
| [04 · Build weekly OHLCV from daily bars](../lessons/04_weekly_bars.html) | Keep · core | 5 / 5 | row 1: Sessions = 2 | Keep the first open, last close and volume on the same weekly bucket; counting observations is not verifying the exchange calendar or bar availability. |

### Research tools

| Lab | Decision | Rows (H/S) | Saved evidence | Desk judgment |
|---|---|---:|---|---|
| [19 · Read a valuation table](../lessons/19_valuations.html) | Keep · reference | 3 / 3 | row 1: Forward P/E = 24.038 | Keep the API lesson, not a valuation signal. A Current multiple and two quarter ends do not establish cheapness or the multiple available on an old trade date. |
| [20 · Scope a sector to one market](../lessons/20_regional_sector.html) | Keep · reference | 8 / 2 | row 1: Market weight % = 23.281 | Useful as a check on the region argument. Eight reported constituents cannot supply a historical UK sector universe; never normalize them to stand for the whole sector. |
| [21 · Build a dividend screen](../lessons/21_dividend_screen.html) | Keep · reference | 5 / 2 | row 1: Symbol = ZWS | Teach filtering versus ranking. A capped page of positive trailing dividend payers cannot identify the best yield, let alone forecast a sustainable payout. |
| [09 · Look up exchange trading hours](../lessons/09_exchange_sessions.html) | Keep · core | 5 / 2 | row 1: Regular hours = 6.500 | A session is an exchange-local interval, not a fixed UTC offset. Essential before joining US and Korean observations or comparing a half day with a full day. |

### Applied workflows

| Lab | Decision | Rows (H/S) | Saved evidence | Desk judgment |
|---|---|---:|---|---|
| [22 · Compare EPS on the same basis](../lessons/22_eps_basis.html) | Keep · reference | 4 / 2 | row 1: Normalized minus GAAP = 0.096 | Match EPS basis, horizon and currency. The archived arithmetic lacks currency fields: keep the comparison but do not certify it as a verified same-currency earnings adjustment. |
| [23 · Read a watchlist calendar](../lessons/23_watchlist_events.html) | Keep · reference | 2 / 2 | row 1: Date fields supplied = 3 | Appropriate as calendar-feed coverage only. Two endpoints of an earnings window need not be two announcements; a dividend can populate two different date fields. |
| [177 · Inspect an option-chain snapshot](../lessons/177_option_chain.html) | Keep · core | 5 / 3 | row 1: Mid USD = 3.195 | Keep the quote-quality screen before any option valuation. A displayed midpoint and provider IV are neither an executable entry nor a synchronized quote. |
| [17 · Export an auditable watchlist](../lessons/17_watchlist.html) | Keep · core | 3 / 3 | row 1: Status = at panel end | Retain missing and lagging tickers in the deliverable. “At panel end” is relative to this file, not proof that a mark is current at a portfolio cutoff. |

### Financial statements

| Lab | Decision | Rows (H/S) | Saved evidence | Desk judgment |
|---|---|---:|---|---|
| [24 · Measure fiscal-year revenue growth](../lessons/24_revenue_growth.html) | Keep · core | 4 / 4 | row 2: YoY % = 15.670 | Match fiscal ends and show the sales base. The growth calculation on the captured statement is defensible; trading on it at period end rather than publication is not. |
| [25 · Trace a dollar of sales through the income statement](../lessons/25_profit_margins.html) | Keep · elective | 4 / 4 | row 1: Gap pp = 27.147 | Keep for equity researchers: reconcile the change in operating income to sales and margin. The gross/operating gap alone does not identify which expense drove it. |
| [26 · Compare working capital with the current ratio](../lessons/26_liquidity.html) | Keep · elective | 5 / 4 | row 2: Current ratio = 1.769 | Keep the stock/flow distinction. Current assets less current liabilities is a dated balance, not the cash available to meet a particular payment tomorrow. |
| [27 · Reconcile free cash flow](../lessons/27_free_cash_flow.html) | Keep · core | 5 / 4 | row 2: Difference USD bn = 0.000 | Rebuild cash flow using signed capex and reconcile to the reported line. Agreement checks accounting arithmetic, not the quality or persistence of cash generation. |
| [28 · Distinguish basic and diluted share counts](../lessons/28_share_dilution.html) | Keep · elective | 4 / 4 | row 1: Increment % = 0.349 | Estimate the denominator effect at fixed earnings. Diluted weighted-average shares are not the actual new shares issued during the reporting year. |
| [29 · Join earnings to cash flow](../lessons/29_cash_conversion.html) | Keep · elective | 5 / 4 | row 2: Cash / earnings = 1.210 | Keep ratio and dollar gap together. A large cash/earnings ratio on a small profit tells a different story from the same dollar gap on normal earnings. |

### Analyst expectations

| Lab | Decision | Rows (H/S) | Saved evidence | Desk judgment |
|---|---|---:|---|---|
| [30 · Measure disagreement on sales](../lessons/30_sales_estimates.html) | Keep · reference | 4 / 4 | row 1: Range / avg % = 2.364 | Read analyst range with contributor count; low/high are respondent extremes, not quantiles of a predictive distribution. |
| [31 · Read the revision trail for one EPS horizon](../lessons/31_eps_vintages.html) | Keep · reference | 4 / 2 | row 1: 30-day EPS change = 0.020 | The revision trail measures one horizon across lookbacks. A changing contributor roster can move consensus even if each continuing analyst cuts; it is not a vintage archive. |
| [32 · Count upward versus downward EPS revisions](../lessons/32_revision_breadth.html) | Keep · reference | 4 / 2 | row 1: Net breadth % = 26.316 | Good breadth example: revision direction and size can disagree. Do not infer a flow of new revisions by differencing overlapping rolling counts. |
| [33 · Reconstruct an earnings surprise](../lessons/33_earnings_surprises.html) | Keep · core | 4 / 3 | row 1: Surprise % = 34.076 | Keep as an event-data checkpoint: actual minus forecast has meaning only on a common EPS basis; a stored comparator is not proof it was available pre-release. |
| [34 · Turn rating counts into a distribution](../lessons/34_rating_mix.html) | Keep · reference | 4 / 2 | row 1: Buy share % = 94.828 | Buy-share is a proportion of observed recommendations. The denominator matters; it is neither an average return forecast nor a count of new upgrades. |
| [35 · Put analyst targets on one scale](../lessons/35_target_range.html) | Keep · reference | 4 / 8 | row 1: Distance % = -10.370 | A target-price gap can close because the stock rose, without any analyst revision. The median target is not a probability-weighted fair value. |

### Funds and discovery

| Lab | Decision | Rows (H/S) | Saved evidence | Desk judgment |
|---|---|---:|---|---|
| [36 · Read a fund’s asset mix](../lessons/36_asset_mix.html) | Keep · reference | 6 / 3 | row 1: Weight % = 99.940 | Retain the disclosed asset mix. Reweighting disclosed categories to 100% would make missing exposures look like observed zeros. |
| [37 · Measure concentration in disclosed holdings](../lessons/37_holdings_concentration.html) | Keep · core | 10 / 2 | row 1: Cumulative % = 8.159 | A concentration check should keep fund NAV as denominator. A top-holdings subtotal is meaningful; concentration of the undisclosed tail is not identified. |
| [38 · Compare two funds’ sector allocations](../lessons/38_sector_tilts.html) | Keep · core | 11 / 2 | row 1: Tilt pp = 19.780 | A sector tilt is a difference in weights, not return attribution. Compare like denominators and leave a missing fund-sector entry unknown. |
| [10 · Resolve a company name to a tradable symbol](../lessons/10_symbol_search.html) | Keep · reference | 5 / 3 | row 1: Equity candidate = True | Demote to instrument discovery, not automatic security resolution. The Toyota capture includes TM, 7203.T and another Tokyo-listed issuer; an EQUITY flag cannot choose among them. |
| [39 · Read industry peer weights](../lessons/39_industry_peers.html) | Keep · reference | 8 / 2 | row 1: Leader = 1 = 1.000 | Relative-to-leader is a size ratio inside the returned list. Use the original industry weights, not that ratio, to talk about concentration. |
| [40 · Estimate overlap from two top-holdings lists](../lessons/40_fund_overlap.html) | Keep · core | 7 / 2 | row 1: Cumulative overlap % = 7.701 | Keep because it turns incomplete holdings into a bound rather than a false exact overlap. The bound assumes compatible dates, identifiers and long-only holdings. |

### Markets, currencies and sessions

| Lab | Decision | Rows (H/S) | Saved evidence | Desk judgment |
|---|---|---:|---|---|
| [11 · Read a Korean stock and ETF in local units](../lessons/11_korean_listings.html) | Keep · reference | 10 / 6 | row 3: Close KRW = 171,300.000 | Keep as identifier and currency plumbing. A common KRW denomination does not make a stock and an ETF equivalent, or last-observed marks contemporaneous. |
| [12 · Translate a won-denominated close to dollars](../lessons/12_fx_translation.html) | Keep · core | 8 / 3 | row 1: Indicative USD = 146.060 | Verify the FX quote direction by units: KRW divided by KRW per USD gives USD. Same-date equity and FX marks need not have been available at the same instant. |
| [05 · Audit a stock split in price history](../lessons/05_split_events.html) | Keep · core | 5 / 3 | row 1: Split recorded = False | Demonstrate double adjustment on split-normalized closes. A large artificial price move from adjusting twice is a data-basis error, not a trading loss. |
| [13 · Estimate the average price paid so far today](../lessons/13_intraday_vwap.html) | Keep · core | 10 / 3 | row 1: VWAP proxy = 712.837 | Keep as a bar-based execution benchmark proxy. Weighting typical prices by volume cannot recover the transaction VWAP or prove a fill at the plotted value. |
| [06 · Build a quarterly distribution ledger](../lessons/06_cash_distributions.html) | Keep · elective | 4 / 1 | row 1: Cash / share USD = 1.696 | Distinguish a verified zero distribution from a missing dividend field. A quarterly dollar-per-share sum is neither yield nor a total return series. |
| [07 · Rebase two assets to the same starting value](../lessons/07_common_base.html) | Keep · core | 23 / 65 | row 1: SPY index = 100.000 | Rebase both adjusted series at a common valid observation. A higher subsequent index is more growth since the anchor, not the more expensive share. |

### Return and risk measurement

| Lab | Decision | Rows (H/S) | Saved evidence | Desk judgment |
|---|---|---:|---|---|
| [46 · Estimate rolling realized volatility](../lessons/46_realized_volatility.html) | Keep · core | 6 / 6 | row 1: 20-day vol % = 23.453 | Useful risk foundation: full windows of daily returns, a stated sample SD and annualization convention. Scaling by the square root of 252 is not a one-year forecast. |
| [47 · Track a drawdown from its running peak](../lessons/47_drawdown.html) | Keep · core | 6 / 6 | row 1: Drawdown % = -19.905 | Keep peak-to-current loss separate from volatility. The sample's deepest observed drawdown is conditional on the starting peak and cannot bound future loss. |
| [48 · Measure range including overnight gaps](../lessons/48_true_range.html) | Keep · core | 6 / 6 | row 1: True range = 24.250 | Prior close is necessary to capture a price gap in true range. Range in price units is not a Gaussian sigma or a loss cap for a stop order. |
| [49 · Compare correlations with their sample counts](../lessons/49_return_correlation.html) | Keep · core | 3 / 3 | row 1: Paired returns = 64 | Retain pair-specific observation counts. Correlations on different date sets cannot simply be assembled into a portfolio covariance matrix without checking consistency. |
| [50 · Estimate sensitivity to a benchmark](../lessons/50_benchmark_beta.html) | Keep · core | 1 / 1 | row 1: QQQ beta vs SPY = 1.485 | Beta is covariance divided by market variance on paired returns. A high correlation does not imply unit beta; a fitted slope is not an implementable hedge on its own. |
| [08 · Reconcile opening gaps and session moves](../lessons/08_overnight_session.html) | Keep · core | 6 / 6 | row 1: Compounded % = -1.962 | Keep the two endpoint dates and compound both legs. An interval from the previous observed close is not necessarily one overnight session. |

### Option-chain research

| Lab | Decision | Rows (H/S) | Saved evidence | Desk judgment |
|---|---|---:|---|---|
| [178 · Compare spreads on a common scale](../lessons/178_option_spreads.html) | Keep · core | 7 / 4 | row 1: Spread / mid % = 0.345 | Quote spread relative to midpoint is a friction diagnostic. It is not realized slippage, especially without a simultaneous timestamp and displayed size. |
| [179 · Separate trading volume from open interest](../lessons/179_option_activity.html) | Keep · reference | 2 / 2 | row 1: Volume / OI = 7.741 | Volume is flow during a period; open interest is a stock. Their ratio cannot distinguish opening from closing trades or identify informed direction. |
| [180 · Compare put and call IV at matched strikes](../lessons/180_paired_iv.html) | Keep · elective | 7 / 3 | row 1: Pair check = Near-zero IV; gap withheld | Keep the same-strike, same-expiry comparison and withhold suspect tiny IVs. A call/put IV gap is not a cash-price parity arbitrage. |
| [181 · Compare implied volatility across expirations](../lessons/181_iv_term_structure.html) | Keep · elective | 2 / 2 | row 1: Days = 7 | Nearest listed expiries and strikes are a useful snapshot. Different moneyness and actual days prevent calling this a constant-maturity forward variance curve. |

### Data quality and capstone

| Lab | Decision | Rows (H/S) | Saved evidence | Desk judgment |
|---|---|---:|---|---|
| [15 · Audit price bars before analysis](../lessons/15_bar_audit.html) | Keep · core | 5 / 20 | row 1: Audit = OK | Mandatory ingestion gate: keep bad rows visible rather than computing through them. A clean OHLC relation does not detect a whole missing session. |
| [14 · Audit a cross-market date join](../lessons/14_calendar_alignment.html) | Keep · core | 7 / 3 | row 1: Coverage = paired date | Coverage on a union of local dates is useful; a paired date is not simultaneous market information. Use 161 for the as-of version of the question. |
| [16 · Build a volume baseline without looking ahead](../lessons/16_lagged_volume.html) | Keep · core | 6 / 6 | row 1: Volume multiple = 1.481 | Compare volume to an earlier median that excludes the test observation. Partial sessions need comparable elapsed time, not a denominator from a full day. |
| [18 · Build a coverage-gated ETF research scorecard](../lessons/18_research_scorecard.html) | Keep · core | 4 / 4 | row 1: Excess vs SPY pp = 0.000 | Strong first capstone: require a common complete return window and valid benchmark, then separate excess return from tracking error. Blanks are a defensible result. |

### Return distributions and path risk

| Lab | Decision | Rows (H/S) | Saved evidence | Desk judgment |
|---|---|---:|---|---|
| [51 · Reconcile log returns with compounded wealth](../lessons/51_log_compounding.html) | Keep · core | 4 / 4 | row 1: Compounded % = 58.243 | Reconcile cumulative simple return to summed log growth. Summing daily simple returns is an approximation, not the account balance. |
| [52 · Measure the arithmetic–geometric growth gap](../lessons/52_growth_drag.html) | Keep · core | 4 / 4 | row 1: Gap bp = 0.326 | Arithmetic return describes a one-period mean; geometric return describes growth. Keep the exact gap rather than treating half the variance as an identity for every distribution. |
| [53 · Decompose mean return into wins and losses](../lessons/53_payoff_expectancy.html) | Keep · core | 4 / 4 | row 1: Loss contribution bp = -26.179 | Weight gains and losses by their frequencies, including flats in the denominator. A high historical win rate can coexist with negative expectancy and says nothing about costs. |
| [54 · Estimate zero-target downside deviation](../lessons/54_downside_deviation.html) | Keep · elective | 4 / 4 | row 1: Downside % = 8.556 | A hurdle defines what counts as downside. Averaging squared shortfalls across all days measures a different quantity from average severity conditional on a miss. |
| [55 · Separate historical VaR from expected shortfall](../lessons/55_tail_losses.html) | Keep · core | 4 / 4 | row 1: Tail days = 26 | Keep empirical tail mass explicit. Counting every observation beyond an interpolated quantile need not average exactly the worst 5% when the sample is discrete. |
| [56 · Measure the worst five-session holding period](../lessons/56_multiday_loss.html) | Keep · core | 4 / 4 | row 1: Five-day end = 2024-08-07 | Measure the worst five-observation holding period directly from its endpoints. Overlapping outcomes describe path risk; they are not independent five-day trials. |
| [57 · Count consecutive sessions below a peak](../lessons/57_underwater_duration.html) | Keep · core | 4 / 4 | row 1: Current spell = 16 | Show duration as well as depth; an open drawdown is right-censored. Restarting the peak at the reporting date can erase a real underwater spell. |
| [58 · Measure persistent drawdown with the Ulcer Index](../lessons/58_ulcer_index.html) | Keep · elective | 4 / 4 | row 1: Ulcer index % = 2.669 | Use RMS drawdown when persistence matters. Two paths with the same worst loss can impose different sustained pain; this is a path statistic, not a forecast. |
| [59 · Read a return autocorrelation profile](../lessons/59_serial_dependence.html) | Keep · core | 4 / 4 | row 1: Pairs = 500.000 | Keep as the single descriptive autocorrelation lesson. Compare signed moves and magnitudes on matched pairs; searching several lags is not a prespecified prediction test. |
| [60 · Test variance scaling across disjoint blocks](../lessons/60_variance_ratio.html) | Keep · elective | 4 / 4 | row 1: Complete blocks = 100 | A disjoint variance ratio is sensitive to block alignment. Near one at one horizon does not establish a random walk, especially with few long blocks. |

### Risk estimation and inference

| Lab | Decision | Rows (H/S) | Saved evidence | Desk judgment |
|---|---|---:|---|---|
| [61 · Forecast next-session risk with EWMA](../lessons/61_ewma_forecast.html) | Keep · core | 20 / 20 | row 1: Forecast daily % = 0.691 | Keep the forecast clock explicit: today's squared move changes tomorrow's variance, not today's forecast. Compare decay and seed sensitivity before scoring in 62. |
| [62 · Does a faster risk forecast beat a simple baseline?](../lessons/62_vol_clustering.html) | Replace → core | 4 / 4 | row 1: Paired difference = -0.002 | Replace the duplicate lag-one exercise with a paired forecast contest. A large magnitude correlation is not the decision criterion; use later QLIKE against expanding history and read the uncertainty interval. |
| [63 · Compare robust and conventional volatility](../lessons/63_robust_scale.html) | Keep · elective | 4 / 4 | row 1: MAD vol % = 11.271 | Contrast sensitivity to an extreme observation without deleting the loss. MAD is a robust scale estimator, not tail insurance or a substitute for stress testing. |
| [64 · Split the daily second moment by sign](../lessons/64_partial_variance.html) | Keep · elective | 4 / 4 | row 1: Down share % = 44.031 | Downside share decomposes raw squared moves, without centering. It is not the probability of a down day or the fraction of portfolio losses borne by an asset. |
| [65 · Contrast quadratic and bipower variation](../lessons/65_bipower_proxy.html) | Keep · elective | 4 / 3 | row 1: Positive gap share % = 7.919 | Keep as a sampling-frequency counterexample only. Adjacent products at daily closes are not high-frequency evidence that jumps caused a particular share of variance. |
| [66 · Estimate uncertainty in mean returns with HAC](../lessons/66_hac_precision.html) | Keep · core | 4 / 4 | row 1: HAC SE bp = 3.509 | Use HAC uncertainty for an estimated mean when returns are dependent. Distinguish the SE of the mean from portfolio volatility; bandwidth choice remains material. |
| [67 · Bootstrap an interval for mean daily return](../lessons/67_block_bootstrap.html) | Keep · core | 3 / 3 | row 1: Block = 1 | Resample consecutive returns to preserve some dependence. A circular-block interval quantifies uncertainty conditional on this tape, not the chance of a new crisis. |
| [68 · Measure co-exceedance in the lower tail](../lessons/68_tail_dependence.html) | Keep · elective | 4 / 4 | row 1: SPY tail days = 51 | Joint empirical tail frequency versus marginal independence is a useful stress diagnostic, not an estimate of asymptotic copula tail dependence. |
| [69 · Compare benchmark sensitivity on up and down days](../lessons/69_downside_beta.html) | Keep · elective | 4 / 4 | row 1: Pairs = 212 | Condition on the sign of the market before fitting each slope. A difference between up and down beta can reflect the composition and size of the two subsamples. |
| [70 · Test a fitted hedge ratio out of sample](../lessons/70_hedge_validation.html) | Keep · core | 2 / 2 | row 1: Residual vol % = 7.211 | Freeze the hedge ratio in the first window and test residual volatility later. This evaluates exposure reduction, not the net P/L of a financed short hedge. |

### Portfolio construction and attribution

| Lab | Decision | Rows (H/S) | Saved evidence | Desk judgment |
|---|---|---:|---|---|
| [84 · Follow buy-and-hold weight drift](../lessons/84_weight_drift.html) | Keep · core | 4 / 4 | row 1: Drift pp = 1.898 | Track sleeve wealth before normalizing holdings. Equal opening dollars do not stay equally weighted; drift is what the next rebalance must actually trade. |
| [85 · Compare constant mix with buy and hold](../lessons/85_rebalance_paths.html) | Keep · core | 25 / 26 | row 1: Constant mix = 100.000 | Compare constant mix with buy-and-hold on the same path. Gross rebalancing gains can disappear once turnover costs are introduced in 95–96. |
| [86 · Allocate by inverse standalone volatility](../lessons/86_inverse_vol_weights.html) | Keep · elective | 4 / 4 | row 1: Inverse vol % = 29.430 | Useful heuristic benchmark. Inverse standalone volatility need not equalize covariance-based risk contributions, especially with duplicate exposures. |
| [87 · Decompose portfolio volatility by asset](../lessons/87_euler_risk.html) | Keep · core | 4 / 4 | row 1: Risk share % = 24.445 | Euler contributions must sum to total volatility. A marginal change in one asset is not a funded trade; the source of proceeds changes the answer. |
| [88 · Quantify diversification at several stock weights](../lessons/88_diversification_ratio.html) | Keep · elective | 5 / 5 | row 1: Diversification ratio = 1.000 | Diversification ratio and minimum variance solve different objectives even on the same covariance. Compare like-for-like feasible weights rather than naming a universal optimum. |
| [89 · Stabilize a covariance matrix by shrinkage](../lessons/89_covariance_shrinkage.html) | Keep · core | 5 / 5 | row 1: Condition number = 31.953 | Keep shrinkage as estimation discipline. Improving conditioning is a numerical result; evaluate resulting fixed weights on later outcomes before claiming better risk control. |
| [90 · Measure concentration in principal components](../lessons/90_pca_concentration.html) | Keep · elective | 4 / 4 | row 1: Explained % = 50.110 | Use covariance PCA for risk in original units and correlation PCA for standardized co-movement. Near-tied components can rotate; a loading is not a stable trade. |
| [91 · Solve a two-asset minimum-variance allocation](../lessons/91_min_variance.html) | Keep · core | 4 / 4 | row 1: SPY % = 50.000 | Compare analytical two-asset minimum variance with long-only and capped solutions. An in-sample minimum is a property of estimated covariance, not a risk guarantee. |
| [92 · Solve equal risk budgets with correlated assets](../lessons/92_equal_risk_budget.html) | Keep · elective | 4 / 4 | row 1: Budget % = 25.000 | Useful risk-budget solver exercise: verify contributions, not just sum-to-one weights. A well-matched budget does not specify the level of total portfolio risk. |
| [93 · Attribute a portfolio’s worst observed session](../lessons/93_stress_attribution.html) | Keep · core | 4 / 4 | row 1: Contribution pp = -0.745 | Select the portfolio's stress date first, then attribute holdings on that *same* date. Adding each asset's individual worst day describes a different scenario. |

### Signals and factor research

| Lab | Decision | Rows (H/S) | Saved evidence | Desk judgment |
|---|---|---:|---|---|
| [110 · Rank trailing momentum without the latest month](../lessons/110_skip_month.html) | Keep · elective | 4 / 4 | row 1: Skip rank = 1.000 | Skip-month and full-lookback ranks separate recent reversals from longer momentum. Four ETFs on one endpoint do not reproduce a cross-sectional stock factor. |
| [111 · Strip out market exposure before scoring momentum](../lessons/111_residual_momentum.html) | Keep · elective | 21 / 21 | row 1: Residual sum pp = 0.890 | Estimate exposure on an older window before measuring residual momentum. Residual here means unexplained by the specified market model, not pure alpha. |
| [112 · Standardize a move against a prior-only baseline](../lessons/112_prior_zscore.html) | Keep · core | 20 / 20 | row 1: Prior SD % = 0.749 | Standardize a surprise against prior data. Including the surprise in its own mean and scale compresses its apparent extremeness. |
| [113 · Measure the effect of a close-to-close execution delay](../lessons/113_trend_delay.html) | Keep · core | 43 / 69 | row 1: Delayed = 100.000 | Keep a direct timing counterfactual: a known signal cannot collect a return that precedes its assumed execution. Compare both delays on matching dates. |
| [114 · Build a stateful breakout with separate exits](../lessons/114_breakout_state.html) | Keep · elective | 30 / 28 | row 1: Held for interval = 1.000 | Distinguish an entry event, an ongoing state and the lagged position earning a return. A channel crossing is not a fill at the signal close. |
| [115 · Separate net movement from distance travelled](../lessons/115_path_efficiency.html) | Keep · elective | 4 / 3 | row 1: Efficiency = 0.096 | Net displacement divided by total travel describes trend efficiency without direction. A steady fall can have maximum efficiency and still hurt a long position. |
| [116 · Evaluate a signal with cross-sectional rank IC](../lessons/116_rank_ic.html) | Repair → core | 80 / 83 | row 1: Rank IC = -0.400 | Keep the delayed rank test, but return every eligible anchor. The former last-24 export reversed the sign of the mean IC on this capture; neither mean is evidence of net long-short profit. |
| [117 · Estimate empirical volatility-state transitions](../lessons/117_state_transitions.html) | Keep · elective | 2 / 2 | row 1: Transitions = 415 | Rolling windows overlap mechanically. Even a frozen threshold can produce persistent state labels without a latent regime or an exploitable transition probability. |
| [118 · Study non-overlapping selloff events](../lessons/118_event_study.html) | Repair → core | 27 / 32 | row 1: Forward % = 0.905 | Keep the event definition and spacing, but export every retained event. Averaging a display slice while quoting full-sample counts is not a reproducible event study. |
| [119 · Attribute ETF returns with a multi-factor regression](../lessons/119_factor_attribution.html) | Keep · core | 4 / 4 | row 1: Mean contribution bp = 1.765 | Reconcile mean contributions to the fitted return in stated units. Correlated ETF regressors admit alternative bases; the intercept is not proof of manager skill. |

### Validation, execution and walk-forward research

| Lab | Decision | Rows (H/S) | Saved evidence | Desk judgment |
|---|---|---:|---|---|
| [120 · Distinguish training fit from holdout skill](../lessons/120_forecast_holdout.html) | Keep · core | 2 / 2 | row 1: Relative R2 = 0.002 | Compare a frozen lagged regression with a benchmark knowable at forecast time. Hindsight-centered R² is a descriptive normalization, not a tradable baseline. |
| [121 · Audit expanding-window forecast errors by fold](../lessons/121_rolling_origin.html) | Keep · core | 6 / 7 | row 1: N = 63 | Rolling-origin errors show stability across time. Pool by individual forecast, not equally across unequal folds; a fold boundary need not mean the model stopped updating. |
| [122 · Purge labels that cross a validation boundary](../lessons/122_purged_labels.html) | Keep · core | 4 / 4 | row 1: Purged = 1 | Keep as an evaluation prerequisite. A pre-test feature can have a post-boundary label; the date on which its outcome became known controls eligibility. |
| [123 · Compare active timing returns with a block sign placebo](../lessons/123_block_placebo.html) | Keep · elective | 3 / 3 | row 1: Blocks = 45 | Block sign flips answer a particular symmetric-null question conditional on the blocks. They do not correct for choosing this rule after testing many rules. |
| [126 · Measure trading against drifted holdings](../lessons/126_drift_turnover.html) | Keep · core | 24 / 25 | row 1: Drift-aware traded % = 100.000 | Measure buys and sells from drifted pre-trade positions. Unchanged target weights can still require turnover; include the initial move out of cash. |
| [127 · Stress a rebalancing rule with one-way costs](../lessons/127_cost_sensitivity.html) | Keep · core | 4 / 4 | row 1: Drag pp = 0.000 | Charge the same fixed strategy at different fees. Cash fees and terminal wealth drag differ because earlier fees forgo subsequent gains or losses. |
| [128 · Audit a lagged, unlevered volatility target](../lessons/128_capped_vol_target.html) | Keep · core | 2 / 2 | row 1: Realized vol % = 12.584 | Lag the volatility estimate and cap exposure. A cap can prevent reaching target risk and realized volatility can miss even an attainable target. |
| [71 · Backtest rolling historical VaR exceptions](../lessons/71_var_exceptions.html) | Keep · core | 4 / 4 | row 1: Forecasts = 375 | Backtest strict exceptions using thresholds available before the loss. Equal breach counts need not mean equal loss severity or independent breaches. |
| [124 · Select a lookback before opening the holdout](../lessons/124_frozen_selection.html) | Keep · core | 2 / 2 | row 1: Lookback = 100 | Freeze model selection before later performance is read. A winner among three earlier lookbacks is a selection exercise; the repeatedly viewed later tape is not a new holdout. |
| [129 · Capstone: audit a walk-forward ETF allocation](../lessons/129_walkforward_audit.html) | Keep · core | 2 / 2 | row 1: Traded notional per 100 = 257.202 | Strong portfolio capstone: require aligned funding, rebalance dates, costs and an equal-weight comparator. Ending marked wealth differs from liquidation cash. |

### Equity research desk: from thesis to paper trade

| Lab | Decision | Rows (H/S) | Saved evidence | Desk judgment |
|---|---|---:|---|---|
| [41 · Does Microsoft trade at a premium to two alternatives?](../lessons/41_peer_valuation.html) | Keep · elective | 3 / 3 | row 1: Premium % = -21.449 | Use as cross-sectional valuation triage. A discount to two other positive-EPS peers is not intrinsic value; business mix and estimate availability can dominate the comparison. |
| [42 · What would have to be true for MSFT to be worth more?](../lessons/42_price_scenarios.html) | Keep · elective | 3 / 3 | row 1: Break-even EPS USD = 24.496 | Treat EPS and multiples as assumptions, not independent random draws. A break-even EPS is a hurdle, not an analyst forecast or a probability of upside. |
| [43 · Can Microsoft fund both its dividend and its buybacks?](../lessons/43_payout_funding.html) | Keep · elective | 4 / 4 | row 1: Cash left USD bn = 18.271 | Reconcile dividends and gross repurchases against free cash flow. Buybacks that lift EPS can destroy per-share value; gross outlay does not prove net share retirement. |
| [44 · Did an earnings beat survive the next opening bell?](../lessons/44_earnings_reaction.html) | Keep · core | 4 / 2 | row 1: Relative gap pp = 2.984 | Teach the announcement clock, next open and paired benchmark gap. Abnormal attribution needs more than subtracting QQQ; guidance and macro news remain confounders. |
| [45 · Turn a breakout thesis into a cash-limited paper ticket](../lessons/45_paper_trade_ticket.html) | Keep · core | 3 / 3 | row 1: Net P/L USD = -39.120 | Keep the cash-and-loss-budget ticket, including the option not to enter. A stress fill below a stop can exceed the budget; a stop is not a maximum loss. |

### Financial machine learning with stock and bond prices

| Lab | Decision | Rows (H/S) | Saved evidence | Desk judgment |
|---|---|---:|---|---|
| [131 · Find historical neighbors of a market close](../lessons/131_market_neighbors.html) | Keep · elective | 5 / 5 | row 1: Neighbor date = 2024-06-17 | Useful illustration of distance in training-scaled feature space. Five neighbors are analogues, not independent confirmations; duplicated features alter the distance metric. |
| [132 · Can ridge regression beat a flat return forecast?](../lessons/132_ridge_returns.html) | Keep · core | 3 / 3 | row 1: RMSE pp = 0.909 | Good benchmarked forecast exercise. Use the chronological price-target score separately from the sector experiment's rank, forecast loss and net return; none implies the other. |
| [133 · Does a 55% probability behave like 55%?](../lessons/133_direction_calibration.html) | Keep · core | 3 / 3 | row 1: Days = 2 | Evaluate probability calibration on held-out observations and inspect counts in each bin. A nearly empty bin is not reliable evidence of a mispriced probability. |
| [134 · Forecast move size instead of direction](../lessons/134_forest_move_size.html) | Keep · elective | 2 / 2 | row 1: Bias pp = -0.030 | Forecast magnitude against a trailing absolute-move baseline. A model of move size is neither a sign predictor nor automatically a conditional tail quantile. |
| [135 · Discover market states without future-return labels](../lessons/135_frozen_market_states.html) | Keep · elective | 2 / 2 | row 1: Test N = 53 | Freeze centers and scaling before assigning later dates. An out-of-training-distance flag is descriptive; the cluster names do not identify stable market regimes. |
| [136 · Audit a direction model across successive test windows](../lessons/136_walkforward_probabilities.html) | Keep · core | 5 / 5 | row 1: Baseline Brier = 0.254 | Require the base-rate forecast and classifier to face identical future outcomes. Pool raw squared probability errors, not fold percentages, before reporting skill. |

### ML trading: return forecasts and entry rules

| Lab | Decision | Rows (H/S) | Saved evidence | Desk judgment |
|---|---|---:|---|---|
| [138 · Trade only when a ridge forecast clears costs](../lessons/138_ridge_cost_hurdle.html) | Keep · elective | 250 / 261 | 29 fills; +10.057%; +19.156 pp | Use as the single introductory ML-to-order example: forecast the open-to-close leg and clear the two-sided fee hurdle. A profitable SPY year is not evidence for ridge in general. |
| [139 · Build a sparse Apple entry signal](../lessons/139_sparse_entry.html) | Keep · elective | 250 / 261 | 208 fills; +24.845%; +7.004 pp | Keep for coefficient sparsity, not feature discovery. A zero Lasso coefficient can reflect correlated predictors or scaling rather than economic irrelevance. |
| [140 · Downweight outliers in an NVIDIA return forecast](../lessons/140_robust_entry.html) | Keep · elective | 250 / 261 | 82 fills; +4.465%; +4.637 pp | Huber limits outliers' influence on fit, not their losses in a funded account. Keep extreme outcomes in the test ledger when comparing the robust rule. |
| [141 · Read an IWM decision tree as a trading rule](../lessons/141_tree_leaf.html) | Keep · elective | 250 / 261 | 34 fills; +6.646%; +14.137 pp | A tree leaf predicts a training-group mean. Minimum leaf size helps stability but does not turn that mean into a reliable payoff for every future member. |
| [142 · Ask nearby Nasdaq sessions to vote on an entry](../lessons/142_neighbor_vote.html) | Keep · elective | 250 / 261 | 69 fills; -5.171%; +7.099 pp | A neighbor vote estimates frequency, not payoff size. This account beat daily entry but lost to cash: those are different answers, not contradictory results. |
| [143 · Average randomized trees before buying Microsoft](../lessons/143_random_splits.html) | Keep · elective | 250 / 261 | 25 fills; +15.237%; +21.375 pp | Keep randomized trees as an ensemble mechanics elective. Seeds create different fits, not new market histories; compare to a single tree on the same MSFT dates before crediting averaging. |
| [144 · Build an entry forecast in small corrections](../lessons/144_boosted_residuals.html) | Keep · elective | 250 / 261 | 29 fills; +9.707%; +18.806 pp | Keep as the sequential counterpart to 117: residual fits are incremental predictions, not independent votes. Compare net decisions with 112 on the same SPY session tape. |
| [145 · Require two different forecasts to agree](../lessons/145_consensus_entry.html) | Keep · elective | 250 / 261 | 136 fills; +24.956%; +7.116 pp | A two-model veto changes participation as well as the mix of trades. Agreement is not independent confirmation when both models learn from the same labels. |

### ML trading: probabilities, payoff and downside sizing

| Lab | Decision | Rows (H/S) | Saved evidence | Desk judgment |
|---|---|---:|---|---|
| [146 · Turn a probability into a position budget](../lessons/146_logistic_budget.html) | Keep · elective | 250 / 261 | 120 fills; +7.258%; +13.395 pp | A probability-to-budget mapping expresses a policy. A 55% estimated hit rate does not mathematically warrant a quarter position without payoff and risk assumptions. |
| [147 · Combine noisy clues with a Gaussian Bayes classifier](../lessons/147_bayes_evidence.html) | Keep · elective | 250 / 261 | 19 fills; -2.292%; +9.978 pp | Use for conditional-independence misspecification. Correlated inputs can double-count evidence; a Gaussian Bayes posterior need not be a calibrated betting probability. |
| [148 · Trade with a covariance-aware class boundary](../lessons/148_covariance_boundary.html) | Keep · elective | 250 / 261 | 23 fills; +8.616%; +16.107 pp | A shrinkage discriminant model handles correlated features differently from naive Bayes. Its shared-covariance assumption and gate remain hypotheses, not market facts. |
| [149 · Calibrate a nonlinear margin before trading](../lessons/149_calibrated_margin.html) | Keep · elective | 250 / 261 | 158 fills; -3.241%; -3.070 pp | Keep for split discipline: estimate the margin model and sigmoid on separate, timely labels. Better calibrated probabilities need not earn back round-trip fees. |
| [150 · Separate win frequency from payoff size](../lessons/150_payoff_asymmetry.html) | Keep · elective | 250 / 261 | 151 fills; -2.338%; -20.178 pp | Valuable counterexample to maximizing win rate. Weight conditional gains and losses before applying costs; pooled payoff estimates assume sizes transfer across feature states. |
| [151 · Size SPY against a learned lower-tail move](../lessons/151_quantile_sizing.html) | Keep · elective | 250 / 261 | 247 fills; -11.800%; -2.701 pp | A conditional tenth percentile is a sizing estimate, not a hard capital floor. Frequent exposure incurs costs even if a tail forecast looks conservative. |
| [152 · Budget for a forecast miss using calibration residuals](../lessons/152_residual_buffer.html) | Keep · elective | 250 / 261 | 246 fills; -1.711%; +10.560 pp | A later calibration block is preferable to in-fit residuals. With serially changing forecast errors, the empirical buffer is not guaranteed future coverage. |
| [153 · Size from losses among similar Microsoft sessions](../lessons/153_neighbor_tail.html) | Keep · elective | 250 / 261 | 243 fills; -2.968%; +3.169 pp | Size against adverse local outcomes rather than a positive neighbor vote. The worst six of 60 neighbors are a thin local tail, not a stable loss limit. |

### ML trading: regimes, refits and execution stress

| Lab | Decision | Rows (H/S) | Saved evidence | Desk judgment |
|---|---|---:|---|---|
| [154 · Skip NVIDIA sessions unlike the training sample](../lessons/154_novelty_veto.html) | Keep · elective | 250 / 261 | 185 fills; -16.923%; -16.752 pp | Use to show why novelty is not an alpha signal: an unusual feature vector has no implied payoff sign. Report the veto's economic cost, including missed profitable days. |
| [155 · Learn an intraday policy for each small-cap state](../lessons/155_state_policy.html) | Keep · elective | 250 / 261 | 0 fills; +0.000%; +7.491 pp | Retain the no-fill result. An idle account overtook a losing comparator without forecasting a single profitable fill; do not loosen the gate to improve the lesson's appearance. |
| [156 · Compress correlated inputs before fitting Nasdaq returns](../lessons/156_component_forecast.html) | Keep · elective | 250 / 261 | 22 fills; +14.716%; +26.986 pp | PCA orders predictors by variance, not return relevance. A good ending balance is not evidence that discarded directions were noise. |
| [157 · Refresh a Microsoft classifier every 21 sessions](../lessons/157_rolling_refresh.html) | Keep · elective | 250 / 261 | 156 fills; -8.543%; -2.405 pp | Separate the rolling training window from the period over which coefficients are frozen. A frequent refit spends more estimation noise as well as incorporating newer data. |
| [158 · Choose the entry threshold before the trading year](../lessons/158_validation_gate.html) | Keep · elective | 250 / 261 | 22 fills; +1.036%; +10.136 pp | This is the gate-selection elective to teach first: select on a funded validation book, preserve ties, then freeze before evaluation. Don't reselect on the reported year. |
| [159 · Weight recent Apple observations more heavily](../lessons/159_decay_weighted.html) | Keep · elective | 250 / 261 | 122 fills; +7.320%; -10.520 pp | Weight both scaler and estimator consistently. A chosen half-life makes a recency assumption; this replay does not identify an optimal decay. |
| [160 · Give direction and risk to different models](../lessons/160_two_model_budget.html) | Keep · elective | 250 / 261 | 127 fills; -0.510%; -0.338 pp | Keep sign and size as separate decisions. A predicted absolute move has no direction and inversely scaling it does not guarantee a fixed realized loss. |
| [161 · Audit an ensemble at two execution costs](../lessons/161_execution_stress.html) | Keep · elective | 250 / 261 | 35 fills; +8.551%; +17.651 pp | Best execution-stress elective: freeze forecasts and allocations before changing the fee. Higher fees can change affordable whole shares, not just subtract a constant. |

### Trading strategies: ten ways to test mean reversion

| Lab | Decision | Rows (H/S) | Saved evidence | Desk judgment |
|---|---|---:|---|---|
| [162 · Buy a dip below the recent mean](../lessons/162_mean_reversion_zscore.html) | Keep · elective | 250 / 261 | 26 fills; +3.764%; +12.864 pp | Teach prior-window versus self-normalized price deviations. A low price z-score is an entry hypothesis, not an estimated probability of reversion. |
| [163 · Buy a two-session RSI washout](../lessons/163_rsi2_reversal.html) | Keep · elective | 250 / 261 | 55 fills; +10.202%; +19.302 pp | The simple two-change RSI is useful for reproducing a rule exactly. It is not Wilder RSI and an undefined flat-window ratio is not an oversold reading. |
| [164 · Fade three consecutive down closes](../lessons/164_three_down_closes.html) | Keep · elective | 250 / 261 | 19 fills; +8.261%; +17.361 pp | A fourth consecutive down close can qualify again. Treat such events as related exposures, not independent confirmations of a bounce. |
| [165 · Wait for price to return inside the lower band](../lessons/165_lower_band_reentry.html) | Keep · elective | 250 / 261 | 8 fills; -7.811%; +1.289 pp | Re-entry inside a band is a crossing, not merely a low price. Few fills and a loss despite beating daily entry make this a good comparator lesson. |
| [166 · Fade a close near the session low](../lessons/166_weak_range_close.html) | Keep · elective | 250 / 261 | 45 fills; +11.982%; +21.081 pp | Closing location within the day's range is observable after the close. It cannot justify buying at that day's low; a zero-width bar supplies no location. |
| [167 · Buy after a downside gap is partly reclaimed](../lessons/167_gap_recovery.html) | Keep · elective | 250 / 261 | 7 fills; +0.169%; +9.269 pp | Keep as a timing trap: the observed partial gap recovery is part of the signal, not profit available to tomorrow's opening buyer. |
| [168 · Fade a discount to a volume-weighted close](../lessons/168_volume_weighted_anchor.html) | Keep · elective | 250 / 261 | 22 fills; +15.875%; +24.975 pp | The anchor weights daily closes by daily volume; it is not transaction VWAP. A high replay return is not evidence of execution below the market's traded average. |
| [169 · Buy a failed breakdown below prior support](../lessons/169_failed_breakdown.html) | Keep · elective | 250 / 261 | 12 fills; -1.081%; +8.018 pp | A low below support and a higher close can identify a daily pattern, not the intraday fill sequence. The next-open ticket avoids claiming the rebound itself. |
| [170 · Buy a dip only above the long-term average](../lessons/170_uptrend_pullback.html) | Keep · elective | 250 / 261 | 9 fills; +1.665%; +10.765 pp | A long-trend filter changes which pullbacks qualify. With sparse fills, a favorable result cannot distinguish robust conditional alpha from one rebound. |
| [171 · Fade a high-volume selloff](../lessons/171_volume_flush.html) | Keep · elective | 250 / 261 | 12 fills; +13.284%; +22.384 pp | The lagged volume median prevents a flush from setting its own baseline. Abnormal turnover and a down close do not by themselves identify forced selling. |

### Trading strategies: trend, breakouts and regime switching

| Lab | Decision | Rows (H/S) | Saved evidence | Desk judgment |
|---|---|---:|---|---|
| [172 · Buy strength above a prior price channel](../lessons/172_channel_breakout.html) | Keep · elective | 250 / 261 | 39 fills; -3.047%; +6.053 pp | Exclude today's high from the breakout hurdle and execute no earlier than the next bar. Use the calendar exercise to distinguish next observed from next scheduled auction. |
| [173 · Trade the session after a bullish EMA crossover](../lessons/173_ema_cross_event.html) | Keep · elective | 250 / 261 | 3 fills; +0.160%; +9.259 pp | Keep the sparse crossover as an event, not a continuous long signal. Count crossings, submitted orders and fills separately instead of retuning until the account looks busy. |
| [174 · Trade a breakout after a narrow-range day](../lessons/174_narrow_range_release.html) | Keep · elective | 250 / 261 | 20 fills; +1.438%; +10.538 pp | A prior narrow range and a later close above its high define the setup. Data identify the daily condition, not an intraday stop entry at that high. |
| [175 · Require two momentum horizons to agree](../lessons/175_dual_horizon_momentum.html) | Keep · elective | 250 / 261 | 157 fills; -12.967%; -3.868 pp | Two positive momentum horizons can trigger many daily round trips. This is not continuous trend exposure: repeat entry costs can outweigh gross gains. |
| [176 · Switch between breakout and mean reversion](../lessons/176_regime_switch.html) | Keep · elective | 250 / 261 | 34 fills; +4.868%; +13.968 pp | Keep as a family comparison, not a strategy contest. The regime switch combines two hypotheses and shares dates with its single-rule rivals; report all, not just the winner. |

### From Yahoo prices to a fair trading-model comparison

| Lab | Decision | Rows (H/S) | Saved evidence | Desk judgment |
|---|---|---:|---|---|
| [125 · Build the return a next-open order could earn](../lessons/125_execution_labels.html) | Keep · core | 13 / 2 | row 1: Session bp = -88.948 | Essential bridge: compound adjusted overnight and ordinary daytime legs to recover the close-to-close outcome. Only the daytime leg belongs to an opening buyer. |
| [130 · Follow a five-day trend signal into a cash account](../lessons/130_trend_tickets.html) | Keep · core | 250 / 261 | row 1: Trailing 5d bp = -144.779 | Follow one known signal into requested shares, missed fills, fees and cash. Compare against both cash and every-session entry; neither is passive total return. |
| [137 · Change the forecast target, not the trading rules](../lessons/137_forecast_target_audit.html) | Keep · core | 4 / 4 | row 1: Net return % = -16.066 | Recommended trading capstone. Hold features, dates and execution fixed and change only the training label. Score both predictions on the outcome the order could earn. |

### Risk desk: explain and test a portfolio loss limit

| Lab | Decision | Rows (H/S) | Saved evidence | Desk judgment |
|---|---|---:|---|---|
| [72 · Which holding pays for the portfolio’s worst days?](../lessons/72_tail_contributions.html) | Keep · core | 2 / 2 | row 1: Component ES pp = 0.676 | Attribute ES on the portfolio's tail scenarios using the same fractional tail mass for every sleeve. Standalone worst losses cannot be added to recreate portfolio ES. |
| [73 · Replay old shocks at today’s volatility](../lessons/73_filtered_tail.html) | Keep · core | 252 / 262 | row 1: Filtered ES % = 1.615 | Compare raw and volatility-filtered tail forecasts on the same dated loss tape. Deflating a historical loss must use the volatility estimate available before that loss. |
| [74 · Can a risk limit fail on the right number of days but at the wrong times?](../lessons/74_breach_clusters.html) | Keep · core | 2 / 2 | row 1: Hits = 13 | Distinguish unconditional breach frequency from clustering of consecutive hits. Sparse hit transitions make asymptotic test results fragile, even with a correct count. |
| [75 · Which forecast priced the severity of a breach better?](../lessons/75_joint_tail_score.html) | Keep · core | 3 / 3 | row 1: Mean difference = 0.069 | Strong risk capstone: grade paired VaR and ES together on every date, not only after breaches. Pair differences before resampling; a confidence interval is not a win probability. |

### Volatility indices: VIX, VKOSPI and realized Korean equity risk

| Lab | Decision | Rows (H/S) | Saved evidence | Desk judgment |
|---|---|---:|---|---|
| [76 · What move does a VIX quote imply for the S&P 500?](../lessons/76_vix_implied_move.html) | Keep · core | 63 / 57 | row 1: 30d move % = 3.759 | Convert annualized VIX into a horizon scale using calendar time. An SPX point scale is neither a bound nor a guaranteed physical-probability interval. |
| [77 · What does the daily range miss about KOSPI volatility?](../lessons/77_kospi_realized_range.html) | Keep · elective | 43 / 38 | row 1: Close minus range pp = 3.911 | Compare close-based and high–low volatility on the same KOSPI Composite sessions. A range estimator can miss overnight jumps; this is not the VKOSPI underlying. |
| [78 · Did the KOSPI 200 realize the variance priced by VKOSPI?](../lessons/78_vkospi_forward_variance.html) | Keep · elective | 63 / 29 | row 1: Variance gap pt² = 111.852 | Good matched-underlying experiment. Exact 30-calendar-day endpoints exclude some origins and overlapping paths share returns. The ex-post variance gap is not an earned variance premium. |
| [79 · Which US VIX close was known when Seoul closed?](../lessons/79_vix_at_seoul_close.html) | Keep · core | 63 / 58 | row 2: Gap pts = 3.530 | A US close with the same printed date is still in the future at the Seoul close. Retain the last available US mark and its age rather than forcing synchronous spreads. |

### Option strategy desk: IV, RV and expiration payoffs

| Lab | Decision | Rows (H/S) | Saved evidence | Desk judgment |
|---|---|---:|---|---|
| [182 · Is SPY option volatility above or below recent realized volatility?](../lessons/182_chain_iv_vs_rv.html) | Keep · elective | 2 / 2 | row 1: IV minus RV pp = -13.743 | Keep as a chain comparison, not a short-volatility signal. A listed ATM IV and prior RV use different horizons and information; price the cash ticket separately. |
| [183 · How far must SPY move to pay for a long straddle?](../lessons/183_long_straddle.html) | Keep · elective | 6 / 5 | row 1: Straddle P/L USD = 4,075.900 | Buy both options at their asks and include contract fees. Expiry break-evens answer how far spot must finish from strike, not the probability of making money en route. |
| [184 · How much can a short iron condor lose on each wing?](../lessons/184_credit_iron_condor.html) | Keep · elective | 9 / 9 | row 1: Condor P/L USD = -693.600 | Reconcile each wing at both tails after credit and fees. Asymmetric strikes change which side has maximum expiry loss; assignment and margin are separate exposures. |
| [185 · What upside pays for a protective collar on 100 SPY shares?](../lessons/185_protective_collar.html) | Keep · elective | 6 / 6 | row 1: Collar P/L USD = -1,657.300 | Compare shares, put-only and collar at identical settlements. A signed hedge credit is not free protection: the call gives away upside and the spot mark is not an executed stock purchase. |

## Reproduce the findings

From the checkout with its locked environment installed:

```sh
make run                       # 179 guided labs
make run-all                   # 223, including 44 archived comparisons
.venv/bin/python examples/62_vol_clustering.py --csv output/62-variance.csv
.venv/bin/python examples/116_rank_ic.py --csv output/87-anchors.csv
.venv/bin/python examples/118_event_study.py --csv output/89-events.csv
make check
make student-edition
.venv/bin/python student_edition/verify.py output/quant-research-student.zip
```

In the rank CSV, compare the arithmetic mean of `Rank IC` over all rows to the mean of the final 24, **without** selecting a window after seeing its sign. In the selloff CSV, reconcile distinct dated events with `Retained after spacing`, then compare the full `Forward %` mean with the final 12. In the variance CSV, compare `Paired difference` and its interval with zero only when `Scored dates` equals `Evaluation dates` and is positive. A missing score is not a tie.

**Method reference for 62:** Andrew J. Patton (2011), [“Volatility forecast comparison using imperfect volatility proxies,” *Journal of Econometrics* 160(1), 246–256](https://doi.org/10.1016/j.jeconom.2010.03.034), eq. 6. The paper motivates QLIKE with an imperfect but conditionally unbiased variance proxy. The lab uses squared daily returns as a second-moment proxy and treats the daily mean as negligible; the paper does not validate these ETFs, decay, dates, or block length.
