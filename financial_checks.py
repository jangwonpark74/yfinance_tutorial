"""Lesson-specific questions for challenging financial interpretations of the saved output."""

CHECKS = {
    "80_weighted_returns": (
        "Portfolio %",
        "Rescaling every price of one ETF leaves all its percentage changes unchanged.",
    ),
    "81_mean_vs_growth": (
        "Arithmetic %",
        "Two opposite percentage moves average to zero but leave wealth below its initial level.",
    ),
    "82_covariance_bridge": (
        "Variance term %²",
        "Reconcile the sum to 252 times the daily sample variance of the weighted return, using percent returns on both sides.",
    ),
    "83_correlation_worlds": (
        "Vol %",
        "Under perfect positive correlation, calculate volatility by weighting individual standard deviations directly.",
    ),
    "94_two_fund_locus": (
        "Vol %",
        "The bond-only endpoint must reproduce the TLT standalone volatility even though gold was downloaded too.",
    ),
    "95_expand_feasible_set": (
        "Vol %",
        "The expanded minimum cannot exceed the restricted minimum because zero gold is feasible in both searches.",
    ),
    "96_efficient_frontier": (
        "Mean %",
        "A lower mean at the same risk is never a second efficient point.",
    ),
    "97_return_floor": (
        "Vol %",
        "A floor one percentage point above the best asset mean must leave zero eligible portfolios.",
    ),
    "98_variance_utility": (
        "Vol %",
        "Recalculate the utility after dividing displayed mean and volatility by 100; square volatility, not mean.",
    ),
    "99_tangency_rate": (
        "Sharpe",
        "A risky mean exactly equal to the cash rate cannot produce a positive excess-return slope.",
    ),
    "100_capital_allocation_line": (
        "Mean %",
        "Half the risky holding halves the premium over cash, not the total expected return.",
    ),
    "101_two_fund_separation": (
        "Risky %",
        "The riskier client cannot allocate above 100% here even if the unconstrained utility optimum calls for leverage.",
    ),
    "102_weight_cap": (
        "Sharpe",
        "A capped optimum cannot beat the uncapped optimum on the identical grid and inputs.",
    ),
    "103_implied_premia": (
        "Implied premium %",
        "Only the model-implied premium scales with assumed risk aversion; the realized sample mean does not.",
    ),
    "104_security_market_line": (
        "Gap pp",
        "The market-proxy row must have beta one and zero gap unless the proxy has constant returns.",
    ),
    "105_mean_shrinkage": (
        "Vol %",
        "At full shrinkage compare the resulting variance, not just the weights, with the global grid minimum.",
    ),
    "106_premium_uncertainty": (
        "SE pp",
        "The annual mean estimate and its standard error both scale by 252 from daily units, not by the square root of 252.",
    ),
    "107_estimation_window": (
        "SPY %",
        "A revised 2024 close cannot change either estimate when both training datasets end in 2023.",
    ),
    "108_frozen_risk": (
        "Realized vol %",
        "Shocking a holdout price may change realized volatility but cannot change the fitted volatility.",
    ),
    "109_portfolio_holdout": (
        "Net vs equal USD",
        "A positive ending gain can coexist with a negative net dollar gap versus equal weight.",
    ),
    "186_yield_changes": (
        "10Y change bp",
        "If all three quoted yields are unchanged, all three changes are zero even if a bond earned coupon income.",
    ),
    "187_curve_slope": (
        "30Y minus 5Y bp",
        "An inverted spread can become less negative without turning positive.",
    ),
    "188_curve_belly": (
        "Belly residual bp",
        "Changing only the ten-year mark changes curvature without changing the endpoint spread.",
    ),
    "189_curve_twist": (
        "Slope change bp",
        "A widening spread need not pay a long-only bondholder a positive return.",
    ),
    "190_parallel_residual": (
        "Largest miss bp",
        "A zero residual sum can coexist with a large error at the maturity you actually hold.",
    ),
    "191_discount_dollar": (
        "PV USD",
        "At a negative discount rate a certain future payment can have a present value above face.",
    ),
    "192_coupon_par": (
        "Price USD",
        "A discount to par can reflect a low coupon without implying default risk.",
    ),
    "193_duration_dv01": (
        "DV01 USD",
        "Two positions of equal duration can carry different dollar risks because their market values differ.",
    ),
    "194_convexity_error": (
        "Linear error USD",
        "Halving the shock quarters the quadratic correction; it does not halve it.",
    ),
    "195_bond_carry": (
        "Holding return %",
        "A premium bond can lose price value at unchanged yields while earning a positive total return.",
    ),
    "196_liability_strip": (
        "Liability PV USD",
        "A lower PV reduces the modeled funding cost, not the contractual dollars due.",
    ),
    "197_funded_status": (
        "Funded %",
        "Identical funded ratios need not imply identical dollar contributions to restore full funding.",
    ),
    "198_surplus_dv01": (
        "Asset DV01 USD",
        "Reverse the sign of the DV01 gap to estimate surplus change for a one-basis-point rise.",
    ),
    "199_barbell_match": (
        "Short sleeve USD",
        "The hedge weights are current values, not face amounts payable at maturity.",
    ),
    "200_key_rate_twist": (
        "After twist surplus USD",
        "Rebalancing after the twist cannot erase the loss on the positions held through it.",
    ),
    "201_active_return": (
        "Active pp",
        "If the two books both lose money, positive active return means losing less, not making a profit.",
    ),
    "202_market_capture": (
        "Capture %",
        "An absent down-market group has no downside capture, not a capture of zero.",
    ),
    "203_active_payoff": (
        "Mean active pp",
        "The positive and negative contributions must sum to the mean even if there are ties.",
    ),
    "204_tracking_variance": (
        "Variance contribution",
        "Dividing a sleeve contribution by zero total tracking variance produces no meaningful share.",
    ),
    "205_active_wealth": (
        "Wealth gap USD",
        "Summing active percentage points is not a substitute for comparing compounded dollars.",
    ),
    "206_allocation_effect": (
        "Allocation pp",
        "A positive equity return can still penalize an overweight if policy bonds earn more.",
    ),
    "207_selection_effect": (
        "Selection pp",
        "Replacing IEF by TLT can earn a selection effect simply by taking longer interest-rate exposure.",
    ),
    "208_interaction_effect": (
        "Interaction pp",
        "An underweight and an underperformer have two negative signs; their interaction is positive.",
    ),
    "209_attribution_bridge": (
        "Active pp",
        "A near-zero residual validates the bookkeeping, not the interpretation of selection as skill.",
    ),
    "210_linked_attribution": (
        "Linked gap pp",
        "Only the sum of all dated linked contributions should equal the full-window compounded gap.",
    ),
    "211_draw_timing": (
        "Start draw balance USD",
        "With positive returns the late draw keeps an extra dollar invested; that is exposure, not free cash.",
    ),
    "212_sequence_risk": (
        "Forward USD",
        "The reversed path is allowed to use the last observed return first because it is a stress test, not a prediction.",
    ),
    "213_variable_spending": (
        "Fixed draw USD",
        "Higher ending capital is not necessarily better service to the beneficiary; reconcile total payments too.",
    ),
    "214_cash_runway": (
        "Cash reserve USD",
        "A reserve postpones sales rather than guaranteeing that later sales will be at better prices.",
    ),
    "215_spending_guardrail": (
        "Authorized draw USD",
        "Verify the authorization does not react to a return observed only after that decision.",
    ),
    "216_reserve_first": (
        "Risk sleeve USD",
        "A reserve’s current cost and its future redemption are different dollar amounts at positive yields.",
    ),
    "217_funding_hurdle": (
        "Required annual %",
        "A negative hurdle means the book can absorb some loss and still meet the stated nominal target.",
    ),
    "218_surplus_bridge": (
        "Surplus change USD",
        "Positive ETF P/L is not enough to maintain funding if promised payments become more expensive faster.",
    ),
    "219_funding_buffer": (
        "Top-up USD",
        "Do not sum the independent daily cash calls as though the sponsor had actually paid each one.",
    ),
    "220_committee_stress": (
        "Cash call USD",
        "A zero cash call in one stress is not evidence that the plan is safe under other shocks.",
    ),
    "221_ticker_news": (
        "Ticker tag",
        "An article can name several companies; confirm its MSFT tag and UTC publication separately from its later collection time.",
    ),
    "222_search_sentiment": (
        "Tone",
        "Change a positive keyword to a negated phrase. Its missing score is not neutral and a headline is not a return forecast.",
    ),
    "223_news_snapshot": (
        "Scored coverage %",
        "Reconcile the count of unique, recent, tagged titles with the number that actually received a score.",
    ),
    "01_first_bars": (
        "Range USD",
        "Recalculate high minus low, then compare close minus open. A wide range with an unchanged close is consistent with substantial intraday risk and no price gain for an opening buyer.",
    ),
    "02_prices_and_dividends": (
        "Adj Close change %",
        "On an ex-dividend row, add the ordinary price return and cash contribution before comparing with the adjusted return. Explain why an unknown action leaves only the price comparison, not a confirmed zero distribution.",
    ),
    "03_batch_returns": (
        "SPY change %",
        "Remove one QQQ close but keep SPY intact. The missing quote should interrupt QQQ returns on both adjoining intervals without changing SPY. Do not use yesterday’s carried price as evidence of zero risk.",
    ),
    "04_weekly_bars": (
        "Sessions",
        "Reconcile session count to the dated input, not to the number of available closes or to five weekdays. An observed session with an unknown close can still contribute valid volume.",
    ),
    "19_valuations": (
        "Forward P/E",
        "Hold price fixed and lower expected earnings. The forward multiple rises without the investor earning anything. Check that both earnings denominators are positive and on comparable accounting bases before comparing them.",
    ),
    "20_regional_sector": (
        "Market weight %",
        "Identify the provider’s sector and region before naming a leader. A large weight in this slice does not imply a large share of the global industry, its revenues or its profits.",
    ),
    "21_dividend_screen": (
        "Symbol",
        "The returned five are a screen, not a ranking by yield. For an income decision, obtain cash dividends, price and payment history; do not infer the missing inputs from order or ticker alone.",
    ),
    "09_exchange_sessions": (
        "Regular hours",
        "Compare a shortened day with a normal session using local trading times. Daily share volume can fall even when activity per open hour is unchanged.",
    ),
    "22_eps_basis": (
        "Normalized minus GAAP",
        "Reconcile both earnings numbers to the same company, currency and fiscal horizon. The adjustment gap is not earnings growth and is not itself evidence of recurring cash earnings.",
    ),
    "23_watchlist_events": (
        "Date fields supplied",
        "Count populated fields, not the dates printed within each field. A reported earnings window has different timing risk from a confirmed release; an ex-date has different cash implications from payday.",
    ),
    "177_option_chain": (
        "Mid USD",
        "Set the bid to zero while keeping the vendor IV. The midpoint must disappear; the remaining IV does not establish an executable quote. Check the screened IV separately.",
    ),
    "17_watchlist": (
        "Status",
        "Compare the ticker’s last date with the panel end. Then compare that panel end with the decision date: an entire stale panel can still give every available ticker a matching date.",
    ),
    "24_revenue_growth": (
        "YoY %",
        "Verify the displayed prior fiscal end and positive growth base. Inspect the filing periods before comparing 52/53-week years or changes in fiscal dates; a nearby observation is not an automatic substitute.",
    ),
    "25_profit_margins": (
        "Gap pp",
        "Translate the gross-to-operating gap into cents per sales dollar. Reconcile the annual dollar change with both effects when both margins are available. Remove one revenue figure: the effects should disappear, but the reported income difference should remain. Missing fiscal years do not become a two-year annual bridge.",
    ),
    "26_liquidity": (
        "Current ratio",
        "Reconcile the dollar change to the two signed balance-sheet effects. The current ratio can fall even when working capital rises; neither metric shows when receivables arrive or bills come due.",
    ),
    "27_free_cash_flow": (
        "Difference USD bn",
        "Check the cash-flow arithmetic and the capex convention separately. A positive capex value can agree with the reported FCF, but numerical agreement does not validate the sign or economic definition.",
    ),
    "28_share_dilution": (
        "Increment %",
        "Compare the share-count increment with the fixed-earnings EPS reduction. Different denominators produce different percentages; neither measures how much the company actually issued by year-end.",
    ),
    "29_cash_conversion": (
        "Cash / earnings",
        "Compare the size of the dollar gap with the earnings base. A very small positive earnings value can make the multiple extreme; a loss still permits a dollar gap but not a positive-earnings conversion ratio.",
    ),
    "30_sales_estimates": (
        "Range / avg %",
        "Distinguish a zero range with several reported contributors from a blank range with only one. A high–low range is not a probability interval; the endpoints are estimates, not quantiles.",
    ),
    "31_eps_vintages": (
        "30-day EPS change",
        "Compare a fixed fiscal horizon across vintages. Preserve changes in currency per share, especially near zero; retrospective vintage fields do not recreate a timestamped investable feed.",
    ),
    "32_revision_breadth": (
        "Net breadth %",
        "Read upward and downward counts together with total activity. One upward revision and no cuts gives maximum breadth but little breadth of evidence; zero activity does not mean balanced opinions.",
    ),
    "33_earnings_surprises": (
        "Surprise %",
        "In the synthetic archive, check when each consensus became available, not just when it was observed. Look for a withheld surprise when the only forecast arrived late. Separately, a smaller-than-forecast loss can still be an earnings beat.",
    ),
    "34_rating_mix": (
        "Buy share %",
        "Compare the buy numerator and total coverage between snapshots. A buy share can rise because non-buy analysts disappear, without any analyst upgrading the company.",
    ),
    "35_target_range": (
        "Distance %",
        "Recompute the distance from a common quote. For two dated snapshots, reconcile the quote and target effects before calling a lower distance a downgrade. These are price-only scenarios, not expected returns.",
    ),
    "36_asset_mix": (
        "Weight %",
        "Sum the reported allocations without rescaling them. If the total is not exactly 100%, check rounding, unreported categories and the reporting date before assigning the residual to cash.",
    ),
    "37_holdings_concentration": (
        "Cumulative %",
        "Keep top-holding weights relative to the whole fund. Renormalizing the disclosed list to 100% would make a partial report appear to describe all the shareholder’s exposure.",
    ),
    "38_sector_tilts": (
        "Tilt pp",
        "A positive QQQ-minus-SPY tilt is active exposure in percentage points. To attribute a performance difference you also need sector returns, timing and within-sector holdings.",
    ),
    "10_symbol_search": (
        "Equity candidate",
        "Confirm exchange, currency and share class for the chosen result. A local share and a depositary receipt can describe the same business but represent different units and trading hours.",
    ),
    "39_industry_peers": (
        "Leader = 1",
        "Divide by the largest disclosed industry weight to check relative size. A leader score of one is a normalization, not 100% economic market share or a valuation recommendation.",
    ),
    "40_fund_overlap": (
        "Cumulative overlap %",
        "Sum the smaller weights to get documented overlap. Then ask how much remaining fund weight can match names shown by only one fund. A conditional upper bound is not a forecast of total overlap.",
    ),
    "11_korean_listings": (
        "Close KRW",
        "Inspect a Korean listing on a day for which it lacks a close. An overseas market’s quote on that date cannot fill it, and two differently priced share classes are not ranked by cheapness.",
    ),
    "12_fx_translation": (
        "Indicative USD",
        "Hold the won share price fixed and weaken the won. The translated dollar price must fall. The Korea close and FX fixing need separate timestamps before claiming a hedge could be executed at that rate.",
    ),
    "05_split_events": (
        "Split recorded",
        "Compare the supplied close move with the intentionally wrong double adjustment on the split row. Verify share basis independently; a large or small observed price move does not prove the basis.",
    ),
    "13_intraday_vwap": (
        "VWAP proxy",
        "On one session, replace the highest-volume bar’s typical price with its high or low and inspect the effect. A proxy based on bar summaries cannot establish the price an actual order would have received.",
    ),
    "06_cash_distributions": (
        "Cash / share USD",
        "Compare quarter-end ex-dates with the separate cash-payment dates a spending budget needs. Try replacing a zero with a blank, then with a negative amount. Each withholds the quarterly total without erasing known positive events; the field counts distinguish the two cases.",
    ),
    "07_common_base": (
        "SPY index",
        "Re-anchor both funds on the same later observation. Moving the anchor can reverse a relative-performance headline without changing a single subsequent daily return.",
    ),
    "46_realized_volatility": (
        "20-day vol %",
        "Compare ten- and twenty-return windows around the same shock. Volatility can jump after a rally; its square-root-of-time annualization is a convention, not a forecast of a one-year loss.",
    ),
    "47_drawdown": (
        "Drawdown %",
        "Locate the prior peak as well as the trough. Two rows near the bottom may belong to one episode; the six deepest dates are not six independent crashes.",
    ),
    "48_true_range": (
        "True range",
        "Construct a narrow trading day following a large opening gap. Its true range should exceed its high–low range. The trailing mean is a price-unit measure; normalize before comparing very different share prices.",
    ),
    "49_return_correlation": (
        "Paired returns",
        "Compare pair counts before comparing correlations. Different pairs can use different sessions, and pairwise estimates on different rows need not form a valid portfolio covariance matrix.",
    ),
    "50_benchmark_beta": (
        "QQQ beta vs SPY",
        "A beta above one measures sensitivity, not a guaranteed amplified return. Inspect benchmark variance and dates; a flat or nearly flat market window cannot support a reliable hedge ratio.",
    ),
    "08_overnight_session": (
        "Compounded %",
        "Check the two dates before calling an opening gap overnight. Multiplying its growth factor by the session factor recovers the move between the observed closes, even across an omitted bar. Only the session leg belongs to the opening buyer.",
    ),
    "178_option_spreads": (
        "Spread / mid %",
        "On the synthetic tape, find a narrow-looking quote whose two sides were not usable at the decision time. On the historical tape, convert the full relative spread back to dollars without assuming the displayed prices were executable.",
    ),
    "179_option_activity": (
        "Volume / OI",
        "Check that each expiry, side and strike appears once before interpreting aggregate activity. An omitted contract is still possible; without open/close indicators this ratio cannot identify bullish buyers.",
    ),
    "180_paired_iv": (
        "Pair check",
        "Retain the reported call and put before interpreting their difference. A near-zero leg can dominate the spread; a withheld gap is unknown, not zero or a signal to sell the other option.",
    ),
    "181_iv_term_structure": (
        "Days",
        "Compare actual maturity and strike versus spot on both rows. A missing near-spot call IV must not turn a farther contract into the selected one, and separate quote times prevent a clean term comparison.",
    ),
    "15_bar_audit": (
        "Audit",
        "Verify that a quarantined price bar blocks moves on both sides of its date. A volume-only issue is distinct. This observed-date audit cannot detect an exchange session wholly absent from the feed.",
    ),
    "14_calendar_alignment": (
        "Coverage",
        "Separate matching date labels from simultaneously tradable prices. A US close on the same date may still be future information for a decision at the Korean close.",
    ),
    "16_lagged_volume": (
        "Volume multiple",
        "Compare today against the prior five observations without including the spike itself. When session types are supplied, verify that early closes and partial snapshots affect neither the benchmark nor the result.",
    ),
    "18_research_scorecard": (
        "Excess vs SPY pp",
        "Check both legs’ coverage for excess return and tracking error. Two funds with the same endpoint return can have very different active risk, which measures the dispersion of daily return differences.",
    ),
    "51_log_compounding": (
        "Compounded %",
        "Use the ratio of the final to the initial adjusted price as an independent check. Adding two offsetting percentage changes does not generally recover the change in a dollar of wealth.",
    ),
    "52_growth_drag": (
        "Gap bp",
        "Compare a steady path with an alternating path of equal arithmetic mean. Test whether the second-order estimate still matches the exact compounded gap when daily moves are large.",
    ),
    "53_payoff_expectancy": (
        "Loss contribution bp",
        "Add the signed contributions to recover the unconditional mean. Compare the hit rate with its break-even threshold only on a matched nonflat basis; large losses can offset many wins.",
    ),
    "54_downside_deviation": (
        "Downside %",
        "Keep all sessions in each shortfall denominator. Changing the hurdle requires changing both the excess-return numerator and shortfall denominator, not filtering to losing days.",
    ),
    "55_tail_losses": (
        "Tail days",
        "Compare whole days admitted by the interpolated threshold with the exact 5% tail mass. They need not match, especially at a tie. Neither result supplies more observations just because a weight is fractional.",
    ),
    "56_multiday_loss": (
        "Five-day end",
        "Reconstruct the compounded return from the reported endpoints. A rolling stress window can straddle two disjoint blocks, and overlapping bad windows need not be separate crises.",
    ),
    "57_underwater_duration": (
        "Current spell",
        "Compare the current observed age with the longest completed recovery. An open spell can be the longest seen without telling you how long recovery will take. Read depth and duration separately.",
    ),
    "58_ulcer_index": (
        "Ulcer index %",
        "Multiply underwater-only RMS depth by the square root of the fraction of observed marks underwater. This separates depth and persistence; an always-at-peak path has index zero and no conditional depth.",
    ),
    "59_serial_dependence": (
        "Pairs",
        "Use identical pairs at each lag to distinguish signed moves from magnitude persistence. Selecting the largest coefficient after scanning lags is not an independently tested signal.",
    ),
    "60_variance_ratio": (
        "Complete blocks",
        "Recompute both variances on each anchor’s own complete dates. Contrast the anchors without choosing one after seeing the ratios; a ratio near one does not establish independence.",
    ),
    "61_ewma_forecast": (
        "Forecast daily %",
        "Check both forecasts against their last input date. The shock updates the next observed forecast at two different speeds; neither forecast for the shock date can use it.",
    ),
    "62_vol_clustering": (
        "Paired difference",
        "Start with the count of common scored dates. Subtract expanding-history loss from EWMA loss and check the five-session block interval against zero. Magnitude correlation alone cannot tell which forecast scored better.",
    ),
    "63_robust_scale": (
        "MAD vol %",
        "Replace one return without changing the observation count. The robust estimate can stay unchanged while measured sample volatility jumps; neither result makes the hypothetical loss irrelevant.",
    ),
    "64_partial_variance": (
        "Down share %",
        "Compare down-day frequency with its squared-movement share. Use the conditional RMS moves and frequencies to reconstruct the two contributions about zero.",
    ),
    "65_bipower_proxy": (
        "Positive gap share %",
        "Inspect the neighbors of large moves. Reordering does not change the quadratic sum but can change the bipower estimate. A zero floored gap is not evidence of no jumps.",
    ),
    "66_hac_precision": (
        "HAC SE bp",
        "Compare zero, five and ten lags on identical returns. Check the highest-lag pair count before interpreting the change in uncertainty about the mean.",
    ),
    "67_block_bootstrap": (
        "Block",
        "Compare interval width and complete-block counts. A longer block preserves more neighbors but may leave too little history; a narrow interval is not a forecast range for individual returns.",
    ),
    "68_tail_dependence": (
        "SPY tail days",
        "Distinguish joint frequency among all days, frequency conditional on SPY’s tail, and expected overlap under independence. Count cutoff ties in the observed base rate; do not treat a large lift as a formal test.",
    ),
    "69_downside_beta": (
        "Pairs",
        "Reconcile up, down and flat counts to the all-days fit. Compare beta against the ratio of mean returns, then check the pair count and benchmark dispersion before inferring an asymmetry.",
    ),
    "70_hedge_validation": (
        "Residual vol %",
        "Compare the frozen hedge ratio with the observed holdout beta. A nonzero residual beta means benchmark exposure remains. Negative variance removed means the hedge made dispersion worse; neither result includes financing.",
    ),
    "84_weight_drift": (
        "Drift pp",
        "Subtract each portfolio’s own starting weight to isolate drift. Comparing end weights across portfolios also reflects the different beginning allocations, not just asset moves.",
    ),
    "85_rebalance_paths": (
        "Constant mix",
        "Add the cumulative allocation and compounding effects to recover the wealth gap per 100 starting units. Any gross advantage must still pay for the extra trading.",
    ),
    "86_inverse_vol_weights": (
        "Inverse vol %",
        "Compare inverse-vol capital weights with actual risk shares under the same covariance. Equal weight times standalone volatility is not an equal risk contribution when correlation patterns differ.",
    ),
    "87_euler_risk": (
        "Risk share %",
        "Sum the components to recover total volatility. Compare the existing risk share with the exact volatility change from a one-point weight increase funded by reducing the other sleeves.",
    ),
    "88_diversification_ratio": (
        "Diversification ratio",
        "Hold weights and standalone volatilities fixed. Check that setting correlation to +1 removes the diversification benefit without changing either single-asset endpoint.",
    ),
    "89_covariance_shrinkage": (
        "Condition number",
        "Compare the original and shrunk matrices, then compare later risk for the two frozen synthetic allocations. The better-conditioned fit has higher volatility in one fictional path and lower volatility in the other.",
    ),
    "90_pca_concentration": (
        "Explained %",
        "Reconcile each set of component shares to its own total variance. A dominant direction describes shared movement; changes between the two fits can reflect asset volatility rather than stronger co-movement.",
    ),
    "91_min_variance": (
        "SPY %",
        "Verify which cap restricts the optimum and compare the fitted volatility with the long-only minimum. This is the cost under the same estimated covariance, not a permanent trade-off.",
    ),
    "92_equal_risk_budget": (
        "Budget %",
        "Compare fitted risk shares with each target, then check how all capital weights change when the first relative target doubles. These shares depend on the fitted covariance, not future realized correlations.",
    ),
    "93_stress_attribution": (
        "Contribution pp",
        "Add contributions on the portfolio’s own stress date using weights known at the prior close. Using different dates or end-of-day weights does not reconcile the observed scenario.",
    ),
    "110_skip_month": (
        "Skip rank",
        "Use the three observed closes to multiply the two subwindow growth factors. Compare ranks on the same asset universe, and attribute the rank shift to returns excluded from the score.",
    ),
    "111_residual_momentum": (
        "Residual sum pp",
        "Verify the calibration cutoff precedes the scoring interval. Contrast the genuine frozen residual sum with the forced zero from refitting on the same outcomes.",
    ),
    "112_prior_zscore": (
        "Prior SD %",
        "Check the historical scale when a move has a large z-score. An ordinary percentage move can look extreme after a quiet window; the score is not a normal-distribution tail probability by default.",
    ),
    "113_trend_delay": (
        "Delayed",
        "Trace a disagreement row back to both signal closes and the common start of the earned interval. Reconcile the signed return difference without assuming a real fill at either close.",
    ),
    "114_breakout_state": (
        "Held for interval",
        "Inspect the prior channels and the held decision date. Count the continued exposures the one-shot flag misses, without changing the execution delay in either path.",
    ),
    "115_path_efficiency": (
        "Efficiency",
        "Reconcile the signed move, travelled distance and canceled distance over all 63 intervals. A path and its sign-reversed version have identical efficiency and opposite net movement.",
    ),
    "116_rank_ic": (
        "Rank IC",
        "Trace one signal date through the delayed entry and common exit. Test whether the excluded interval changes the ranking. In the separate sector case, distinguish overall ranks from ordering the names within each sector.",
    ),
    "117_state_transitions": (
        "Transitions",
        "For both windows use transitions out of each starting state as its denominator. Verify both calibration cutoffs precede the same evaluation dates and that the boundary transition is excluded.",
    ),
    "118_event_study": (
        "Forward %",
        "Trace event, entry and exit separately. Reconcile raw completed triggers to kept and excluded outcomes, and do not count a trigger without an observed exit as a completed event.",
    ),
    "119_factor_attribution": (
        "Mean contribution bp",
        "Reconcile both sets of contributions to the same fitted mean. Check the maximum fitted difference before interpreting changes in factor attribution as economic evidence.",
    ),
    "120_forecast_holdout": (
        "Relative R2",
        "Compare errors against the frozen training-mean benchmark on the same dates. Do not substitute the realized test mean when judging whether the model beat an available forecast.",
    ),
    "121_rolling_origin": (
        "N",
        "Weight fold errors by their observation counts when comparing pooled forecasts. A short final fold is useful evidence but should not count as much as a complete block.",
    ),
    "122_purged_labels": (
        "Purged",
        "Reconcile candidate signals to safe, purged and unavailable counts. Label endpoints equal to the test boundary are not safe under the strict timing policy.",
    ),
    "123_block_placebo": (
        "Blocks",
        "Read the placebo probability under the stated block-sign null. The result is not the probability the rule has no skill, and it does not correct for other rules tried before choosing this one.",
    ),
    "126_drift_turnover": (
        "Drift-aware traded %",
        "Reconcile purchases plus sales to gross traded notional. In the synthetic cap example verify that only filled trades alter the account, and that cash changes when the legs fill unevenly.",
    ),
    "127_cost_sensitivity": (
        "Drag pp",
        "Reconcile terminal drag to cash fees and the returns those fees would have earned, all per 100 starting units. Cash fees are not negative, but foregone P&L can be.",
    ),
    "128_capped_vol_target": (
        "Realized vol %",
        "Compare realized volatility on matched dates. Separate sizing-time shortfall (a positive estimate that would need leverage, or a zero estimate) from realized volatility that misses the target despite the forecast.",
    ),
    "71_var_exceptions": (
        "Forecasts",
        "Compare overall coverage with the rate after a prior breach and the rate after a nonbreach. A plausible overall rate can hide streaks; check the pair counts before interpreting either rate.",
    ),
    "124_frozen_selection": (
        "Lookback",
        "Record the cutoff and selected lookback before opening the holdout. Appending observations must not expand the selection window or move old holdout rows into training.",
    ),
    "129_walkforward_audit": (
        "Traded notional per 100",
        "Compare both allocation policies on identical return dates and costs. Trace one rebalance from trailing observations through the modeled trade. Multiply each traded fraction by its own opening wealth before comparing total notional and fees.",
    ),
    "41_peer_valuation": (
        "Premium %",
        "Change one of the two comparison companies, keeping Microsoft’s earnings and price unchanged. Its measured premium can change because of the comparator, not because its business became more expensive.",
    ),
    "42_price_scenarios": (
        "Break-even EPS USD",
        "Divide the observed price by the assumed multiple. Ask whether that required earnings figure is plausible before calling a scenario cheap; the price gap is not a probability-weighted expected return.",
    ),
    "43_payout_funding": (
        "Cash left USD bn",
        "Distinguish cash remaining after dividends from cash after both dividends and repurchases. A negative residual can be financed with borrowing or existing cash; it is not proof a dividend was missed.",
    ),
    "44_earnings_reaction": (
        "Relative gap pp",
        "Verify the release time and compare the stock’s opening gap with QQQ on the same interval. A beat followed by a relative decline is possible; the comparison cannot separate guidance, market news and prior expectations.",
    ),
    "45_paper_trade_ticket": (
        "Net P/L USD",
        "Compare the planned stop fill with the lower gap exit using the same shares. A cash limit prevents borrowing at entry; a stop does not put a floor under the exit price or guarantee the planned loss budget.",
    ),
    "131_market_neighbors": (
        "Neighbor date",
        "Check the dates behind the five neighbors. If several sit in the same market episode, five close matches may represent only one kind of market experience.",
    ),
    "132_ridge_returns": (
        "RMSE pp",
        "Read the paired squared-error gain beside each baseline. Positive favors ridge, but an interval including zero leaves the apparent improvement inconclusive. A short holdout still shows the point estimate; a blank interval is not a zero-width interval.",
    ),
    "133_direction_calibration": (
        "Days",
        "Compare the number of forecasts in each probability band with the observed up rate. A band with very few days provides little evidence that a forecast of that size is well calibrated.",
    ),
    "134_forest_move_size": (
        "Bias pp",
        "Compare average predicted and observed absolute move, then compare individual errors. Over- and underestimates can cancel in average bias even when the daily sizing forecast is poor.",
    ),
    "135_frozen_market_states": (
        "Test N",
        "Inspect how often each training-defined cluster actually appeared later. A group with a higher training volatility center need not predict a larger next move; do not rename it using the test outcomes.",
    ),
    "136_walkforward_probabilities": (
        "Baseline Brier",
        "Weight each fold’s squared probability error by its test count before comparing with the baseline. A negative skill score means that the training up-frequency forecast was better on that measure, not that a short trade made money.",
    ),
    "138_ridge_cost_hurdle": (
        "Forecast bp",
        "Put the predicted move beside the round-trip fee hurdle and inspect the following open against the limit. Clearing the first hurdle requests shares; it does not clear the second or earn the forecast.",
    ),
    "139_sparse_entry": (
        "Forecast bp",
        "Compare the trades taken before and after omitting a highly correlated predictor in a training-only experiment. A Lasso coefficient of zero can mean another predictor supplied similar information, not that the economic effect vanished.",
    ),
    "140_robust_entry": (
        "Forecast bp",
        "Inspect the largest realized losses alongside the Huber forecasts. Downweighting extreme residuals at fitting time must not remove the corresponding large gains or losses from the account.",
    ),
    "141_tree_leaf": (
        "Leaf mean bp",
        "Compare two close feature observations on opposite sides of a tree split. The sudden change in their forecasts is a property of the fitted tree, not evidence that fair value jumped.",
    ),
    "142_neighbor_vote": (
        "Success probability",
        "Look for nearby historical sessions from the same turbulent week. A strong distance-weighted vote can come from a single episode rather than many independent demonstrations that the entry pays.",
    ),
    "143_random_splits": (
        "Forest mean bp",
        "Several trees can agree because they share the same training data and miss the same market shock. Compare their averaged forecast with the plain entry benchmark after costs, not with the least accurate tree.",
    ),
    "144_boosted_residuals": (
        "Boosted bp",
        "Inspect whether later boosting stages reduce errors on later, unseen dates as well as in training. Do not pick the number of stages that would have made this published trading year look best.",
    ),
    "145_consensus_entry": (
        "Weaker forecast bp",
        "Compare fills with a one-model rule as well as against cash. Requiring agreement can beat a losing daily-entry benchmark simply by trading less, even if it selects no better days.",
    ),
    "146_logistic_budget": (
        "Allocation",
        "Trace a graded probability budget through requested and filled whole shares. The budget is not the fraction of trades expected to win, and a high probability need not imply a large expected dollar gain.",
    ),
    "147_bayes_evidence": (
        "Success probability",
        "If two indicators contain nearly the same information, multiplying their likelihoods can count one clue twice. Check reliability on untouched dates before reading a high score as high conviction.",
    ),
    "148_covariance_boundary": (
        "Success probability",
        "Compare the variability of features on winning and losing training days. Shrinking a shared covariance makes the fit easier; it does not make the equal-covariance assumption true.",
    ),
    "149_calibrated_margin": (
        "Calibrated probability",
        "Keep the classifier fit, probability calibration and replay dates separate. Calibrating the margin on the trading year would spend the very observations meant to test the probabilities.",
    ),
    "150_payoff_asymmetry": (
        "Expected gross bp",
        "Compare an often-winning small payoff with a rarer large loss. Multiplying the two estimated payoff sizes by their probabilities before costs can overturn what the win rate alone suggests.",
    ),
    "151_quantile_sizing": (
        "Lower decile bp",
        "Count how often the realized intraday return falls below the fitted lower decile. Such losses are expected sometimes; a decile forecast is not a hard stop-loss price.",
    ),
    "152_residual_buffer": (
        "Buffered return bp",
        "Compare the calibration buffer with later overprediction errors. If errors become larger during a new regime, deducting the historical buffer may still leave far more downside than the sizing rule suggests.",
    ),
    "153_neighbor_tail": (
        "Local tail mean bp",
        "Inspect the worst six neighbors and their dates. Replacing one observation can change the local loss budget substantially; these six losses are a thin basis for sizing an account.",
    ),
    "154_novelty_veto": (
        "Inlier score",
        "Compare returns on both admitted and vetoed dates. A low inlier score identifies an unusual set of features, not a negative future return; skipping a rebound has an opportunity cost.",
    ),
    "155_state_policy": (
        "State payoff bp",
        "If no state clears the hurdle, reconcile requested and filled trades to the cash balance. A flat account in that case means no participation, not perfect forecasts or an absence of market risk.",
    ),
    "156_component_forecast": (
        "Component forecast bp",
        "Compare a retained high-variance component with a discarded low-variance direction. Capturing most feature movement is not the same as capturing most information about tomorrow’s return.",
    ),
    "157_rolling_refresh": (
        "Last fit outcome",
        "Check that the last training outcome precedes each block and stays unchanged inside it. A shift in forecasts between updates can reflect changing inputs rather than a newly fitted classifier.",
    ),
    "158_validation_gate": (
        "Probability minus gate",
        "Identify which dates selected the gate and which evaluated it. A gate chosen because it had the best net return among three candidates can still have won calibration by chance.",
    ),
    "159_decay_weighted": (
        "Weighted forecast bp",
        "Compare the influence of a recent shock with the same shock much earlier in training. Recency weighting can adapt faster but can also emphasize a regime just as it ends.",
    ),
    "160_two_model_budget": (
        "Predicted move bp",
        "Examine a large expected absolute move with a positive entry signal. The risk model can reduce the budget even when the direction model likes the trade; neither output bounds tail losses.",
    ),
    "161_execution_stress": (
        "Stress equity USD",
        "Reconcile the fixed-cost ledgers on identical decisions. In the separate synthetic size case, reconcile the linear charge and nonlinear impact in dollars before comparing net edge across sizes.",
    ),
    "162_mean_reversion_zscore": (
        "Price z",
        "Compare a sharp dip in an otherwise flat market with the same standardized dip during a persistent decline. A large negative reading measures distance from the prior mean, not when buying pressure will arrive.",
    ),
    "163_rsi2_reversal": (
        "Simple RSI 2",
        "Compare two flat closes with two losing closes. Only the latter support an oversold reading; assigning zero when there was no movement would turn missing information into a buy order.",
    ),
    "164_three_down_closes": (
        "Down closes of 3",
        "Compare three tiny declines with three large ones, then inspect the fourth day of a losing streak. The count can trigger again despite growing cumulative losses; it is not a one-time bet per episode.",
    ),
    "165_lower_band_reentry": (
        "Band distance %",
        "Compare each close with its own day’s band. A price can return inside because the band fell, even without a rebound; make sure the next opening trade is not credited for the signal day.",
    ),
    "166_weak_range_close": (
        "Range position",
        "Compare a narrow-range day and a wide-range day that both close at the low. The same ratio can correspond to very different dollar pressure; a zero range offers no location information.",
    ),
    "167_gap_recovery": (
        "Opening gap %",
        "Separate the gap that qualified yesterday’s signal from the open where today’s order might fill. Check for ex-dividend dates before treating an ordinary-price gap as a change in investor expectations.",
    ),
    "168_volume_weighted_anchor": (
        "Anchor USD",
        "Compare the weighted close anchor with a genuine intraday trade-weighted price. This rule has daily bars only: high volume on one day assigns that day’s close more influence, not more execution evidence.",
    ),
    "169_failed_breakdown": (
        "Prior floor USD",
        "Check the low and close against support fixed before the session. A bar that broke support and recovered is not proof an order could have bought at the low or exited at support.",
    ),
    "170_uptrend_pullback": (
        "Above SMA200 %",
        "Count pullbacks that passed the long-trend filter and those it rejected. The filter changes how often capital is at risk; attributing the whole performance difference to better entry timing would be premature.",
    ),
    "171_volume_flush": (
        "Volume multiple",
        "Check the selloff against a volume baseline that excludes the selloff itself. Heavy turnover during a fall tells you positions changed hands, not that informed sellers have finished selling.",
    ),
    "172_channel_breakout": (
        "Prior ceiling USD",
        "Freeze the prior high before testing the breakout close. A strong overnight move after that close can cause the opening limit to expire; that rise is not earned by the simulated account.",
    ),
    "173_ema_cross_event": (
        "EMA spread",
        "A positive spread alone is not a new signal. Check the prior spread, then match the signal close to the next trade date, requested shares and filled shares. The crossing itself earns no return.",
    ),
    "174_narrow_range_release": (
        "Prior range USD",
        "Mark yesterday’s narrow range before inspecting today’s closing confirmation. A high above yesterday’s high with a close back below it is not a signal and cannot justify a retrospective intraday fill.",
    ),
    "175_dual_horizon_momentum": (
        "63-session return %",
        "The 21-session return is also part of the 63-session return. Their agreement is not two independent votes; compare intraday ledger gains with the closing-price momentum that qualified the signal.",
    ),
    "176_regime_switch": (
        "Branch",
        "Sum fills, fees and net dollars separately for breakout and reversal dates, then reconcile to the single account. Switching branches changes exposure; the better-looking branch in this year has not been independently validated.",
    ),
    "125_execution_labels": (
        "Session bp",
        "Divide the ordinary exit by the ordinary entry. If the adjusted close-to-close label has a different sign, identify which part came before the opening buyer held the share.",
    ),
    "130_trend_tickets": (
        "Trailing 5d bp",
        "Raise only the next open above the order limit. The previous close’s signal and requested shares must stay fixed, but executed shares and both fees should become zero.",
    ),
    "137_forecast_target_audit": (
        "Net return %",
        "Check that both ridge rows use the same first signal, last fit outcome and session count. Compare their session error with the training mean before explaining any difference in net dollars by fills and fees.",
    ),
    "72_tail_contributions": (
        "Component ES pp",
        "Sum both unrounded components, not the repeated portfolio total. If a bond gains on all portfolio tail dates its contribution must be negative, even when the bond has losing dates of its own.",
    ),
    "73_filtered_tail": (
        "Filtered ES %",
        "Multiply an old shock by forecast volatility divided by its own prior volatility. Changing only the next close must change its realized loss but neither forecast for that close.",
    ),
    "74_breach_clusters": (
        "Hits",
        "Add the four transition cells: there should be one fewer transition than evaluated sessions. Equal hit counts survive shuffling the dates; the hit-after-hit rate generally does not.",
    ),
    "75_joint_tail_score": (
        "Mean difference",
        "Subtract raw from filtered before resampling dates. Identical forecasts must have a zero difference and zero-width interval; changing both series from percent to decimals must not change their difference.",
    ),
    "76_vix_implied_move": (
        "30d move %",
        "Keep VIX fixed and halve SPX. The implied percentage size stays fixed and the point size halves; neither column predicts the sign of the move.",
    ),
    "77_kospi_realized_range": (
        "Close minus range pp",
        "Imagine every session trades at just one level, but that level jumps overnight. The high–low estimator is zero even though the close-to-close estimate need not be.",
    ),
    "78_vkospi_forward_variance": (
        "Variance gap pt²",
        "Subtract realized variance, not realized volatility, from the squared origin quote. Deleting an expected interior close withholds the realized leg in the student tape; a scheduled closure does not. A blank gap is not a perfect forecast.",
    ),
    "79_vix_at_seoul_close": (
        "Gap pts",
        "Look up the US close date before subtracting. If replacing the same-date US VIX changes the gap already reported for Seoul, future information has leaked in.",
    ),
    "182_chain_iv_vs_rv": (
        "IV minus RV pp",
        "Keep both asks and IVs fixed and shorten the RV lookback. The gap and the RV-sized straddle scenarios can change, but the cash debit and expiration break-evens cannot.",
    ),
    "183_long_straddle": (
        "Straddle P/L USD",
        "Set the expiry price to the strike, not necessarily to spot. The loss must equal 100 times the sum of both asks plus two opening fees. Recovering the premium alone does not recover the fees.",
    ),
    "184_credit_iron_condor": (
        "Condor P/L USD",
        "Read the loss beyond each long strike. Use the larger of the two actual wing widths, not their sum, and subtract the fee-adjusted credit to reconcile the worst modeled loss.",
    ),
    "185_protective_collar": (
        "Collar P/L USD",
        "Above the call strike, another dollar on SPY adds $100 to the unhedged shares and nothing to the intact collar at expiry. Raising only reported IV changes neither payoff.",
    ),
}
