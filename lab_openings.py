"""A plain-language starting point for each lab, shared by both editions."""

OPENINGS = {
    "01_first_bars": (
        "Each row represents one trading day. Subtracting the lowest price from the highest gives us the day’s price range."
    ),
    "02_prices_and_dividends": (
        "A share can pay you cash even as its price falls. Here we follow both parts of the return."
    ),
    "03_batch_returns": (
        "A single download can bring back several funds. Keeping their dates aligned makes daily returns comparable."
    ),
    "04_weekly_bars": (
        "A week of trading fits into one row when we keep the first open, last close and the highest and lowest prices."
    ),
    "05_split_events": (
        "A stock split changes the number of shares you own and the price of each share, without creating wealth by itself."
    ),
    "06_cash_distributions": (
        "A fund can pay cash more than once in a quarter. We’ll group the payments to see how much each share received."
    ),
    "07_common_base": (
        "Starting two funds at 100 makes their growth easy to compare, even when their share prices differ."
    ),
    "08_overnight_session": (
        "Part of a day’s return can happen before the market opens. We’ll separate that overnight move from the trading session."
    ),
    "09_exchange_sessions": (
        "Exchange hours are easiest to read on the exchange’s own clock. Here we convert the timestamps to local time."
    ),
    "10_symbol_search": (
        "A company name can bring up several search results. The exchange and security type help identify the right listing."
    ),
    "11_korean_listings": (
        "The zeros at the start of a Korean stock symbol matter. We’ll keep the listing code intact and read its price in won."
    ),
    "12_fx_translation": (
        "A Korean share can hold its price in won while its dollar value changes. The exchange rate connects the two prices."
    ),
    "13_intraday_vwap": (
        "A busy trading interval counts more than a quiet one when we calculate a volume-weighted average price."
    ),
    "14_calendar_alignment": (
        "Two exchanges can have different holidays. Lining up their calendars makes missing prices visible."
    ),
    "15_bar_audit": (
        "A quick look at the daily prices can reveal gaps or a high below the low before they affect a calculation."
    ),
    "16_lagged_volume": (
        "Compare today’s volume with the median of the previous five comparable sessions. One unusually busy day has less influence on this benchmark."
    ),
    "17_watchlist": (
        "A useful watchlist shows which prices are current and which have gone stale."
    ),
    "18_research_scorecard": (
        "Comparing funds is easier when each has data for the same period. This report marks gaps before comparing performance."
    ),
    "19_valuations": (
        "The price-to-earnings ratio puts a share price in terms of the earnings behind it. We’ll compare reported ratios over time."
    ),
    "20_regional_sector": (
        "A sector list gives us a starting group of companies. Here we look at technology businesses in the UK."
    ),
    "21_dividend_screen": (
        "Instead of downloading every stock, we can ask Yahoo for a short list that meets a dividend rule."
    ),
    "22_eps_basis": (
        "Two estimates for the same company can use different definitions of profit. We’ll put those estimates side by side."
    ),
    "23_watchlist_events": (
        "An earnings calendar gathers upcoming company events in one place. Some dates may still be uncertain."
    ),
    "24_revenue_growth": (
        "Comparing annual sales with the previous year shows how quickly a business is growing."
    ),
    "25_profit_margins": (
        "Starting with a dollar of sales, we’ll follow how much remains after production costs and operating expenses."
    ),
    "26_liquidity": (
        "A company can have more money left after short-term bills yet less coverage for each dollar it owes."
    ),
    "27_free_cash_flow": (
        "We’ll follow the cash a business generates and subtract what it spends on long-lived assets."
    ),
    "28_share_dilution": (
        "Earnings per share can fall when the same profit is spread across more shares. The basic and diluted counts show the difference."
    ),
    "29_cash_conversion": (
        "Profit and cash often arrive at different times. Here we compare reported earnings with cash from operations."
    ),
    "30_sales_estimates": (
        "The gap between high and low sales estimates shows how far apart analysts are."
    ),
    "31_eps_vintages": (
        "A saved earnings estimate lets us see how expectations for the same period have changed."
    ),
    "32_revision_breadth": (
        "Counting upward and downward revisions shows which direction is more common, even before we look at the size of each change."
    ),
    "33_earnings_surprises": (
        "An earnings surprise is the difference between reported earnings and what analysts expected."
    ),
    "34_rating_mix": (
        "A ratings table becomes easier to read when we express buy recommendations as a share of all ratings."
    ),
    "35_target_range": (
        "Using one current price gives us a common starting point for comparing analysts’ low, middle and high targets."
    ),
    "36_asset_mix": (
        "A fund can hold stocks, cash and other assets. Here we look at the share of the fund in each group."
    ),
    "37_holdings_concentration": (
        "Adding the weights of a fund’s largest holdings shows how much depends on just a few companies."
    ),
    "38_sector_tilts": (
        "Two funds can both hold technology stocks and still give them very different weights."
    ),
    "39_industry_peers": (
        "We’ll use the largest company in a peer group as a yardstick for comparing the others."
    ),
    "40_fund_overlap": (
        "Owning two funds can mean owning some companies twice. Their disclosed holdings show how much overlap we can confirm."
    ),
    "41_peer_valuation": (
        "We’ll compare two share prices by looking at what investors pay for a dollar of expected earnings."
    ),
    "42_price_scenarios": (
        "A future share price depends on both earnings and the price investors are willing to pay for them."
    ),
    "43_payout_funding": (
        "A company can return cash through dividends and share buybacks. We’ll see how much cash is left after each."
    ),
    "44_earnings_reaction": (
        "An earnings announcement and the next opening price tell different parts of the story. We’ll compare the stock’s move with the market’s."
    ),
    "45_paper_trade_ticket": (
        "A simulated order lets us see how cash, fees and the planned exit affect the number of shares we can buy."
    ),
    "46_realized_volatility": (
        "Daily price changes tell us how much a fund has moved around. A short window reacts to recent changes faster than a long one."
    ),
    "47_drawdown": (
        "A fund can be up since you bought it and still be below its peak. Drawdown measures the distance below that peak."
    ),
    "48_true_range": (
        "A price can jump overnight. True range includes the gap from the previous close as well as today’s high and low."
    ),
    "49_return_correlation": (
        "Some funds tend to rise and fall together. Correlation summarizes that pattern on dates when both have returns."
    ),
    "50_benchmark_beta": (
        "Beta describes how strongly one fund has tended to move when its benchmark moves."
    ),
    "51_log_compounding": (
        "Each day’s gain or loss changes the balance for the next day. We’ll connect that running balance to log returns."
    ),
    "52_growth_drag": (
        "A gain followed by an equal percentage loss leaves less than you started with. That gap matters for long-term growth."
    ),
    "53_payoff_expectancy": (
        "A few large losses can outweigh many small wins. We’ll put the frequency and size of both into one average."
    ),
    "54_downside_deviation": (
        "Downside deviation focuses on returns below a chosen target while leaving gains out of the penalty."
    ),
    "55_tail_losses": (
        "We’ll look at the largest losses in the sample and measure both where they begin and how severe they are."
    ),
    "56_multiday_loss": (
        "Several ordinary losses in a row can add up. We’ll follow returns across five trading sessions at a time."
    ),
    "57_underwater_duration": (
        "A loss has a duration as well as a depth. We’ll count how long a fund stays below its earlier peak."
    ),
    "58_ulcer_index": (
        "Two funds can have the same worst loss but spend very different amounts of time near the bottom."
    ),
    "59_serial_dependence": (
        "Large moves can come in clusters even when their directions alternate. We’ll compare the signs and sizes of neighboring returns."
    ),
    "60_variance_ratio": (
        "We’ll compare the variation in daily moves with the variation over longer stretches of time."
    ),
    "61_ewma_forecast": (
        "A volatility estimate can react quickly to a new shock by giving recent moves more weight."
    ),
    "62_vol_clustering": (
        "Two forecasts can disagree after a turbulent week. We’ll see how each compares with the next day’s actual move."
    ),
    "63_robust_scale": (
        "One extreme return can change a risk estimate. A measure based on the middle of the sample gives us another perspective."
    ),
    "64_partial_variance": (
        "We’ll separate upward and downward moves to see which contributes more to total price variation."
    ),
    "65_bipower_proxy": (
        "An isolated jump looks different from several large moves in a row. We’ll compare two ways of measuring that difference."
    ),
    "66_hac_precision": (
        "When neighboring returns move together, a long history may tell us less about the average than it first appears."
    ),
    "67_block_bootstrap": (
        "Reusing short stretches of market history lets us explore how much an estimated average might vary."
    ),
    "68_tail_dependence": (
        "A diversifier matters most when the market struggles. We’ll look for funds that also fell on SPY’s weakest days."
    ),
    "69_downside_beta": (
        "A fund can move differently with the market on up days and down days. We’ll measure each relationship separately."
    ),
    "70_hedge_validation": (
        "We’ll design a hedge using earlier data, then see how much it reduced fluctuations in a later period."
    ),
    "71_var_exceptions": (
        "A daily loss estimate becomes easier to judge when we count how often actual losses exceeded it."
    ),
    "72_tail_contributions": (
        "On a portfolio’s worst days, one holding may soften another’s loss. We’ll show each holding’s part in the total."
    ),
    "73_filtered_tail": (
        "A small move in a quiet market can be as unusual as a large move in a turbulent one. We’ll put them on a common scale."
    ),
    "74_breach_clusters": (
        "Several losses beyond a risk limit can happen close together. Their timing adds information beyond the total count."
    ),
    "75_joint_tail_score": (
        "Two forecasts can flag the same bad days yet disagree about the size of losses. We’ll compare both parts together."
    ),
    "76_vix_implied_move": (
        "The VIX describes the size of market moves priced into options. We’ll translate that annual figure to a shorter period."
    ),
    "77_kospi_realized_range": (
        "The daily high and low capture price movement during trading, but they can miss a jump between sessions."
    ),
    "78_vkospi_forward_variance": (
        "We’ll compare the volatility priced into Korean options with the movement that followed in the KOSPI 200."
    ),
    "79_vix_at_seoul_close": (
        "Seoul closes before the US market finishes trading. We’ll use the most recent US close available at that moment."
    ),
    "80_weighted_returns": (
        "Each fund contributes to your return in proportion to the money you put into it at the start of the period."
    ),
    "81_mean_vs_growth": (
        "Average daily return describes a typical day. Compound growth describes what happened to the money invested."
    ),
    "82_covariance_bridge": (
        "Portfolio risk depends on how much each fund moves and how often the funds move together."
    ),
    "83_correlation_worlds": (
        "The same funds can make a steadier portfolio when their price changes do not all line up."
    ),
    "84_weight_drift": (
        "When one holding grows faster than another, the mix of the portfolio changes even without a trade."
    ),
    "85_rebalance_paths": (
        "Two portfolios can start with the same investments and end differently if only one regularly resets its weights."
    ),
    "86_inverse_vol_weights": (
        "Giving more money to steadier funds is one simple way to balance a portfolio."
    ),
    "87_euler_risk": (
        "An equal share of the money does not always mean an equal share of the risk. We’ll measure each fund’s contribution."
    ),
    "88_diversification_ratio": (
        "Combining funds can smooth out some of their individual fluctuations. The diversification ratio measures that effect."
    ),
    "89_covariance_shrinkage": (
        "Relationships estimated from a short history can be noisy. We’ll gently pull those estimates toward a simpler starting point."
    ),
    "90_pca_concentration": (
        "Many funds can move together for the same underlying reason. We’ll look for the strongest shared patterns in their returns."
    ),
    "91_min_variance": (
        "We’ll look for the mix of funds with the smallest estimated fluctuations, without selling any fund short."
    ),
    "92_equal_risk_budget": (
        "Instead of splitting the money equally, we’ll build a portfolio where each fund contributes the same amount of risk."
    ),
    "93_stress_attribution": (
        "We’ll look inside the portfolio on its worst day to see which funds hurt and which helped."
    ),
    "94_two_fund_locus": (
        "Changing the split between two funds traces a range of possible returns and risks."
    ),
    "95_expand_feasible_set": (
        "Adding gold as an option gives us more portfolios to choose from, even if we decide to hold none."
    ),
    "96_efficient_frontier": (
        "When two portfolios have similar risk, the one with higher expected return stands out. The efficient frontier collects the best trade-offs."
    ),
    "97_return_floor": (
        "A minimum return target narrows the available choices. We’ll see how much risk remains among the portfolios that qualify."
    ),
    "98_variance_utility": (
        "Two people can agree on the outlook and still choose different portfolios because they value stability differently."
    ),
    "99_tangency_rate": (
        "We’ll compare the return each portfolio offers above cash for each unit of risk."
    ),
    "100_capital_allocation_line": (
        "Holding some cash changes both the expected return and the size of the swings in a risky fund."
    ),
    "101_two_fund_separation": (
        "Two investors can hold the same risky fund and choose different levels of risk by changing their cash balances."
    ),
    "102_weight_cap": (
        "A limit on the size of each holding can reduce concentration. We’ll see how it changes the available trade-offs."
    ),
    "103_implied_premia": (
        "Starting with a portfolio we already know, we’ll work backward to the returns that would make its weights look attractive."
    ),
    "104_security_market_line": (
        "The risk a fund shares with the market can differ from its total risk. We’ll connect that distinction to expected return."
    ),
    "105_mean_shrinkage": (
        "We’ll bring unusually high and low return estimates closer together and see how the portfolio changes."
    ),
    "106_premium_uncertainty": (
        "Even years of daily prices can leave plenty of uncertainty about the average reward for taking risk."
    ),
    "107_estimation_window": (
        "A portfolio built from recent prices can look different from one built from a longer history."
    ),
    "108_frozen_risk": (
        "We’ll keep the original portfolio weights fixed for comparison and see how later risk compares with the estimate."
    ),
    "109_portfolio_holdout": (
        "We’ll compare a fitted portfolio with a simple equal split on later dates, including the cost of rebalancing."
    ),
    "110_skip_month": (
        "A strong last month can change a momentum ranking. We’ll compare the rankings with and without that month."
    ),
    "111_residual_momentum": (
        "Part of a fund’s recent gain may simply reflect a rising market. We’ll separate that part from the remaining move."
    ),
    "112_prior_zscore": (
        "Today’s return is easier to judge beside the average and usual variation of earlier days."
    ),
    "113_trend_delay": (
        "A signal observed at the close cannot earn a move that has already happened. We’ll follow the timing of entry."
    ),
    "114_breakout_state": (
        "A breakout can start a position that lasts several days. We’ll track when the position begins and ends."
    ),
    "115_path_efficiency": (
        "Two funds can finish at the same price after very different journeys. We’ll compare progress with total distance traveled."
    ),
    "116_rank_ic": (
        "We’ll rank funds using past returns and see how closely that order matches their later performance."
    ),
    "117_state_transitions": (
        "A market can stay quiet or turbulent for several days. We’ll count how often each condition persists."
    ),
    "118_event_study": (
        "We’ll follow prices after unusually bad days while avoiding repeated counts of the same recovery."
    ),
    "119_factor_attribution": (
        "A fund’s return can reflect several markets at once. We’ll separate the parts associated with stocks, bonds and gold."
    ),
    "120_forecast_holdout": (
        "A forecast can fit the past well and still miss later returns. We’ll compare it with a simple starting estimate."
    ),
    "121_rolling_origin": (
        "Moving the forecast date forward lets us see how a rule performs across several periods."
    ),
    "122_purged_labels": (
        "A training example can start before a cutoff and still use a result from after it. We’ll separate those dates."
    ),
    "123_block_placebo": (
        "A few market periods can drive the average result. We’ll explore how strongly the conclusion depends on them."
    ),
    "124_frozen_selection": (
        "We’ll choose one rule using earlier data and keep it unchanged while following later prices."
    ),
    "125_execution_labels": (
        "Buying at the open misses the overnight move. We’ll separate the return available during the session from the full daily return."
    ),
    "126_drift_turnover": (
        "Even an unchanged investment plan can require trades after prices move. We’ll measure the purchases and sales needed to reset it."
    ),
    "127_cost_sensitivity": (
        "Every rebalance has a cost. We’ll follow how those small charges affect the ending balance."
    ),
    "128_capped_vol_target": (
        "Reducing exposure in turbulent markets can help steady a portfolio. A spending limit also matters when markets are quiet."
    ),
    "129_walkforward_audit": (
        "We’ll follow a forecast and a simple alternative through the same trading dates, costs and account rules."
    ),
    "130_trend_tickets": (
        "A trend signal becomes a simulated order at the next opening. We’ll follow the shares, fees and cash through the close."
    ),
    "131_market_neighbors": (
        "Past trading days that resemble today give us a small set of examples to study."
    ),
    "132_ridge_returns": (
        "We’ll use three market signals to forecast tomorrow’s return, then compare the errors with a forecast of zero."
    ),
    "133_direction_calibration": (
        "A forecast of a rise is easier to interpret when we compare its probability with how often prices actually went up."
    ),
    "134_forest_move_size": (
        "We can estimate how far a price might move without deciding whether it will rise or fall."
    ),
    "135_frozen_market_states": (
        "We’ll group similar trading days together and see where later days fit without changing the groups."
    ),
    "136_walkforward_probabilities": (
        "A probability forecast earns its keep only if it improves on a simpler estimate. We’ll compare their errors over time."
    ),
    "137_forecast_target_audit": (
        "Two models can use the same information but predict different parts of the trading day. We’ll compare them under the same trading rules."
    ),
    "138_ridge_cost_hurdle": (
        "A small predicted gain can disappear into fees. We’ll compare the forecast with the cost of buying and selling."
    ),
    "139_sparse_entry": (
        "A forecasting model can set some inputs aside. We’ll see how the remaining signals affect a simulated order."
    ),
    "140_robust_entry": (
        "A few extreme trading days can pull a forecast off course. This model reduces their influence without discarding them."
    ),
    "141_tree_leaf": (
        "A decision tree groups similar days using simple rules. Each group has its own average return."
    ),
    "142_neighbor_vote": (
        "We’ll look at similar trading days and give the closest matches a stronger vote."
    ),
    "143_random_splits": (
        "Several different decision trees can contribute to a single forecast. We’ll follow their average into an entry decision."
    ),
    "144_boosted_residuals": (
        "A sequence of small trees can learn from earlier forecast errors. Each tree makes a partial correction."
    ),
    "145_consensus_entry": (
        "Two forecasts must agree before this rule buys. A weak forecast from either model can keep the account in cash."
    ),
    "146_logistic_budget": (
        "A probability can guide the size of a position as well as the choice to enter."
    ),
    "147_bayes_evidence": (
        "We’ll start with the usual odds of a successful session and update them using market signals."
    ),
    "148_covariance_boundary": (
        "Some signals carry much the same information. We’ll account for how they move together when classifying trading days."
    ),
    "149_calibrated_margin": (
        "A model’s confidence score is not automatically a probability. Earlier outcomes help put the score on a familiar scale."
    ),
    "150_payoff_asymmetry": (
        "An investment can win more often than it loses and still lose money overall. The size of each outcome matters."
    ),
    "151_quantile_sizing": (
        "A forecast of a bad trading day can help set the amount of money exposed to that risk."
    ),
    "152_residual_buffer": (
        "Past forecast errors can help us leave room for disappointment when sizing a position."
    ),
    "153_neighbor_tail": (
        "Among similar past sessions, the worst outcomes give us a different view of risk than the average day."
    ),
    "154_novelty_veto": (
        "A model can pause when today looks very different from the days it learned from."
    ),
    "155_state_policy": (
        "We’ll group trading days by market conditions and compare the returns seen in each group."
    ),
    "156_component_forecast": (
        "Several related signals can be summarized by a few shared patterns. We’ll use those patterns to forecast a return."
    ),
    "157_rolling_refresh": (
        "A model can learn from new observations only after their outcomes become known. We’ll follow each update in time."
    ),
    "158_validation_gate": (
        "We’ll choose a trading threshold on a separate period before using it on the final set of dates."
    ),
    "159_decay_weighted": (
        "Recent trading days can receive more weight without throwing away older observations."
    ),
    "160_two_model_budget": (
        "One forecast helps decide whether to buy. A second estimates how large a position fits the risk budget."
    ),
    "161_execution_stress": (
        "We’ll keep the trading decisions fixed and increase the fees to see how sensitive the result is to costs."
    ),
    "162_mean_reversion_zscore": (
        "A price can be unusually low compared with its own recent history. This rule looks for a possible rebound."
    ),
    "163_rsi2_reversal": (
        "The last two price changes give a quick picture of whether recent gains or losses dominated."
    ),
    "164_three_down_closes": (
        "Three small declines in a row can trigger a rule that a single large drop would not."
    ),
    "165_lower_band_reentry": (
        "Instead of buying as soon as a price falls, this rule waits for it to move back inside its usual range."
    ),
    "166_weak_range_close": (
        "A close near the day’s low tells us where trading finished within the range, even before we compare it with yesterday."
    ),
    "167_gap_recovery": (
        "A share can open sharply lower and recover some ground by the close. We’ll separate the drop from the recovery."
    ),
    "168_volume_weighted_anchor": (
        "A closing price on a busy day carries more weight in this measure of recent trading levels."
    ),
    "169_failed_breakdown": (
        "A price can fall below a recent low during the day and recover before the close."
    ),
    "170_uptrend_pullback": (
        "A brief decline can happen within a longer rise. We’ll look at both time scales together."
    ),
    "171_volume_flush": (
        "Some declines happen on unusually heavy trading volume. We’ll compare today’s activity with the recent norm."
    ),
    "172_channel_breakout": (
        "A close above the previous trading range marks a breakout. We’ll use only earlier highs to set the boundary."
    ),
    "173_ema_cross_event": (
        "A fast average reacts to prices sooner than a slow one. The moment they cross is different from the days that follow."
    ),
    "174_narrow_range_release": (
        "A quiet day can set the boundary for the next day’s breakout. We’ll follow the two sessions in order."
    ),
    "175_dual_horizon_momentum": (
        "A fund can be rising over several months but falling over the last few weeks. This rule looks for agreement."
    ),
    "176_regime_switch": (
        "A long-term trend helps this rule choose between buying strength and looking for a rebound."
    ),
    "177_option_chain": (
        "An option chain lists contracts at different prices and expiry dates. We’ll start with calls near the current share price."
    ),
    "178_option_spreads": (
        "The gap between a buyer’s bid and a seller’s asking price is easier to compare as a percentage of the option price."
    ),
    "179_option_activity": (
        "Daily trading volume counts trades in contracts, while open interest counts contracts still outstanding."
    ),
    "180_paired_iv": (
        "A call and a put with the same strike and expiry give us two estimates of expected price movement to compare."
    ),
    "181_iv_term_structure": (
        "Options that expire next week and next month can reflect different expectations about market movement."
    ),
    "182_chain_iv_vs_rv": (
        "Options reflect expectations about future price swings. Past prices show how much the fund has already moved."
    ),
    "183_long_straddle": (
        "Buying a call and a put together can benefit from a large move in either direction. Both premiums count toward the cost."
    ),
    "184_credit_iron_condor": (
        "An iron condor earns a premium up front and faces losses if the price moves too far in either direction."
    ),
    "185_protective_collar": (
        "A protective put can limit losses on shares you own. Selling a call helps pay for that protection but caps the upside."
    ),
    "186_yield_changes": (
        "A small change in a bond yield is easier to read in basis points. One basis point is one hundredth of a percentage point."
    ),
    "187_curve_slope": (
        "Comparing short and long yields shows whether lending for longer offers a higher quoted rate."
    ),
    "188_curve_belly": (
        "We’ll draw a line between two bond yields and see where a yield in the middle sits relative to it."
    ),
    "189_curve_twist": (
        "The gap between short and long yields can widen even when both fall. We’ll follow each end separately."
    ),
    "190_parallel_residual": (
        "Interest rates rarely move by exactly the same amount. We’ll separate the common move from the differences."
    ),
    "191_discount_dollar": (
        "A payment due years from now is worth less today when interest rates are positive."
    ),
    "192_coupon_par": (
        "A bond with smaller interest payments can still offer the market yield if its purchase price is low enough."
    ),
    "193_duration_dv01": (
        "A small rate change can move a bond’s value. We’ll estimate the dollar effect of a one-basis-point rise."
    ),
    "194_convexity_error": (
        "A straight line can approximate a bond’s price near today’s yield. Bigger rate changes reveal the curve underneath."
    ),
    "195_bond_carry": (
        "A bond can lose some value as it approaches maturity and still earn a positive return from interest."
    ),
    "196_liability_strip": (
        "Each future payment has its own due date. We’ll value the payments separately before adding them together."
    ),
    "197_funded_status": (
        "A fund can look better prepared to meet its promises even when its investments have not grown."
    ),
    "198_surplus_dv01": (
        "Assets and obligations can have the same value today but respond differently to a change in interest rates."
    ),
    "199_barbell_match": (
        "Combining short and long bonds can help match both the value and the interest-rate sensitivity of a future payment."
    ),
    "200_key_rate_twist": (
        "A hedge that works when all rates move together can struggle when only one part of the yield curve changes."
    ),
    "201_active_return": (
        "A manager can beat a benchmark while losing money. We’ll keep the account return and the relative result separate."
    ),
    "202_market_capture": (
        "We’ll compare how the portfolio participated in the benchmark’s gains and its losses."
    ),
    "203_active_payoff": (
        "A manager can win most months yet lose ground overall if a few misses are large enough."
    ),
    "204_tracking_variance": (
        "One investment can offset another’s differences from the benchmark. We’ll measure each holding’s part in that risk."
    ),
    "205_active_wealth": (
        "Daily differences in performance build into a dollar gap as the manager’s account and benchmark grow."
    ),
    "206_allocation_effect": (
        "Changing the split between stocks and bonds can change performance even when the investments themselves stay the same."
    ),
    "207_selection_effect": (
        "Keeping the stock and bond weights fixed helps us see the effect of choosing different funds."
    ),
    "208_interaction_effect": (
        "Putting more money into a fund that outperforms can amplify the benefit of choosing it."
    ),
    "209_attribution_bridge": (
        "Different reporting methods can split the credit differently while still explaining the same total return."
    ),
    "210_linked_attribution": (
        "An early gain can grow or shrink before the reporting date. We’ll follow its contribution to the ending balance."
    ),
    "211_draw_timing": (
        "Money withdrawn at the beginning of a period misses that period’s gain or loss."
    ),
    "212_sequence_risk": (
        "When money is being withdrawn, the order of good and bad returns can change how much remains."
    ),
    "213_variable_spending": (
        "Spending a percentage of the account lets payments adjust to the market, but the income can become less predictable."
    ),
    "214_cash_runway": (
        "A cash reserve can cover scheduled payments without selling investments. We’ll see how long it lasts."
    ),
    "215_spending_guardrail": (
        "A spending rule can reduce the next payment when the balance falls below a set level."
    ),
    "216_reserve_first": (
        "Setting aside near-term payments leaves a smaller amount available for long-term growth."
    ),
    "217_funding_hurdle": (
        "A future payment and a starting balance give us the growth rate needed to reach the goal."
    ),
    "218_surplus_bridge": (
        "A fund’s cushion changes when its investments move or when the cost of its promises changes."
    ),
    "219_funding_buffer": (
        "A funding buffer leaves room for setbacks. We’ll calculate the contribution needed to restore it."
    ),
    "220_committee_stress": (
        "Falling stock prices and more expensive future obligations can squeeze a fund from both sides at once."
    ),
    "221_ticker_news": (
        "A news item contains more than a headline. We’ll look at its publisher, company tags and publication time."
    ),
    "222_search_sentiment": (
        "A positive word in a headline may describe a different company. We’ll see when a simple scoring rule can safely stay silent."
    ),
    "223_news_snapshot": (
        "Repeated headlines can give one story too much weight. We’ll count distinct stories before summarizing their tone."
    ),
}
