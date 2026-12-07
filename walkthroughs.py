"""Teaching notes keyed by runnable example. {Column names} refer to replay output,
not hard-coded quotes. row is one-based within the visible result preview.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Reading:
    fetch: str
    explore: str
    result: str
    row: int = 1


MPT_FETCH = "`yf.download()` requests daily SPY, TLT and GLD bars from 2023-01-01 through an exclusive 2025-01-01 end. With `auto_adjust=False`, select the multi-ticker `Adj Close` field, not `Close`. The calculation rejects incomplete price rows rather than forward-filling them."


READINGS = {
    "80_weighted_returns": Reading(
        MPT_FETCH,
        "Download SPY, TLT and GLD together. Select Adj Close by field, order the columns by ticker, and apply starting weights of 50%, 30% and 20% to adjacent simple returns.",
        "On {Date}, SPY supplied {SPY contribution pp} percentage points of the {Portfolio %}% portfolio move.",
    ),
    "81_mean_vs_growth": Reading(
        "Use `Ticker.history(auto_adjust=True)` once per ETF. In this mode `Close` is already adjusted. Align the three Series by exchange-local date rather than by row number.",
        "From the same adjusted marks, calculate annualized arithmetic means and geometric growth on a 252-observation year.",
        "{Asset} has {Returns} observations: {Arithmetic %}% arithmetic versus {Growth %}% compounded at the same annualization scale.",
    ),
    "82_covariance_bridge": Reading(
        'Set `group_by="ticker"` and `auto_adjust=False`. The column levels now put symbol before field: `bars["TLT"]["Adj Close"]` selects the bond series.',
        "Use the sample covariance of the aligned returns. List each diagonal term once and each distinct cross term twice for the 50/30/20 policy.",
        "The {Pair} term adds {Variance term %²} squared percentage points to annualized portfolio variance.",
    ),
    "83_correlation_worlds": Reading(
        MPT_FETCH,
        "Price the risk of one 50/30/20 mix in three worlds: observed covariances, zero correlation and perfect positive correlation. Keep each marginal volatility fixed.",
        "With {Correlation} co-movement the same allocations imply annualized volatility of {Vol %}%.",
    ),
    "94_two_fund_locus": Reading(
        MPT_FETCH,
        "Hold no gold. Sweep the SPY fraction from 0% to 100% against TLT and evaluate both annualized moments at every grid point.",
        "Putting {SPY %}% in SPY and {TLT %}% in TLT gives mean {Mean %}% and volatility {Vol %}%.",
    ),
    "95_expand_feasible_set": Reading(
        MPT_FETCH,
        "Search the stock–bond edge, then search the full three-ETF grid for the lowest variance. Leave every old portfolio eligible.",
        "In {Universe}, the lowest grid volatility is {Vol %}%, with {GLD %}% gold.",
    ),
    "96_efficient_frontier": Reading(
        MPT_FETCH,
        "Order all feasible grid portfolios from lower to higher volatility. At equal risk inspect the higher mean first. Keep only new highs in estimated mean.",
        "One retained point has {Vol %}% volatility and {Mean %}% estimated mean, using {SPY %}% equities.",
    ),
    "97_return_floor": Reading(
        MPT_FETCH,
        "Use the minimum, midpoint and maximum asset means as floors, then ask for one percentage point beyond the maximum. Minimize risk only among eligible grid portfolios.",
        "The floor is {Floor %}%; {Eligible mixes} grid mixes qualify. The least volatile qualifying mix has volatility {Vol %}%.",
    ),
    "98_variance_utility": Reading(
        MPT_FETCH,
        "Score every grid mix with annual arithmetic mean minus half its annual variance times risk aversion. Compare the winners for coefficients 1, 4 and 16.",
        "With aversion {Aversion}, the chosen mix has {Mean %}% estimated mean, {Vol %}% volatility and utility {Utility %}%.",
    ),
    "99_tangency_rate": Reading(
        MPT_FETCH,
        "For assumed annual cash rates of 0%, 2% and 4%, search the grid for the highest positive Sharpe slope. Show when no risky mix beats cash.",
        "At a {Cash rate %}% cash rate the selected risky allocation is {Risky %}% and the risky Sharpe slope is {Sharpe}.",
    ),
    "100_capital_allocation_line": Reading(
        MPT_FETCH,
        "Fix the risky fund from the 2% cash-rate search. Put none, one quarter, one half, three quarters or all of the account in it.",
        "At {Risky %}% risky and {Cash %}% cash the model gives {Mean %}% annual mean and {Vol %}% volatility.",
    ),
    "101_two_fund_separation": Reading(
        MPT_FETCH,
        "Choose the best positive slope once. For each client maximize mean–variance utility along that line and constrain the risky fraction to the interval from zero to one.",
        "At aversion {Aversion}, the shared fund plus cash scores {Line utility %}% in utility at {Risky %}% risky. The best fully invested grid alternative scores {Best fully invested utility %}%. These are comparable preference scores, not returns.",
    ),
    "102_weight_cap": Reading(
        MPT_FETCH,
        "Compare the best positive slope with and without a 50% individual weight cap. Use the same annual cash rate and the same risk and mean estimates.",
        "At the {Cap %}% cap there are {Eligible mixes} eligible risky mixes. The best positive slope is {Sharpe}.",
    ),
    "103_implied_premia": Reading(
        MPT_FETCH,
        "Treat 50/30/20 as an assumed reference portfolio. Multiply its covariance exposure by risk aversion four to infer annual excess-return inputs, then compare with historical mean less assumed cash.",
        "For {Asset}, the {Policy %}% policy holding implies a {Implied premium %}% premium, versus {Historical premium %}% in the sample.",
    ),
    "104_security_market_line": Reading(
        MPT_FETCH,
        "Use SPY as a market proxy. Estimate each ETF’s beta against SPY and compare its historical mean with the CAPM mean at an assumed 2% cash rate.",
        "{Asset} has beta {Beta}. Its observed annual mean minus its CAPM benchmark is {Gap pp} percentage points.",
    ),
    "105_mean_shrinkage": Reading(
        MPT_FETCH,
        "Blend each sample mean toward the cross-asset average by 0%, 50% or 100%. Keep the covariance matrix and aversion four fixed, then rescore every feasible mix.",
        "At {Shrinkage %}% shrinkage, the selected portfolio assigns {SPY %}% to equities and has {Vol %}% estimated volatility.",
    ),
    "106_premium_uncertainty": Reading(
        MPT_FETCH,
        "Estimate annual mean excess return over 2% cash. Alongside it show a normal-approximation interval based on the daily sample standard deviation and observation count.",
        "For {Asset}, the annual premium estimate is {Premium %}%, with standard error {SE pp} percentage points from {Returns} returns.",
    ),
    "107_estimation_window": Reading(
        MPT_FETCH,
        "Fit the same utility rule using all eligible 2023 returns and the trailing half of those returns. Stop both fits before the last observed 2023 close.",
        "The {Window} fit uses {Returns} returns through {Fit through} and assigns {SPY %}% to equities.",
    ),
    "108_frozen_risk": Reading(
        MPT_FETCH,
        "Fit minimum-variance and utility weights before the last 2023 close. Freeze the targets and compare predicted annual volatility with the realized volatility of gross daily-reset returns in 2024, alongside equal weight.",
        "For {Book}, the fitted annual volatility of {Fit vol %}% became {Realized vol %}% on the later daily return tape.",
    ),
    "109_portfolio_holdout": Reading(
        MPT_FETCH,
        "Start each frozen book with $100 cash at the last observed 2023 close. Fund the first purchase and every daily reset at five basis points per dollar bought or sold. Compare terminal marks on the same 2024 intervals.",
        "{Book} trades {Traded x NAV} times opening NAV summed over {Returns} intervals and pays ${Fees paid USD} in fees. Its ${Net USD} ending mark is ${Net vs equal USD} relative to equal weight.",
    ),
    "186_yield_changes": Reading(
        "Read Close for ^FVX, ^TNX and ^TYX: five-, ten- and thirty-year Treasury yield indices quoted in percent. These are not bond prices.",
        "Read Close for the 5-, 10- and 30-year yield indices. Difference adjacent observed quotes before converting percentage points to basis points.",
        "Between {Prior date} and {Date}, the ten-year mark changed by {10Y change bp} bp.",
    ),
    "187_curve_slope": Reading(
        "Read Close for ^FVX, ^TNX and ^TYX: five-, ten- and thirty-year Treasury yield indices quoted in percent. These are not bond prices.",
        "Subtract the five-year mark from the thirty-year mark on the same date. Keep both levels beside the spread.",
        "On {Date}, {30Y yield %}% at thirty years less {5Y yield %}% at five gives {30Y minus 5Y bp} bp.",
    ),
    "188_curve_belly": Reading(
        "Read Close for ^FVX, ^TNX and ^TYX: five-, ten- and thirty-year Treasury yield indices quoted in percent. These are not bond prices.",
        "Draw a straight line from five to thirty years; subtract its ten-year height from the observed ten-year mark.",
        "The ten-year mark is {10Y yield %}%; the line gives {Interpolated %}%, a residual of {Belly residual bp} bp.",
    ),
    "189_curve_twist": Reading(
        "Read Close for ^FVX, ^TNX and ^TYX: five-, ten- and thirty-year Treasury yield indices quoted in percent. These are not bond prices.",
        "Compare changes in the two endpoint yields and label the sign of the change in their spread.",
        "The five-year moved {5Y change bp} bp and the thirty-year {30Y change bp} bp: {Shape}.",
    ),
    "190_parallel_residual": Reading(
        "Read Close for ^FVX, ^TNX and ^TYX: five-, ten- and thirty-year Treasury yield indices quoted in percent. These are not bond prices.",
        "Use the equal-weight mean move as the parallel component. Keep each maturity’s unexplained move.",
        "A common {Parallel bp} bp shift misses at least one maturity by {Largest miss bp} bp in absolute value.",
    ),
    "191_discount_dollar": Reading(
        "Read Close for ^FVX, ^TNX and ^TYX: five-, ten- and thirty-year Treasury yield indices quoted in percent. These are not bond prices.",
        "Treat the ten-year index quote as an effective annual discount rate. Discount a single payment; report the difference from face.",
        "At {10Y yield %}%, the modeled ten-year claim is worth {PV USD} dollars per $100 face.",
    ),
    "192_coupon_par": Reading(
        "Read Close for ^FVX, ^TNX and ^TYX: five-, ten- and thirty-year Treasury yield indices quoted in percent. These are not bond prices.",
        "Value ten annual $4 coupons and a $100 redemption using one ten-year rate. Compare the sum with par.",
        "Coupon PV {Coupon PV USD} plus principal PV {Principal PV USD} gives {Price USD} dollars.",
    ),
    "193_duration_dv01": Reading(
        "Read Close for ^FVX, ^TNX and ^TYX: five-, ten- and thirty-year Treasury yield indices quoted in percent. These are not bond prices.",
        "Compute the PV-weighted payment time, divide by one plus yield, then multiply modified duration by price and one basis point.",
        "The slope predicts {DV01 USD} dollars lost per bp; full repricing gives {Repriced 1bp loss USD}.",
    ),
    "194_convexity_error": Reading(
        "Read Close for ^FVX, ^TNX and ^TYX: five-, ten- and thirty-year Treasury yield indices quoted in percent. These are not bond prices.",
        "Raise yield by 100 bp. Reprice all payments, then compare the duration estimate and its convexity correction against that price.",
        "Against the exact price of {Exact price USD}, the two errors are {Linear error USD} and {Quadratic error USD} dollars.",
    ),
    "195_bond_carry": Reading(
        "Read Close for ^FVX, ^TNX and ^TYX: five-, ten- and thirty-year Treasury yield indices quoted in percent. These are not bond prices.",
        "Buy the modeled ten-year bond, collect one $4 coupon, and value the remaining nine-year bond at the unchanged yield.",
        "The coupon contributes {Coupon return %}% and price drift {Price return %}%, for {Holding return %}% over the scenario year.",
    ),
    "196_liability_strip": Reading(
        "Read Close for ^FVX, ^TNX and ^TYX: five-, ten- and thirty-year Treasury yield indices quoted in percent. These are not bond prices.",
        "Discount each payment at its own maturity’s proxy, then sum present dollars rather than face dollars.",
        "The five-year claim costs {5Y claim USD} today and the ten-year claim {10Y claim USD}; together {Liability PV USD}.",
    ),
    "197_funded_status": Reading(
        "Read Close for ^FVX, ^TNX and ^TYX: five-, ten- and thirty-year Treasury yield indices quoted in percent. These are not bond prices.",
        "Hold assets constant on every quote date. Compare the dollar surplus and the assets-to-liability ratio.",
        "Against {Liability PV USD} dollars of debt value, $100 of assets leaves {Surplus USD} dollars of surplus and {Funded %}% funding.",
    ),
    "198_surplus_dv01": Reading(
        "Read Close for ^FVX, ^TNX and ^TYX: five-, ten- and thirty-year Treasury yield indices quoted in percent. These are not bond prices.",
        "Invest exactly the total liability PV in a five-year zero. Compare asset and liability DV01 for a parallel upward move.",
        "Positive-loss DV01 is {Asset DV01 USD} for assets and {Liability DV01 USD} for liabilities, a signed gap of {Asset minus liability DV01 USD}.",
    ),
    "199_barbell_match": Reading(
        "Read Close for ^FVX, ^TNX and ^TYX: five-, ten- and thirty-year Treasury yield indices quoted in percent. These are not bond prices.",
        "Use five- and thirty-year model zeros. Solve two linear equations for the market value in each wing; check the remaining DV01 gap.",
        "Put {Short sleeve USD} dollars in the short wing and {Long sleeve USD} in the long wing. The remaining DV01 gap is {DV01 gap USD}.",
    ),
    "200_key_rate_twist": Reading(
        "Read Close for ^FVX, ^TNX and ^TYX: five-, ten- and thirty-year Treasury yield indices quoted in percent. These are not bond prices.",
        "Freeze barbell positions at each starting curve; lower only the ten-year yield by 50 bp and reprice the ten-year obligation.",
        "The liability changes by {Liability change USD} dollars; the frozen barbell leaves {After twist surplus USD} dollars of surplus.",
    ),
    "201_active_return": Reading(
        "Use ETF Adj Close for SPY, IEF, QQQ and TLT. Return observations share the same dates; none is forward-filled.",
        "Reset the manager to 70% QQQ / 30% TLT and policy to 60% SPY / 40% IEF before each observed return. Compare arithmetic difference and relative growth.",
        "On {Date}, the manager returned {Manager %}% against {Policy %}%, an arithmetic difference of {Active pp} points.",
    ),
    "202_market_capture": Reading(
        "Use ETF Adj Close for SPY, IEF, QQQ and TLT. Return observations share the same dates; none is forward-filled.",
        "Group returns by the sign of the policy move. Divide the manager’s arithmetic mean by the policy’s mean within each group; display the count.",
        "In the {Regime} group there are {Dates} dates. Compare the manager mean {Manager mean %}% with the policy mean {Policy mean %}% before reading the ratio.",
    ),
    "203_active_payoff": Reading(
        "Use ETF Adj Close for SPY, IEF, QQQ and TLT. Return observations share the same dates; none is forward-filled.",
        "Classify each arithmetic active return as a win, loss or tie. Reconcile the mean using unconditional positive and negative contributions.",
        "Of {Dates} intervals, {Wins} are wins, {Losses} are losses and {Ties} are ties. The win rate is {Win rate %}%, while the gains and losses together average {Mean active pp} points per interval.",
    ),
    "204_tracking_variance": Reading(
        "Use ETF Adj Close for SPY, IEF, QQQ and TLT. Return observations share the same dates; none is forward-filled.",
        "Form equity and bond active contributions using each book’s own weights. Take each contribution’s sample covariance with total active return.",
        "The {Sleeve} sleeve contributes {Variance contribution} to total sample tracking variance of {Total tracking variance} squared basis points.",
    ),
    "205_active_wealth": Reading(
        "Use ETF Adj Close for SPY, IEF, QQQ and TLT. Return observations share the same dates; none is forward-filled.",
        "Start both daily-reset accounts at $100. Compound them separately and split each change in the gap between new active return and growth on yesterday’s gap.",
        "Manager capital of {Manager USD} less policy capital of {Policy USD} gives a gap of {Wealth gap USD} dollars.",
    ),
    "206_allocation_effect": Reading(
        "Use ETF Adj Close for SPY, IEF, QQQ and TLT. Return observations share the same dates; none is forward-filled.",
        "Apply the 10-point equity overweight and offsetting Treasury underweight to the policy sleeve returns, SPY and IEF.",
        "Policy equity returned {Policy equity %}% against {Policy bonds %}% for bonds. The funded overweight added {Allocation pp} points.",
    ),
    "207_selection_effect": Reading(
        "Use ETF Adj Close for SPY, IEF, QQQ and TLT. Return observations share the same dates; none is forward-filled.",
        "Weight the QQQ-minus-SPY return by 60% and TLT-minus-IEF by 40%. Keep each contribution visible.",
        "At policy weights the equity substitution adds {Equity selection pp} points and the Treasury substitution {Bond selection pp} points.",
    ),
    "208_interaction_effect": Reading(
        "Use ETF Adj Close for SPY, IEF, QQQ and TLT. Return observations share the same dates; none is forward-filled.",
        "Multiply each active sleeve weight by its within-sleeve fund return difference. Sum both signed products.",
        "The equity interaction is {Equity interaction pp} points and the Treasury interaction {Bond interaction pp} points.",
    ),
    "209_attribution_bridge": Reading(
        "Use ETF Adj Close for SPY, IEF, QQQ and TLT. Return observations share the same dates; none is forward-filled.",
        "Compare three effects with a two-effect convention that folds interaction into selection. Reconcile to observed daily active return.",
        "Allocation of {Allocation pp} points plus manager-weight selection of {Manager-weight selection pp} points reconciles to {Active pp} points.",
    ),
    "210_linked_attribution": Reading(
        "Use ETF Adj Close for SPY, IEF, QQQ and TLT. Return observations share the same dates; none is forward-filled.",
        "Scale each day’s three effects by prior manager wealth and subsequent benchmark growth, then add across dates.",
        "The return interval ending {Date} contributes {Linked gap pp} points of the final gap, including {Linked allocation pp} from allocation.",
    ),
    "211_draw_timing": Reading(
        "Use the SPY adjusted close series for the common investment path. All dollar distributions are policy assumptions, not Yahoo dividends.",
        "Start both SPY accounts with $100 and use the same adjusted returns. Pay $1 either before or after the move, limited by available cash value.",
        "Early payment leaves {Start draw balance USD} dollars versus {End draw balance USD} after a closing draw.",
    ),
    "212_sequence_risk": Reading(
        "Use the SPY adjusted close series for the common investment path. All dollar distributions are policy assumptions, not Yahoo dividends.",
        "Replay a closing $1 draw twice. Reverse the order of SPY returns on the second path while keeping withdrawal dates unchanged.",
        "On the same withdrawal count, original ordering leaves {Forward USD} dollars; the reversed scenario leaves {Reversed USD}.",
    ),
    "213_variable_spending": Reading(
        "Use the SPY adjusted close series for the common investment path. All dollar distributions are policy assumptions, not Yahoo dividends.",
        "Pay at each close. Compare a fixed $1 request with 1% of that interval’s opening wealth; show payments and assets left.",
        "The fixed rule pays {Fixed draw USD} dollars and the opening-wealth rule pays {Fractional draw USD} on {Date}.",
    ),
    "214_cash_runway": Reading(
        "Use the SPY adjusted close series for the common investment path. All dollar distributions are policy assumptions, not Yahoo dividends.",
        "Hold $90 in SPY and $10 in non-interest-bearing cash. Mark equity, pay $1 from cash first and sell equity only for any remainder.",
        "At {Date}, {Cash reserve USD} dollars of reserve remain after the check; {Equity sold USD} dollars of equity were sold.",
    ),
    "215_spending_guardrail": Reading(
        "Use the SPY adjusted close series for the common investment path. All dollar distributions are policy assumptions, not Yahoo dividends.",
        "Authorize $1 at opening wealth of $90 or more, otherwise $0.50. Pay at the close, without borrowing, and expose any unpaid amount.",
        "Opening capital of {Opening USD} dollars authorized {Authorized draw USD}; actual cash paid was {Paid USD}.",
    ),
    "216_reserve_first": Reading(
        "Read five- and ten-year yield-index Close fields in percent, not ETF price changes.",
        "Compare the $40 payment’s present cost with $100 on hand. Cap the reserve investment at available cash, then calculate how much of the payment it buys.",
        "Investing {Reserve invested USD} dollars secures {Reserved payment USD} dollars in five years. The reserve is short {Reserve shortfall USD} dollars today, and {Risk sleeve USD} dollars remain for risk.",
    ),
    "217_funding_hurdle": Reading(
        "Read five- and ten-year yield-index Close fields in percent, not ETF price changes.",
        "Deduct the near reserve from $100 and solve the compound-growth equation on the remaining dollars. Compare with the ten-year yield proxy.",
        "From {Available USD} dollars the required annual rate is {Required annual %}%; compare it with the {10Y proxy %}% proxy.",
    ),
    "218_surplus_bridge": Reading(
        "Combine five- and ten-year yield-index Close fields with SPY and TLT Adj Close. Align by observed date, not capture time.",
        "Buy and hold $60 SPY and $40 TLT on the first date. Revalue the fixed-horizon five- and ten-year liability schedule on each curve. Bridge consecutive surplus marks.",
        "Assets changed by {Asset change USD} dollars and liability value by {Liability change USD}, leaving a {Surplus change USD} dollar change in surplus.",
    ),
    "219_funding_buffer": Reading(
        "Combine five- and ten-year yield-index Close fields with SPY and TLT Adj Close. Align by observed date, not capture time.",
        "Compare the unaltered buy-and-hold book with 110% of liability PV. Calculate a nonnegative hypothetical top-up, not a withdrawal on surplus days.",
        "The policy target is {Target assets USD} dollars against {Assets USD} available, implying a one-time {Top-up USD} dollar contribution.",
    ),
    "220_committee_stress": Reading(
        "Combine five- and ten-year yield-index Close fields with SPY and TLT Adj Close. Align by observed date, not capture time.",
        "Stress the marked buy-and-hold book: SPY −20%, TLT +5%, both liability rates −50 bp. Reprice both promises, then report the shortfall against 100% stressed coverage.",
        "The stress leaves {Stressed assets USD} dollars of assets against {Stressed liability USD} of promises. The full-funding cash call is {Cash call USD}: {Memo}.",
    ),
    "221_ticker_news": Reading(
        "`Ticker.get_news(count=12, tab='news')` returns nested articles. The shared normalizer extracts the article ID, content title, publisher, canonical URL and tagged tickers, converting `pubDate` to UTC while recording the later retrieval instant.",
        "Map each normalized `Related tickers` cell to tagged, other ticker, or unverified ticker. Keep all articles and missing metadata; do not turn an absent tag into a negative match.",
        "{Publisher} published “{Headline}” at {Published UTC}. This request observed it at {Observed UTC}; its MSFT association is {Ticker tag}, not a price-direction label.",
    ),
    "222_search_sentiment": Reading(
        "`Search.news` returns flat records with Unix `providerPublishTime`, unlike the ticker's nested `pubDate`. Normalize to the same table, but keep Search's query and returned ticker tags visible.",
        "Check for an explicit MSFT tag, then match whole headline words. Positive and negative words together, negations, or no matches all abstain. The `Score` column is missing in these cases rather than zero.",
        "The headline “{Headline}” has tone {Tone} and score {Score}. It was returned by {Publisher} at publication time {Published UTC}; neither its retrieval nor its keyword label proves a return.",
    ),
    "223_news_snapshot": Reading(
        "Ask the ticker feed for up to thirty recent items, then record the response time. Do not request historical sentiment from a current feed or invent an availability timestamp earlier than collection.",
        "Keep only publication times within the 24 hours ending at collection and explicit MSFT tags. Collapse case/space-equivalent titles, count scored versus unscored unique titles, then average only the ±1 scores.",
        "Of {Items} retrieved items, {Recent tagged} are recent and MSFT-tagged; {Unique headlines} distinct titles remain. Scored coverage is {Scored coverage %}% and mean tone is {Mean tone}, a description of this one snapshot.",
    ),
    "01_first_bars": Reading(
        '`yf.Ticker("SPY")` identifies the fund; `.history()` asks for observations. Read `period` as how far back and `interval` as how much time one row represents. The double brackets select five columns, not five rows. `lab.dated()` moves the session date out of the index and into a named column so it survives the trip to JSON.',
        "Subtract Low from High on each row, not from yesterday’s price. Use only positive, finite prices and leave the range blank when High is below Low. If the two prices are equal, the range is zero. `assign()` keeps the original columns beside the result.",
        "On {Date}, the high of ${High} minus the low of ${Low} gives a range of ${Range USD} per share. Swapping the close for the high would answer a different question: how far the fund finished above its low.",
    ),
    "02_prices_and_dividends": Reading(
        "`auto_adjust=False` keeps Close and Adj Close available side by side. `actions=True` requests the event fields, including cash dividends. Keeping them on the same dated rows lets you ask whether a return difference coincides with a distribution, rather than guessing from the price chart.",
        "Start with the two `pct_change()` lines. Each divides a price by the preceding price from the same column and subtracts one. Multiplying by 100 gives a percentage; `fill_method=None` leaves a broken comparison blank. The separate `add_dividend_check()` in the full source compares the ordinary price move with an eligible holder’s return. It withholds that comparison if a close, the dividend, or the split status is unknown. It never adds dividends to the adjusted-close return.",
        "On {Date}, the cash dividend field is ${Dividends} per share. The ordinary close changed {Close change %}%, while the adjusted close changed {Adj Close change %}%. Use the adjusted change as it stands; adding the dividend to it would count the distribution twice.",
        4,
    ),
    "03_batch_returns": Reading(
        "Choose Adjusted Close first, leaving one price column per ticker. Keep requested tickers even when Yahoo did not return a price for them. The missing column then stays visible instead of disappearing.",
        "Order the dates and keep the original prices. Calculate each fund’s return down its own column: today’s price divided by the preceding price, minus one. A missing or unusable price leaves both surrounding returns blank for that fund, not for the other fund.",
        "Read across {Date}: SPY changed {SPY change %}% and QQQ changed {QQQ change %}% from their respective preceding panel rows. Compare these percentages, not the difference between the two funds’ share prices.",
        2,
    ),
    "04_weekly_bars": Reading(
        "Start with daily MSFT observations rather than weekly ones so you can inspect exactly what goes into a bar. The date window ends before February 1; `lab.dated()` keeps the local session labels alongside the five numeric fields.",
        "Read the `agg()` rules first: take the first open, maximum high, minimum low, last close and sum of volume. Then compare two counts: `size()` counts daily rows, while `count()` counts nonblank values in each field. If those counts differ, leave that weekly field blank. This default path does not know which dates should have had a bar; the optional `audit_schedule()` handles that separately.",
        "The bucket ending {Week ending} contains {Sessions} observed session bars. Its open (${Open}) and close (${Close}) come from the edges of that bucket. Its high (${High}) could come from any included day.",
    ),
    "19_valuations": Reading(
        "`periods=2` refers to earlier quarterly observations, not the number of valuation measures. The API puts measures down the index and observations across columns. Naming the index Measure before `reset_index()` preserves those labels in the saved input.",
        '`set_index("Measure")` restores the lookup key. `reindex()` asks for two rows by name, leaving a missing row if only one exists. The double `.all()` tests whether both requested series lack every value. Finally `.T` swaps rows and columns: one output row now compares two multiples for the same observation.',
        "For {Observation}, trailing P/E is {Trailing P/E} times earnings and forward P/E is {Forward P/E} times estimated earnings. These are price-to-earnings multiples, not percentages or two prices.",
    ),
    "20_regional_sector": Reading(
        '`region="GB"` determines which technology universe the provider looks up; it is not a filter applied later to a US list. `head(8)` keeps the first provider rows without re-ranking them. `rename_axis()` followed by `reset_index()` preserves identifiers such as exchange-suffixed symbols as ordinary data.',
        "`reindex(columns=...)` keeps the same output columns without reordering the rows. Read the weight as a number, keep only fractions between zero and one, and multiply by 100. A blank is unknown; a reported zero is 0%. Do not scale up the eight displayed weights to make them sum to 100%.",
        "Look up {Symbol} by its symbol even if the name is blank. Its market weight is {Market weight %}% of the regional sector view. Omitted companies can account for the rest.",
    ),
    "21_dividend_screen": Reading(
        "`Q` is shorthand for `yf.EquityQuery`. Read the inner expressions first: one checks the US region, the other checks for a strictly positive trailing cash dividend per share. The outer `and` requires both. Yahoo applies the conditions before returning up to five quotes; Python does not download all equities and filter locally.",
        "`reindex()` in the fetch step has already selected the three fields you can inspect offline. `rename()` only changes the headings. It neither ranks by yield nor repeats the screen. Changing the dividend threshold therefore belongs in `fetch()`, whereas changing a display label works on the saved input.",
        "{Symbol} is returned as {Name} on exchange code {Exchange}. This row identifies a match. There is no share price or dividend amount in these three columns from which to compute a dividend yield.",
    ),
    "09_exchange_sessions": Reading(
        "Metadata supplies both an exchange timezone name and a trading-period table. The code takes the last five regular start/end pairs and saves each timestamp with its offset using `isoformat()`. Date labels answer “which session?”; the two timestamps answer “between which instants?” Format only timestamps the provider supplied; a missing endpoint stays blank.",
        "`exchange_times()` reads each explicit offset and displays the instant in the named exchange zone. Both endpoints must belong to the labelled local date, and the end must follow the start. Subtracting these instants gives elapsed time; dividing seconds by 3600 gives hours. A missing endpoint leaves the duration unknown, not zero. The Seoul columns display the same instants in Korea’s local clock and keep the source session date.",
        "On {Date}, read {start} and {end} as timestamp endpoints in the {Zone} session. Their difference is {Regular hours} hours; that is scheduled regular trading time, not hours during which trades were actually observed.",
        5,
    ),
    "22_eps_basis": Reading(
        "Each request specifies one earnings method. Align the consensus averages by the provider’s relative horizon label, not by row position. Live requests also keep the reported currency for each method. Matching labels are not proof that both requests refer to the same fiscal end.",
        "`assign()` subtracts two columns on the same row. The subtraction order matters: a positive value means normalized consensus exceeds GAAP consensus for that horizon. With only one estimate, there is no meaningful difference to calculate; pandas leaves the result missing.",
        "For period {Period}, normalized EPS {normalized} minus GAAP EPS {gaap} gives {Normalized minus GAAP} per share. This is a difference between accounting bases, not a revision to an estimate over time.",
    ),
    "23_watchlist_events": Reading(
        "`get_calendar(threads=2)` requests both tickers. `reindex()` restores the requested rows and columns even when the response is sparse. The local helper `date_text()` joins multiple earnings dates into one display cell and leaves an empty value missing; a range is not split into two events.",
        "`frame[FIELDS].notna()` produces one true/false cell per requested date field. `sum(axis=1)` adds those flags across each ticker’s row. It counts supplied fields, not distinct calendar dates. If only the earnings window is populated, the count is one no matter how many dates that cell contains.",
        "For {Ticker}, the count of populated date fields is {Date fields supplied}. Compare Earnings Date ({Earnings Date}) with Dividend Date ({Dividend Date}); a dash means the response did not supply that field, not a confirmed absence of an event.",
        2,
    ),
    "177_option_chain": Reading(
        "Discard missing, nonpositive, or nonfinite strikes before ranking. For each usable strike, subtract the underlying quote (`spot`) and take the absolute distance. `nsmallest(5)` selects up to five nearest strikes, not the cheapest premiums. Keep a valid-strike contract even if one side of its quote is missing.",
        "`gt(0)` and `ge()` test the bid and ask on each row; the finite-ask test excludes infinite quotes as well. `.where(valid)` keeps a midpoint only for positive, finite, non-crossed quotes without dropping the contract. Nonpositive or nonfinite IV remains unavailable. Multiplying valid IV by 100 changes its units, not the model that estimated it.",
        "For {contractSymbol}, the displayed bid is ${bid} and ask is ${ask}. Their midpoint is ${Mid USD}; it is a reference between quotes. Reported IV is {Quoted IV %}%; the separate screened column excludes readings at or below 0.001% without erasing the vendor value.",
    ),
    "17_watchlist": Reading(
        "This download selects ordinary closes for three named ETFs. Reindexing before saving retains a place for a failed ticker. That matters because a watchlist should report what happened to every requested symbol, not just those with a full history.",
        "`prices.items()` hands the loop one ticker and its dated Series at a time. `last_valid_index()` locates the last observed close, while `prices.index[-1]` is the end of the entire panel. The change uses the last two panel rows, not the last two nonmissing prices. Thus a lagging ticker can keep a useful last close without implying a fresh return.",
        "{Ticker} last has a close of ${Last close} on {Last date}. Its status is “{Status}”. The change field ({Latest change %}%) describes the last panel interval. The CSV source field identifies the origin of the inputs.",
    ),
    "24_revenue_growth": Reading(
        "An income statement has line items down the rows and fiscal ends across the columns. Selecting TotalRevenue and transposing with `.T` produces one sales observation per year. `sort_index()` orders the fiscal dates rather than relying on the order Yahoo sends them.",
        "Look up the same month and day in the preceding year. Do not replace February 29 with February 28 or shift one row across a missing year. Report the matched fiscal end and sales; an observed zero still supports a dollar difference but not a growth percentage.",
        "At fiscal end {Fiscal end}, sales were {Sales USD bn} billion USD and growth was {YoY %}%. The comparable annual row ends {Prior fiscal end}, with prior sales of {Prior sales USD bn} billion USD. The dollar change is {YoY sales change USD bn} billion USD; no other fiscal end is substituted if the match is missing.",
        2,
    ),
    "25_profit_margins": Reading(
        "Selecting all three statement lines before transposing keeps revenue, gross profit and operating income attached to the same fiscal period. Each row in the saved input has the dollar numerator and denominator needed for both margins.",
        "Use positive revenue as the common denominator for both margins. Look up the exact fiscal end one year before the current row to compare reported operating income. If both margins are available, measure the sales effect at the old operating margin and the margin effect on new sales.",
        "For {Fiscal end}, gross margin was {Gross margin %}% and operating margin was {Operating margin %}%. Their difference of {Gap pp} percentage points is the number of cents per sales dollar between gross and operating profit.",
    ),
    "26_liquidity": Reading(
        "The balance sheet gives two stocks measured at fiscal end: current assets and current liabilities. Selecting both before transposing makes each row a single snapshot. Unlike revenue, these balances are not totals accumulated throughout the year.",
        "Start with one balance sheet: subtract liabilities from assets for the dollar cushion, then divide by positive liabilities for coverage per dollar owed. When liabilities are zero, the dollar cushion is still defined but the ratio is not. The separate `annual_bridge()` in the full source matches the exact prior fiscal date before explaining the change.",
        "At {Fiscal end}, working capital is {Working capital USD bn} billion USD. The current ratio of {Current ratio} reads as dollars of current assets per dollar of current liabilities. The annual dollar changes attributable to assets and liabilities are {Assets effect USD bn} and {Liabilities effect USD bn} billion; blanks mark unavailable comparisons.",
        3,
    ),
    "27_free_cash_flow": Reading(
        "The input deliberately keeps both the pieces of a reconstruction and the reported answer: operating cash flow, signed capital expenditure and reported free cash flow. Pulling all three from one statement makes fiscal-period matching explicit.",
        "Inspect the sign before the arithmetic. An expenditure entered as a negative amount already represents cash leaving the business, so `rebuilt` adds it to operating cash flow. Subtracting reported FCF gives a residual. Evaluate it in original dollars at the classroom tolerance of USD 1 before scaling. A positive capex sign needs a separate review, even when the residual matches.",
        "For {Fiscal end}, signed capex is {Signed capex USD bn} billion USD. Rebuilt FCF of {Rebuilt FCF USD bn} minus reported FCF of {Reported FCF USD bn} leaves {Difference USD bn} billion USD. The residual status is {Residual status}; the separate sign status is {Capex sign status}. Neither determines whether the company can distribute that cash.",
        2,
    ),
    "28_share_dilution": Reading(
        "Read the annual basic and diluted weighted-average share counts from the same income statement. Both count shares used in period EPS calculations. Comparing them within a row avoids mixing a weighted-average count with an end-of-year share count.",
        "`extra` is diluted count minus basic count, not this year’s count minus last year’s. `1e6` converts counts into millions for display. The share increment divides by basic shares. At fixed earnings, the EPS reduction divides the same share difference by diluted shares. Missing, nonpositive or inconsistent counts leave both comparisons blank.",
        "For {Fiscal end}, {Extra shares mn} million extra shares are measured against {Basic shares mn} million basic shares, an increment of {Increment %}%. The denominator alone implies {Fixed-earnings EPS reduction %}% lower EPS at the same positive earnings; this is not a reconstruction of reported EPS.",
    ),
    "29_cash_conversion": Reading(
        "Net income and operating cash flow come from different statements. Each selected Series carries its own fiscal-date index. `concat(..., axis=1)` places the two series side by side on the union of dates. An unmatched fiscal year remains visible, with a blank on the missing side.",
        "The two amounts are displayed in billions for readability, but the ratio divides the original cash figure by the original earnings figure. The units cancel. `earnings.where(earnings > 0)` deliberately leaves loss years without a ratio; that does not turn the loss or the cash flow into zero. The dollar gap stays defined when both totals exist, regardless of the earnings sign.",
        "For {Fiscal end}, {Operating cash USD bn} billion USD of operating cash divided by {Net income USD bn} billion USD of earnings gives {Cash / earnings} dollars of operating cash per dollar of earnings. The two line items differ by {Cash minus earnings USD bn} billion USD; ratio status: {Ratio status}.",
        2,
    ),
    "30_sales_estimates": Reading(
        "Each row returned by the revenue-estimate API refers to a forecast horizon. Keep the low, consensus average, high and contributor count on the same row; combining a current-quarter low with a next-year high would manufacture a range no analyst panel reported.",
        "Subtracting the endpoints gives a range in sales dollars. Dividing that width by the positive consensus average makes it comparable across horizons with different sales levels. This uses the provider’s average, not the midpoint of low and high. Withhold the range for a singleton, an unknown count or inconsistent estimates. No distribution of individual forecasts is reconstructed.",
        "For {Horizon}, the distance from {low} to {high} is {Range / avg %}% of consensus sales. Read that width alongside {numberOfAnalysts} contributors; it is not a probability interval.",
    ),
    "31_eps_vintages": Reading(
        '`methodology="gaap"` fixes the earnings basis. The column names are ages of consensus snapshots; the row label is the fiscal horizon being forecast. Moving across a row changes the age of the forecast without changing what period it refers to.',
        "Both subtractions start with `current`. One uses the estimate from 30 days ago as its baseline and the other the estimate from seven days ago. These overlapping windows describe changes in EPS units, not daily growth rates; adding the two changes would count the most recent week twice.",
        "For {Horizon}, the 30-day-old estimate was {30daysAgo} and the current one is {current}, a change of {30-day EPS change} per share. The seven-day change ({7-day EPS change}) uses a different starting estimate.",
    ),
    "32_revision_breadth": Reading(
        "Both selected fields count revisions over the same 30-day window for the same GAAP horizon. They are counts of directions, not old and new EPS values. Keeping the window fixed makes adding and subtracting the columns meaningful.",
        "Only nonnegative whole counts measure analyst revisions. `activity = up + down` counts observed moves; `up - down` gives the net balance. Equal positive counts give genuine zero breadth. Two observed zeroes give zero activity but no breadth; an unknown or impossible count leaves both results unknown.",
        "For {Horizon}, there are {upLast30days} upward and {downLast30days} downward revisions. Divide the difference by their total ({Activity}), then multiply by 100: net breadth is {Net breadth %}%. This says nothing about how large each revision was.",
    ),
    "33_earnings_surprises": Reading(
        "The historical API returns actual and estimated GAAP EPS by fiscal period, without a timestamped forecast archive. The student tape instead records observation, availability, decision and release times. Select a consensus available by the decision before calculating the surprise; realized EPS stays a separate retrospective outcome.",
        "`diff` is signed: actual minus estimated EPS. `abs()` is applied to the denominator only. This way a smaller-than-expected loss gives a positive surprise even when the estimate was negative. With a zero forecast the dollar difference still exists, but there is no percent base.",
        "For {Quarter}, actual EPS of {epsActual} versus estimated EPS of {epsEstimate} gives a surprise of {EPS surprise} per share, or {Surprise %}% of the absolute estimate. The sign tells you beat or miss, not what the share price did.",
    ),
    "34_rating_mix": Reading(
        "Each period is a snapshot of counts in five recommendation buckets. The raw table has no numeric score for a buy or a hold; the calculation only groups names that the provider has already classified.",
        "Select the five named rating buckets before summing across a period with `axis=1`. A numeric ID or an extra notes column is not a sixth opinion. All five counts must be known, nonnegative whole numbers: a missing sell count is not a reported zero. Divide buys plus strong buys by the resulting coverage only when it is positive.",
        "In snapshot {period}, \\(\\frac{{strongBuy}+{buy}}{{Coverage}}\\approx {Buy share %}\\%\\) is the share of strong buys and buys. The rest of the denominator includes holds as well as sell ratings.",
    ),
    "35_target_range": Reading(
        'The API returns a mapping, not a time series. Reindexing selects the four summary statistics in a deliberate order; `reset_index(name="Target")` turns their names into row labels under Statistic. The current price from the same response is repeated so each row has the same comparison point.',
        '`to_numeric(errors="coerce")` makes an unreadable current quote missing instead of doing arithmetic on text. Divide a target by the positive quote to get a factor, then subtract one to measure distance from today rather than a fraction of today. Mean and median remain different rows. The student bridge pairs the same statistic across two dated snapshots and attributes the quote move first.',
        "The {Statistic} target is ${Target} against a quote of ${Current}, a distance of {Distance %}%. A negative distance puts the target below the quote; it does not assign a probability to getting there.",
    ),
    "36_asset_mix": Reading(
        'The asset-class mapping pairs category names with fractional fund weights. Building a Series preserves each raw value alongside its category name; `reset_index(name="Weight")` makes both visible in the saved rows. A category absent from the mapping is not created with a zero weight.',
        "Convert finite numeric fractions to percentages and leave missing or malformed weights blank. Then sort the displayed values. Keep a reported zero as 0%, and do not normalize the provider rows or turn an unexplained residual into cash.",
        "The {Asset class} row represents {Weight %}% of the fund as reported. Read the percent against the whole fund, not as a share of only the categories that happened to be returned.",
    ),
    "37_holdings_concentration": Reading(
        "The top-holdings response is only a disclosed subset of QQQ. Preserve the symbol index before saving it and keep the original fractional Holding Percent. The input does not contain the fund’s complete position list.",
        "Validate that each ticker is unique and each known weight is a numeric fraction from zero to one, not a boolean. Sort known holdings and accumulate their weights. If any weight is missing, the known subtotal is still useful, but the ranked cumulative total is withheld.",
        "At {Ticker}, this holding alone contributes {Fund weight %}% of the fund. The running total through this row is {Cumulative %}%. The cumulative column already includes this holding; do not add its weight again.",
        3,
    ),
    "38_sector_tilts": Reading(
        "Each fund produces a Series indexed by sector name. Constructing a DataFrame from the two Series aligns by those names rather than by the provider’s list order. A sector disclosed on only one side has an unknown comparison, not a presumed zero on the other side.",
        "Subtract the SPY fraction from the QQQ fraction and scale by 100. The result is in percentage points. A reported zero is usable, but a malformed or missing fraction leaves that fund’s weight and the tilt blank. Sorting puts the largest positive differences first.",
        "In {Sector}, QQQ has {QQQ %}% versus SPY’s {SPY %}%. The difference is {Tilt pp} percentage points. This describes how the holdings differ, not how much the sector contributed to either fund’s return.",
    ),
    "10_symbol_search": Reading(
        "Searching a company name returns ranked candidates, potentially across exchanges and instrument types. `news_count=0` keeps news out of this lookup. Selecting symbol, exchange and quoteType makes it possible to distinguish listings that have similar names.",
        '`insert(0, ...)` adds a human-readable rank starting at one without sorting the provider results. `eq("EQUITY")` tests the reported type; `where()` leaves an unknown type undecided. A true flag means a candidate for inspection, not an automated choice of listing.',
        "Hit {Search rank} pairs symbol {symbol} with exchange {exchange} and type {quoteType}. Use all three to verify the listing. Neither the company name nor its position in the search results uniquely identifies the security you want.",
        2,
    ),
    "39_industry_peers": Reading(
        "The industry key and region scope the comparison before any ranking. The saved columns contain the provider’s name and fractional industry weight, with Symbol taken from its index. There is no market-cap or share-price calculation in this lab.",
        "Check the full response before sorting and showing eight rows. `100 * weight` displays known industry percentages. Divide by the largest weight only if every returned weight is known and at least one is positive; an unknown peer could be larger than the visible leader.",
        "{Symbol} has {Industry weight %}% of the reported industry weight. Its leader-relative value of {Leader = 1} is a multiple of the largest visible weight, not an additional allocation.",
        2,
    ),
    "40_fund_overlap": Reading(
        "The two top-holdings Series are indexed by ticker. Combining them produces one row per exact symbol with separate SPY and QQQ weights. A blank weight is not zero. A blank symbol cannot identify a holding, and a Boolean is not a weight; the check rejects those inputs before computing bounds.",
        "`dropna(subset=...)` keeps only demonstrably shared holdings. For each one, `min(axis=1)` takes the smaller weight: only that much exposure can be present in both funds. Summing those minima after converting to percent measures documented overlap. For a conditional upper bound, match each fund’s unreported weight against the other fund’s unpaired disclosed names, then match remaining unknown weight.",
        "For {Symbol}, compare the raw fund fractions {SPY} and {QQQ}. The smaller contributes {Shared weight %}% of shared exposure. Including preceding disclosed matches gives {Cumulative overlap %}% so far; holdings outside these lists could add more.",
        2,
    ),
    "11_korean_listings": Reading(
        "Treat the six-digit codes and `.KS` suffixes as strings, not numbers: leading zeros identify these listings. Selecting Close leaves one price column per requested symbol. Reindexing keeps both identifiers even on dates where only one price is available.",
        'Check for one row per valid date and one column per symbol first. Then `melt(id_vars="Date")` changes the shape, not the prices: two ticker columns become two rows sharing the date. The old column name becomes Yahoo symbol and the cell becomes Close KRW. Sorting newest first does not skip a row simply because its close is missing.',
        "On {Date}, {Yahoo symbol} has a reported close of {Close KRW} KRW per unit. Another row with the same date but a different symbol is a different instrument, not a duplicate close.",
        3,
    ),
    "12_fx_translation": Reading(
        "The two Close columns have different units. One is KRW per Samsung share; `KRW=X` is KRW per US dollar. Their date labels are aligned in one frame without an instruction to fill missing prices from earlier dates.",
        "Follow the units to decide between multiplying and dividing: (KRW/share) divided by (KRW/USD) leaves USD/share. Both levels must be finite and positive for a translation; neither is filled from an earlier day. `tail(8)` shows the latest dates after ordering and conversion.",
        "On {Date}, divide {005930.KS} KRW per share by {KRW=X} KRW per dollar to obtain about ${Indicative USD} per share. This is a translation using two daily observations, not a simultaneous tradable USD quote.",
    ),
    "05_split_events": Reading(
        "`actions=True` asks for split events next to ordinary Close values in a narrow NVDA window. `auto_adjust=False` does not guarantee pre-split historical share units. Keeping the action and price in separate columns lets you test rather than assume how the series is presented.",
        "The price move uses the supplied close on each side without applying the split. On a valid event row, multiply the close growth factor by the split factor to show what dividing an already restated prior close again would do. Unknown actions stay distinct from a recorded zero.",
        "On {Date} the split field is {Stock Splits}. The supplied closes give {Price move %}%; the deliberately wrong second adjustment would give {Double-adjusted move % (wrong)}%. A blank counterfactual is expected on a nonsplit row or when a price is missing.",
        3,
    ),
    "13_intraday_vwap": Reading(
        '`interval="15m"` yields a sequence of bars within each day. `prepost=False` excludes extended hours. Saving the start as an ISO timestamp with its exchange offset preserves both the time of the bar and the local date needed to restart the calculation.',
        "Sort the bars in New York time. At 10:00 the grid should contain 09:30, 09:45 and 10:00. A missing start, unknown volume, or an unpriced bar with positive volume leaves the session-to-date proxy blank. A reported zero-volume bar adds no shares or value. With a complete prefix, compute \\(\\frac{\\sum_i P_iV_i}{\\sum_i V_i}\\). Show only the first and last observed bars of each date, even when the last one is mid-morning.",
        "At {Bar start}, the bar closed at ${Close} and the session-to-date proxy was ${VWAP proxy}. The close describes the end of this bar; the proxy gives each included bar’s typical price weight in proportion to its volume.",
        2,
    ),
    "06_cash_distributions": Reading(
        "Daily history with actions supplies a per-share cash field. Saving only that field and its date is enough for a distribution ledger. No adjusted-close series or hypothetical reinvestment price enters the input.",
        '`to_period("Q")` assigns daily rows to calendar quarters. Within each quarter, count finite nonnegative amounts, then count only positive amounts as events. Keep separate counts of blank fields and invalid amounts on supplied rows. If either count is positive, withhold the total. This does not test whether any trading session is missing entirely.',
        "In {Quarter}, the number of bars with dividend data is {Bars with data}, but the count of positive events is {Positive events}. The sum for the supplied rows is ${Cash / share USD} per share for that quarter. A yield would also require a price denominator.",
    ),
    "07_common_base": Reading(
        "The input has one adjusted-close column per fund. These prices need not start at similar dollar levels, and a missing first observation for either ticker would make a simple “divide by the first row” comparison misleading.",
        "Mask nonpositive and nonfinite levels, then use `notna().all(axis=1)` to find a date usable by both funds. Take the earliest such date and divide each subsequent price by its own anchor. Multiplication by 100 sets both starting levels to 100; it does not invest money or combine the two series.",
        "On {Date}, SPY’s index is {SPY index} and IWM’s is {IWM index}. Subtract 100 from either index to read its percent change since the common base. Neither index is a share price in dollars.",
        2,
    ),
    "46_realized_volatility": Reading(
        "Keep the adjusted closes from a multi-month SPY history. Calculating from prices directly would make the estimate depend on the share-price level; first converting them to one-observation returns gives a comparable unit.",
        "Each iteration gives `rolling()` a different number of returns. `min_periods=n` demands a full window and `ddof=1` requests the sample standard deviation. The square root of 252 scales daily dispersion to an annual convention; the final factor of 100 expresses it as percent. Selecting six rows at the end does not shorten the estimation history.",
        "At {Date}, the shorter window gives {10-day vol %}% annualized volatility and the longer one gives {20-day vol %}%. Both end on this date: their difference reflects which earlier returns are included, not two different annualization rules.",
    ),
    "47_drawdown": Reading(
        "The input is a chronological history of adjusted closes, not just the highest and lowest prices in the window. You need the path because a later peak cannot have been the reference price for an earlier day.",
        "`cummax()` finds the highest usable close seen so far. Carry that peak over a missing mark but leave that day’s drawdown blank. Divide each usable close by its running peak and subtract one. Only then rank those drawdowns; sorting prices first destroys the chronology.",
        "On {Date}, compare the adjusted close of ${Adj Close} with its running peak of ${Running peak}. The drawdown is {Drawdown %}%; this measures distance from that peak, not the change since the preceding session.",
    ),
    "48_true_range": Reading(
        "High and low describe the current session only. Keeping the Close column across dates makes it possible to include a jump between the preceding close and today’s traded range without needing a separate overnight dataset.",
        "First reject a close as an anchor if it contradicts its own available high or low. Then `shift()` places the preceding row’s usable close beside the current high and low. The row maximum takes the largest of the three distances. `skipna=False` prevents a missing prior close from quietly giving an ordinary day range. `rolling(14).mean()` then averages complete ranges in dollars, not returns.",
        "On {Date}, compare the within-day range (${Day range}) to the true range (${True range}). They agree when the prior close is inside today’s interval. The 14-bar mean (${14-bar mean}) smooths those gap-aware ranges.",
    ),
    "49_return_correlation": Reading(
        "A single panel holds adjusted closes for SPY, TLT and GLD. Preserve all requested columns and dates: the bonds versus equities comparison should not lose a date just because the gold ETF has a missing price.",
        "Compute percentage changes before filtering so a gap does not become a one-day return. For each asset `a`, the slice `i+1:` visits only later columns, avoiding self-pairs and duplicates. Drop missing returns for that pair alone. Correlation measures linear co-movement; it needs enough paired observations and variation in both series.",
        "{Asset} and {Peer} have {Paired returns} paired returns and a correlation of {Correlation}. Read the coefficient on a scale from −1 to +1, not as a percentage return. Always compare the counts before comparing two pairs.",
    ),
    "50_benchmark_beta": Reading(
        "Request QQQ and the SPY benchmark on the same adjusted-close panel. The input is intentionally only those two columns: dropping incomplete return pairs later does not require an unrelated asset to be present.",
        "Build returns on sorted dates, then keep the same paired rows for both parts of the slope. Covariance measures how QQQ varies with SPY; dividing it by SPY’s own variance sets the unit to QQQ return per unit of SPY return. A constant benchmark has zero variance and cannot identify a slope.",
        "Using {Paired returns} return pairs from {First return} through {Last return}, the slope is {QQQ beta vs SPY}. In this fitted relationship, a one-percentage-point difference in SPY return corresponds to a {QQQ beta vs SPY}-point difference in fitted QQQ return, not a guaranteed move.",
    ),
    "08_overnight_session": Reading(
        "Each row holds an ordinary SPY open and close. The previous observed close comes from another row: keep its date rather than assuming it was the previous trading session.",
        "`close.shift()` takes the preceding observed close on the sorted panel; `Calendar days` measures elapsed dates, not exchange sessions. Multiply the two gross factors and the open cancels: \\(\\frac{O_t}{C_{t-1}}\\frac{C_t}{O_t}=\\frac{C_t}{C_{t-1}}\\). A missing open prevents the decomposition, but two valid closes still give the direct change.",
        "From the close on {From close date} to the open on {Date}, the price changed {Close to open %}% (calendar days elapsed: {Calendar days}). The session move was {Session %}%. Compounding gives {Compounded %}%, compared with {Close move %}% directly between closes. The arithmetic cannot tell whether an intervening bar was omitted.",
        2,
    ),
    "178_option_spreads": Reading(
        "`expiries[0]` selects the first listed maturity. The `near_strikes()` helper chooses strikes from the listed calls closest to the underlying. Matching puts may be recorded, but cannot determine which calls are compared. The input is not ranked by spread.",
        "Build the quote-validity flag before computing a midpoint: bid must be positive, ask must be finite, and ask must not be below bid. The dollar spread is ask minus bid, but that alone cannot compare cheap and expensive contracts. Dividing by the midpoint scales the width to that contract’s own price. Invalid prices stay visible with no relative spread. In the student edition, a stale, delayed or mismatched quote also stays visible with a reason and no spread.",
        "For the {strike} call expiring {Expiry}, compare the ${bid} bid and ${ask} ask. The full width relative to their average is {Spread / mid %}%. It is the full quoted spread, not the distance from the midpoint to just one side.",
    ),
    "179_option_activity": Reading(
        "The shared chain helper uses one expiration and selects a common set of nearby strike labels for calls and puts. Each input row is one returned contract record with separate volume and open-interest fields. Neither figure tells you whether the trade opened or closed a position.",
        "Validate expiry, side and strike first so duplicate or unidentifiable contracts cannot distort the totals. Grouping by Expiry and Side then keeps calls, puts and maturities separate. Negative or nonfinite counts become unavailable. For a group of `n` rows, `sum(min_count=n)` requires every field in that total to be valid. The adjacent field counts diagnose a blank numerator or denominator. Divide the two totals, not individual ratios: strikes need not have the same open interest.",
        "The {Side} group has {Contracts} contract rows. Volume of {Volume} contracts divided by open interest of {Open interest} gives {Volume / OI} times. Turnover can exceed open interest because contracts can trade repeatedly.",
    ),
    "180_paired_iv": Reading(
        "Start with the first listed expiration and the nearby strikes returned by the chain helper. Both sides carry the same identity fields (expiry and strike) and the provider’s own implied-volatility estimate. Row position alone is not a reliable pairing key.",
        "`pivot()` pairs the call and put by expiry and strike. `reindex()` keeps both columns even if one side is absent. `iv_percentages()` preserves finite positive readings in percent but removes near-zero readings from its comparison series. Subtracting the two screened readings gives percentage points, or a dash when either is unavailable.",
        "At strike {strike} for {Expiry}, reported put IV is {Put IV %}% and call IV is {Call IV %}%. Pair check: {Pair check}. The comparison is {Put minus call pp} percentage points; a dash means no usable gap. The 0.001% screen is a teaching convention, not proof that the vendor is wrong.",
    ),
    "181_iv_term_structure": Reading(
        "Count calendar days from the New York date to each listed expiration and discard nonfuture dates. Score increasing expiry pairs by their combined distance to the two targets, and choose the best pair jointly. The live request keeps the nearest listed call strike independently for each chain before looking at IV.",
        'Validate the calendar day counts before comparing expiries. `frame["Side"].eq("call")` holds option side constant. Choose the nearest positive strike among calls, breaking ties at the lower strike and refusing duplicate records at the chosen strike. Convert finite positive IV to percent, then sort by actual Days. Read Target as the requested horizon, Days as the horizon that actually exists, and strike as the contract used. The code neither interpolates a 30-day IV nor carries a quote across maturities.',
        "For the {Target}-day target, the selected contract expires {Expiry}, actually {Days} days away. At strike {strike} against spot {Spot}, the strike is {Strike vs spot %}% away from spot on a signed basis and the reported call IV is {Call IV %}%. The chart uses the screened reading, excluding values at or below 0.001%. Compare maturities using actual days.",
        2,
    ),
    "15_bar_audit": Reading(
        "`keepna=True` asks history to retain missing rows supplied by the provider. Keeping all five OHLCV fields is essential: a plausible close alone cannot reveal a high below the open, a missing low or a negative volume.",
        "The numeric copy lets bad text become missing without rewriting the original evidence. Check the date as well: 2024-02-29 is real; 2025-02-29 is not. `duplicated(keep=False)` marks every occurrence of a repeated label. Unlike a return calculation, the audit keeps each bad row and joins all its reasons. “OK” is an internal consistency check, not an exchange-calendar certification.",
        "For {Date}, check whether open {Open} and close {Close} sit between low {Low} and high {High}. The combined audit reads “{Audit}”. The price move status is {Price move status}. Keep a quarantined date in the grid so the calculation does not jump over it.",
    ),
    "14_calendar_alignment": Reading(
        "SPY trades in the US, while 069500.KS trades in Korea. Downloading the two closes together retains dates present in either series. Comparing date labels with `ignore_tz=True` does not make the two exchanges close at the same instant.",
        "`daily_panel()` validates and sorts the date labels. After screening for positive, finite prices, `notna()` flags each usable close. Start every row at “neither”, then assign labels using `&` (both conditions) and `~` (not). Forward-filling would turn a stale close into a false paired observation.",
        "On {Date}, SPY is {SPY} and 069500.KS is {069500.KS}; the coverage label is “{Coverage}”. Check which closes are usable, not the numerical difference between these prices: the two listings use different currencies.",
        4,
    ),
    "16_lagged_volume": Reading(
        "The input contains daily share volume, not dollar turnover or cumulative volume for the month. Keeping the dated history allows each observation to be compared with its own trailing baseline instead of a single average across the entire sample.",
        "Read `shift(1).rolling(5)` from left to right: first move yesterday’s value onto today’s row, then take the median of that row and the four preceding shifted values. Today’s volume is therefore only in the numerator. Requiring all five observations and a positive median prevents an incomplete or zero baseline from producing a multiple. If explicit session labels are present, filter to regular completed rows before shifting; keep the other rows visible without a multiple.",
        "On {Date}, divide {Volume} shares by the prior five-bar median of {Prior median} shares. The result is {Volume multiple} times baseline, not {Volume multiple}% above baseline. A multiple of one means exactly typical by this measure.",
    ),
    "18_research_scorecard": Reading(
        "Download one adjusted-close panel for all four ETFs, then select the price field and restore the requested columns. SPY stays in the panel as both an asset and the benchmark. No ticker gets to extend its own window backwards to replace a missing observation.",
        "`tail(21)` fixes the dates before the ticker loop. A price passes `good` only if it is finite and positive; `n == 21` gates both the endpoint return and the standard deviation of the 20 adjacent returns. A missing interior price therefore blocks even an apparently calculable endpoint return. After the loop, subtract SPY’s endpoint return for excess and subtract its daily returns before computing tracking error. A failed benchmark removes both relative metrics but does not erase valid absolute results.",
        "{Ticker} has {Usable closes} usable closes and status “{Status}”. Its 20-interval return is {20-interval return %}%, while its excess versus SPY is {Excess vs SPY pp} percentage points. Tracking error is {Annualized tracking error %}% annualized. It uses the path of daily differences, not merely the difference between endpoint returns.",
        2,
    ),
    "41_peer_valuation": Reading(
        "Each `snapshot()` pairs the last daily close before today’s New York session with the normalized EPS consensus retrieved now. The close and the estimate have different clocks: this is a research snapshot, not what investors necessarily knew at that close. `+1y` means next fiscal year, not the next twelve months.",
        "Read `pe.drop(ticker)` as “leave the company under review out of its own comparison.” The median of the two remaining multiples is their midpoint. Requiring both avoids turning a missing estimate into a different benchmark. Divide the company multiple by that midpoint, subtract one, then multiply by 100; a negative premium is a discount.",
        "At the {Session} close, {Ticker} cost ${Close} per share against estimated EPS of ${FY+1 EPS USD}: {Forward P/E} times earnings. The other two averaged {Other two P/E} times, a relative premium of {Premium %}%. Before treating a discount as an opportunity, check whether slower expected growth or a more capital-intensive business explains it.",
    ),
    "42_price_scenarios": Reading(
        "The low, average and high come from one MSFT estimate table for the same fiscal horizon and reporting basis. They are not three prices and they are not probability bounds. The ordinary close supplies the common comparison price.",
        "Follow the Base pass through the loop: take the mean EPS and multiply by the assumed 25 times earnings to get an implied price. Reverse the equation with `close / multiple` to find the EPS that merely justifies the close. If earnings are absent or negative, a positive P/E valuation is not meaningful; the code leaves it blank.",
        "The {Case} case needs ${Break-even EPS USD} in earnings per share at {Assumed P/E} times just to support ${Close USD}. Applying that multiple to ${FY+1 EPS USD} implies ${Implied USD}, a {Price gap %}% difference. Monitor both inputs: even if the EPS estimate holds up, a lower multiple can erase the apparent upside.",
        2,
    ),
    "43_payout_funding": Reading(
        "The rows are fiscal years, not announcement dates. `reindex(fields)` requests three lines from the same statement. Transposing puts the lines for one year together, so a dividend is not accidentally paired with the previous year’s free cash flow.",
        "Start with free cash flow: capital spending has already been deducted. Reverse the sign of cash paid once to express each payout as a positive use of cash. Subtract dividends first to isolate their coverage, then subtract buybacks. A missing repurchase leaves the final cushion unknown without erasing the dividend calculation.",
        "For {Fiscal end}, ${FCF USD bn}bn of free cash flow less ${Dividends USD bn}bn of dividends left ${After dividend USD bn}bn. Deducting ${Buybacks USD bn}bn of repurchases leaves ${Cash left USD bn}bn. If that cushion shrinks, check capital spending and working capital before concluding the dividend itself is at risk.",
    ),
    "44_earnings_reaction": Reading(
        "One input row is one observed market session. Most have no earnings event; that is expected. The date join puts the announcement on its New York date while preserving ordinary trading days. Both instruments use adjusted bars so a cash distribution is not treated as a price shock.",
        "First verify that the release timestamp belongs to the labelled New York date. The student input uses the supplied close and looks up the scheduled opening by date; a missing row leaves the gap blank. The historical input uses a 16:00 screen and shifts the full observed date panel before filtering to earnings, which can miss a shortened session or skip an absent day. Divide each open by its preceding close, then subtract QQQ’s percentage move. These future prices are outcomes, not forecast inputs.",
        "For the {Date} report, EPS differed from the estimate by {EPS surprise %}%. At the {Next session} open, MSFT had moved {MSFT gap %}% versus {QQQ gap %}% for QQQ: a {Relative gap pp} percentage-point spread. A beat and a weak relative open can coexist. Check guidance and what investors already expected; the gap alone cannot tell you why.",
        3,
    ),
    "45_paper_trade_ticket": Reading(
        "The daily history excludes today in New York. The oldest of the 21 bars supplies the previous close for the first measured range. Only the remaining 20 highs set the trigger. Treat the plan as a rehearsal from the last bar, not an instruction to enter at a stale price.",
        "True range includes jumps from the previous close; the code takes a simple mean, not Wilder smoothing. Entry cost includes the buy fee, while stop proceeds are reduced by the sell fee. Divide the risk budget by that loss per share and available cash by entry cost; round both down and take the smaller number. Zero shares means pass, including when a target fill would not cover fees.",
        "With the assumed ${Trigger USD} entry and {Shares} shares, the “{Exit case}” exit at ${Exit USD} gives a modeled net P/L of ${Net P/L USD}, including {Cost bp/side} bp on each side. Compare that with the ${Risk budget USD} budget. If even this single gap is intolerable, the stop level alone cannot make the position small enough.",
        3,
    ),
    "125_execution_labels": Reading(
        "`auto_adjust=False` preserves both Close and Adj Close. The end date is exclusive. `xs()` selects SPY along the named Ticker level before the dates and three price fields are saved.",
        "Keep today’s signal close on the row. Shift tomorrow’s open and close onto it as outcomes, not features. Multiplying an ordinary open by its own day’s adjustment factor puts the overnight comparison on the same basis as the adjusted close; the two ordinary execution prices already share a basis.",
        "For the {Signal date} signal, the {Trade date} opening buyer paid ${Open USD} and exited at ${Close USD}: {Session bp} bp before fees. Including the preceding adjusted overnight leg gives {Rebuilt bp} bp; compare that with the direct {Next adjusted bp} bp.",
    ),
    "130_trend_tickets": Reading(
        "The shared SPY download keeps ordinary and adjusted prices separate and ends before January 2026. Dates before the evaluation year supply the trailing history rather than an earlier start to the simulated account.",
        "A positive trailing five-session return permits a full-budget order. `tr.account()` sizes it before seeing the next open. The daily-entry call uses the same rows and starts its own cash account; it is not a second position inside the rule account.",
        "At the {Signal date} close the last five sessions returned {Trailing 5d bp} bp. Enter = {Enter}. On {Trade date}, {Shares} of {Requested} requested shares filled. Gross P/L ${Gross USD} less ${Costs USD} in fees left ${Net USD} net and ${Equity USD} in the account.",
        4,
    ),
    "137_forecast_target_audit": Reading(
        "Use the same SPY price window as the fixed-rule lab. A forecast needs earlier labeled observations to fit; the five-day rule does not. Neither account earns training-period profits.",
        "Select training rows by their outcome date, not their feature date. Fit both scalers only on those rows. On the same test features, score both ridge forecasts and the training mean against open-to-close returns. Charge fees only when the pre-sized order fills.",
        "For {Policy}, the last training outcome is {Last fit outcome}, before the first signal on {First signal}. Session RMSE over {Sessions} observations is {Session RMSE bp} bp. The account filled {Fills} round trips and returned {Net return %}% after fees. The error uses all sessions, the account only its fills.",
        4,
    ),
    "72_tail_contributions": Reading(
        "Use adjusted closes for SPY and TLT on the same observed dates. The observation date belongs to the close, not to the time the provider response was collected.",
        "Compute both daily sleeve losses, then form the 60/40 portfolio loss for each date. `empirical_tail()` assigns scenario weights by that portfolio loss. The same weights multiply both sleeve columns; standalone ES deliberately ranks each sleeve again.",
        "At {As of}, {Asset} was {Weight %}% of capital. It lost {Loss in portfolio tail %}% on average within the portfolio tail, contributing {Component ES pp} percentage points to the portfolio ES of {Portfolio ES %}%. Compare {Weighted standalone pp} points using its own worst dates.",
        2,
    ),
    "73_filtered_tail": Reading(
        "Both models consume the same pair of adjusted prices. The forecast is issued after one observed close; the overnight and next daytime changes both belong to the following close-to-close outcome.",
        "Start with the mean squared loss over 20 previous observations. Save each daily volatility before updating with that day’s loss. The raw and filtered windows both end at `As of`; only the column `Loss %` uses the outcome close.",
        "At {As of}, using {Scenarios} past losses and forecast daily volatility of {Forecast vol %}%, the filtered limit was {Filtered VaR %}% and filtered ES was {Filtered ES %}%. On {Outcome date} the actual loss was {Loss %}%. Compare the realized loss with the threshold, not with ES, when counting a breach.",
    ),
    "74_breach_clusters": Reading(
        "Replay the paired prices to rebuild Lab 73’s entire forecast tape. There is no second sampling period and no retuning to match the target hit count.",
        "Count a hit using `loss > VaR`, then shift by one evaluated row to form transitions. For independence, fit the common next-hit rate using transitions only; the first observation has no predecessor. Read a missing rate as unavailable.",
        "For {Model}, {Hits} of {Sessions} losses exceeded VaR versus {Expected hits} expected at 5%. The table has {n01} quiet-to-hit and {n11} hit-to-hit transitions. The coverage LR is {Coverage LR} and the independence LR is {Independence LR}; they answer different questions.",
    ),
    "75_joint_tail_score": Reading(
        "Build both forecasts from one price panel. Do not join unpaired observations, pick only breach dates or select a model after inspecting its best month.",
        "Score the realized percentage loss against each model’s threshold and tail mean. Average the difference on identical dates. For the interval, sample the same dates for both models by resampling the difference itself.",
        "Using blocks of {Block (days)} sessions, the mean filtered-minus-raw score was {Mean difference}, with a 95% interval from {Lower 95%} to {Upper 95%}. The two means were {Filtered mean FZ0} (filtered) and {Raw mean FZ0} (raw) over {Sessions} sessions. Check zero before naming a winner.",
        2,
    ),
    "76_vix_implied_move": Reading(
        "Select the ordinary `Close` field for both ^VIX and ^GSPC. One is an option-implied volatility quote; the other is a cash-index level. Neither needs a dividend adjustment.",
        "Multiply VIX by the square root of 30/365; it is already in percentage units. Divide by 100 only when applying that percentage to the S&P 500 level. A missing input cannot create a point estimate.",
        "At the {Date} close, VIX was {VIX pts} and SPX was {SPX pts}. The 30-day scale was {30d move %}%, or approximately {SPX move pts} SPX points. This calculation does not choose up or down.",
    ),
    "77_kospi_realized_range": Reading(
        "The daily ^KS11 high, low and close belong to the same Korean session. Preserve the exchange-local date and use the ordinary price-index levels, not stock prices or volatility-index quotes.",
        "Start with 21 closes. The first supplies the previous level for the first log return. Both rolling estimates end on the row date. Square each high–low log ratio before averaging; calculate the difference only when both estimates exist.",
        "Through {Date}, the 20-return close estimate was {Close vol %}% annualized versus {Range vol %}% from the corresponding 20 daily ranges. The difference was {Close minus range pp} percentage points; it is not a forecast of the next month.",
    ),
    "78_vkospi_forward_variance": Reading(
        "Read KRED’s KRVKOSPI chart and Naver’s KPI200 closes. An outer join retains dates reported by only one source. The live code checks the named series and fixed-window boundaries rather than substituting an ETF or the broad KOSPI Composite.",
        "Advance the origin date by 30 calendar days, not 30 rows. Student calendar records reveal holes even when no observation row exists. For a scored origin, sum squared percentage log returns after that close through the exact expiry. Multiply by 365/30 before subtracting from the squared origin quote. Inspect Status for every blank.",
        "For the {Origin} quote of {VKOSPI pts}, the target date was {Expiry} (status: {Status}). The path supplied {Returns} returns; implied variance was {Implied var pt²} versus realized variance of {Realized var pt²} squared points. Their difference was {Variance gap pt²} squared points.",
    ),
    "79_vix_at_seoul_close": Reading(
        "Keep the union of KRED’s local Korean dates and the US dates from Yahoo’s ^VIX history. Do not inner-join or forward-fill first: a US-only date may be the right mark for the next Korean note.",
        "Build two lists of dated observations. `merge_asof()` looks backward with `allow_exact_matches=False`. Report the US source date even for a stale match; the four-calendar-day rule masks only the comparison.",
        "For Seoul on {Seoul date}, VKOSPI was {VKOSPI pts}. The most recent prior US closing date was {US close date} ({Age days} calendar days earlier), with VIX at {Last VIX pts}. The Korean-minus-US gap was {Gap pts} volatility points; status: {Status}.",
        2,
    ),
    "182_chain_iv_vs_rv": Reading(
        "The chain comes from `Ticker.option_chain()`. The spot reference time belongs to the underlying, not to each bid or ask. `Ticker.history()` ends before that New York session and supplies ordinary SPY closes, not dividend-adjusted total returns. A daily series cannot establish that every expected exchange session was reported.",
        "Pair both screened IVs, sort the earlier closes, and require every adjacent return in each lookback. Subtract volatilities before calling anything a point gap. For the separate dollar stress, scale RV to the actual expiry and compare terminal intrinsic value with the full ask-side debit.",
        "The {Days to expiry}-day chain had ATM IV of {ATM IV %}%. The {RV window} returns through {RV through} gave {Trailing RV %}% RV: a gap of {IV minus RV pp} points. A ${RV move USD} move from spot gives hypothetical straddle P/L of ${Down case P/L USD} down or ${Up case P/L USD} up. Neither outcome was observed.",
        2,
    ),
    "183_long_straddle": Reading(
        "Select the nearest listed expiry to 30 calendar days within 14–45 days and the strike nearest the chain’s underlying quote. Use regular USD SPY contracts; the lower strike wins a distance tie. A bad quote on the chosen leg does not trigger a search for a cheaper replacement.",
        "Add the call ask, put ask and per-share equivalent of both entry fees. At each assumed terminal spot, subtract this debit from the absolute distance to the strike and multiply by 100. The curve is not a price history.",
        "At an assumed expiry spot of ${Scenario spot USD}, the pair has P/L of ${Straddle P/L USD}. The call and put asks were ${Call ask/share} and ${Put ask/share} per share. The strike is ${Strike USD}; the price hurdles after fees are ${Lower break-even USD} and ${Upper break-even USD}.",
        3,
    ),
    "184_credit_iron_condor": Reading(
        "Choose both wings and both short strikes by distance from SPY spot, not by which premiums look most profitable. Read all four legs from one expiry and retain the actual strikes. Listed strikes need not be equally spaced.",
        "Sell the inner legs at their bids, buy the wings at their asks and deduct four opening fees. At expiry cap each spread liability at its own strike width. Only one side can owe intrinsic value at a given settlement.",
        "At an assumed ${Scenario spot USD}, P/L is ${Condor P/L USD}. The net credit was ${Net credit/share} per share, received for selling the ${Short put K} put and ${Short call K} call against the ${Long put K} and ${Long call K} wings. The package risks up to ${Max loss USD} at expiry.",
    ),
    "185_protective_collar": Reading(
        "Select one listed OTM put below spot and one OTM call above spot at a common maturity. Save their quoted IVs separately from the bid and ask prices. They are fixed-moneyness targets, not a matched-delta volatility surface.",
        "Start every alternative with the same marked shares. The put-only case pays one ask and one fee. The collar pays the put ask, collects the call bid and pays two fees. Subtract the signed hedge cost even when it is a credit.",
        "From a starting mark of ${Spot USD}, a hypothetical finish at ${Scenario spot USD} leaves the shares at ${Shares P/L USD} P/L, the put-protected shares at ${Put-only P/L USD}, and the collar at ${Collar P/L USD}. Its net hedge debit was ${Net hedge debit/share} per share; the wing IV difference was {Put minus call IV pp} points.",
    ),
}
