"""Financial meaning for both editions. Each entry contains a question,
a concrete example and guidance for interpreting the calculation.
All illustrative amounts are hypothetical.
"""

FINANCIAL_MEANING = {
    "01_first_bars": (
        "Can a volatile day leave you exactly even?",
        "Imagine a share that opens and closes at $50. Someone who held it all day broke even "
        "before costs, even if it traded as low as $47 and as high as $52.",
        "The $5 range measures the distance between those extremes. Which price came first? "
        "The daily bar leaves that question open.",
    ),
    "02_prices_and_dividends": (
        "Where did the dividend go?",
        "Suppose a fund closes at $100 and goes ex-dividend the next day. A $99 close and a "
        "$1 dividend leave the holder with $100 of value before tax.",
        "Compare the cash and price changes with the adjusted return. Adding the dividend "
        "again to an already adjusted return would count the same income twice.",
    ),
    "03_batch_returns": (
        "How many returns depend on Tuesday’s price?",
        "Monday to Tuesday needs Tuesday’s close as the ending price. Tuesday to Wednesday "
        "needs it as the starting price.",
        "If one fund lacks that quote, both daily returns for that fund are unknown. The "
        "other fund may still have two perfectly usable returns.",
    ),
    "04_weekly_bars": (
        "What does a weekly bar keep?",
        "A fund can reach its weekly high on Tuesday and give back the entire gain by Friday. "
        "A chart of Friday closes alone would miss the rally.",
        "Read the first open and last close alongside the week’s extremes. The session count "
        "tells you how many dated rows went into the summary.",
    ),
    "05_split_events": (
        "Did the split change your wealth?",
        "In a ten-for-one split, one $500 share becomes ten $50 shares if nothing else moves. "
        "You still own $500 of stock.",
        "Check whether the provider has already put earlier prices on the new share basis. "
        "Adjusting those prices again would manufacture a return.",
    ),
    "06_cash_distributions": (
        "When can you spend a distribution?",
        "A fund may go ex-dividend in March and pay in April. A holder entitled to the "
        "distribution can record it in one quarter and receive cash in the next.",
        "Use the quarterly total to track distributions per share. A cash budget also needs "
        "the payment dates and the number of eligible shares.",
    ),
    "07_common_base": (
        "Which fund made the same dollar grow more?",
        "Two funds can trade at $40 and $400 on the same morning. A 5% gain turns $100 "
        "invested in either fund into $105.",
        "Start both lines at 100 on the first shared usable date. At 112 the investment has "
        "gained 12% since that date, regardless of the fund’s share price.",
    ),
    "08_overnight_session": (
        "Who earned the opening gap?",
        "A share closes at $100, opens at $110 and finishes at $105. The overnight holder who "
        "stays through the close gains 5%. The opening buyer loses about 4.55%.",
        "The daytime loss starts from $110. Multiply the two growth factors to put both moves "
        "on the same starting balance.",
    ),
    "09_exchange_sessions": (
        "Was trading slow or was the session short?",
        "Three million shares in three hours and six million in six hours imply the same "
        "average pace of trading.",
        "Read the regular hours in exchange time before comparing daily volume. A shortened "
        "session gives traders less time to transact.",
    ),
    "10_symbol_search": (
        "Which security would you actually own?",
        "A search for one business can return its ordinary shares, another share class and a "
        "receipt traded abroad. Each may represent a different claim.",
        "Use the candidate flag to narrow the list. Confirm the exchange and security type "
        "before you attach a price history to a name.",
    ),
    "11_korean_listings": (
        "What gets lost when a ticker becomes a number?",
        "A spreadsheet may turn 005930 into 5930. That small change removes part of the "
        "listing identifier before the first price comparison.",
        "Keep the code and exchange suffix together as text. Read the close in won per share "
        "and check the share class before comparing listings.",
    ),
    "12_fx_translation": (
        "Can a flat won price hide a dollar loss?",
        "Suppose a share stays at ₩120,000. At ₩1,200 per dollar it is worth $100. At ₩1,500 "
        "per dollar it is worth $80.",
        "Divide the local price by the number of won each dollar buys. The translated value "
        "depends on both quotes and when each was observed.",
    ),
    "13_intraday_vwap": (
        "Which price represents most of the trading?",
        "Imagine equal stretches of time near $10 and $20. If three quarters of the shares "
        "trade near $20, the volume-weighted average is about $17.50.",
        "The lab estimates a representative price for each bar. Trades within a bar can "
        "cluster near either extreme, so the estimate can differ from a trade-by-trade "
        "average.",
    ),
    "14_calendar_alignment": (
        "Could you have seen both closes at once?",
        "Seoul can finish trading on Monday before New York opens for Monday. A table can "
        "still place both closing prices on the same line.",
        "Use the coverage column to find shared dates. For a decision at the Seoul close, "
        "also check which US observation was already available.",
    ),
    "15_bar_audit": (
        "Which prices deserve a second look?",
        "A bad close can invent a crash today and a rebound tomorrow. A missing volume figure "
        "raises a different problem for a strategy that tracks trading activity.",
        "Read the reason beside each flagged row. Check both return intervals that touch a "
        "suspect close before you interpret either move.",
    ),
    "16_lagged_volume": (
        "How unusual was today’s volume?",
        "Suppose the previous five sessions traded 1, 2, 2, 3 and 12 million shares. "
        "The middle value is 2 million. At 6 million shares today, volume is three times "
        "that median.",
        "The unusually busy day lifts the mean to 4 million. Using that mean would give "
        "a very different reading of just 1.5 times normal volume.",
    ),
    "17_watchlist": (
        "How fresh is the last quote?",
        "A Friday report might show a stock last priced on Wednesday. Treating that price as "
        "Friday’s would hide two days of uncertainty.",
        "Compare each symbol’s last observation with the latest date in the table. Then check "
        "the date on the report itself. Every symbol can be equally stale.",
    ),
    "18_research_scorecard": (
        "Can two funds tie and still take different risks?",
        "One fund can track SPY closely while another lags for months and catches up on the "
        "last day. Both may finish level with SPY.",
        "Excess return tells you the finishing gap in percentage points. Tracking error "
        "measures how much the daily differences varied along the way.",
    ),
    "19_valuations": (
        "Why can a stock have two P/E ratios?",
        "At $60 a share, $3 of past earnings gives a trailing multiple of 20. A forecast of "
        "$4 gives a forward multiple of 15 at the very same price.",
        "The smaller multiple depends on earnings that have yet to arrive. Check the earnings "
        "period and accounting basis before interpreting the gap.",
    ),
    "20_regional_sector": (
        "What does a large sector weight mean?",
        "A company can dominate a regional technology list while representing only a small "
        "part of global technology stocks.",
        "Read each weight against the provider’s UK technology list. Estimating a company’s "
        "share of industry sales would require revenue data.",
    ),
    "21_dividend_screen": (
        "What did the dividend screen select?",
        "A high yield can appear when a share price falls, even if the company pays exactly "
        "the same dividend. A screen can surface that company alongside growing payers.",
        "Treat the returned symbols as candidates. Check the cash paid per share and the "
        "price behind each yield before comparing income.",
    ),
    "22_eps_basis": (
        "Are analysts measuring the same profit?",
        "Two forecasts for the same quarter can differ because one excludes a charge that the "
        "other includes. Both can reflect the same view of sales.",
        "Subtract GAAP earnings per share from normalized earnings per share. A positive gap "
        "tells you how much higher the adjusted estimate is on that basis.",
    ),
    "23_watchlist_events": (
        "How certain is the next event date?",
        "A company expected to report between Tuesday and Thursday leaves three possible "
        "release days. A calendar may store that whole window in a single field.",
        "The count measures how many date fields the provider populated. Open each field to "
        "distinguish a range from a confirmed event.",
    ),
    "24_revenue_growth": (
        "Which year supplies the growth rate’s denominator?",
        "An extra $10 billion in sales means 10% growth from $100 billion and only 5% from "
        "$200 billion.",
        "Find the previous fiscal year’s sales before dividing. Check the two period ends so "
        "that a gap in reporting cannot pass for one year of growth.",
    ),
    "25_profit_margins": (
        "Where does each dollar of sales go?",
        "At a gross margin of 60%, a company retains 60 cents after direct costs. An "
        "operating margin of 35% leaves 35 cents after operating expenses.",
        "The 25 percentage point gap represents 25 cents per sales dollar. For changes in "
        "total profit, also ask how many sales dollars the business earned.",
    ),
    "26_liquidity": (
        "Can working capital rise while liquidity ratios fall?",
        "With $100 of current assets and $50 of current liabilities, working capital is $50 "
        "and the current ratio is 2. At $180 and $120, the surplus rises to $60 while the "
        "ratio falls to 1.5.",
        "The surplus measures dollars left over. The ratio measures assets available per "
        "dollar due. Payment dates determine when the company needs cash.",
    ),
    "27_free_cash_flow": (
        "Have you subtracted investment spending twice?",
        "A company generates $80 of operating cash and spends $30 on equipment. If the "
        "statement records that outflow as −$30, adding the signed amount leaves $50.",
        "Compare that calculation with reported free cash flow. If the figures disagree, "
        "inspect the sign and the kinds of spending included in each definition.",
    ),
    "28_share_dilution": (
        "How much does a larger share count reduce EPS?",
        "Spread $110 of earnings over 100 shares and each gets $1.10. Spread the same "
        "earnings over 110 shares and each gets $1.00.",
        "The share count rose 10% while earnings per share fell about 9.1%. The lab isolates "
        "that denominator effect using weighted-average shares.",
    ),
    "29_cash_conversion": (
        "How much profit arrived as cash?",
        "A company can book a sale today and collect next quarter. Profit rises now while the "
        "unpaid invoice sits in receivables.",
        "With positive net income, a ratio of 0.80 means 80 cents of operating cash per "
        "dollar of earnings. Check the dollar gap too, especially when earnings are close to "
        "zero.",
    ),
    "30_sales_estimates": (
        "How much disagreement sits behind the average?",
        "Two groups of analysts can both expect $100 million of sales on average. One group "
        "might span $99–101 million and the other $80–120 million.",
        "Divide each range by its average to get 2% and 40%. Check how many analysts "
        "contributed before interpreting a narrow range as agreement.",
    ),
    "31_eps_vintages": (
        "Did the forecast change or did the quarter change?",
        "A forecast of $2.10 today versus $2.00 a month ago implies a ten-cent increase only "
        "if both refer to the same fiscal period and earnings definition.",
        "Follow one horizon across snapshots. The change is in dollars per share, which stays "
        "meaningful even if the earlier estimate was zero.",
    ),
    "32_revision_breadth": (
        "How much support is behind a positive reading?",
        "One upward revision and no cuts gives the same net breadth as twenty increases and "
        "no cuts. The second reading rests on much more activity.",
        "Read the counts alongside the percentage. With no revisions at all, there is no "
        "direction to measure.",
    ),
    "33_earnings_surprises": (
        "Can a loss beat expectations?",
        "Suppose analysts expected a loss of 50 cents per share and the company lost 40 "
        "cents. The result beat the estimate by 10 cents, or 20% of the expected loss.",
        "Use the absolute size of the estimate in the denominator. To reconstruct a decision, "
        "you also need evidence that investors could see that estimate before the release.",
    ),
    "34_rating_mix": (
        "Did anyone actually upgrade the stock?",
        "Four buys among ten recommendations give a 40% buy share. If two neutral analysts "
        "stop reporting, the share rises to 50% with the same four buys.",
        "Compare the count of buys and strong buys with total coverage at each date. A change "
        "in the mix can explain the entire increase.",
    ),
    "35_target_range": (
        "Did the target move or did the price catch up?",
        "A $120 target stands 20% above a $100 quote. If the stock rises to $110, the "
        "remaining distance falls to about 9.1% even though the target never changed.",
        "Compare all targets with the same quote. The distances describe possible price "
        "changes and give no probability of reaching any target.",
    ),
    "36_asset_mix": (
        "Where is the rest of the fund?",
        "Suppose the reported categories add to 99.6%. The difference could come from "
        "rounding or an omitted category. Assigning it all to cash would create a holding "
        "without evidence.",
        "Keep the weights as reported. Translate each percentage into dollars per $100 "
        "invested and flag any amount you still cannot explain.",
    ),
    "37_holdings_concentration": (
        "How much do the largest holdings matter?",
        "If three companies account for 30% of a fund and each falls 10%, they subtract 3 "
        "percentage points from its return, assuming fixed starting weights and no other "
        "moves.",
        "Read the cumulative weight at the third position. Its denominator is the entire "
        "fund, even when the disclosure lists only a handful of names.",
    ),
    "38_sector_tilts": (
        "What exposure changes when you switch funds?",
        "Suppose a sector makes up 30% of QQQ and 20% of SPY. Moving $1,000 from SPY to QQQ "
        "adds $100 of exposure to that sector.",
        "The tilt is 10 percentage points. Whether the switch helps performance depends on "
        "subsequent returns and the stocks each fund owns.",
    ),
    "39_industry_peers": (
        "What does a score of one mean?",
        "If the largest disclosed company has a 12% weight and a peer has 6%, their relative "
        "scores are 1 and 0.5.",
        "The score compares each weight with the leader in this list. To measure industry "
        "market share, you would need a separate measure such as sales.",
    ),
    "40_fund_overlap": (
        "How much exposure do both funds share?",
        "If a company weighs 8% in one fund and 5% in another, five cents of each invested "
        "dollar can be matched across the two portfolios.",
        "Add the smaller weight for each shared name. This gives the overlap you can "
        "document. Partial disclosures leave room for more.",
    ),
    "41_peer_valuation": (
        "Why can a stock’s premium change while its price stands still?",
        "Suppose a stock trades at 30 times forecast earnings and its peers at 25 times. That "
        "puts the stock at a 20% premium. If the peer multiple rises to 30, the premium "
        "disappears.",
        "Check both the company and its comparison group before attributing a change in "
        "relative valuation to the company.",
    ),
    "42_price_scenarios": (
        "What earnings would justify today’s price?",
        "At $120 a share and an assumed multiple of 20, the company needs $6 of earnings per "
        "share to support the price. At 15 times earnings it needs $8.",
        "Read across the scenarios to see how much stronger earnings must be if investors "
        "become willing to pay less per dollar of profit.",
    ),
    "43_payout_funding": (
        "Which payout used up the cash?",
        "Imagine $100 of free cash flow, $60 of dividends and $50 of buybacks. Dividends "
        "leave $40 available. Repurchases then put the company $10 short.",
        "Check the balance after each payout. The final shortfall tells you how much "
        "financing or existing cash the combined payments required.",
    ),
    "44_earnings_reaction": (
        "Did the stock beat the market after earnings?",
        "A stock can open 2% higher after a positive surprise while QQQ opens 3% higher. "
        "Shareholders gained overnight, yet the stock lagged by one percentage point.",
        "Match the release to the first opening price that could reflect it. The relative "
        "move can also reflect guidance or other news released that night.",
    ),
    "45_paper_trade_ticket": (
        "What if the stock opens below the stop?",
        "A plan to sell 100 shares at $48 after buying at $50 budgets a $200 loss before "
        "fees. An exit at $45 turns that into $500.",
        "Compare the two exits at the same position size. The cash budget limits what you can "
        "buy. The actual sale price determines the loss.",
    ),
    "46_realized_volatility": (
        "Why do two volatility estimates disagree?",
        "A large move twelve sessions ago still affects a twenty-session estimate. It has "
        "already dropped out of the ten-session estimate.",
        "Compare the two windows on the same date. A change in volatility can come from an "
        "old return leaving the calculation as well as a new one arriving.",
    ),
    "47_drawdown": (
        "How far are you from the previous peak?",
        "A fund that falls from $100 to $80 has a 20% drawdown. From $80 it needs a 25% gain "
        "to recover.",
        "Follow the highest value reached so far. Each drawdown uses that peak as its "
        "reference, so a positive day can still end well below the peak.",
    ),
    "48_true_range": (
        "What did the overnight holder experience?",
        "A stock closes at $50 and trades between $44 and $45 the next day. The session spans "
        "just $1, yet a shareholder saw a price $6 below the previous close.",
        "True range includes the previous close when measuring the full span. That makes the "
        "opening gap visible even on a quiet trading day.",
    ),
    "49_return_correlation": (
        "Do the funds tend to move together?",
        "Stocks and bonds can both finish the year higher while often moving in opposite "
        "directions from day to day.",
        "Read the correlation of paired daily returns. Check how many pairs support it before "
        "comparing two estimates based on different histories.",
    ),
    "50_benchmark_beta": (
        "What would a beta of 1.2 tell you?",
        "In a fitted relationship with beta 1.2, a one percentage point increase in SPY’s "
        "return corresponds to a 1.2 percentage point increase in QQQ’s fitted return.",
        "The slope describes an average relationship over these dates. The actual QQQ return "
        "on any one day can lie far from the fitted line.",
    ),
    "51_log_compounding": (
        "Which returns can you add across days?",
        "A gain of 25% takes $80 to $100. A loss of 20% brings it back to $80. Adding the "
        "percentages would suggest a gain of 5%.",
        "Multiply the daily growth factors to recover the ending balance. Log returns turn "
        "that multiplication into addition, so their sum here is zero.",
    ),
    "52_growth_drag": (
        "What steady rate would leave you equally wealthy?",
        "A smooth path and a bumpy path can have the same average daily return. A loss on a "
        "larger balance can erase more dollars than an earlier gain earned.",
        "Compare the daily arithmetic average with the constant daily rate that reproduces "
        "final wealth. One basis point of difference is 0.01 percentage points.",
    ),
    "53_payoff_expectancy": (
        "Can you win most days and still lose money?",
        "Nine daily gains of 1% and one loss of 12% produce an average daily return of −0.3%. "
        "The losing day outweighs all nine wins.",
        "Multiply each group’s average return by its frequency. Add the signed contributions "
        "to recover the daily mean, then compound to measure wealth.",
    ),
    "54_downside_deviation": (
        "Which moves count as downside risk?",
        "An investor with a zero return target treats a 3% gain as no shortfall and a 3% loss "
        "as a three-point shortfall.",
        "Square the shortfalls, average across all sessions and take the square root. Days "
        "above the target enter with zero shortfall, so the measure reflects how often losses "
        "occur.",
    ),
    "55_tail_losses": (
        "How bad were the losses beyond the cutoff?",
        "Value at risk marks the threshold for unusually large losses. Expected shortfall "
        "measures the average loss in the worst fraction of outcomes.",
        "In 30 equally weighted days, 5% represents one and a half days of weight. Giving "
        "every observation tied at the cutoff full weight can change the average.",
    ),
    "56_multiday_loss": (
        "Can several ordinary losses make an exceptional week?",
        "Five consecutive 2% losses turn $100 into about $90.39. No individual day reveals "
        "the full decline.",
        "Read the start and end of the worst five-session window. Two neighboring windows can "
        "share four returns, so several bad rows may describe one selloff.",
    ),
    "57_underwater_duration": (
        "How long was your money below its peak?",
        "A 10% fall followed by a quick recovery can be easier to live through than a 5% "
        "decline that lasts a year.",
        "Compare the current spell with completed recoveries. If the sample ends below the "
        "peak, you know how long the wait has lasted so far.",
    ),
    "58_ulcer_index": (
        "Did the fund spend much time near its low?",
        "Imagine two funds that both fall 15%. One rebounds immediately. The other stays near "
        "the bottom for months.",
        "The Ulcer Index squares each drawdown before averaging and taking the square root. "
        "Deep losses weigh heavily, and every extra day below the peak contributes again.",
    ),
    "59_serial_dependence": (
        "Does a big move predict direction or size?",
        "A sharp fall followed by a sharp rally reverses direction while keeping the size of "
        "the moves large.",
        "Compare the correlations of signed and absolute returns at the same lag. Large moves "
        "can cluster even when yesterday’s sign tells you little about today’s.",
    ),
    "60_variance_ratio": (
        "How quickly does risk build over time?",
        "If daily log returns have stable variance and zero correlation across days, five "
        "days of returns have five times the daily variance.",
        "The variance ratio compares measured variation with that benchmark. A value above "
        "one means more variation over the longer horizon than proportional scaling suggests.",
    ),
    "61_ewma_forecast": (
        "When should a shock enter the forecast?",
        "A large move on Tuesday can change Wednesday’s risk estimate. Letting it change "
        "Tuesday’s opening forecast would give the model advance knowledge.",
        "Follow the first forecast after the shock. The model that puts more weight on recent "
        "squared moves reacts faster and forgets the shock sooner.",
    ),
    "62_vol_clustering": (
        "Did a faster response improve the forecast?",
        "A model can react sharply to yesterday’s selloff just as the market calms down. "
        "Speed alone tells you little about tomorrow’s accuracy.",
        "Compare the two losses on each shared date. A negative average difference favors the "
        "exponentially weighted forecast. Check whether the uncertainty interval also "
        "includes zero.",
    ),
    "63_robust_scale": (
        "How much influence does one extreme day have?",
        "One crash can raise the standard deviation substantially while leaving the middle of "
        "the return distribution almost unchanged.",
        "Compare ordinary volatility with the estimate based on the median absolute "
        "deviation. A large gap invites a closer look at extreme days before deciding which "
        "risk you want to measure.",
    ),
    "64_partial_variance": (
        "Did most of the variation come from losses?",
        "A 4% loss contributes as much squared movement as four separate 2% gains. Counting "
        "up and down days would give a very different impression.",
        "Compare the fraction of down days with their share of squared returns. The "
        "difference tells you whether size amplified or muted their influence.",
    ),
    "65_bipower_proxy": (
        "Was the largest move isolated?",
        "A single large return surrounded by quiet days looks different from a sequence of "
        "large returns. The sum of squared returns misses that ordering.",
        "The bipower calculation pairs neighboring absolute moves. A positive gap flags "
        "variation those pairs leave unexplained. Daily data alone cannot identify its cause.",
    ),
    "66_hac_precision": (
        "How precise is the estimated daily mean?",
        "When adjacent returns tend to move together, a hundred observations may contain less "
        "information about the mean than a hundred independent draws.",
        "Compare standard errors as you allow more lags. The mean stays fixed. Positive or "
        "negative dependence can change the uncertainty around it in either direction.",
    ),
    "67_block_bootstrap": (
        "Why resample runs of days together?",
        "Drawing days one at a time can scatter a turbulent week across an artificial year. "
        "Drawing consecutive blocks preserves some of that local dependence.",
        "Compare the intervals for the mean across block lengths. Longer blocks preserve more "
        "neighbors but leave fewer distinct stretches of history to work with.",
    ),
    "68_tail_dependence": (
        "What happened elsewhere on SPY’s worst days?",
        "Suppose another fund falls into its own lower tail on three of ten SPY tail days. "
        "That makes the conditional frequency 30%.",
        "Compare 30% with the fund’s usual tail frequency. Count how many SPY tail days "
        "support the estimate, since one extra shared loss can move it sharply.",
    ),
    "69_downside_beta": (
        "Does market sensitivity change on down days?",
        "A single slope can conceal a fund that follows modest rallies but falls sharply when "
        "the market sells off.",
        "Fit the relationship separately on rising and falling SPY days. Check how widely SPY "
        "moved in each group, since a narrow range makes a slope harder to estimate.",
    ),
    "70_hedge_validation": (
        "Did the hedge keep working?",
        "A hedge sized during a calm period can leave a large exposure when the relationship "
        "between the two funds changes.",
        "Freeze the hedge ratio and measure the remaining volatility on later dates. If the "
        "fraction of variance removed is negative, adding the hedge increased variation.",
    ),
    "71_var_exceptions": (
        "How often did losses exceed the forecast?",
        "A 95% loss threshold aims to leave about one day in twenty beyond it under a "
        "continuous, well-calibrated model. Short samples can look quite different.",
        "Match each loss with the forecast available beforehand. Divide breaches by days with "
        "a forecast and an outcome, then inspect whether breaches arrived in runs.",
    ),
    "72_tail_contributions": (
        "Did bonds cushion the portfolio’s worst days?",
        "On a day when stocks lose 5% and bonds gain 1%, a 60/40 portfolio loses 2.6%. The "
        "bond position offsets 0.4 percentage points of the stock loss.",
        "Select the portfolio’s worst days first. Average each holding’s weighted loss on "
        "those same dates. A negative contribution means the holding softened the loss.",
    ),
    "73_filtered_tail": (
        "How severe would an old shock be today?",
        "Suppose a 2% loss occurred when forecast daily volatility was 1%. The loss was twice "
        "that day’s risk estimate. At 1.5% volatility, a shock of the same relative size "
        "would cost 3%.",
        "The filtered method rescales past surprises this way. Compare its tail estimate with "
        "one that reuses the original losses unchanged.",
    ),
    "74_breach_clusters": (
        "Did one breach tend to follow another?",
        "Four losses beyond the limit can arrive in four separate months or in one trading "
        "week. The total count treats those histories alike.",
        "Compare the next-day breach rate after a breach with the rate after a quiet day. A "
        "blank rate means there were no eligible starting days for that comparison.",
    ),
    "75_joint_tail_score": (
        "How do you compare forecasts that predict the same breaches?",
        "Two models can agree on the loss threshold but forecast average tail losses of 3% "
        "and 6%. Counting breaches gives them the same result.",
        "The joint score evaluates both forecasts together. Lower is better. Subtract the raw "
        "model’s score from the filtered model’s score on each date before averaging.",
    ),
    "76_vix_implied_move": (
        "How big a move does a VIX of 20 imply?",
        "VIX quotes a 30-day volatility estimate at an annual rate. Scaling 20% by the square "
        "root of 30 over 365 gives a move of about 5.7% over the month.",
        "Multiply that scale by the S&P 500 level to express it in index points. The "
        "calculation leaves the direction open, and larger moves remain possible.",
    ),
    "77_kospi_realized_range": (
        "Can a quiet session still leave you with a loss?",
        "Imagine the index closes at 100, opens at 95 and stays there all day. The day’s high "
        "and low coincide, yet an overnight holder lost 5%.",
        "Compare the close-based and range-based estimates for the same KOSPI window. "
        "Overnight moves can help explain a gap, though the two methods also weight intraday "
        "information differently.",
    ),
    "78_vkospi_forward_variance": (
        "How much movement did Korean options price in?",
        "Freeze the VKOSPI quote before watching the next 30 calendar days. The KOSPI 200 can "
        "end near its starting level after a series of large daily moves.",
        "Compare annualized variances in squared percentage points. A positive gap means the "
        "initial implied variance exceeded the subsequent estimate from closing prices.",
    ),
    "79_vix_at_seoul_close": (
        "Which US close was available in Seoul?",
        "A Monday afternoon report in Seoul cannot use Monday’s closing VIX from New York. A "
        "US holiday can push the latest available observation even further back.",
        "Read the US date and the age of the quote beside the gap. Part of the difference may "
        "reflect news that arrived between the two closes.",
    ),
    "80_weighted_returns": (
        "Which holding moved the account most?",
        "A 4% gain on a $10 holding adds 40 cents. A 1% gain on a $90 holding adds 90 cents. "
        "The smaller percentage move has the larger effect.",
        "Multiply each starting weight by its return. Add the contributions in percentage "
        "points to get the return on the whole account.",
    ),
    "81_mean_vs_growth": (
        "Which average describes the investor’s experience?",
        "An investor planning for one period wants an estimate of the next return. An "
        "investor looking back over years wants the steady growth rate that reproduces ending "
        "wealth.",
        "Use the arithmetic mean for the first calculation and compound the actual path for "
        "the second. Wider swings can pull the growth rate further below the arithmetic mean.",
    ),
    "82_covariance_bridge": (
        "Why can adding a volatile fund reduce risk?",
        "A fund that tends to rise when your other holdings fall can soften swings in the "
        "combined account. Its own volatility tells only part of that story.",
        "Add the weighted variance and covariance terms before taking the square root. "
        "Negative pair terms offset some of the risk from individual positions.",
    ),
    "83_correlation_worlds": (
        "What if every fund moved together?",
        "Keep the weights and each fund’s volatility fixed. Now imagine that every "
        "standardized daily move is identical across funds.",
        "With perfect positive correlation, the long-only portfolio’s volatility reaches the "
        "weighted average of the individual volatilities. Compare that figure with the "
        "estimate using observed correlations.",
    ),
    "84_weight_drift": (
        "Why did the stock weight rise without a purchase?",
        "Start with $50 in stocks and $50 in bonds. If stocks rise to $60 and bonds stay put, "
        "stocks now represent about 54.5% of the $110 account.",
        "Subtract the initial 50% to get drift of about 4.5 percentage points. The position "
        "changed because the two investments grew at different rates.",
    ),
    "85_rebalance_paths": (
        "What does rebalancing change tomorrow?",
        "After a stock rally, a buy-and-hold account owns a larger fraction in stocks. A "
        "rebalanced account sells some stock to restore the target.",
        "Follow the next return. A reversal can favor the rebalanced account while a "
        "continuing rally can favor the drifting one. Each difference changes the balance "
        "that compounds next.",
    ),
    "86_inverse_vol_weights": (
        "What does weighting by inverse volatility equalize?",
        "If one fund is twice as volatile as another, inverse weighting assigns it half as "
        "much capital. Each weight times its own volatility then gives the same number.",
        "Compare the resulting risk shares. Each fund’s relationship with the rest of the "
        "portfolio can still make those shares unequal.",
    ),
    "87_euler_risk": (
        "Does equal money mean equal risk?",
        "A quarter of the capital can account for most of the portfolio’s volatility if that "
        "holding is volatile and tends to move with the others.",
        "Read each contribution as a share of current risk. To estimate the effect of buying "
        "more, specify which holdings would fund the purchase.",
    ),
    "88_diversification_ratio": (
        "How much risk did diversification remove?",
        "Suppose the weighted average of individual volatilities is 15% and the portfolio’s "
        "volatility is 10%. The diversification ratio is 1.5.",
        "The combined volatility is two thirds of the weighted average. A ratio of one would "
        "mean that combining the holdings provided no reduction by this measure.",
    ),
    "89_covariance_shrinkage": (
        "Why can a small change in returns produce very different weights?",
        "Two funds that move almost identically can make it hard to distinguish their "
        "separate effects. An optimizer may switch heavily between them after a tiny change "
        "in the estimates.",
        "Shrinking correlations toward zero can make the calculation less sensitive. Check "
        "the condition number first, then judge risk on later observations.",
    ),
    "90_pca_concentration": (
        "How many distinct patterns drive the funds?",
        "Several tickers can respond to the same broad market move. Principal components "
        "summarize their variation along directions that are uncorrelated in the fitted "
        "sample.",
        "Read the share explained by the first component, then add successive shares. "
        "Standardizing returns gives each fund equal starting variance before the comparison.",
    ),
    "91_min_variance": (
        "Why would the safest mix leave a fund out?",
        "A fund can be available to buy yet add risk to every feasible alternative near the "
        "minimum. With short sales ruled out, its optimal weight can stop at zero.",
        "Look for zero weights and weights at the cap. Compare the fitted volatility with the "
        "less restricted solution to see what the limit costs in this sample.",
    ),
    "92_equal_risk_budget": (
        "How much capital buys one quarter of the risk?",
        "Four equal risk targets give each fund a quarter of portfolio risk. A relatively "
        "stable fund may need substantially more than a quarter of the money to reach that "
        "target.",
        "Compare the target shares with the fitted contributions. When one target changes, "
        "the other weights can move too because each holding affects total risk.",
    ),
    "93_stress_attribution": (
        "Who helped on the portfolio’s worst day?",
        "The worst day for stocks may be a good day for bonds. Adding up each fund’s worst "
        "loss would combine events that may never have happened together.",
        "Find the worst date for the chosen mix. Multiply each return on that date by its "
        "weight going into the session and add the signed contributions.",
    ),
    "94_two_fund_locus": (
        "Why does the risk curve bend?",
        "Moving another 10% of an account from stocks to bonds changes the estimated mean by "
        "the same amount at every step. The change in risk depends on the mix you already "
        "own.",
        "Follow volatility across the full range of weights. Once you pass the lowest point, "
        "adding more of the quieter asset can increase portfolio risk.",
    ),
    "95_expand_feasible_set": (
        "What is the value of allowing gold?",
        "A portfolio manager given permission to hold gold can keep the old stock and bond "
        "mix. Every previous choice remains available.",
        "Compare the lowest volatility in each set. The difference measures how much the "
        "extra choice helped under these estimates, even if the best gold weight turns out to "
        "be zero.",
    ),
    "96_efficient_frontier": (
        "Which portfolios can you rule out?",
        "Suppose two portfolios both have 10% volatility. One has an estimated return of 5%, "
        "the other 6%. At the same risk, the second offers more return.",
        "Now lower the first portfolio’s volatility to 8%. Would you give up a point of "
        "return for two points less risk? The frontier keeps the mixes where improving one "
        "measure requires giving up something on the other.",
    ),
    "97_return_floor": (
        "Can any available mix meet the target?",
        "If the best estimated return among the funds is 7%, a fully invested mix with no "
        "borrowing or short sales cannot reach 8%.",
        "Check how many portfolios clear the floor before looking for the least volatile one. "
        "An empty set tells you the target and constraints are incompatible.",
    ),
    "98_variance_utility": (
        "Why might two investors choose different portfolios?",
        "One investor may accept wider swings for another percentage point of expected "
        "return. Another may put a higher price on those swings.",
        "The score subtracts a penalty for variance from estimated return. Increase the "
        "penalty and watch which weights become attractive even though the return estimates "
        "stay fixed.",
    ),
    "99_tangency_rate": (
        "How does the cash rate change the best risky mix?",
        "A fund expected to earn 7% offers four extra percentage points when cash pays 3%. "
        "When cash pays 5%, the extra return falls to two points.",
        "Divide that excess return by volatility. Compare Sharpe ratios using the same cash "
        "rate and time period for every candidate.",
    ),
    "100_capital_allocation_line": (
        "Does putting half in cash halve your return?",
        "Suppose cash earns 2% and the risky fund is expected to earn 8%. A half-and-half "
        "allocation has an expected return of 5%.",
        "The premium above cash falls from six percentage points to three. With a fixed cash "
        "return, the portfolio’s volatility also falls by half.",
    ),
    "101_two_fund_separation": (
        "Can two different accounts hold the same risky fund?",
        "One client puts $30 of every $100 into a stock and bond fund. Another puts in $80. "
        "Both hold the rest in cash.",
        "Compare the stock and bond proportions inside the fund first. The clients can share "
        "that mix while taking very different amounts of overall risk.",
    ),
    "102_weight_cap": (
        "What does a concentration limit cost?",
        "A rule limiting each fund to half the account removes some portfolios from "
        "consideration. It has no effect if the preferred mix already meets the rule.",
        "Compare the best Sharpe ratio before and after the cap. The difference measures the "
        "estimated trade-off for limiting exposure to any one fund.",
    ),
    "103_implied_premia": (
        "What return assumptions would explain these weights?",
        "Start with the portfolio a committee already holds. Given its risk and the "
        "committee’s assumed tolerance for uncertainty, what reward would make each holding "
        "worthwhile?",
        "The implied premiums are the model’s answers. Change risk aversion to see how much "
        "those answers depend on a judgment about preferences.",
    ),
    "104_security_market_line": (
        "Can a volatile fund have a low beta?",
        "A fund may swing sharply on news specific to its holdings while barely responding to "
        "market moves. Those swings raise its volatility without necessarily raising its "
        "beta.",
        "Compare its average return with the return implied by its sensitivity to SPY. The "
        "gap depends on the market proxy and the chosen cash rate.",
    ),
    "105_mean_shrinkage": (
        "How much do the weights depend on small differences in returns?",
        "A fund can look unusually attractive because a few strong days lifted its sample "
        "mean. Pulling each estimate toward a common mean reduces that advantage.",
        "Watch what happens to the allocation as the means converge. Once every estimated "
        "return is identical, risk becomes the deciding factor.",
    ),
    "106_premium_uncertainty": (
        "How precise is the estimated premium over cash?",
        "A daily mean of two basis points annualizes to 5.04% over 252 sessions. Subtract "
        "the assumed 2% cash rate and the estimated annual premium is 3.04%.",
        "If the daily mean has a standard error of three basis points, its annualized "
        "standard error is 7.56 percentage points. That uncertainty dwarfs the premium.",
    ),
    "107_estimation_window": (
        "Which years shaped the allocation?",
        "Two managers can use the same funds and the same final date yet choose different "
        "portfolios because one included an earlier period of market stress.",
        "Hold the fitting method fixed and compare weights across starting dates. Large "
        "changes tell you how strongly the chosen history influences the decision.",
    ),
    "108_frozen_risk": (
        "Did the lowest estimated risk survive the test?",
        "A portfolio selected for low volatility has an advantage on the dates used to choose "
        "it. Later returns give it a fresh test.",
        "Freeze the weights at the cutoff and compare realized volatility over the same later "
        "sessions. Look for changes in the ranking as well as changes in risk.",
    ),
    "109_portfolio_holdout": (
        "Was optimization worth the trading cost?",
        "Suppose an optimized account ends at $108 for every $100 invested. If equal weights "
        "finish at $110 after the same fees, optimization leaves the investor $2 behind.",
        "Read the signed difference in ending wealth. Both strategies can make money while "
        "the simpler one wins the comparison.",
    ),
    "110_skip_month": (
        "Did the latest rally decide the ranking?",
        "A fund that lagged for months can jump to the top after one strong week. A momentum "
        "score that skips recent observations leaves that rally out.",
        "Compare the ranks with and without the recent interval. Rebuild the full return by "
        "multiplying the growth factors for the two parts.",
    ),
    "111_residual_momentum": (
        "How much of the move did the market explain?",
        "Suppose a market model fitted last quarter predicts a 1% rise in QQQ today. A 1.4% "
        "gain leaves a residual of 0.4 percentage points.",
        "Sum the daily residuals with the earlier coefficients fixed. Fitting an intercept "
        "again on those same days would force the residuals to sum to nearly zero.",
    ),
    "112_prior_zscore": (
        "When is a 1% move unusual?",
        "After a quiet month, a 1% move might be several standard deviations from the recent "
        "mean. In a turbulent month it might be routine.",
        "Subtract the mean of the previous 20 returns and divide by their standard deviation. "
        "The score measures distance from that baseline. A probability would require further "
        "assumptions.",
    ),
    "113_trend_delay": (
        "What does one session of delay cost?",
        "A trend signal may become clear only when the market closes. A rally before the "
        "first feasible entry can account for much of the apparent gain.",
        "Find an interval where the two timing rules hold different positions. Follow each "
        "decision back to the close that supplied its information.",
    ),
    "114_breakout_state": (
        "What keeps a breakout trade open?",
        "A price can break above its recent high on Monday and drift sideways on Tuesday. "
        "Tuesday brings no fresh breakout, yet the rule may still hold the position.",
        "Trace the latest entry or exit decision through the trading delay. Counting only "
        "breakout days would drop the sessions spent waiting for an exit.",
    ),
    "115_path_efficiency": (
        "How much of the movement canceled out?",
        "Suppose a fund records daily log returns of +2% and −1%. Its net log return "
        "is +1%, while the absolute moves add up to 3%. Only a third of that movement "
        "survives the reversal.",
        "Divide the absolute net log return by the sum of the absolute daily log returns. "
        "A steady decline scores just as highly as a steady rise. Both score 1.",
    ),
    "116_rank_ic": (
        "Did the leaders stay ahead?",
        "A ranking can put every fund in the right order even when every fund loses money. It "
        "can also fail in a rising market.",
        "Compare the signal ranks with subsequent return ranks after the entry delay. A "
        "positive rank correlation means the ordering tended to persist.",
    ),
    "117_state_transitions": (
        "How often did high volatility persist?",
        "If eight of ten transitions that start in a high-volatility state also end there, "
        "the estimated persistence is 80%.",
        "Use only transitions that start in the state you are studying. Check how many such "
        "transitions occurred before comparing the two windows.",
    ),
    "118_event_study": (
        "How many separate recoveries did you observe?",
        "Three steep down days in one week may all be followed by the same rebound. Averaging "
        "overlapping windows can give that rebound several votes.",
        "Follow each trigger to its entry and exit. Compare completed events with those "
        "retained after removing overlaps, and set unfinished windows aside.",
    ),
    "119_factor_attribution": (
        "Which exposure gets credit for the return?",
        "Stock, bond and gold returns can share some of the same movements. Changing how you "
        "represent those shared movements can shift credit from one factor to another.",
        "Add the contributions and intercept, then compare the fitted values across models. "
        "The explanation can change even when the predictions barely move.",
    ),
    "120_forecast_holdout": (
        "Did yesterday’s return improve the forecast?",
        "A model that uses yesterday’s return must compete with a simple forecast available "
        "at the same time, such as the average from the training period.",
        "A negative relative R² means the model made larger total squared errors than that "
        "benchmark. Check both forecasts against exactly the same later returns.",
    ),
    "121_rolling_origin": (
        "Is the historical average more useful than zero?",
        "A small positive average can help in one test period and hurt in the next. A zero "
        "forecast gives you a stable point of comparison.",
        "Read each test block in date order. When pooling errors, give each prediction equal "
        "weight so a short final block has proportionally less influence.",
    ),
    "122_purged_labels": (
        "When is a training example really complete?",
        "A signal observed on Friday may describe a return ending next Wednesday. If testing "
        "begins on Monday, that Friday row already reaches into the test period.",
        "Check the end date of every outcome. Keep a training row only when its outcome was "
        "available strictly before the boundary.",
    ),
    "123_block_placebo": (
        "Could a few market episodes explain the advantage?",
        "Imagine reversing the sign of every active return in a month together. The sequence "
        "of large and small moves within that month stays intact.",
        "Compare the observed mean with the results of repeated block sign changes. The "
        "resulting frequency depends on that specific assumption about how returns could "
        "vary.",
    ),
    "124_frozen_selection": (
        "When did you choose the lookback period?",
        "Trying several windows and keeping the strongest one gives the winner a head start "
        "on the data used for selection.",
        "Record the winning window and the cutoff before measuring later performance. If "
        "later results influence the choice, you need fresh observations for another "
        "independent test.",
    ),
    "125_execution_labels": (
        "Which return could the opening buyer earn?",
        "Imagine a share closes at $100, opens at $106 and finishes at $103. The previous "
        "shareholder gains 3% over the full interval. The new buyer loses about 2.83% before "
        "fees.",
        "Train a daytime strategy on the move from the ordinary open to the ordinary close. "
        "The opening gap occurred before the buyer owned the shares.",
    ),
    "126_drift_turnover": (
        "Why trade if the target never changes?",
        "A 50/50 account can drift to 55/45 as prices move. Restoring the target requires "
        "selling $5 and buying $5 for every $100 held.",
        "The two trades total $10 of gross activity. Compare the target with the holdings "
        "just before the trade, including the effect of any orders that went unfilled.",
    ),
    "127_cost_sensitivity": (
        "Why can the final shortfall differ from the fees paid?",
        "A dollar spent on fees early in the year can no longer earn a later gain. It also "
        "avoids any later loss.",
        "Compare ending wealth across cost assumptions. Separate the fees charged from the "
        "gains or losses those dollars would have experienced had they stayed invested.",
    ),
    "128_capped_vol_target": (
        "Why might a 10% risk target be out of reach?",
        "If a fund’s forecast volatility is 20%, investing half the account targets 10% under "
        "a fixed cash return. At 5% volatility the same target would require twice the "
        "account value.",
        "Check where the exposure cap binds. Even when the requested weight fits, subsequent "
        "volatility can differ from the forecast.",
    ),
    "129_walkforward_audit": (
        "Did the forecast earn enough to pay for rebalancing?",
        "A strategy that changes weights frequently can look attractive before fees. Each "
        "adjustment uses actual dollars, and the account balance changes as returns "
        "accumulate.",
        "Compare the two policies over identical dates. Convert every traded fraction into "
        "dollars using that day’s starting wealth before adding up costs.",
    ),
    "130_trend_tickets": (
        "What happened after the winning week?",
        "Five rising sessions can trigger an order, but the account was still in cash during "
        "the move that prompted it.",
        "Find the next open and compare it with the order limit. Only filled shares "
        "participate in that session’s return and incur the two fees.",
    ),
    "131_market_neighbors": (
        "How much did similar days have in common afterward?",
        "Two past sessions can look almost identical in stocks and bonds yet lead to opposite "
        "outcomes the next day.",
        "Read the five subsequent returns alongside their dates. A cluster of close matches "
        "from the same week offers a narrower range of experience than five separate "
        "episodes.",
    ),
    "132_ridge_returns": (
        "Can three signals beat a forecast of zero?",
        "A forecast of zero sounds unambitious, yet a noisy prediction can do worse by "
        "introducing errors of its own. Ridge regression limits how strongly the fitted model "
        "can respond to each input.",
        "Compare errors on the same future dates. A lower root mean squared error means "
        "better accuracy on that sample, with large misses carrying extra weight.",
    ),
    "133_direction_calibration": (
        "What would a reliable 60% forecast look like?",
        "Across many sessions assigned a probability near 60%, a well-calibrated model should "
        "see roughly six rises in ten. A single down day tells you very little.",
        "Compare the average forecast with the observed frequency in each band. Read the "
        "count beside the gap to see how much evidence supports it.",
    ),
    "134_forest_move_size": (
        "How large was the move in either direction?",
        "For a model predicting size, a 2% rally and a 2% selloff have the same outcome. Both "
        "matter to someone deciding how much risk to take.",
        "Compare predicted and actual absolute returns. Check daily errors alongside average "
        "bias because equally large overestimates and underestimates can cancel.",
    ),
    "135_frozen_market_states": (
        "Can you recognize a market state before seeing the outcome?",
        "The model groups earlier sessions using stock volatility and bond momentum. A later "
        "session joins a group based on the characteristics visible that day.",
        "Inspect the training group centers first. Then compare how often the groups appeared "
        "later and what happened next, keeping the original definitions fixed.",
    ),
    "136_walkforward_probabilities": (
        "Was the probability forecast useful across time?",
        "A logistic model might beat the historical frequency of up days during one rally and "
        "lose its advantage elsewhere.",
        "Compare Brier scores in each test period. Lower scores mean smaller squared "
        "probability errors. Pool those errors across predictions before calculating overall "
        "skill.",
    ),
    "137_forecast_target_audit": (
        "Does forecasting the right interval change the trade?",
        "Two models see the same signals. One learns the full move between closes. The other "
        "learns only the part an opening buyer could earn.",
        "Score both against the same daytime outcome on every test date. Then compare fills "
        "and fees to see which forecast errors actually affected the account.",
    ),
    "138_ridge_cost_hurdle": (
        "Is a positive forecast enough to cover fees?",
        "Suppose the forecast is a gain of eight basis points. Entry and exit each cost five "
        "basis points of the amount traded, so even a correct forecast would leave a small "
        "loss.",
        "Compare the forecast with the break-even move first. If it clears that threshold, "
        "check whether the next open allows the order to fill.",
    ),
    "139_sparse_entry": (
        "Why did a predictor disappear?",
        "Two momentum signals may carry much the same information. Lasso penalizes the size "
        "of the coefficients and can set one of them to zero.",
        "Inspect which inputs remain in the forecast. A discarded signal might still be "
        "informative on its own, especially if another input already captures its pattern.",
    ),
    "140_robust_entry": (
        "How much should one exceptional day influence the model?",
        "A large forecasting error can pull an ordinary regression toward a single unusual "
        "observation. Huber regression reduces that influence as the error grows.",
        "Check the forecast against the actual trade. The account still absorbs the full gain "
        "or loss on every filled position, however lightly the model weighted similar days.",
    ),
    "141_tree_leaf": (
        "Why can a tiny change flip the decision?",
        "A decision tree sorts earlier sessions into groups. Two nearly identical "
        "observations can fall on opposite sides of a cutoff and inherit different group "
        "averages.",
        "Trace the path to the final group, called a leaf. Compare its average subsequent "
        "return with the fee threshold before following the order.",
    ),
    "142_neighbor_vote": (
        "What does a strong vote from nearby sessions mean?",
        "The model finds 35 earlier sessions with similar inputs. Closer matches get more "
        "weight when it counts how often the following trade would have covered costs.",
        "A vote above 55% qualifies for entry. Check whether a few very close days dominate "
        "the vote and how large the losing trades were.",
    ),
    "143_random_splits": (
        "Why average many different trees?",
        "A single tree may rely heavily on one split in the training data. Randomizing the "
        "candidate splits gives the trees different ways to group the same sessions.",
        "Compare their average return forecast with costs. Because the trees share a history, "
        "they can still make the same mistake when conditions change.",
    ),
    "144_boosted_residuals": (
        "What does the next tree learn?",
        "Suppose the first model predicts a gain of four basis points on a training day that "
        "gained ten. The next tree sees a residual of six basis points for that day.",
        "Each stage adds a fraction of its correction. Look at later sessions to see whether "
        "fitting the earlier mistakes improved decisions after fees.",
    ),
    "145_consensus_entry": (
        "Which forecast can block the order?",
        "Suppose one model predicts a gain of 18 basis points and the other predicts six. The "
        "rule uses six, which falls short of the round-trip cost.",
        "Track the lower forecast on each date. Requiring agreement can reduce trading costs, "
        "but it can also leave the account in cash on profitable days.",
    ),
    "146_logistic_budget": (
        "How does a probability become a position size?",
        "Under this rule, a 55% estimated chance of covering fees permits a quarter of the "
        "account. At 70% the rule permits the full budget.",
        "Follow the dollar allowance through whole-share rounding and the opening limit. The "
        "amount invested reflects a sizing choice as well as the probability estimate.",
    ),
    "147_bayes_evidence": (
        "Can two indicators repeat the same evidence?",
        "Momentum and volume may both respond to one sharp rally. A model that treats them as "
        "independent within each outcome group can give that rally too much influence.",
        "Compare the estimated probability of covering costs with what happened on later "
        "dates. Check whether the most confident forecasts held up.",
    ),
    "148_covariance_boundary": (
        "How does correlation change the classification?",
        "Imagine two indicators that usually rise together. A day when one rises and the "
        "other falls can be unusual even if each reading looks ordinary by itself.",
        "The classifier uses a shared estimate of how the inputs vary together. Check how "
        "that assumption shapes the estimated chance of a profitable trade.",
    ),
    "149_calibrated_margin": (
        "How does a model score become a probability?",
        "A larger distance from the classifier’s boundary indicates a stronger score. To give "
        "the score a probability interpretation, the lab measures how often similar scores "
        "succeeded on later calibration dates.",
        "Trace the dates used to fit the classifier, calibrate the scores and evaluate the "
        "trades. Each stage needs its own evidence.",
    ),
    "150_payoff_asymmetry": (
        "Can a 60% win rate lose money?",
        "Suppose six trades earn $1 each and four lose $2 each. The ten trades lose $2 in "
        "total, even before fees.",
        "Weight the average gain and signed loss by their estimated probabilities. Compare "
        "the expected gross payoff with costs before interpreting a high chance of winning.",
    ),
    "151_quantile_sizing": (
        "How much can you invest within a loss budget?",
        "Suppose the estimated bad-day loss including fees is 4% of the position. Investing a "
        "quarter of the account would cost 1% of account value in that scenario.",
        "The model uses a lower percentile to describe a bad day. More severe losses remain "
        "possible, even when the estimate is well calibrated.",
    ),
    "152_residual_buffer": (
        "How much room should you leave for forecast error?",
        "A forecast of a 20 basis point gain becomes a 30 basis point loss scenario after "
        "subtracting a 50 basis point allowance for overprediction.",
        "Compare the original forecast with the buffered estimate used for sizing. The "
        "allowance comes from earlier errors and can fall short if conditions change.",
    ),
    "153_neighbor_tail": (
        "What happened on the worst of the similar days?",
        "The model finds 60 earlier sessions that resemble today. It uses the six worst "
        "following returns to estimate how painful a repeat might be.",
        "Read the average of those six outcomes alongside the allocation. One extreme loss "
        "can move the average enough to change the position materially.",
    ),
    "154_novelty_veto": (
        "What does the model know when it skips a trade?",
        "An unusual combination of price and volume can be easy to isolate from the training "
        "sample. That tells you the situation is unfamiliar. Either a rally or a decline "
        "could follow.",
        "Compare the sessions the rule skipped with those it admitted. Look for missed gains "
        "as well as losses avoided.",
    ),
    "155_state_policy": (
        "Why did the account stay in cash?",
        "The model groups sessions by risk and volume. Each group inherits an average "
        "next-session return from the training period.",
        "Find the assigned group and compare its payoff with trading costs. If no group "
        "qualifies, a flat balance simply records that the account never entered.",
    ),
    "156_component_forecast": (
        "Can a compact summary throw away a useful signal?",
        "The first three principal components capture broad patterns across six inputs. A "
        "quieter combination could still carry information about tomorrow’s return.",
        "Judge the reduced model by its forecasts and subsequent trades. The share of input "
        "variation it preserves answers a separate question.",
    ),
    "157_rolling_refresh": (
        "How old is the model behind today’s forecast?",
        "At the start of each 21-observation block the classifier learns from the latest 252 "
        "eligible outcomes. Its coefficients stay fixed until the next update.",
        "Follow the last training outcome date across a block. Probabilities can change each "
        "day because the inputs change even when the fitted model stays the same.",
    ),
    "158_validation_gate": (
        "Which dates chose the entry threshold?",
        "Three thresholds compete on a calibration period. A low threshold may admit more "
        "winners while also generating enough extra fees to erase their gains.",
        "Find the winning threshold and freeze it. Only the later evaluation period can show "
        "how that choice performed on dates that played no part in selecting it.",
    ),
    "159_decay_weighted": (
        "How quickly does the model forget?",
        "With a half-life of 126 sessions, an observation 126 sessions older than another "
        "gets half its weight. A difference of 252 sessions leaves one quarter.",
        "Trace the forecast across a refit. A recent shock can have more influence than an "
        "older one of the same size, even if the latest conditions prove temporary.",
    ),
    "160_two_model_budget": (
        "Why buy less when the entry signal is favorable?",
        "One model decides whether to trade. A second estimates how far the stock might move "
        "in either direction and uses that estimate to size the position.",
        "Before the cash cap applies, doubling the expected move from 1% to 2% halves the "
        "allocation. The account can still lose more than the forecast suggests.",
    ),
    "161_execution_stress": (
        "How much of the result survives higher fees?",
        "Keep the entry decisions fixed and raise fees from five to fifteen basis points per "
        "side. Each completed round trip now costs roughly twenty extra basis points on the "
        "position.",
        "Compare the two balances through time. Earlier fees reduce the cash available for "
        "later orders, so even the number of shares can change.",
    ),
    "162_mean_reversion_zscore": (
        "How deep is the dip relative to recent prices?",
        "Suppose the previous 20 adjusted closes average $100 with a standard deviation of "
        "$2. A close at $97 sits 1.5 standard deviations below that average.",
        "That reading qualifies for the next opening order. A continuing decline can satisfy "
        "the rule just as easily as a temporary dip.",
    ),
    "163_rsi2_reversal": (
        "How can a small gain leave RSI near zero?",
        "A $9 fall followed by a $1 gain gives the gain only one tenth of the total movement. "
        "The simple two-session RSI is 10.",
        "That value just meets the entry rule. Two flat days leave no movement to divide by, "
        "so they provide no comparable signal.",
    ),
    "164_three_down_closes": (
        "How much does the losing streak tell you?",
        "Three declines of one cent qualify just as three declines of one dollar do. One much "
        "larger loss followed by two flat closes fails the test.",
        "Read the count over the latest three changes. A fourth consecutive decline creates "
        "another qualifying window and can prompt another order.",
    ),
    "165_lower_band_reentry": (
        "Did the price recover or did the band move?",
        "Suppose yesterday’s close was $99 against a lower band of $100. Today the price "
        "stays at $99 while the band drops to $98. The price is back inside.",
        "Compare each close with its own day’s band. Reentry can occur without a price gain, "
        "and the simulated purchase comes at the following open.",
    ),
    "166_weak_range_close": (
        "How close was the finish to the day’s low?",
        "A stock trades between $40 and $44 and closes at $41. It finishes one quarter of the "
        "way from the low to the high, just inside the rule’s entry zone.",
        "The ratio describes location within the range. Check the range in dollars too. If "
        "high and low coincide, the ratio is undefined.",
    ),
    "167_gap_recovery": (
        "How much of the opening drop did buyers recover?",
        "A stock closes at $100 and opens at $96. A close at $98 recovers half of the $4 gap "
        "and satisfies the recovery condition.",
        "The rebound establishes the signal. The account can participate only from the "
        "following open, provided its order fills.",
    ),
    "168_volume_weighted_anchor": (
        "Which days pull the reference price toward them?",
        "A session with three million shares traded gives its close three times the weight of "
        "a session with one million shares. That changes the level used to identify a dip.",
        "Compare today’s close with the weighted average of 20 closes. Daily volume tells you "
        "how much traded during the day, while the exact prices of those trades remain "
        "unknown.",
    ),
    "169_failed_breakdown": (
        "Did the break below support last until the close?",
        "Suppose the lowest low of the previous ten sessions was $50. Today’s low is $49 and "
        "the close is $50.20. The market crossed the floor and recovered.",
        "Both observations matter. The recovery becomes visible at the close, long after the "
        "opportunity to buy at $49 may have passed.",
    ),
    "170_uptrend_pullback": (
        "Can a short decline fit inside a longer uptrend?",
        "A fund can lose 2% in three sessions and still finish above its 200-session average. "
        "The rule requires both the recent setback and the longer-term strength.",
        "Compare the dips that qualify with those the trend filter excludes. Spending more "
        "days in cash changes both exposure and trading costs.",
    ),
    "171_volume_flush": (
        "Was unusually heavy trading behind the decline?",
        "If the previous 20 sessions had median volume of two million shares, three million "
        "meets the volume threshold. The adjusted close must also fall at least 1.5%.",
        "Check both conditions before looking at the next day. Heavy trading shows that many "
        "shares changed hands but leaves open whether selling pressure will continue.",
    ),
    "172_channel_breakout": (
        "Did the market close above the old high?",
        "A stock can trade above its previous 20-session high at midday and finish below it. "
        "This rule waits for a close strictly above the earlier high.",
        "Follow the next opening price. A further jump can carry it beyond the limit and "
        "leave a strong signal with no trade.",
    ),
    "173_ema_cross_event": (
        "When does a positive spread become a new signal?",
        "Suppose the fast average moves from ten cents below the slow average to five cents "
        "above it. That is one crossover. Staying above for a week adds no new crossings.",
        "Compare consecutive unrounded spreads. Then follow the signal to the next opening "
        "order and check the filled shares before counting a trade.",
    ),
    "174_narrow_range_release": (
        "Which of the three sessions earns the return?",
        "The first day has the smallest range in seven sessions, allowing ties. The second "
        "must close above the first day’s high. Only the third offers an opening entry.",
        "Keep those dates separate. The confirming rally helps select the trade, while only "
        "the third day’s move after a fill affects the account.",
    ),
    "175_dual_horizon_momentum": (
        "Are the two momentum signals independent?",
        "The latest 21 sessions also form part of the 63-session return. A strong month can "
        "therefore lift both readings above zero.",
        "Compare the closing-price trend with the daytime returns actually earned. The rule "
        "misses overnight moves and pays fresh fees each time it reenters.",
    ),
    "176_regime_switch": (
        "Which rule made the decision today?",
        "When the 100-session average has risen over the past 20 sessions, the strategy looks "
        "for a breakout. Otherwise it looks for an unusually deep dip.",
        "Read the branch first. One measures a percentage above a high and the other measures "
        "distance in standard deviations. Compare their net dollar contributions to the same "
        "account.",
    ),
    "177_option_chain": (
        "Which price could you actually trade at?",
        "A call quoted at $1.80 bid and $2.20 ask has a midpoint of $2.00. A buyer willing to "
        "pay the displayed ask would budget $2.20 per share before fees.",
        "Start with the strikes closest to the underlying price. Check both sides of each "
        "quote before using a midpoint as a reference.",
    ),
    "178_option_spreads": (
        "Why does the same ten-cent spread matter more on a cheap option?",
        "A ten-cent spread is 20% of a 50-cent midpoint and only 2% of a $5 midpoint. The "
        "same dollar gap takes a larger share of the cheaper premium.",
        "Compare spreads as a percentage of midpoint after checking the quotes. A blank "
        "percentage means the comparison lacks a usable input.",
    ),
    "179_option_activity": (
        "Can a contract trade more than once in a day?",
        "An option position can change hands several times. Each transaction adds to volume, "
        "while the number of outstanding contracts depends on whether positions open or "
        "close.",
        "A volume-to-open-interest ratio above one is possible. Check coverage and the date "
        "of the open-interest figure before interpreting a high ratio.",
    ),
    "180_paired_iv": (
        "Why might a call and put show different implied volatilities?",
        "A stale quote on one side can create an apparent gap even when the contracts share a "
        "strike and expiration.",
        "Match both identifiers first, then inspect each volatility estimate. If a value is "
        "missing or suspiciously close to zero, the lab withholds the comparison.",
    ),
    "181_iv_term_structure": (
        "Are you comparing a week with a month?",
        "A listed expiry may be eight days away even when the target is seven. The closest "
        "strike can also differ across expiries.",
        "Read the actual days and strikes beside each annualized volatility. A difference "
        "between the quotes can reflect the contracts selected as well as the time horizon.",
    ),
    "182_chain_iv_vs_rv": (
        "Did options get dearer or did the market get quieter?",
        "Keep today’s option quotes fixed. A recent calm spell can lower ten-day realized "
        "volatility while an older shock still affects the twenty-day estimate.",
        "Compare both gaps in percentage points. To estimate what the straddle costs in "
        "dollars, use the two ask prices, the contract size and the entry fees.",
    ),
    "183_long_straddle": (
        "How far must the price move to cover both premiums?",
        "Suppose a call and put share a $100 strike and cost $411.30 together, including "
        "fees. At a $104 expiry price, the call pays $400 for 100 shares and the put pays "
        "nothing. The pair still loses $11.30.",
        "Divide the full cost by 100 shares. A move of $4.113 in either direction from "
        "the strike covers the cost. The two break-even prices are $95.887 and $104.113.",
    ),
    "184_credit_iron_condor": (
        "Which side of the condor carries more risk?",
        "Selling the inner options brings in cash. Buying the outer options spends some of it "
        "to limit losses. Between the two short strikes the position keeps its net credit at "
        "expiry.",
        "Measure each side’s strike width separately. Multiply by the contract size and "
        "subtract the net credit to find the loss beyond that side’s outer strike.",
    ),
    "185_protective_collar": (
        "What do you give up to help pay for protection?",
        "A shareholder buys a put to set a floor at expiry. Selling a call helps pay for the "
        "put but gives up share gains above the call strike.",
        "Compare the three positions at the same low and high settlement prices. The "
        "difference in dollars shows both the savings on protection and the upside "
        "surrendered.",
    ),
    "186_yield_changes": (
        "What changed when the ten-year yield rose?",
        "A move from 4.00% to 4.15% is an increase of 15 basis points. That figure measures a "
        "change in the discount rate.",
        "To find what a bondholder earned, you also need the purchase price, ending value and "
        "any payments received during the holding period.",
    ),
    "187_curve_slope": (
        "How much extra yield comes with the longer maturity?",
        "If the thirty-year yield is 4.6% and the five-year yield is 4.1%, the spread is 50 "
        "basis points.",
        "Subtract the shorter yield on the same date. A negative result means the longer "
        "maturity offers a lower quoted yield, even though the money is committed for longer.",
    ),
    "188_curve_belly": (
        "Where would the ten-year yield sit on a straight line?",
        "Ten years is only one fifth of the way from five to thirty years. The straight-line "
        "estimate therefore gives four fifths of the weight to the five-year yield.",
        "Subtract that estimate from the observed ten-year quote. A positive residual places "
        "the middle point above the line joining the two endpoints.",
    ),
    "189_curve_twist": (
        "Why did the yield curve steepen?",
        "The spread can widen by 20 basis points if the long yield rises by 20 or if the "
        "short yield falls by 20, with the other yield unchanged.",
        "Read both endpoint changes before interpreting the slope. The two scenarios can have "
        "very different effects on a portfolio of long bonds.",
    ),
    "190_parallel_residual": (
        "Would one rate shock capture the whole move?",
        "Suppose the three yields rise by 5, 10 and 15 basis points. A common increase of 10 "
        "captures the average but misses both ends by five.",
        "Subtract the average change from each maturity’s change. The largest absolute miss "
        "shows how much a single parallel shift leaves out.",
    ),
    "191_discount_dollar": (
        "How much would you set aside today for $100 in ten years?",
        "At an assumed annual rate of 4%, about $67.56 grows to $100 in ten years with annual "
        "compounding.",
        "The lab uses the ten-year quote as a discount rate for one payment. A higher rate "
        "lets a smaller amount today grow to the same promised sum.",
    ),
    "192_coupon_par": (
        "Why might a $100 bond sell for less than $100?",
        "A bond pays $4 each year. If investors require 5%, paying face value would leave the "
        "coupon too small to deliver that yield.",
        "Discount every coupon and the final repayment. A purchase below face value adds a "
        "gain at redemption if the issuer pays as promised.",
    ),
    "193_duration_dv01": (
        "How many dollars does one basis point put at risk?",
        "A $1,000 position with modified duration of seven years loses about 70 cents when "
        "its yield rises by 0.01 percentage points.",
        "Multiply price by modified duration and 0.0001. The resulting DV01 gives the "
        "approximate size of the price change for a small yield move.",
    ),
    "194_convexity_error": (
        "Why does duration miss part of a large price move?",
        "Duration follows the slope of the price curve at today’s yield. A rise of a full "
        "percentage point takes the bond far enough along the curve for its bend to matter.",
        "Reprice every payment at the new yield. Compare the straight-line estimate and the "
        "estimate with convexity against that same repriced bond.",
    ),
    "195_bond_carry": (
        "Can a bond lose value and still earn a positive return?",
        "Imagine paying $105 for a bond, collecting a $4 coupon and ending the year with a "
        "bond worth $104. The $1 decline leaves a $3 gain overall.",
        "Divide the combined gain by the purchase price. Even with an unchanged yield, one "
        "fewer year remains to collect above-market coupons.",
    ),
    "196_liability_strip": (
        "How much would fund both promised payments today?",
        "A $40 payment in five years and an $80 payment in ten years total $120 in future "
        "cash. The later payment has twice as long to earn interest.",
        "Discount each amount at its own maturity’s assumed rate. Once both values refer to "
        "today, you can add them to estimate the required reserve.",
    ),
    "197_funded_status": (
        "Can funding improve without an investment gain?",
        "Suppose assets stay at $100 while the present value of promised payments falls from "
        "$100 to $90. The funding ratio rises from 100% to about 111%.",
        "Check the liability value alongside the ratio. A higher discount rate can improve "
        "reported coverage while the cash amounts promised to beneficiaries stay fixed.",
    ),
    "198_surplus_dv01": (
        "Does matching values today protect tomorrow’s surplus?",
        "A five-year investment can match the present value of two obligations due in five "
        "and ten years. The later obligation makes the payment schedule respond differently "
        "to changes in yield.",
        "Compare asset and liability DV01. A gap means even a small parallel rate move can "
        "push the plan away from full funding.",
    ),
    "199_barbell_match": (
        "How can two bonds match two funding targets?",
        "A five-year bond and a thirty-year bond respond differently to the same small rate "
        "move. Adjusting the split changes sensitivity while keeping the total investment "
        "fixed.",
        "Check that the two market values add to the liability value and their dollar "
        "sensitivities add to the liability DV01. Both tests apply at today’s curve.",
    ),
    "200_key_rate_twist": (
        "What if only the ten-year yield falls?",
        "The hedge owns five-year and thirty-year payments. Hold both of those yields fixed "
        "and lower the ten-year yield by half a percentage point.",
        "The ten-year obligation becomes more expensive while the modeled hedge stays "
        "unchanged. The resulting deficit shows the risk left after matching a parallel move.",
    ),
    "201_active_return": (
        "How much more wealth did the manager create?",
        "Suppose $100 grows to $110 under the manager and $105 under the benchmark. The "
        "manager leads by five percentage points of return and $5 of wealth.",
        "Divide that $5 by the benchmark’s ending $105 to get about 4.76% more wealth. The "
        "starting balance and ending benchmark answer different questions.",
    ),
    "202_market_capture": (
        "What does 80% downside capture mean?",
        "Suppose the policy portfolio loses 2% on average during its down periods and the "
        "manager loses 1.6%. Dividing two negative returns gives a positive capture ratio of "
        "80%.",
        "Read the two averages and the number of observations in each group. Here a lower "
        "downside ratio means a smaller average loss.",
    ),
    "203_active_payoff": (
        "Can a manager win often and still lag?",
        "A manager who beats the benchmark by one point on three dates and trails by four on "
        "the fourth has a 75% win rate. The average active return is still −0.25 percentage "
        "points.",
        "Add the positive and negative contributions using all dates in the denominator. Ties "
        "add zero but still count as observations.",
    ),
    "204_tracking_variance": (
        "Which holding drives tracking risk?",
        "An equity position can stray from the benchmark on the same days that the bond "
        "position offsets the difference. Looking at each in isolation misses that offset.",
        "Compare each contribution’s covariance with total active return. A negative "
        "contribution offsets some tracking variance. The contributions sum to the variance "
        "before taking the square root.",
    ),
    "205_active_wealth": (
        "Can the manager’s dollar lead grow on a tied day?",
        "Suppose the manager starts a day with $110 and the benchmark with $100. Both earn "
        "5%. The $10 lead grows to $10.50 even though the daily returns match.",
        "Separate the effect of today’s return difference from growth on yesterday’s lead. "
        "Together they explain the change in the dollar gap.",
    ),
    "206_allocation_effect": (
        "How much did the extra equity weight help?",
        "Suppose policy stocks gain 3% while policy bonds gain 1%. Moving ten percentage "
        "points from bonds to stocks adds 0.2 percentage points of return.",
        "Use the policy funds on both sides of the comparison. That isolates the effect of "
        "changing weights before introducing the manager’s fund choices.",
    ),
    "207_selection_effect": (
        "What did fund selection contribute at the policy weights?",
        "Keep the account at 60% stocks and 40% bonds. Replace the stock fund and bond fund "
        "with the manager’s choices while leaving those proportions intact.",
        "Multiply each fund’s advantage over its policy counterpart by the policy weight. The "
        "sum estimates what selection alone contributed that period.",
    ),
    "208_interaction_effect": (
        "What happens when the manager puts more behind a winner?",
        "Suppose the manager’s stock fund beats the policy stock fund by two percentage "
        "points. An extra ten percentage points invested there adds another 0.2 points of "
        "return.",
        "This extra effect is the interaction between selection and weighting. Calculate the "
        "bond side too, keeping the sign of the underweight.",
    ),
    "209_attribution_bridge": (
        "Why do two reports give different credit to selection?",
        "One report lists the effect of overweighting a winning fund separately. Another "
        "includes that effect in the selection figure.",
        "Move the interaction amount into selection and add the effects again. The reported "
        "breakdown changes while the total advantage over policy stays the same.",
    ),
    "210_linked_attribution": (
        "What became of an early lead by the reporting date?",
        "An extra dollar earned in January can grow or shrink before year-end. Adding daily "
        "percentage point differences ignores that later growth and the capital available on "
        "each date.",
        "Weight each effect by the manager’s starting wealth for that day and subsequent "
        "benchmark growth. Sum the linked effects to reconcile the ending wealth gap.",
    ),
    "211_draw_timing": (
        "What does paying one dollar earlier cost?",
        "Start with $100 and earn 10%. Paying $1 first leaves $99 to grow to $108.90. Paying "
        "after the gain leaves $109.",
        "The ten-cent difference is the return on the dollar withdrawn early. A losing period "
        "reverses the advantage because the early payment escapes that loss.",
    ),
    "212_sequence_risk": (
        "Why does a retiree care which return comes first?",
        "A withdrawal after a steep decline removes money before it can participate in a "
        "recovery. Reversing the same returns can leave more capital available when gains "
        "arrive.",
        "Compare the balances after each payment in the two paths. Without withdrawals, "
        "multiplying the same growth factors in reverse order gives identical ending wealth.",
    ),
    "213_variable_spending": (
        "Who bears the risk when spending adjusts?",
        "A fixed $1 request buys the same nominal amount while funds last. A draw of 1% of "
        "opening wealth falls to 80 cents when the account starts at $80.",
        "Compare payments as well as ending assets. A rule can leave more money invested by "
        "asking the beneficiary to accept a lower income.",
    ),
    "214_cash_runway": (
        "When does the reserve force the first stock sale?",
        "A $10 cash reserve can cover ten $1 payments if cash earns nothing and no other "
        "withdrawals occur. The tenth check uses the final dollar of cash.",
        "Look for the first positive amount of equity sold. An empty reserve at the end of a "
        "period can still mean the entire payment came from cash.",
    ),
    "215_spending_guardrail": (
        "Which balance sets today’s spending limit?",
        "An account opens at $91 and falls to $88 before payment. Under the opening-balance "
        "rule, the full $1 was already authorized when the day began.",
        "Compare the authorized amount with what the closing balance can fund. Any shortfall "
        "remains unpaid because the account cannot borrow.",
    ),
    "216_reserve_first": (
        "How much of the grant fund is free to invest?",
        "A fund with $100 owes $40 in five years. Buying a matching payment today reserves "
        "the amount needed for that promise at the modeled yield.",
        "Subtract the purchase cost from available assets. Only the remainder can pursue the "
        "ten-year goal without relying on the first reserve.",
    ),
    "217_funding_hurdle": (
        "What growth rate does the second promise require?",
        "Suppose the first reserve leaves $60 to fund $80 in ten years. The remaining assets "
        "need to grow by one third overall, or about 2.92% a year compounded.",
        "Compare the required rate with the ten-year yield proxy. A gap tells you how much "
        "extra growth the plan requires. It says little about the likelihood of earning it.",
    ),
    "218_surplus_bridge": (
        "Did investments improve the surplus or did obligations get cheaper?",
        "Suppose assets rise by $4 while the value of promised payments rises by $6. The "
        "portfolio gained money, yet the surplus fell by $2.",
        "Subtract the change in liabilities from the change in assets. This comparison "
        "revalues fixed horizons at each date, so the payment dates move forward with the "
        "valuation.",
    ),
    "219_funding_buffer": (
        "How much cash restores the funding cushion?",
        "With obligations worth $100 and assets of $104, the fund covers its promises but "
        "falls $6 short of a 110% target.",
        "Calculate each date’s hypothetical contribution from the original investment path. "
        "Earlier estimates never enter the account, so adding them can count the same "
        "shortfall repeatedly.",
    ),
    "220_committee_stress": (
        "What happens when assets fall and obligations rise together?",
        "A stock selloff cuts asset value. A bond rally offsets some of the loss, while lower "
        "discount rates raise the present cost of future payments.",
        "Reprice both sides under the same scenario. The cash call covers any remaining gap "
        "to full funding under those assumptions, without assigning the scenario a "
        "probability.",
    ),
    "221_ticker_news": (
        "What did the news feed actually tell you?",
        "A story returned for Microsoft may discuss several companies. A ticker tag shows an "
        "explicit association, while a missing list leaves the association uncertain.",
        "Read the publisher, headline and tags together. Keep publication time separate from "
        "the later moment when your program retrieved the story.",
    ),
    "222_search_sentiment": (
        "Can a positive word give the wrong impression?",
        "“Profit failed to rise” gets a positive score here. The rule recognizes “profit” but "
        "misses what “failed to rise” does to its meaning.",
        "Compare that with “Earnings did not beat estimates.” The rule spots “not” before "
        "“beat” and leaves the score blank. Check the wording before drawing conclusions from "
        "either label.",
    ),
    "223_news_snapshot": (
        "How many headlines shaped the average?",
        "Imagine three distinct eligible headlines. One scores +1, one scores −1 and one "
        "cannot be classified. The average is zero across two scored titles, with coverage of "
        "about 67%.",
        "Check timestamps and ticker tags before removing duplicate titles. Report the scored "
        "count beside the average so readers can distinguish opposing views from missing "
        "evidence.",
    ),
}
