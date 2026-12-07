# Whole-course essential-guide review

**Decision:** Add 22 new **cross-lab decision guides** (9.87% of the 223 numbered labs) and move 22 more existing labs (also 9.87%) out of the default route. The [earlier 22-lab comparison archive](quant-curriculum-review.md#the-22-lab-pruning-decision) remains intact. The result is **179 guided runnable labs, 22 new essential guides, and 44 optional reference labs**. All 223 numbered scripts, saved inputs, published URLs, negative accounts and student-edition exercises remain available. This is a guided-path reduction, not an alteration of the original evidence or a claim that any archived method is inferior.

The added pages are *guides*, not fictitious new provider captures or 22 additional fitted strategies. Each has a specific decision question, links to runnable labs and their saved input files, copyable offline commands, a countercheck, and a limit. Historical pages label actual saved captures; the student ZIP rebuilds the same routes against its explicitly synthetic inputs. An exercise that requires an unavailable event or quote timestamp is a paper counterexample, not a pretended past observation. The full archive remains reproducible with `make run-all`; `make run` follows only the guided 179 labs.

## What the review found across the entire course

The [full lab-by-lab financial review](financial-lab-review.md) pairs every numbered lab with a saved result, a question and a limitation. The following stage-level inventory reconciles every lab to a guided or optional route; it does not treat several replays on one tape as independent tests.

| Learning stage | Numbered labs | Previously optional | Newly optional | Now guided | Essential decision gap bridged by the new guides |
|---|---:|---:|---:|---:|---|
| Market data and timing | 18 | 0 | 0 | 18 | Price basis, missing-session coverage, intraday completion and cross-currency cutoffs. |
| Companies, funds and research | 27 | 0 | 0 | 27 | Incomplete fund disclosures, analyst vintages, fiscal cash flows and a conditional thesis. |
| Returns, uncertainty and risk | 34 | 0 | 4 | 30 | Tail severity, later forecast scoring, stress co-movement and portfolio contribution. |
| Portfolio design and holdout | 30 | 0 | 9 | 21 | Feasibility and frozen weights after fees rather than a parade of objective grids. |
| Signals, validation and execution | 28 | 0 | 4 | 24 | Eligibility, placebo, label timing, multiple attempts and funded payoff. |
| Trading methods as electives | 39 | 22 | 0 | 17 | Negative, zero-fill, validation and fee-stress controls stay in the route. |
| Options: quotes to payoff | 9 | 0 | 0 | 9 | Match quote sides and expiry before calculating a cash-priced payoff. |
| Rates and institutional decisions | 35 | 0 | 5 | 30 | Connect rate sensitivity, liability payments and a key-rate hedge failure. |
| News evidence and headline tone | 3 | 0 | 0 | 3 | Distinguish publication, observation, association and abstention. |
| **All stages** | **223** | **22** | **22** | **179** | **22 new cross-lab routes; no new data or alpha claim.** |

## Twenty-two new essential guides

These are new pages under `guides/`, discoverable from both `index.html` editions. A link to a lesson in this table means the existing Python source and input remain the calculation—not that the guide has invented an additional API result.

| Guide | Evidence chain and adverse decision |
|---|---|
| [1 · Price basis](../guides/price-basis.html) | [2](../lessons/02_prices_and_dividends.html) → [5](../lessons/05_split_events.html) → [125](../lessons/125_execution_labels.html): adjusted shareholder returns versus actual opening fills; challenge double-counted dividends. |
| [2 · Calendar coverage](../guides/coverage-calendar.html) | [3](../lessons/03_batch_returns.html) → [9](../lessons/09_exchange_sessions.html) → [15](../lessons/15_bar_audit.html) → [18](../lessons/18_research_scorecard.html): a successful request can still omit a required session. |
| [3 · Intraday decision](../guides/intraday-decision.html) | [8](../lessons/08_overnight_session.html), [13](../lessons/13_intraday_vwap.html), [16](../lessons/16_lagged_volume.html): an incomplete bar is not a completed signal. |
| [4 · Currency cutoff](../guides/currency-cutoff.html) | [11](../lessons/11_korean_listings.html), [12](../lessons/12_fx_translation.html), [79](../lessons/79_vix_at_seoul_close.html): distinguish a same-date quote from one known by the Seoul close. |
| [5 · Fund look-through](../guides/holdings-lookthrough.html) | [36](../lessons/36_asset_mix.html), [37](../lessons/37_holdings_concentration.html), [40](../lessons/40_fund_overlap.html): keep unreported NAV and overlap uncertainty explicit. |
| [6 · Estimate vintage](../guides/estimates-vintage.html) | [22](../lessons/22_eps_basis.html), [31](../lessons/31_eps_vintages.html), [33](../lessons/33_earnings_surprises.html), [44](../lessons/44_earnings_reaction.html): a current estimate does not prove a pre-release consensus. |
| [7 · Earnings to cash](../guides/earnings-cash.html) | [24](../lessons/24_revenue_growth.html), [27](../lessons/27_free_cash_flow.html), [29](../lessons/29_cash_conversion.html), [43](../lessons/43_payout_funding.html): match fiscal dates and capex signs. |
| [8 · Valuation ticket](../guides/valuation-paper-ticket.html) | [41](../lessons/41_peer_valuation.html) → [42](../lessons/42_price_scenarios.html) → [44](../lessons/44_earnings_reaction.html) → [45](../lessons/45_paper_trade_ticket.html): the thesis can survive a missed fill. |
| [9 · Return and risk](../guides/return-risk-baseline.html) | [46](../lessons/46_realized_volatility.html), [47](../lessons/47_drawdown.html), [51](../lessons/51_log_compounding.html), [55](../lessons/55_tail_losses.html): ordering matters to drawdown even with the same return multiset. |
| [10 · Variance forecast](../guides/variance-forecast.html) | [61](../lessons/61_ewma_forecast.html), [62](../lessons/62_vol_clustering.html), [71](../lessons/71_var_exceptions.html), [74](../lessons/74_breach_clusters.html), [75](../lessons/75_joint_tail_score.html): later score, coverage and clustering answer different questions. |
| [11 · Tail attribution](../guides/tail-attribution.html) | [55](../lessons/55_tail_losses.html), [72](../lessons/72_tail_contributions.html), [73](../lessons/73_filtered_tail.html), [75](../lessons/75_joint_tail_score.html): a sleeve's bad day is not necessarily a portfolio bad day. |
| [12 · Correlation regime](../guides/correlation-regime.html) | [49](../lessons/49_return_correlation.html), [68](../lessons/68_tail_dependence.html), [69](../lessons/69_downside_beta.html), [70](../lessons/70_hedge_validation.html): pooled correlation can hide stress behavior. |
| [13 · Feasible portfolio](../guides/feasible-portfolio.html) | [86](../lessons/86_inverse_vol_weights.html), [87](../lessons/87_euler_risk.html), [89](../lessons/89_covariance_shrinkage.html), [96](../lessons/96_efficient_frontier.html), [97](../lessons/97_return_floor.html): stable math is not independent exposure. |
| [14 · Portfolio holdout](../guides/portfolio-holdout.html) | [105](../lessons/105_mean_shrinkage.html), [106](../lessons/106_premium_uncertainty.html), [108](../lessons/108_frozen_risk.html), [109](../lessons/109_portfolio_holdout.html): later returns must not alter frozen weights. |
| [15 · Factor diagnostics](../guides/factor-diagnostics.html) | [110](../lessons/110_skip_month.html), [116](../lessons/116_rank_ic.html), [119](../lessons/119_factor_attribution.html): scoring and active factor exposure need the same eligible universe. |
| [16 · Falsification](../guides/falsification.html) | [118](../lessons/118_event_study.html), [120](../lessons/120_forecast_holdout.html), [123](../lessons/123_block_placebo.html), [124](../lessons/124_frozen_selection.html): a holdout chosen after inspection is no longer a holdout. |
| [17 · Label availability](../guides/label-availability.html) | [122](../lessons/122_purged_labels.html), [125](../lessons/125_execution_labels.html), [130](../lessons/130_trend_tickets.html), [137](../lessons/137_forecast_target_audit.html): features and tradeable outcomes have different clocks. |
| [18 · Model to orders](../guides/model-to-orders.html) | [132](../lessons/132_ridge_returns.html), [136](../lessons/136_walkforward_probabilities.html), [138](../lessons/138_ridge_cost_hurdle.html), [161](../lessons/161_execution_stress.html): lower forecast error does not guarantee net wealth. |
| [19 · No-fill controls](../guides/no-fill-account.html) | [142](../lessons/142_neighbor_vote.html), [155](../lessons/155_state_policy.html), [158](../lessons/158_validation_gate.html), [161](../lessons/161_execution_stress.html): outperforming a losing comparator need not beat cash. |
| [20 · Options quotes](../guides/options-from-quote.html) | [177](../lessons/177_option_chain.html), [178](../lessons/178_option_spreads.html), [182](../lessons/182_chain_iv_vs_rv.html), [183](../lessons/183_long_straddle.html): mid, ask, prior RV and expiry payoff are not interchangeable. |
| [21 · Liability hedge](../guides/hedge-liability.html) | [193](../lessons/193_duration_dv01.html), [196](../lessons/196_liability_strip.html), [199](../lessons/199_barbell_match.html), [200](../lessons/200_key_rate_twist.html): matched parallel DV01 can still fail under a curve twist. |
| [22 · News availability](../guides/news-availability.html) | [221](../lessons/221_ticker_news.html), [222](../lessons/222_search_sentiment.html), [223](../lessons/223_news_snapshot.html): a publication claim does not reconstruct when the desk observed a story. |

## Twenty-two additional archive decisions

Each moved lab is still linked in the [optional comparison archive](../index.html#optional-archive) and the [complete capability map](../capabilities.html). Its saved input, output table and exercise are unchanged. Substitute means *teach the foundational distinction*, not reproduce every specialist formula.

| Optional lab | Why the default route can skip it | Guided substitute |
|---|---|---|
| [58 · Ulcer Index](../lessons/58_ulcer_index.html) | Another summary of a drawdown path. | [47 · path drawdown](../lessons/47_drawdown.html), [57 · spell duration](../lessons/57_underwater_duration.html). |
| [60 · variance ratio](../lessons/60_variance_ratio.html) | Additional horizon test of dependence after signs and magnitudes. | [59 · serial dependence](../lessons/59_serial_dependence.html), [62 · forecast score](../lessons/62_vol_clustering.html). |
| [63 · robust scale](../lessons/63_robust_scale.html) | Alternative median scale; not a replacement for actual tail loss. | [46 · realized volatility](../lessons/46_realized_volatility.html), [55 · tail losses](../lessons/55_tail_losses.html). |
| [64 · signed variation](../lessons/64_partial_variance.html) | Another up/down decomposition of squared returns. | [54 · downside deviation](../lessons/54_downside_deviation.html), [55 · tail losses](../lessons/55_tail_losses.html). |
| [81 · arithmetic versus growth inputs](../lessons/81_mean_vs_growth.html) | Repeats the return-basis choice after compounding is taught. | [51 · log compounding](../lessons/51_log_compounding.html), [52 · growth drag](../lessons/52_growth_drag.html), [80 · weighted return](../lessons/80_weighted_returns.html). |
| [83 · change correlation](../lessons/83_correlation_worlds.html) | A second illustration of portfolio covariance sensitivity. | [49 · paired correlation](../lessons/49_return_correlation.html), [82 · variance terms](../lessons/82_covariance_bridge.html). |
| [88 · diversification ratio](../lessons/88_diversification_ratio.html) | An additional objective on the same ETF panel. | [86 · inverse volatility](../lessons/86_inverse_vol_weights.html), [87 · risk contributions](../lessons/87_euler_risk.html). |
| [90 · PCA concentration](../lessons/90_pca_concentration.html) | Further covariance geometry; useful when needed, not a prerequisite. | [89 · condition and shrinkage](../lessons/89_covariance_shrinkage.html), [96 · frontier](../lessons/96_efficient_frontier.html). |
| [94 · two-asset feasible grid](../lessons/94_two_fund_locus.html) | The later efficient frontier covers feasible choices and dominance. | [96 · frontier](../lessons/96_efficient_frontier.html). |
| [95 · gold expands feasible grid](../lessons/95_expand_feasible_set.html) | A second grid comparison once asset eligibility is understood. | [96 · frontier](../lessons/96_efficient_frontier.html), [97 · return floor](../lessons/97_return_floor.html). |
| [98 · variance utility](../lessons/98_variance_utility.html) | One more assumed objective on a fitted frontier. | [96 · frontier](../lessons/96_efficient_frontier.html), [99 · cash-rate assumption](../lessons/99_tangency_rate.html). |
| [101 · two-fund separation](../lessons/101_two_fund_separation.html) | A second client-risk split of the same risky/cash fund. | [99 · tangency](../lessons/99_tangency_rate.html), [100 · cash mix](../lessons/100_capital_allocation_line.html). |
| [102 · weight cap opportunity cost](../lessons/102_weight_cap.html) | Extra constraint sensitivity after feasible-set and holdout gates. | [97 · floor feasibility](../lessons/97_return_floor.html), [109 · fee-aware holdout](../lessons/109_portfolio_holdout.html). |
| [111 · residual momentum](../lessons/111_residual_momentum.html) | Another ranking transformation; useful only after the basic signal is auditable. | [110 · frozen ranking](../lessons/110_skip_month.html), [119 · factor context](../lessons/119_factor_attribution.html). |
| [112 · standardized move](../lessons/112_prior_zscore.html) | Overlaps a later lagged reversion signal. | [110 · momentum timing](../lessons/110_skip_month.html), [162 · reversion](../lessons/162_mean_reversion_zscore.html). |
| [115 · price-path efficiency](../lessons/115_path_efficiency.html) | Specialist path statistic, not another trade proof. | [110 · momentum](../lessons/110_skip_month.html), [114 · breakout state](../lessons/114_breakout_state.html). |
| [117 · volatility-state transitions](../lessons/117_state_transitions.html) | A second state representation on the same history. | [135 · frozen clusters](../lessons/135_frozen_market_states.html), [176 · regime switch](../lessons/176_regime_switch.html). |
| [202 · up/down capture](../lessons/202_market_capture.html) | Extra manager summary after active return is measurable. | [201 · active return](../lessons/201_active_return.html), [205 · dollar gap](../lessons/205_active_wealth.html). |
| [203 · active wins](../lessons/203_active_payoff.html) | Duplicates the win/loss expectancy check for active returns. | [53 · expectancy](../lessons/53_payoff_expectancy.html), [201 · active return](../lessons/201_active_return.html). |
| [204 · tracking variance](../lessons/204_tracking_variance.html) | Further covariance attribution; the return and dollar bridge come first. | [49 · covariance basis](../lessons/49_return_correlation.html), [205 · wealth gap](../lessons/205_active_wealth.html). |
| [213 · variable spending](../lessons/213_variable_spending.html) | Alternative draw policy after path and guardrail are established. | [212 · sequence risk](../lessons/212_sequence_risk.html), [215 · funded guardrail](../lessons/215_spending_guardrail.html). |
| [219 · sponsor buffer](../lessons/219_funding_buffer.html) | Additional target-coverage calculation rather than an independent committee decision. | [197 · funded status](../lessons/197_funded_status.html), [220 · stressed cash call](../lessons/220_committee_stress.html). |

**Non-prunes:** Basic bar/API identity, calendars, sample provenance, statement bases, beta and volatility, holdout/purging, independently sized cash accounts, option quote sides, bond liability hedges and the three news-timestamp lessons retain their own failure boundaries. In particular [142](../lessons/142_neighbor_vote.html), [149](../lessons/149_calibrated_margin.html), [155](../lessons/155_state_policy.html), [158](../lessons/158_validation_gate.html) and [161](../lessons/161_execution_stress.html) retain losing, no-fill, validation and cost-stress evidence. Pruning by the best ending balance would be data snooping.

**Limits:** Saved Yahoo prices and later-retrieved statements are educational snapshots, not point-in-time historical decision records. No guide claims a live strategy, a recovered historical news archive, a new independent holdout or commercial data rights. The routes are learning scaffolds whose predictions must be tested on a *new* pre-registered dataset before claiming skill.
