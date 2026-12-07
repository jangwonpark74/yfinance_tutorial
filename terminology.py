"""Lesson-specific vocabulary: meaning, units and how the example uses the term.

General references (the runnable lab determines each calculation's convention):
https://www.investor.gov/introduction-investing/investing-basics/glossary/exchange-traded-fund-etf
https://scikit-learn.org/stable/glossary.html
https://www.itl.nist.gov/div898/handbook/pmc/section3/pmc324.htm
https://www.bis.org/committees/bcbs/basel-framework/standard/mar/10/inforce/2023-01-01/published/2020-03-27
"""

TERMINOLOGY = {
    "80_weighted_returns": (
        (
            "Return contribution",
            "Opening weight times the asset return, expressed as percentage points of the whole book.",
        ),
        (
            "Adjusted close",
            "A distribution- and split-adjusted price series used for return comparisons, not an executable share price.",
        ),
    ),
    "81_mean_vs_growth": (
        (
            "Geometric growth",
            "The constant compound rate that reproduces the observed wealth change on the chosen time scale.",
        ),
        (
            "Adjusted close",
            "A distribution- and split-adjusted price series used for return comparisons, not an executable share price.",
        ),
    ),
    "82_covariance_bridge": (
        (
            "Cross term",
            "Two times the product of distinct sleeve weights and their covariance.",
        ),
        (
            "Adjusted close",
            "A distribution- and split-adjusted price series used for return comparisons, not an executable share price.",
        ),
    ),
    "83_correlation_worlds": (
        (
            "Marginal volatility",
            "The standard deviation of one asset, unchanged in this correlation experiment.",
        ),
        (
            "Adjusted close",
            "A distribution- and split-adjusted price series used for return comparisons, not an executable share price.",
        ),
    ),
    "94_two_fund_locus": (
        (
            "Opportunity set",
            "All combinations permitted by the weights and assets, whether efficient or not.",
        ),
        (
            "Adjusted close",
            "A distribution- and split-adjusted price series used for return comparisons, not an executable share price.",
        ),
    ),
    "95_expand_feasible_set": (
        (
            "Global minimum variance",
            "The least variance attainable in the stated opportunity set without a return target.",
        ),
        (
            "Adjusted close",
            "A distribution- and split-adjusted price series used for return comparisons, not an executable share price.",
        ),
    ),
    "96_efficient_frontier": (
        (
            "Dominance",
            "At least as much estimated mean at no greater risk, with one comparison strictly better.",
        ),
        (
            "Adjusted close",
            "A distribution- and split-adjusted price series used for return comparisons, not an executable share price.",
        ),
    ),
    "97_return_floor": (
        (
            "Feasibility",
            "Whether at least one allowed mix satisfies the specified return floor.",
        ),
        (
            "Adjusted close",
            "A distribution- and split-adjusted price series used for return comparisons, not an executable share price.",
        ),
    ),
    "98_variance_utility": (
        (
            "Risk aversion",
            "The coefficient charging annual decimal variance against annual decimal mean return.",
        ),
        (
            "Adjusted close",
            "A distribution- and split-adjusted price series used for return comparisons, not an executable share price.",
        ),
    ),
    "99_tangency_rate": (
        (
            "Tangency fund",
            "The risky portfolio defining the steepest positive cash-to-portfolio line among feasible candidates.",
        ),
        (
            "Adjusted close",
            "A distribution- and split-adjusted price series used for return comparisons, not an executable share price.",
        ),
    ),
    "100_capital_allocation_line": (
        (
            "Capital allocation line",
            "Expected return against volatility when only the fraction in one fixed risky fund varies.",
        ),
        (
            "Adjusted close",
            "A distribution- and split-adjusted price series used for return comparisons, not an executable share price.",
        ),
    ),
    "101_two_fund_separation": (
        (
            "Separation",
            "With common inputs, choose a risky fund once and then choose its scale for each investor.",
        ),
        (
            "Adjusted close",
            "A distribution- and split-adjusted price series used for return comparisons, not an executable share price.",
        ),
    ),
    "102_weight_cap": (
        (
            "Binding constraint",
            "A limit which restricts the chosen allocation; restricting candidates need not alter the winner.",
        ),
        (
            "Adjusted close",
            "A distribution- and split-adjusted price series used for return comparisons, not an executable share price.",
        ),
    ),
    "103_implied_premia": (
        (
            "Implied premium",
            "The model compensation for bearing covariance risk in an assumed reference portfolio.",
        ),
        (
            "Adjusted close",
            "A distribution- and split-adjusted price series used for return comparisons, not an executable share price.",
        ),
    ),
    "104_security_market_line": (
        (
            "Market beta",
            "Sensitivity to the selected market proxy, measured by covariance divided by proxy variance.",
        ),
        (
            "Adjusted close",
            "A distribution- and split-adjusted price series used for return comparisons, not an executable share price.",
        ),
    ),
    "105_mean_shrinkage": (
        (
            "Shrinkage target",
            "The common mean toward which the three separate mean estimates are pulled.",
        ),
        (
            "Adjusted close",
            "A distribution- and split-adjusted price series used for return comparisons, not an executable share price.",
        ),
    ),
    "106_premium_uncertainty": (
        (
            "Standard error",
            "Estimated sampling variability of the mean, not the volatility of a single holding-period return.",
        ),
        (
            "Adjusted close",
            "A distribution- and split-adjusted price series used for return comparisons, not an executable share price.",
        ),
    ),
    "107_estimation_window": (
        (
            "Common cutoff",
            "The same last usable observation for competing estimates, regardless of when each history starts.",
        ),
        (
            "Adjusted close",
            "A distribution- and split-adjusted price series used for return comparisons, not an executable share price.",
        ),
    ),
    "108_frozen_risk": (
        (
            "Frozen target",
            "Portfolio proportions chosen on training observations and not re-estimated during evaluation.",
        ),
        (
            "Adjusted close",
            "A distribution- and split-adjusted price series used for return comparisons, not an executable share price.",
        ),
    ),
    "109_portfolio_holdout": (
        (
            "Net terminal wealth",
            "Ending marked account value after funding entry and subsequent rebalances, before final liquidation.",
        ),
        (
            "Adjusted close",
            "A distribution- and split-adjusted price series used for return comparisons, not an executable share price.",
        ),
    ),
    "186_yield_changes": (
        ("Basis point", "One hundredth of a percentage point of quoted yield."),
        (
            "Yield index",
            "A quoted rate in percent, not a bond price or total-return series.",
        ),
    ),
    "187_curve_slope": (
        (
            "Term spread",
            "Long-maturity yield less short-maturity yield on the same date.",
        ),
        (
            "Yield index",
            "A quoted rate in percent, not a bond price or total-return series.",
        ),
    ),
    "188_curve_belly": (
        (
            "Belly",
            "The intermediate maturity, ten years in this three-point comparison.",
        ),
        (
            "Yield index",
            "A quoted rate in percent, not a bond price or total-return series.",
        ),
    ),
    "189_curve_twist": (
        (
            "Steepening",
            "An increase in the long-minus-short spread, whatever its initial sign.",
        ),
        (
            "Yield index",
            "A quoted rate in percent, not a bond price or total-return series.",
        ),
    ),
    "190_parallel_residual": (
        ("Parallel shift", "The same additive change in yield at every maturity."),
        (
            "Yield index",
            "A quoted rate in percent, not a bond price or total-return series.",
        ),
    ),
    "191_discount_dollar": (
        (
            "Discount factor",
            "Present dollars per dollar due at a specified future date.",
        ),
        (
            "Effective annual yield",
            "The decimal rate used to discount one year of cash flow under this model.",
        ),
    ),
    "192_coupon_par": (
        (
            "Par",
            "The $100 face amount repaid at maturity, not necessarily the issue or current price.",
        ),
        (
            "Effective annual yield",
            "The decimal rate used to discount one year of cash flow under this model.",
        ),
    ),
    "193_duration_dv01": (
        (
            "DV01",
            "Approximate dollars lost on this face amount for a parallel one-basis-point increase.",
        ),
        (
            "Effective annual yield",
            "The decimal rate used to discount one year of cash flow under this model.",
        ),
    ),
    "194_convexity_error": (
        (
            "Convexity",
            "Price curvature relative to price, with respect to a decimal change in annual yield.",
        ),
        (
            "Effective annual yield",
            "The decimal rate used to discount one year of cash flow under this model.",
        ),
    ),
    "195_bond_carry": (
        (
            "Pull to par",
            "Change in an ex-coupon bond price as maturity approaches at unchanged yield.",
        ),
        (
            "Effective annual yield",
            "The decimal rate used to discount one year of cash flow under this model.",
        ),
    ),
    "196_liability_strip": (
        (
            "Liability strip",
            "A payment schedule separated into individually discounted cash flows.",
        ),
        (
            "Fixed horizon",
            "On every quote date the example values new five- and ten-year promises rather than aging a dated payment schedule.",
        ),
    ),
    "197_funded_status": (
        (
            "Funded ratio",
            "Asset market value divided by the present value of promised payments.",
        ),
        (
            "Fixed horizon",
            "On every quote date the example values new five- and ten-year promises rather than aging a dated payment schedule.",
        ),
    ),
    "198_surplus_dv01": (
        (
            "Surplus DV01 gap",
            "Asset DV01 minus liability DV01, in dollars per basis point.",
        ),
        (
            "Fixed horizon",
            "On every quote date the example values new five- and ten-year promises rather than aging a dated payment schedule.",
        ),
    ),
    "199_barbell_match": (
        (
            "Immunization",
            "Here, matching present value and first-order sensitivity to a common yield change.",
        ),
        (
            "Fixed horizon",
            "On every quote date the example values new five- and ten-year promises rather than aging a dated payment schedule.",
        ),
    ),
    "200_key_rate_twist": (
        (
            "Key-rate shock",
            "A change to one maturity while other specified curve points stay fixed.",
        ),
        (
            "Fixed horizon",
            "On every quote date the example values new five- and ten-year promises rather than aging a dated payment schedule.",
        ),
    ),
    "201_active_return": (
        (
            "Active return",
            "Manager return minus the policy return on the same observations.",
        ),
        (
            "Policy benchmark",
            "The frictionless daily reset to 60% SPY and 40% IEF used as the comparison book.",
        ),
    ),
    "202_market_capture": (
        (
            "Capture ratio",
            "Ratio of conditional mean manager return to conditional mean benchmark return.",
        ),
        (
            "Policy benchmark",
            "The frictionless daily reset to 60% SPY and 40% IEF used as the comparison book.",
        ),
    ),
    "203_active_payoff": (
        (
            "Batting average",
            "Fraction of all observed intervals won by the manager. Ties, including differences within the numerical tolerance, count in the denominator but not as wins.",
        ),
        (
            "Policy benchmark",
            "The frictionless daily reset to 60% SPY and 40% IEF used as the comparison book.",
        ),
    ),
    "204_tracking_variance": (
        (
            "Tracking variance",
            "Sample variance of aligned manager-minus-benchmark returns in basis points, measured in bp squared.",
        ),
        (
            "Policy benchmark",
            "The frictionless daily reset to 60% SPY and 40% IEF used as the comparison book.",
        ),
    ),
    "205_active_wealth": (
        (
            "Wealth gap",
            "Difference between the two separately compounded account values.",
        ),
        (
            "Policy benchmark",
            "The frictionless daily reset to 60% SPY and 40% IEF used as the comparison book.",
        ),
    ),
    "206_allocation_effect": (
        (
            "Allocation effect",
            "Return from different asset-class weights, with benchmark instruments held fixed.",
        ),
        (
            "Percentage point",
            "One percentage point is a difference of 0.01 in decimal return.",
        ),
    ),
    "207_selection_effect": (
        (
            "Selection effect",
            "Within-sleeve fund return difference aggregated at policy weights.",
        ),
        (
            "Percentage point",
            "One percentage point is a difference of 0.01 in decimal return.",
        ),
    ),
    "208_interaction_effect": (
        (
            "Interaction effect",
            "Active weight times within-bucket fund return difference.",
        ),
        (
            "Percentage point",
            "One percentage point is a difference of 0.01 in decimal return.",
        ),
    ),
    "209_attribution_bridge": (
        (
            "Attribution residual",
            "Observed active return less the sum of the chosen nonoverlapping effects.",
        ),
        (
            "Percentage point",
            "One percentage point is a difference of 0.01 in decimal return.",
        ),
    ),
    "210_linked_attribution": (
        (
            "Terminal linking factor",
            "Prior manager growth multiplied by subsequent benchmark growth.",
        ),
        (
            "Percentage point",
            "One percentage point is a difference of 0.01 in decimal return.",
        ),
    ),
    "211_draw_timing": (
        (
            "Withdrawal timing",
            "Whether the distributed capital participates in the current interval’s return.",
        ),
        (
            "Observed interval",
            "The step between successive dated closes; spending is assessed once per step, not once per year.",
        ),
    ),
    "212_sequence_risk": (
        (
            "Sequence risk",
            "Sensitivity of a cash-flow-paying account to the order of investment returns.",
        ),
        (
            "Observed interval",
            "The step between successive dated closes; spending is assessed once per step, not once per year.",
        ),
    ),
    "213_variable_spending": (
        (
            "Spending base",
            "The opening account value used to authorize a percentage-based distribution.",
        ),
        (
            "Observed interval",
            "The step between successive dated closes; spending is assessed once per step, not once per year.",
        ),
    ),
    "214_cash_runway": (
        (
            "Cash runway",
            "Number of specified payments a ring-fenced cash balance can meet on its own.",
        ),
        (
            "Observed interval",
            "The step between successive dated closes; spending is assessed once per step, not once per year.",
        ),
    ),
    "215_spending_guardrail": (
        (
            "Guardrail",
            "A predeclared threshold that changes authorized distributions when crossed.",
        ),
        (
            "Observed interval",
            "The step between successive dated closes; spending is assessed once per step, not once per year.",
        ),
    ),
    "216_reserve_first": (
        (
            "Dedicated reserve",
            "Capital set aside for an explicitly matched payment rather than included in risky assets.",
        ),
        (
            "Sponsor",
            "The party responsible for meeting the future dollar payments, distinct from the asset manager.",
        ),
    ),
    "217_funding_hurdle": (
        (
            "Funding hurdle",
            "Annual compound growth required to meet a target without additional contributions.",
        ),
        (
            "Sponsor",
            "The party responsible for meeting the future dollar payments, distinct from the asset manager.",
        ),
    ),
    "218_surplus_bridge": (
        (
            "Surplus bridge",
            "A signed reconciliation of asset and liability changes on the same date interval.",
        ),
        (
            "Sponsor",
            "The party responsible for meeting the future dollar payments, distinct from the asset manager.",
        ),
    ),
    "219_funding_buffer": (
        (
            "Funding buffer",
            "Target asset value above the modeled present cost of the promises.",
        ),
        (
            "Sponsor",
            "The party responsible for meeting the future dollar payments, distinct from the asset manager.",
        ),
    ),
    "220_committee_stress": (
        (
            "Joint stress",
            "Simultaneous, specified moves in assets and liability discount rates without an assigned probability.",
        ),
        (
            "Sponsor",
            "The party responsible for meeting the future dollar payments, distinct from the asset manager.",
        ),
    ),
    "221_ticker_news": (
        (
            "Article ID",
            "The identifier returned with one provider news item; it does not establish a unique underlying event.",
        ),
        (
            "Published UTC / Observed UTC",
            "The article's claimed publication time and the later time this request observed the result, each with a UTC offset.",
        ),
        (
            "Ticker tag",
            "An exact provider association with MSFT, distinct from a search match or the article's impact.",
        ),
    ),
    "222_search_sentiment": (
        (
            "Unix seconds",
            "Seconds since 1970-01-01 00:00 UTC; convert to an aware UTC timestamp before comparing times.",
        ),
        (
            "Tone / Score",
            "One-sided matched headline words are +1 or −1; ambiguous, mixed or out-of-scope language gets no score.",
        ),
        (
            "Abstention",
            "No inferred polarity where the small rule lacks adequate evidence. Missing is not a neutral zero.",
        ),
    ),
    "223_news_snapshot": (
        (
            "Exact-title deduplication",
            "Collapses case- and whitespace-equivalent headlines in this snapshot; it does not detect rewritten syndicated stories.",
        ),
        (
            "Scored coverage %",
            "The scored unique recent MSFT-tagged headlines divided by all eligible unique headlines, times 100.",
        ),
        (
            "Mean tone",
            "The average of available +1 and −1 keyword labels, not a calibrated sentiment probability or return forecast.",
        ),
    ),
    "01_first_bars": (
        (
            "Ticker / ETF",
            'A ticker is a provider’s identifier for a traded instrument. SPY identifies an exchange-traded fund (ETF): a fund whose shares trade on an exchange. `yf.Ticker("SPY")` creates the object used to request its data.',
        ),
        (
            "OHLCV / bar",
            "Open, High, Low, Close and Volume summarize one interval. Here each bar covers one exchange session; volume counts traded shares, while High minus Low is a dollar range per share.",
        ),
        (
            "DataFrame / column",
            'A pandas DataFrame is a table with labelled rows and columns. `frame["High"]` selects a whole column; subtracting Low pairs the two prices on each row.',
        ),
    ),
    "02_prices_and_dividends": (
        (
            "Cash dividend",
            "A cash payment per share to eligible holders. The Dividends field records that amount on the provider’s event date; it is dollars per share, not a percentage return.",
        ),
        (
            "Adjusted close",
            "A historical close restated by the provider for corporate actions such as splits and dividends. Its percentage change already reflects those adjustments; adding the cash dividend again double counts it.",
        ),
        (
            "Simple return",
            "The change relative to the preceding price: \\(\\frac{P_t}{P_{t-1}}-1\\). A move from 100 to 102 is 0.02, displayed as 2% after multiplying by 100.",
        ),
    ),
    "03_batch_returns": (
        (
            "Panel / alignment",
            "A panel places several series on common row labels. Aligning by date compares SPY and QQQ on the same labelled row; missing prices remain unknown.",
        ),
        (
            "MultiIndex columns",
            "Columns with more than one label level. The download identifies both a price field and a ticker; selecting Adj Close removes the field level and leaves one column per ticker.",
        ),
        (
            "Vectorized calculation",
            "An operation applied to a whole column or table. `pct_change()` computes each ticker’s return down its own column rather than dividing different tickers across a row.",
        ),
    ),
    "04_weekly_bars": (
        (
            "Resampling",
            "Grouping time-indexed observations into a different frequency. Here daily bars become weekly bars; the original prices are aggregated, not averaged indiscriminately.",
        ),
        (
            "Aggregation rule",
            "The operation used to summarize a group: first Open, maximum High, minimum Low, last Close and summed Volume. Each field answers a different question about the week.",
        ),
        (
            "W-FRI / bucket label",
            "A pandas weekly frequency ending on Friday. The Friday label names the bucket even when that Friday is a holiday; Sessions counts the observed daily bars, including a bar whose close is missing.",
        ),
    ),
    "19_valuations": (
        (
            "P/E multiple",
            "Price-to-earnings ratio: share price divided by earnings per share. A P/E of 20 means 20 units of price per unit of annual EPS, not a 20% return.",
        ),
        (
            "Trailing versus forward",
            "Trailing earnings refer to a past reporting window; forward earnings are estimates for a future window. Comparing the multiples mixes observed and estimated earnings, so check their periods and basis.",
        ),
        (
            "Transpose",
            "Swap rows and columns with `.T`. The lab turns measures listed vertically into columns so one observation can show trailing and forward P/E side by side.",
        ),
    ),
    "20_regional_sector": (
        (
            "Sector / regional universe",
            "A sector groups businesses by broad activity. A regional universe limits the provider’s candidate set first; GB technology constituents need not match a US technology list.",
        ),
        (
            "Constituent / market weight",
            "A constituent is one member of the selected universe. Its reported weight is a fraction of that universe’s market value, not a share of only the displayed eight rows.",
        ),
        (
            "Fraction to percent",
            "Multiply a weight by 100 to display a percentage. A fraction of 0.03 becomes 3%; this conversion does not change the denominator or renormalize the list.",
        ),
    ),
    "21_dividend_screen": (
        (
            "Screen / query",
            "A screen asks the provider for instruments satisfying conditions. Here both the US-region condition and a positive dividend-per-share condition must hold before results are returned.",
        ),
        (
            "Trailing dividend per share",
            "Cash dividends per share reported over the provider’s trailing window. A positive amount establishes a past payment; it does not measure yield or promise the next dividend.",
        ),
        (
            "Boolean AND",
            "A logical combination that is true only when every condition is true. The query’s `and` joins the region test to the dividend test rather than accepting either one alone.",
        ),
    ),
    "09_exchange_sessions": (
        (
            "Regular session",
            "The exchange’s main trading window, separate from premarket and after-hours trading. Session metadata describes scheduled boundaries rather than proving every minute contains a trade.",
        ),
        (
            "Unix timestamp",
            "A count of seconds since the Unix epoch in UTC. Convert it as a timestamp before displaying exchange-local opening and closing times.",
        ),
        (
            "Timezone / UTC offset",
            "A timezone supplies local clock and daylight-saving rules; an offset is its difference from UTC at one instant. Preserve the timezone so a US open is not mistaken for Korean local time.",
        ),
    ),
    "22_eps_basis": (
        (
            "EPS",
            "Earnings per share: earnings allocated to each share under the stated accounting and share-count basis. Match the fiscal horizon and currency before comparing two EPS estimates.",
        ),
        (
            "GAAP",
            "Generally Accepted Accounting Principles. GAAP EPS follows the applicable accounting framework; the lab requests this estimate basis explicitly rather than assuming all EPS fields use it.",
        ),
        (
            "Normalized EPS",
            "An adjusted earnings basis that removes selected items. Definitions can differ across providers and companies; its gap from GAAP EPS is a basis difference, not automatically earnings growth.",
        ),
    ),
    "23_watchlist_events": (
        (
            "Watchlist",
            "A chosen set of tickers monitored together. Fetching their calendars in one workflow does not make every company’s reporting dates or fields identical.",
        ),
        (
            "Earnings calendar",
            "A provider’s scheduled or reported earnings-event information. A future calendar date is a plan or estimate, not proof that results were released then.",
        ),
        (
            "Missing value",
            "An unavailable field, distinct from zero or an event that never occurs. Retain missing dates so the reader can see which tickers still need verification.",
        ),
    ),
    "177_option_chain": (
        (
            "Call / strike / expiry",
            "A call gives its holder the right to buy the underlying at a specified strike price under the contract’s terms. Expiry identifies when that right ends; different strikes and expiries are different contracts.",
        ),
        (
            "Bid / ask / last price",
            "Bid is a quoted buying price, ask a quoted selling price, and last price the latest reported trade. They can have different timestamps; last price need not be executable now.",
        ),
        (
            "IV / open interest",
            "Implied volatility (IV) is the volatility input consistent with an option price under a pricing model. Open interest counts outstanding contracts, rather than contracts traded during this session.",
        ),
    ),
    "17_watchlist": (
        (
            "Snapshot / as-of date",
            "A snapshot is a captured view of data at a collection time. Its latest price session can be earlier than that time; preserve both to describe what the exported watchlist contains.",
        ),
        (
            "CSV",
            "Comma-separated values: a plain-text table suitable for another program. Exported numeric columns keep their units; a CSV file does not supply a live connection to Yahoo.",
        ),
        (
            "Data provenance",
            "The record of where observations came from and when they were collected. Source mode and UTC capture time let a reader distinguish a saved replay from a fresh request.",
        ),
    ),
    "24_revenue_growth": (
        (
            "Revenue / fiscal year",
            "Revenue is sales recognized during a reporting period. A fiscal year is the company’s accounting year and can end in a month other than December; compare matching fiscal ends.",
        ),
        (
            "YoY growth",
            "Year-over-year growth compares a period with the corresponding period one year earlier: \\(\\frac{S_t}{S_{t-1}}-1\\). Missing the matching prior year leaves growth undefined.",
        ),
        (
            "USD billions",
            "A display scale obtained by dividing dollar amounts by one billion. Scaling both periods changes the displayed amounts but leaves their growth ratio unchanged.",
        ),
    ),
    "25_profit_margins": (
        (
            "Gross profit / gross margin",
            "Gross profit is revenue less cost of revenue. Dividing gross profit by revenue gives gross margin: 0.40 means 40 cents of gross profit per dollar of sales.",
        ),
        (
            "Operating income / margin",
            "Operating income reflects operating expenses beyond cost of revenue. Operating margin divides that amount by revenue; it is distinct from the net margin after financing and taxes.",
        ),
        (
            "Percentage point (pp)",
            "An absolute difference between percentages. Gross margin of 40% minus operating margin of 25% is 15 percentage points, not a 15% relative change.",
        ),
    ),
    "26_liquidity": (
        (
            "Current assets / liabilities",
            "Assets expected to be realized or used, and obligations expected to be settled, within the operating cycle or usual short-term reporting horizon. These are balance-sheet stocks at a date, not annual cash flows.",
        ),
        (
            "Working capital",
            "Current assets minus current liabilities. This lab displays the dollar difference in billions; a positive balance alone does not establish that all assets can quickly become cash.",
        ),
        (
            "Current ratio",
            "Current assets divided by current liabilities. Assets of 120 and liabilities of 80 give 1.5 times coverage; the ratio has no dollar unit and needs a positive denominator here.",
        ),
    ),
    "27_free_cash_flow": (
        (
            "Operating cash flow (OCF)",
            "Cash generated or consumed by operating activities during the reporting period. It differs from accounting profit because recognition timing and noncash items differ.",
        ),
        (
            "Capital expenditure / capex",
            "Spending on long-lived assets. The saved cash-flow table records expenditure as a negative cash flow, so reconstructed free cash flow adds that signed amount to OCF.",
        ),
        (
            "Free cash flow / reconciliation",
            "In this lab, OCF plus signed capex. Reconciliation subtracts the provider’s reported free cash flow from that reconstruction; zero means these lines agree under this convention.",
        ),
    ),
    "28_share_dilution": (
        (
            "Basic weighted-average shares",
            "The average ordinary share count used for basic EPS over a reporting period, weighted by time outstanding. It is not necessarily the share count at fiscal year-end.",
        ),
        (
            "Diluted weighted-average shares",
            "The EPS denominator after including dilutive potential shares under the reporting rules. The difference from basic average shares measures the additional shares in this denominator.",
        ),
        (
            "Dilution gap",
            "Diluted minus basic weighted-average shares, divided by basic shares for the percentage. A 5% gap describes the denominator difference, not a directly observed 5% stock-price loss.",
        ),
    ),
    "29_cash_conversion": (
        (
            "Net income",
            "Accounting profit for the reporting period after relevant expenses and taxes. It includes accruals and noncash items, so it need not equal operating cash flow.",
        ),
        (
            "Cash conversion ratio",
            "Here, operating cash flow divided by positive net income for the same fiscal end. A ratio above one means more operating cash than reported profit in that period, without proving recurring quality.",
        ),
        (
            "Outer join",
            "Combine two tables while retaining labels present on either side. Joining by fiscal end preserves unmatched statement years instead of pairing unrelated column positions.",
        ),
    ),
    "30_sales_estimates": (
        (
            "Consensus / horizon",
            "Consensus summarizes analysts’ forecasts for a specified future reporting period. Keep that horizon attached to the revenue estimate; next-quarter and next-year sales are not comparable amounts.",
        ),
        (
            "Estimate dispersion",
            "The spread between analyst estimates. Here \\(\\frac{\\mathrm{high}-\\mathrm{low}}{\\mathrm{average}}\\) measures the range relative to consensus; it is not a confidence interval or a probability distribution.",
        ),
        (
            "Analyst count",
            "The number of contributors reported for the estimate. A narrow range based on few analysts need not convey the same evidence as a similarly narrow range with broad coverage.",
        ),
    ),
    "31_eps_vintages": (
        (
            "Estimate vintage",
            "A snapshot of an estimate as it stood at an earlier observation time. Current, 7-day-old and 30-day-old EPS vintages describe changing expectations for the same horizon.",
        ),
        (
            "Revision / growth",
            "A revision changes the forecast for a given fiscal period; earnings growth compares different fiscal periods. This lab studies revisions while holding the GAAP basis and horizon fixed.",
        ),
        (
            "EPS-unit change",
            "Current EPS estimate minus an earlier estimate, in currency per share. This subtraction stays interpretable near zero, where dividing by the earlier EPS can produce unstable percentages.",
        ),
    ),
    "32_revision_breadth": (
        (
            "Revision breadth",
            "The balance of upward and downward forecast revisions. Here breadth is \\(\\frac{N_{\\mathrm{up}}-N_{\\mathrm{down}}}{N_{\\mathrm{up}}+N_{\\mathrm{down}}}\\), so +1 means all observed revisions were upward.",
        ),
        (
            "Activity denominator",
            "Upward plus downward revisions in the selected window. No activity gives a zero denominator and undefined breadth, rather than a neutral score of zero.",
        ),
        (
            "Fixed comparison window",
            "The common 30-day period used for both counts. Mixing upward 7-day revisions with downward 30-day revisions would measure different opportunities to revise.",
        ),
    ),
    "33_earnings_surprises": (
        (
            "Earnings surprise / beat",
            "Reported EPS minus the consensus estimate for that quarter on a matching basis. A positive difference is a beat, including when the reported loss is smaller than the estimated loss.",
        ),
        (
            "Absolute-estimate denominator",
            "The surprise is divided by the magnitude of estimated EPS. Actual −0.10 versus estimated −0.20 gives +50%; dividing by the signed estimate would reverse the beat’s direction.",
        ),
        (
            "Reported versus estimated",
            "Reported EPS is the observed release value; estimated EPS is the expectation used for comparison. A saved history is not proof that the expectation was available unchanged before the release.",
        ),
    ),
    "34_rating_mix": (
        (
            "Recommendation buckets",
            "Ordered labels such as strong buy, buy, hold, sell and strong sell. They convey categories, not equally spaced numeric scores.",
        ),
        (
            "Buy share / coverage",
            "Buy plus strong-buy counts divided by the total analyst count in that period. Ten buys out of twenty analysts give 50%; report the headcount alongside the share.",
        ),
        (
            "Completeness requirement",
            "All bucket counts must be available before computing the total. A missing sell count is unknown, so treating it as zero would overstate the measured buy share.",
        ),
    ),
    "35_target_range": (
        (
            "Price target",
            "An analyst’s projected price under a stated horizon and assumptions. The provider’s target summary is an expectations snapshot, not a guaranteed payoff or an executable quote.",
        ),
        (
            "Mean versus median",
            "The mean averages all values; the median is the middle ranked value. Extreme targets can pull the mean away from the median, so keep their labels distinct.",
        ),
        (
            "Target distance",
            "\\(\\frac{P_{\\mathrm{target}}}{P_{\\mathrm{quote}}}-1\\), displayed in percent. A target of 110 against 100 is 10% above the quote; the calculation assigns no probability of reaching it.",
        ),
    ),
    "36_asset_mix": (
        (
            "Asset class",
            "A broad investment category such as stocks, bonds or cash. This lab reads the provider’s categories rather than inferring the fund’s allocation from its name.",
        ),
        (
            "Allocation weight",
            "The portion of the whole fund attributed to a category. A weight of 0.60 becomes 60%; sorting categories does not change these reported shares.",
        ),
        (
            "Renormalization",
            "Dividing returned weights by their own total so they sum to one. The lab avoids this because an incomplete disclosure should not silently become a complete portfolio.",
        ),
    ),
    "37_holdings_concentration": (
        (
            "Holding / concentration",
            "A holding is one portfolio position. Concentration describes how much of the fund sits in its largest positions; the top-holdings response is only a disclosed subset.",
        ),
        (
            "Cumulative weight",
            "A running sum of weights after sorting largest first. Weights of 8%, 6% and 4% give an 18% top-three total, measured against the whole fund.",
        ),
        (
            "Missing versus zero weight",
            "A missing weight is undisclosed; a zero is a reported amount. Keeping them distinct prevents an incomplete running total from appearing fully known.",
        ),
    ),
    "38_sector_tilts": (
        (
            "Benchmark / sector tilt",
            "A benchmark supplies the comparison allocation. Here tilt is QQQ’s sector weight minus SPY’s corresponding weight; positive means more exposure than SPY.",
        ),
        (
            "Overweight / underweight",
            "Relative allocation descriptions. A 30% sector weight versus a 20% benchmark weight is a 10-percentage-point overweight, independent of the sector’s return.",
        ),
        (
            "Label alignment",
            "Match sector names before subtracting weights. An undisclosed sector stays missing; row order and a presumed zero are not reliable substitutes for matching labels.",
        ),
    ),
    "10_symbol_search": (
        (
            "Listing identity",
            "The combination of instrument, exchange and provider symbol. The same company can have several listings, so a company name alone does not identify the security.",
        ),
        (
            "Instrument type",
            "The kind of quoted product, such as equity or ETF. The EQUITY flag narrows candidates but does not verify that a listing is the intended one.",
        ),
        (
            "Search rank",
            "The provider’s ordering of search matches. Rank one means first returned candidate, not the highest-quality investment or necessarily the correct exchange.",
        ),
    ),
    "39_industry_peers": (
        (
            "Industry / peer universe",
            "An industry is a narrower business grouping within a sector. The semiconductors key and US region define which provider peers enter this comparison.",
        ),
        (
            "Industry market weight",
            "A company’s provider-reported share of the industry universe. It is an allocation fraction rather than a valuation multiple or expected return.",
        ),
        (
            "Leader-relative scale",
            "Each visible weight divided by the largest visible weight. A value of 0.5 means half the leader’s weight, not 50% of the entire industry.",
        ),
    ),
    "40_fund_overlap": (
        (
            "Shared exposure",
            "The portion of a matching holding present in both funds. Weights of 7% and 4% contribute the smaller 4% to the documented overlap.",
        ),
        (
            "Partial overlap estimate",
            "The sum of minimum matched weights in the disclosed lists. Holdings outside those lists can add overlap, so the result is not a complete-fund overlap measure.",
        ),
        (
            "Symbol join",
            "Match positions by exact ticker before comparing weights. An absent position in a top-holdings slice is undisclosed, rather than proof that the fund holds zero shares.",
        ),
    ),
    "11_korean_listings": (
        (
            "Exchange suffix / KRW",
            "Yahoo’s `.KS` suffix identifies these Korean listings; KRW is Korean won. Preserve leading zeros in the six-digit identifiers and label the currency of the quoted close.",
        ),
        (
            "Long-form table",
            "A layout with one observation per date and symbol, instead of one ticker per column. `melt()` reshapes the table without changing the underlying prices.",
        ),
        (
            "Per-share versus per-unit price",
            "A stock close prices a share; an ETF close prices a fund unit. Their raw won prices do not directly measure which investment is cheaper or performed better.",
        ),
    ),
    "12_fx_translation": (
        (
            "FX quotation",
            "The units of an exchange rate. `KRW=X` is won per US dollar here, so dividing KRW per share by KRW per USD leaves USD per share.",
        ),
        (
            "Currency translation",
            "Expressing the same observed price in another currency. It does not create a separately traded USD listing or remove foreign-exchange exposure.",
        ),
        (
            "Nonsynchronous observations",
            "Prices carrying the same date label can be recorded at different times. The daily equity and FX conversion is indicative rather than a simultaneous executable dollar quote.",
        ),
    ),
    "05_split_events": (
        (
            "Stock split / split factor",
            "A change in the number of shares per existing share. A 10-for-1 factor describes ten new shares for one old share; it is not a tenfold investment return.",
        ),
        (
            "Corporate action",
            "An issuer event affecting shares or distributions, such as a split or dividend. The action column records the event separately from the price series.",
        ),
        (
            "Historical share basis",
            "The share units used to express past prices. Ordinary Close can already reflect splits even with auto-adjust disabled, so applying the split factor again can distort the history.",
        ),
    ),
    "13_intraday_vwap": (
        (
            "Intraday bar",
            "An observation covering part of a session; here 15 minutes. Its timestamp marks the interval start with an exchange offset, rather than a complete daily close.",
        ),
        (
            "Missing intervals",
            "Expected 15-minute starts from 09:30 through this bar that did not appear. Zero says the prefix is present; it does not say that the whole trading day has finished.",
        ),
        (
            "Typical price",
            "Here (High + Low + Close) / 3 for one bar. It approximates a representative price inside the interval rather than observing every trade price.",
        ),
        (
            "VWAP proxy",
            "A volume-weighted average price approximation: \\(\\frac{\\sum_i P_i V_i}{\\sum_i V_i}\\) within a session. Bar summaries cannot reproduce exact trade-by-trade VWAP.",
        ),
    ),
    "06_cash_distributions": (
        (
            "Distribution ledger",
            "A dated record of cash distributions per share. The historical events here are dated by entitlement (ex-date), not by when the cash was paid.",
        ),
        (
            "Calendar quarter",
            "One of the January–March, April–June, July–September or October–December groups. These buckets need not coincide with a company’s fiscal quarters.",
        ),
        (
            "Cash amount versus yield",
            "Cash per share is a currency amount; yield divides a cash amount by a price. This lab has no price denominator, so its quarterly totals are not yields.",
        ),
    ),
    "07_common_base": (
        (
            "Rebasing / base 100",
            "Divide each series by its value on a shared starting date, then multiply by 100. An index level of 105 means 5% above its own base, regardless of the original share price.",
        ),
        (
            "Common anchor",
            "The first date with positive prices for both funds. Using different starting dates would mix performance measured over different windows.",
        ),
        (
            "Normalized index versus portfolio",
            "Rebased series are comparable performance scales. Displaying two base-100 lines does not combine them into one investment or specify portfolio weights.",
        ),
    ),
    "46_realized_volatility": (
        (
            "Realized volatility",
            "The dispersion of observed returns over a past window, estimated here with sample standard deviation. It measures historical variability rather than predicting a guaranteed future range.",
        ),
        (
            "Rolling window / warm-up",
            "A moving group of the most recent returns. A 20-return estimate needs 20 complete returns, so early dates remain missing instead of using a shorter window.",
        ),
        (
            "Annualization",
            "Rescaling daily volatility by the square root of 252 under a conventional time-scaling assumption. Multiply by 100 for percent; this is not multiplication of returns by 252.",
        ),
    ),
    "47_drawdown": (
        (
            "Running peak",
            "The highest adjusted price observed up to the current date. It uses past and current prices rather than a future maximum.",
        ),
        (
            "Drawdown",
            "\\(\\frac{P_t}{\\max_{s\\le t}P_s}-1\\). A price of 80 after a peak of 100 is a −20% drawdown; a new peak has zero drawdown.",
        ),
        (
            "Recovery asymmetry",
            "The gain needed to regain a peak differs from the preceding loss. Recovering from 80 to 100 requires 25%, even though falling from 100 to 80 lost 20%.",
        ),
    ),
    "48_true_range": (
        (
            "True range",
            "\\(\\max\\left(H_t-L_t,\\lvert H_t-C_{t-1}\\rvert,\\lvert L_t-C_{t-1}\\rvert\\right)\\). Including prior Close captures overnight gaps that the intraday high-low range can miss.",
        ),
        (
            "ATR / simple rolling average",
            "Average True Range smooths true ranges. This lab uses a simple average of 14 complete ranges in dollars per share; other ATR implementations can use different smoothing.",
        ),
        (
            "Lag / shift",
            "Moving an observation to a later row so the current row can access an earlier value. `shift(1)` aligns the previous observed close with today’s High and Low.",
        ),
    ),
    "49_return_correlation": (
        (
            "Pearson correlation",
            "A unitless measure of linear co-movement, ranging from −1 to +1 when defined. It compares return movements, rather than the dollar levels of different funds.",
        ),
        (
            "Pairwise complete observations",
            "Dates on which both series have usable returns. Each pair can have a different count; the lab reports that count alongside its correlation.",
        ),
        (
            "Undefined correlation",
            "Correlation needs enough observations and nonzero variation. A missing result is not evidence of zero dependence or proof of diversification.",
        ),
    ),
    "50_benchmark_beta": (
        (
            "Beta",
            "The fitted sensitivity of an asset’s returns to benchmark returns: covariance(asset, benchmark) / variance(benchmark). Beta 1.2 describes a slope, not a promised 1.2% return.",
        ),
        (
            "Covariance",
            "A measure of joint deviations from the two series’ means. Using the same complete return pairs in numerator and denominator keeps the slope’s sample consistent.",
        ),
        (
            "Benchmark variance",
            "The dispersion of benchmark returns squared. A constant benchmark gives zero variance, so it cannot identify a meaningful beta.",
        ),
    ),
    "08_overnight_session": (
        (
            "Close-to-open return",
            "\\(\\frac{O_t}{C_{t-1}}-1\\). This is an overnight leg if the sessions are consecutive on the exchange. A weekend or holiday can extend the calendar span, but so can a missing bar.",
        ),
        (
            "Session return",
            "\\(\\frac{C_t}{O_t}-1\\). It measures the open-to-close move during the regular session and excludes the preceding overnight gap.",
        ),
        (
            "Gross return factor",
            "One plus a simple return. Multiply the opening-gap and session factors to reconstruct the price change between the two observed closes: \\((1+r_{\\mathrm{gap}})(1+r_{\\mathrm{session}})-1\\).",
        ),
    ),
    "178_option_spreads": (
        (
            "Bid-ask spread / midpoint",
            "The quoted ask minus bid is the spread; their average is the midpoint. A bid of 2 and ask of 2.20 give a 0.20 spread around a 2.10 midpoint.",
        ),
        (
            "Relative spread",
            "Spread divided by midpoint, shown as a percentage. It compares quoted friction across options with different premium levels; the midpoint is not a guaranteed fill.",
        ),
        (
            "Crossed / invalid quote",
            "An ask below bid is crossed, and a missing or nonpositive bid fails this lab’s usability rule. Such rows stay visible with undefined spread percentages.",
        ),
    ),
    "179_option_activity": (
        (
            "Volume versus open interest",
            "Volume counts contracts traded during the reported session; open interest counts outstanding contracts at its reporting time. They measure activity and existing positions at different clocks.",
        ),
        (
            "Turnover proxy",
            "Here total disclosed volume divided by total disclosed open interest for a selected side and strike slice. Contracts can trade repeatedly, so a ratio above one is possible.",
        ),
        (
            "Call / put side",
            "Calls and puts are distinct contract groups. Compare their totals within the same selected strike neighbourhood, without interpreting volume as uniquely bullish or bearish positioning.",
        ),
    ),
    "180_paired_iv": (
        (
            "Implied volatility (IV)",
            "A model-implied annualized volatility consistent with an option quote. A fractional IV of 0.25 is displayed as 25%; it is not an observed next-day return.",
        ),
        (
            "Matched contract pair",
            "A call and put sharing the same strike and expiry. Matching these dimensions avoids confusing a strike or maturity difference with a put-versus-call IV difference.",
        ),
        (
            "IV gap in percentage points",
            "Put IV minus call IV after percent conversion. IVs of 27% and 25% differ by 2 percentage points, rather than by 2% relative to call IV.",
        ),
    ),
    "181_iv_term_structure": (
        (
            "Term structure",
            "How a measure varies across maturities. Here it compares selected near-spot call IVs across listed expiries, rather than tracking one contract through time.",
        ),
        (
            "Calendar days to expiry",
            "The elapsed-date distance from the observation date to expiry, including weekends. A target of 7 days need not have an exactly seven-day listed contract.",
        ),
        (
            "Near-spot strike",
            "The listed strike closest to the underlying price in that chain. Choosing it before reading IV prevents selection based on whichever quote gives a preferred conclusion.",
        ),
    ),
    "15_bar_audit": (
        (
            "Data-quality flag",
            "A recorded reason an observation may be unusable. The lab retains rows with missing fields, invalid prices, negative volume or duplicate dates so problems remain inspectable.",
        ),
        (
            "Finite value",
            "A number that is neither missing nor positive or negative infinity. Merely having a numeric type does not make a price or volume usable.",
        ),
        (
            "OHLC geometry",
            "The consistency relationship that Low cannot exceed High and Open and Close must lie within that range. Passing these checks does not independently verify the provider’s prices.",
        ),
    ),
    "14_calendar_alignment": (
        (
            "Union versus intersection",
            "A union keeps dates supplied by either market; an intersection keeps dates supplied by both. Retaining the union exposes US-only and Korea-only observations.",
        ),
        (
            "Forward fill",
            "Carrying the most recent value into a missing date. The lab avoids it because a repeated old close would manufacture a price observation on a market holiday.",
        ),
        (
            "Calendar-date alignment",
            "Matching date labels rather than simultaneous trading instants. Korean and US sessions with the same label still occur at different times.",
        ),
    ),
    "16_lagged_volume": (
        (
            "Lagged baseline",
            "A reference calculated from observations strictly before the day being evaluated. Shifting volume first keeps today’s activity from changing its own comparison level.",
        ),
        (
            "Rolling median",
            "The middle ranked value in a moving window. The previous five volumes provide a baseline less sensitive to one large day than their arithmetic mean.",
        ),
        (
            "Relative volume",
            "Current volume / positive prior median volume. A value of 1.5 means 50% more shares than the baseline, rather than a 1.5% price increase.",
        ),
    ),
    "18_research_scorecard": (
        (
            "Coverage gate",
            "A requirement that data be complete and usable before performance is calculated. Here 21 finite positive prices are required for a comparable 20-interval return.",
        ),
        (
            "Common evaluation window",
            "The same final 21 panel dates for every asset. Selecting each asset’s last 21 available prices separately could compare different periods.",
        ),
        (
            "Excess return in pp",
            "Asset return minus SPY return in percentage points on that window. It remains undefined when the asset or benchmark fails coverage; missing performance is not a zero score.",
        ),
    ),
    "51_log_compounding": (
        (
            "Log return",
            "The natural logarithm of a price ratio: \\(\\log\\!\\left(\\frac{P_t}{P_{t-1}}\\right)\\), equivalently `log1p(simple_return)`. Log returns add across consecutive intervals, while simple returns generally do not.",
        ),
        (
            "Compounding",
            "Multiplying successive growth factors to follow accumulated wealth. A 10% rise followed by a 10% fall gives \\(1.10\\times0.90-1=-1\\%\\), despite the simple returns summing to zero.",
        ),
        (
            "Log-to-simple conversion",
            "Exponentiate the sum of log returns and subtract one to recover compounded simple return. `expm1()` performs that conversion accurately even for small inputs.",
        ),
    ),
    "52_growth_drag": (
        (
            "Arithmetic mean return",
            "The sum of daily simple returns divided by their count. It describes an average one-period observation rather than the constant rate that reproduces the compounded path.",
        ),
        (
            "Geometric growth rate",
            "The constant per-period rate matching compounded growth. Here it is \\(\\exp\\!\\left(\\overline{r_{\\log}}\\right)-1\\); variability usually puts it below the arithmetic mean.",
        ),
        (
            "Growth drag / basis point (bp)",
            "The arithmetic mean minus geometric growth, displayed in basis points. One bp is 0.01 percentage point, so multiplying a fractional return by 10,000 converts it to bp.",
        ),
    ),
    "53_payoff_expectancy": (
        (
            "Win rate",
            "The share of all observed days with a positive return. Flat days remain in the denominator here, so the positive-day and negative-day frequencies need not sum to one.",
        ),
        (
            "Conditional payoff",
            "The average return within positive days or within negative days. These conditional averages describe move sizes separately from how often each type occurs.",
        ),
        (
            "Expectancy",
            "Frequency-weighted average payoff: \\(p_+\\bar r_+ + p_-\\bar r_-\\). A high win rate alone can coexist with a negative average payoff.",
        ),
    ),
    "54_downside_deviation": (
        (
            "Downside deviation",
            "The square root of the average squared shortfall below a target. This lab uses zero as the target and averages over all days, assigning zero shortfall to nonnegative returns.",
        ),
        (
            "Lower partial moment",
            "A moment using only outcomes below a threshold. Squaring the shortfall gives a second lower partial moment; taking its square root restores return units.",
        ),
        (
            "Target versus mean",
            "Downside deviation is measured around the target, while standard deviation is measured around the sample mean. They answer different questions and can differ even with identical observations.",
        ),
    ),
    "55_tail_losses": (
        (
            "Loss / quantile",
            "Here loss is the negative of daily return, so a −2% return becomes a +2% loss. The 95th percentile locates a high-loss cutoff in the observed sample.",
        ),
        (
            "Value at Risk (VaR)",
            "A loss quantile at a stated confidence and horizon. Here historical one-day 95% VaR marks a sample threshold; it is neither the maximum possible loss nor a guaranteed limit.",
        ),
        (
            "Expected shortfall / tail mean",
            "A summary of loss severity beyond the quantile. This example averages sample losses at or above VaR, including ties; this empirical convention can differ from formal quantile-weighted expected shortfall in discrete samples.",
        ),
    ),
    "56_multiday_loss": (
        (
            "Holding-period return",
            "The compounded return between two endpoints. A five-interval return uses \\(\\frac{P_t}{P_{t-5}}-1\\), rather than adding five simple percentages.",
        ),
        (
            "Overlapping windows",
            "Successive five-interval returns share most of their daily observations. Their count therefore overstates the number of independent five-day experiences.",
        ),
        (
            "Square-root time rule",
            "A conventional volatility scaling rule under restrictive assumptions. It does not generally convert a one-day loss quantile into the actual five-day loss quantile measured here.",
        ),
    ),
    "57_underwater_duration": (
        (
            "Underwater state",
            "An adjusted price below its running historical peak. Being underwater describes the path relative to that peak rather than whether the latest daily return was negative.",
        ),
        (
            "Drawdown duration",
            "The consecutive number of observed dates below the running peak. The counter resets when price equals or exceeds the peak; it counts sessions, not calendar days.",
        ),
        (
            "Unrecovered spell",
            "An underwater stretch still ongoing at the sample end. Its observed length is a lower bound on eventual duration because the sample has not observed recovery.",
        ),
    ),
    "58_ulcer_index": (
        (
            "Ulcer Index",
            "The root mean square of percentage drawdowns from running peaks. It combines repeated underwater observations with their depth, rather than measuring only the single worst drawdown.",
        ),
        (
            "Root mean square (RMS)",
            "Square values, average them, then take the square root. Squaring gives deep drawdowns more influence; the final root returns the measure to percentage-point scale.",
        ),
        (
            "Path risk",
            "Risk that depends on the sequence of returns. Two samples with similar daily volatility can have different drawdown paths and therefore different Ulcer Index values.",
        ),
    ),
    "59_serial_dependence": (
        (
            "Autocorrelation",
            "Correlation between a series and a lagged copy of itself. Lag-one return autocorrelation compares a day’s return with the preceding observed day’s return.",
        ),
        (
            "Lag / overlap count",
            "A lag is the number of observation steps separating two values. Longer lags leave fewer matched pairs, so retain the count alongside the estimated correlation.",
        ),
        (
            "Serial dependence",
            "A relationship between observations at different times. Near-zero linear autocorrelation does not establish independence or rule out relationships in squared or absolute returns.",
        ),
    ),
    "60_variance_ratio": (
        (
            "Variance ratio",
            "Here variance of five-day log-return sums divided by five times daily log-return variance on the included dates. A value near one is consistent with linear variance scaling in this sample.",
        ),
        (
            "Disjoint blocks",
            "Consecutive groups that share no observations. The lab uses complete five-return blocks and discards the incomplete remainder, keeping numerator and denominator on the same dates.",
        ),
        (
            "Descriptive statistic versus test",
            "A descriptive ratio reports the observed sample relationship. Without a specified sampling distribution or robust test procedure, departure from one alone is not statistical rejection.",
        ),
    ),
    "61_ewma_forecast": (
        (
            "EWMA",
            "Exponentially Weighted Moving Average: a recursive average giving progressively less weight to older observations. In this lab the averaged quantity is squared return, used to forecast variance.",
        ),
        (
            "Variance versus volatility",
            "Variance is measured in squared-return units; volatility is its square root. Compare like units when displaying a forecast and the next observed move.",
        ),
        (
            "Forecast alignment",
            "Attach an estimate formed from information through today to its later target session. A forecast that includes its own target return would use information unavailable at prediction time.",
        ),
    ),
    "62_vol_clustering": (
        (
            "Volatility clustering",
            "The tendency of large absolute moves to occur near other large moves. A market can show clustering even when signed returns have little lag-one correlation.",
        ),
        (
            "Signed versus absolute return",
            "Signed return records direction and size; absolute return keeps size only. A +2% day and a −2% day have opposite signed returns but identical absolute moves.",
        ),
        (
            "Magnitude persistence",
            "A relationship between today’s absolute move and the preceding day’s absolute move. The lab estimates that relationship descriptively, rather than treating it as a directional signal.",
        ),
    ),
    "63_robust_scale": (
        (
            "Robust scale",
            "A variability estimate designed to be less sensitive to extreme observations. Comparing it with standard deviation shows how strongly large sample moves influence the usual scale estimate.",
        ),
        (
            "Median absolute deviation (MAD)",
            "The median of \\(\\lvert r_i-\\operatorname{median}(r)\\rvert\\). It measures typical distance from the median rather than averaging squared distances from the mean.",
        ),
        (
            "Normal-consistent scaling",
            "Multiplying MAD by about 1.4826 makes it comparable to standard deviation for a normal population. This calibration does not establish that the observed returns are normally distributed.",
        ),
    ),
    "64_partial_variance": (
        (
            "Downside / upside semivariance",
            "Here the average squared negative or positive return around a zero target. They split squared movement by sign rather than by deviation from the sample mean.",
        ),
        (
            "Squared-move share",
            "Negative or positive squared returns divided by total squared returns. The two shares reconcile to the full squared movement when total movement is positive.",
        ),
        (
            "Uncentered second moment",
            "The average of squared returns without subtracting the mean. It equals variance plus squared mean under matching population conventions, so it should not be casually labelled sample variance.",
        ),
    ),
    "65_bipower_proxy": (
        (
            "Quadratic variation proxy",
            "Here the sum of squared daily log returns. Squaring makes large individual moves contribute heavily; daily observations provide only a coarse proxy for finer-scale price variation.",
        ),
        (
            "Bipower variation proxy",
            "A scaled sum of adjacent absolute-log-return products. Pairing neighbouring moves changes sensitivity to isolated extremes; the lab also applies a finite-sample correction.",
        ),
        (
            "Positive gap share",
            "The positive part of quadratic minus bipower variation, divided by quadratic variation. With daily closes it is an illustration, rather than a statistically identified fraction of jumps.",
        ),
    ),
    "66_hac_precision": (
        (
            "Standard error (SE)",
            "An estimate of uncertainty in a statistic such as mean return. It is different from daily return volatility: increasing the sample can reduce uncertainty in the mean without shrinking daily moves.",
        ),
        (
            "HAC / IID",
            "Heteroskedasticity and Autocorrelation Consistent estimation allows certain changing-variance and serial-dependence patterns. The IID comparison assumes independent, identically distributed observations; both SEs describe the mean in bp.",
        ),
        (
            "Bandwidth / Bartlett weights",
            "Bandwidth selects the largest included autocovariance lag. Bartlett weights decrease with lag, tapering distant contributions; the lab uses five lags as an illustrative choice.",
        ),
    ),
    "67_block_bootstrap": (
        (
            "Bootstrap",
            "Repeatedly resampling observed data to approximate how a statistic varies. Each replication here computes a new mean from resampled return blocks, rather than generating a new market history from a fitted price model.",
        ),
        (
            "Circular block",
            "A run of consecutive observations whose index can wrap from the sample end to its start. Sampling blocks preserves some local dependence that resampling individual days would discard.",
        ),
        (
            "Bootstrap percentile interval",
            "Lower and upper quantiles of the resampled means. Its interpretation depends on block length and resampling assumptions; it is not a guaranteed range for future returns.",
        ),
    ),
    "68_tail_dependence": (
        (
            "Empirical decile threshold",
            "A cutoff estimated from the sample, such as each asset’s lowest 10% of returns. Each ETF gets its own threshold rather than sharing SPY’s numerical loss cutoff.",
        ),
        (
            "Tail co-exceedance",
            "How often another asset crosses its own tail threshold on SPY’s tail dates. This is a finite-threshold conditional frequency, not an estimate of a limiting tail-dependence coefficient.",
        ),
        (
            "Conditional denominator",
            "Only SPY tail dates enter the denominator. A 30% conditional frequency therefore differs from saying that both funds fall into their tails on 30% of all dates.",
        ),
    ),
    "69_downside_beta": (
        (
            "Downside / upside beta",
            "A benchmark-response slope estimated separately on negative-SPY and positive-SPY days. Each subsample has its own means, covariance, variance and observation count.",
        ),
        (
            "Conditional sensitivity",
            "A relationship measured only when a condition holds. A downside beta describes co-movement on benchmark-down days, not the probability or size of a crash.",
        ),
        (
            "Subsample uncertainty",
            "Splitting the data leaves fewer observations behind each slope. A difference between upside and downside estimates can be sensitive to the chosen window and extreme days.",
        ),
    ),
    "70_hedge_validation": (
        (
            "Hedge ratio",
            "The benchmark exposure used to offset part of another asset’s movement. Here a QQQ-to-SPY beta is fitted on the earlier half and held fixed for later evaluation.",
        ),
        (
            "Residual return",
            "Asset return minus the fitted hedge ratio times benchmark return in this exercise. The remaining move need not be risk-free, independent or profitable after financing and trading costs.",
        ),
        (
            "Holdout",
            "Later observations reserved for evaluation rather than coefficient fitting. Comparing raw and residual volatility there tests whether the earlier hedge estimate transfers to unseen dates.",
        ),
    ),
    "84_weight_drift": (
        (
            "Portfolio sleeve",
            "One asset’s portion of a portfolio. Its value changes with that asset’s compounded return even when no shares are traded.",
        ),
        (
            "Weight drift",
            "The change in each sleeve’s share of total portfolio value as assets perform differently. An initially equal allocation generally stops being equal without rebalancing.",
        ),
        (
            "Value normalization",
            "Divide each current sleeve value by the sum of all sleeve values. This produces current weights that sum to one, rather than continuing to apply the initial weights.",
        ),
    ),
    "85_rebalance_paths": (
        (
            "Daily rebalancing",
            "Restoring target weights every session in the illustration. Compounding daily equal-weight portfolio returns represents a different holdings path from leaving the original shares untouched.",
        ),
        (
            "Buy and hold",
            "Keep the initial asset quantities while values and weights drift. For equal initial dollars, portfolio growth is the average of separately compounded sleeve growth factors.",
        ),
        (
            "Rebalancing effect",
            "The difference between the two wealth paths under the sample’s return sequence. It depends on co-movement and trends and is not a guaranteed bonus; this comparison omits trading frictions.",
        ),
    ),
    "86_inverse_vol_weights": (
        (
            "Inverse-volatility weight",
            "An allocation proportional to 1 / estimated volatility, normalized to sum to one. An asset with half another’s volatility gets twice its unnormalized weight.",
        ),
        (
            "Capital versus risk weight",
            "Capital weight is the fraction of invested money; risk contribution also depends on covariance with the portfolio. Inverse volatility alone does not ensure equal risk contributions with correlated assets.",
        ),
        (
            "Full-window estimate",
            "A statistic fitted on all sample dates. These weights illustrate allocation mathematics; applying them retrospectively would use information unavailable at the sample’s start.",
        ),
    ),
    "87_euler_risk": (
        (
            "Marginal risk",
            "The change in portfolio volatility for a small increase in an asset weight, holding other weights fixed. It depends on the asset’s covariance with the whole portfolio.",
        ),
        (
            "Euler risk contribution",
            "Asset weight times marginal volatility. Because volatility is homogeneous of degree one, these contributions sum to portfolio volatility under the stated calculation.",
        ),
        (
            "Negative contribution",
            "An asset can reduce total volatility through negative covariance with the portfolio. Its risk contribution can therefore be negative even when its capital weight is positive.",
        ),
    ),
    "88_diversification_ratio": (
        (
            "Diversification ratio",
            "Weighted average standalone asset volatility divided by portfolio volatility. It compares the sum of individual risk scales with their combined risk under one covariance estimate.",
        ),
        (
            "Covariance effect",
            "Co-movement changes portfolio volatility without changing standalone volatilities. Less-than-perfect positive correlation can make the ratio exceed one for long-only weights.",
        ),
        (
            "Common risk estimate",
            "All displayed stock/bond allocations use the same sample covariance. This isolates the weight comparison, while leaving uncertainty about future covariance unresolved.",
        ),
    ),
    "89_covariance_shrinkage": (
        (
            "Shrinkage target / intensity",
            "Blend sample covariance S with a simpler target D: \\((1-a)S+aD\\). Here D keeps the diagonal variances and sets covariances to zero; a controls the blend.",
        ),
        (
            "Eigenvalue",
            "A variance scale along a matrix’s corresponding eigenvector direction. A very small eigenvalue can make calculations using inverse covariance numerically fragile.",
        ),
        (
            "Condition number",
            "Here the largest eigenvalue divided by the smallest positive eigenvalue. Lower values indicate improved numerical conditioning, without establishing better future investment performance.",
        ),
    ),
    "90_pca_concentration": (
        (
            "PCA",
            "Principal Component Analysis finds orthogonal directions that summarize variation. This lab decomposes the return correlation matrix, so each input series is treated on a standardized scale.",
        ),
        (
            "Explained-variance share",
            "A component’s eigenvalue divided by the sum of eigenvalues. A dominant first component means much of the standardized sample variation lies along one direction.",
        ),
        (
            "Component versus asset",
            "A principal component is a mathematical combination of assets, not a ticker or necessarily a tradable allocation. Explained variance is also distinct from explained future return.",
        ),
    ),
    "91_min_variance": (
        (
            "Minimum-variance portfolio",
            "Weights chosen to minimize portfolio return variance under an estimated covariance matrix. Here there are two assets and the weights must sum to one.",
        ),
        (
            "Long-only constraint",
            "Weights cannot be negative. The unconstrained stock solution is clipped to the feasible interval [0, 1], with the remaining weight assigned to bonds.",
        ),
        (
            "Estimated optimum",
            "The best allocation for this objective and sample estimate. It does not incorporate expected returns, guarantee the smallest future loss, or establish an out-of-sample trading record.",
        ),
    ),
    "92_equal_risk_budget": (
        (
            "Risk budget",
            "A target share of portfolio risk contribution. Equal budgets request equal risk shares, which generally requires unequal capital weights when volatilities and correlations differ.",
        ),
        (
            "Coordinate update / convergence",
            "An iterative solver changes one variable at a time and repeats until its residual is small enough. The lab checks the risk-budget equation and raises an error if it fails to converge.",
        ),
        (
            "Positive definite covariance",
            "A covariance matrix with strictly positive variance in every nonzero direction. The solver requires it here to avoid singular or invalid risk-budget calculations.",
        ),
    ),
    "93_stress_attribution": (
        (
            "Historical stress day",
            "The worst portfolio-return date within the selected sample. It is chosen from the portfolio path, rather than by selecting a different worst day for each asset.",
        ),
        (
            "Return contribution",
            "An asset’s portfolio weight times its return on the selected date. Contributions add to that day’s portfolio return under the stated weights.",
        ),
        (
            "Attribution versus standalone loss",
            "Attribution asks what each sleeve added to the same portfolio event. Summing each asset’s separate historical worst loss would describe a different hypothetical event.",
        ),
    ),
    "110_skip_month": (
        (
            "Momentum",
            "Past cumulative performance used as a descriptive signal. A trailing 252-session return compares two historical endpoints, rather than forecasting an assured continuation.",
        ),
        (
            "Skip-month window",
            "A momentum window ending 21 observed sessions before the current endpoint. The lab retains the same starting price, removing the recent segment from the comparison.",
        ),
        (
            "Session approximation",
            "Using 21 and 252 observations as approximate trading-month and trading-year lengths. They are not exact calendar-month or calendar-year boundaries.",
        ),
    ),
    "111_residual_momentum": (
        (
            "Regression intercept / beta",
            "An intercept captures the fitted constant term; beta captures SPY return sensitivity. They are estimated on older observations before calculating subsequent residuals.",
        ),
        (
            "Residual momentum",
            "The sum of later returns left unexplained by that frozen intercept-and-beta model. It measures a model-relative historical trend rather than proving company-specific alpha.",
        ),
        (
            "Estimation / measurement separation",
            "Use one window to fit exposures and the following window to measure unexpected returns. Fitting on the later window would change what counts as unexpected.",
        ),
    ),
    "112_prior_zscore": (
        (
            "Z-score",
            "Current return minus a reference mean, divided by a reference standard deviation. A score of −2 means two reference standard deviations below the estimated mean.",
        ),
        (
            "Prior-only normalization",
            "Fit the mean and scale using earlier returns, then evaluate today’s return. Shifting the window prevents the unusual observation from changing its own reference.",
        ),
        (
            "Scale versus probability",
            "A z-score is a standardized distance. Without a justified distribution model, a score of −2 does not establish a particular tail probability.",
        ),
    ),
    "113_trend_delay": (
        (
            "Trend signal",
            "A rule that compares price with its trailing moving average to choose exposure. The signal becomes observable only after the prices used in that average are known.",
        ),
        (
            "Execution delay",
            "The interval between observing a signal and the return it is allowed to earn. The lab compares shifted exposure conventions on identical post-warm-up dates.",
        ),
        (
            "Look-ahead bias",
            "Using information that was not available at the modeled decision time. Letting a closing-price signal earn an already completed close-to-close return overstates what could have been implemented.",
        ),
    ),
    "114_breakout_state": (
        (
            "Breakout / price channel",
            "A breakout crosses an earlier high or low boundary. Here the channel is built from prior observations so today’s price cannot redefine the level it is testing.",
        ),
        (
            "Position state",
            "The exposure carried between explicit entry and exit decisions. A day with no fresh signal retains the previous state rather than automatically returning to zero.",
        ),
        (
            "State machine",
            "A rule system whose next state depends on both the current state and an event. Tracking state distinguishes holding a position from merely marking isolated breakout dates.",
        ),
    ),
    "115_path_efficiency": (
        (
            "Path efficiency",
            "Absolute endpoint log movement divided by the sum of absolute daily log movements. The ratio lies between zero and one when defined; a straighter path has a larger value.",
        ),
        (
            "Net versus travelled distance",
            "The endpoint difference measures how far the series ended from its start; accumulated absolute moves measure how far it travelled along the way. Reversals increase travel without necessarily increasing net progress.",
        ),
        (
            "Direction-free statistic",
            "Taking absolute endpoint movement removes its sign. A steady decline can be just as efficient as a steady rise, so a high ratio alone is not a buy signal.",
        ),
    ),
    "116_rank_ic": (
        (
            "Rank information coefficient (IC)",
            "A correlation between signal rankings and subsequent return rankings across assets. Here it asks whether higher trailing-return ranks precede higher forward-return ranks at each evaluation anchor.",
        ),
        (
            "Cross-sectional comparison",
            "A comparison across assets at one date, rather than across many dates for one asset. Only four ETFs support each ranking here, limiting precision.",
        ),
        (
            "Forward horizon / anchor",
            "An anchor is a selected evaluation date; the forward horizon is the later return interval being ranked. Disjoint anchors and a one-close delay define which future observations count.",
        ),
    ),
    "117_state_transitions": (
        (
            "State / calibration threshold",
            "A state is a category assigned by a fixed rule. The lab estimates a median threshold on the initial sample and freezes it before classifying later observations.",
        ),
        (
            "Transition probability",
            "The observed fraction of moves from one state into another on adjacent dates. Each starting state has its own denominator, so counts matter alongside percentages.",
        ),
        (
            "Persistence / Markov interpretation",
            "A high same-state transition frequency indicates observed persistence. A transition table alone does not establish that the current state contains all information relevant to the next state.",
        ),
    ),
    "118_event_study": (
        (
            "Event study",
            "An analysis of outcomes aligned around a defined event. Here an event is a return crossing a downside threshold estimated from earlier data.",
        ),
        (
            "Event window",
            "The observations used to measure the post-event outcome. This lab admits only events with a complete five-session future window and excludes overlapping outcome windows.",
        ),
        (
            "Selection versus causation",
            "Selecting extreme-return dates can reveal conditional sample patterns. It does not prove the event caused the later return or that the pattern will recur.",
        ),
    ),
    "119_factor_attribution": (
        (
            "Factor exposure",
            "A regression coefficient relating an asset’s return to one explanatory return while controlling for the others. These ETF-return proxies are not automatically pure economic risk factors.",
        ),
        (
            "Intercept / alpha",
            "The fitted constant after accounting for the selected factor proxies. It is model- and sample-dependent, rather than proof of manager skill or a risk-free return.",
        ),
        (
            "Mean attribution",
            "Decompose the fitted average return into intercept plus each exposure times its factor’s average return. This accounting identity describes the fitted model, not causal contributions.",
        ),
    ),
    "120_forecast_holdout": (
        (
            "Training versus holdout error",
            "Training error is measured where coefficients were fitted; holdout error is measured on later unused observations. A small training error alone does not establish predictive value.",
        ),
        (
            "Baseline forecast",
            "A simple prediction rule used for comparison. Freeze its training estimate and score it on the same dates as the model to keep the comparison fair.",
        ),
        (
            "Overfitting",
            "Learning sample-specific noise or quirks that do not transfer to later data. A model can outperform in training while failing to improve on a simple baseline in the holdout.",
        ),
    ),
    "121_rolling_origin": (
        (
            "Rolling-origin evaluation",
            "Move the prediction origin forward through time, generating each forecast from observations available before its target. This mimics a sequence of historical forecasting decisions.",
        ),
        (
            "Expanding mean",
            "A reference average updated with all observations available so far. Its sample grows over time instead of using a fixed-length moving window.",
        ),
        (
            "Fold / chronological block",
            "A consecutive group of evaluation dates. Separate 63-session fold errors show whether apparent performance is concentrated in one period rather than stable across periods.",
        ),
    ),
    "122_purged_labels": (
        (
            "Forward label",
            "A supervised-learning outcome measured after a signal date. A five-session label has an end date later than its start, so an old signal can still have an unresolved future outcome.",
        ),
        (
            "Purging",
            "Removing training observations whose label windows overlap the evaluation boundary. This lab requires training outcomes to end strictly before the first test signal date.",
        ),
        (
            "Temporal leakage",
            "Information from the evaluation future entering training. Splitting only on signal dates is insufficient when a training label extends into the test period.",
        ),
    ),
    "123_block_placebo": (
        (
            "Active return",
            "Strategy return minus a reference exposure’s return. Here the comparison is with half exposure, so active return measures the timing difference relative to that benchmark.",
        ),
        (
            "Block sign placebo / null",
            "A reference experiment randomly flips signs of entire return-block sums. Its null assumes an approximate conditional sign symmetry; it is not arbitrary randomization of individual market days.",
        ),
        (
            "Two-sided p-value",
            "The fraction of placebo statistics at least as extreme in absolute size as observed, with a finite-simulation correction. It is not the probability that the trading rule is false or will lose money.",
        ),
    ),
    "126_drift_turnover": (
        (
            "Pretrade weight",
            "An asset’s weight after market returns have changed holdings values but before the next rebalance. Use this drifted weight when calculating how much must be traded.",
        ),
        (
            "Target weight",
            "The desired allocation after rebalancing. Restoring equal weights requires selling relative winners and buying relative laggards according to their current values.",
        ),
        (
            "Turnover convention",
            "A measure of traded notional relative to portfolio value. The shared accounting sums absolute risky-asset trades; it can differ from a half-sum convention, so read the helper before comparing figures.",
        ),
    ),
    "127_cost_sensitivity": (
        (
            "Gross versus net return",
            "Gross return precedes modeled trading costs; net return deducts them. Keeping the gross holdings rule fixed isolates the effect of changing the cost assumption.",
        ),
        (
            "Notional / cost in bp",
            "Notional is the dollar amount traded. A 10 bp cost is 0.1% of traded risky notional, not 0.1% of total portfolio wealth regardless of activity.",
        ),
        (
            "Sensitivity analysis",
            "Recompute outcomes under several explicit assumptions. This lab varies cost per traded dollar; it does not claim any one setting reproduces actual spreads, impact or fills.",
        ),
    ),
    "128_capped_vol_target": (
        (
            "Volatility targeting",
            "Adjusting exposure inversely with an estimated volatility to aim for a risk scale. The size for a future holding uses delayed historical estimates rather than future realized volatility.",
        ),
        (
            "Exposure cap",
            "An upper bound on invested exposure. Capping at one prevents leveraged exposure here, so low estimated volatility does not force the strategy to reach its target.",
        ),
        (
            "Target versus realized risk",
            "The target is a sizing input; realized risk is measured from subsequent strategy returns. Estimation error, delay and the cap can make them differ.",
        ),
    ),
    "71_var_exceptions": (
        (
            "Rolling historical VaR",
            "A loss quantile re-estimated from a prior window. Here the previous 126 observations set the 95th-percentile loss threshold for the next evaluated date.",
        ),
        (
            "Exception / breach",
            "A realized loss strictly greater than the prior VaR forecast. Ties are not breaches under this lab’s rule; the threshold is calculated before the evaluated return.",
        ),
        (
            "Coverage versus independence",
            "Coverage asks whether the breach rate is near its nominal level; independence asks whether breaches cluster. An average rate near 5% alone does not validate a 95% VaR model.",
        ),
    ),
    "124_frozen_selection": (
        (
            "Candidate selection",
            "Choose among a prespecified set of lookbacks using training observations. All candidates share the same comparison dates so warm-up differences do not decide the winner.",
        ),
        (
            "Frozen rule",
            "After selecting on training data, retain the chosen setting through the holdout. Switching to the best holdout setting would make that period part of model development.",
        ),
        (
            "Selection bias",
            "Searching many alternatives can produce a strong-looking winner by chance. A training winner therefore needs separate later evaluation, even when every candidate is a simple rule.",
        ),
    ),
    "129_walkforward_audit": (
        (
            "Walk-forward allocation",
            "Repeatedly estimate weights from available past returns, then apply them to later periods. The lab begins after a warm-up and updates inverse-volatility targets every 21 sessions.",
        ),
        (
            "Audit trail",
            "A record connecting decision dates, information cutoffs, targets, turnover and costs to resulting performance. This makes it possible to inspect whether each allocation used eligible information.",
        ),
        (
            "Matched benchmark path",
            "An equal-weight comparison evaluated on the same dates with the same accounting conventions. Matching timing and costs makes differences easier to attribute to the allocation rule.",
        ),
    ),
    "41_peer_valuation": (
        (
            "Forward P/E / EPS basis",
            "Ordinary share close divided by positive next-fiscal-year normalized EPS. Price and EPS are both USD here; using a different horizon or accounting basis would change the comparison.",
        ),
        (
            "Other-peer median",
            "The median multiple of the other two companies, excluding the company under review. It supplies a relative reference without letting a company influence its own peer benchmark.",
        ),
        (
            "Valuation premium / discount",
            "A multiple above or below the chosen peer reference. Differences in growth, risk and business mix can justify differences; a low relative multiple alone does not establish undervaluation.",
        ),
    ),
    "42_price_scenarios": (
        (
            "Bear / base / bull case",
            "Three labelled combinations of EPS estimates and assumed valuation multiples. They are scenarios rather than assigned probabilities or forecasts guaranteed by the data provider.",
        ),
        (
            "Implied price",
            "\\(\\mathrm{EPS}\\times\\mathrm{PE}_{\\mathrm{assumed}}\\). For example, 10 USD of EPS at an assumed 25× multiple gives 250 USD per share; the multiple is an analyst assumption, not a disclosed fact.",
        ),
        (
            "Break-even EPS",
            "Reference close divided by assumed P/E. It is the earnings level that supports that reference price under the multiple, rather than the EPS needed for the company to avoid an accounting loss.",
        ),
    ),
    "43_payout_funding": (
        (
            "Shareholder payout",
            "Cash returned through dividends and stock repurchases. Compare payouts with cash generation from the same fiscal period rather than mixing annual statements with today’s snapshot.",
        ),
        (
            "Gross buybacks",
            "Cash spent repurchasing stock before considering new issuance. Gross repurchases do not necessarily equal the net reduction in shares or the total financing cash flow.",
        ),
        (
            "Cash left after payouts",
            "Free cash flow less dividends and gross buybacks under this lab’s sign convention. A negative value identifies a funding gap in these lines, without by itself identifying how the company financed it.",
        ),
    ),
    "44_earnings_reaction": (
        (
            "After-close report",
            "For a supplied calendar, a report timestamped later than that session’s close. An exact tie cannot establish order. Without a supplied calendar, the historical replay screens at or after 16:00 New York time as an approximation.",
        ),
        (
            "Earnings-night gap",
            "The next scheduled session’s Open divided by the release-session Close, minus one. If that opening bar is missing, the scheduled calculation withholds the gap. Without a calendar, the lab uses the next observed date.",
        ),
        (
            "Benchmark-relative gap",
            "The stock gap minus QQQ’s gap across the same observed sessions, in percentage points. A reported EPS beat can still coincide with a negative relative gap.",
        ),
    ),
    "45_paper_trade_ticket": (
        (
            "Paper trade / trigger",
            "A hypothetical order plan, not an executed trade. The entry trigger is one cent above the prior 20-session high; the lab stands aside if the opening price already exceeds that trigger.",
        ),
        (
            "Stop / gap risk",
            "A planned downside exit and the risk of price moving past it before a fill. The modeled gap-through-stop case loses more than the planned stop case; a stop level does not guarantee its execution price.",
        ),
        (
            "Risk budget / cash constraint",
            "The maximum modeled loss allocation and the funds available for entry. Whole-share sizing must satisfy both with assumed costs; a nominal 50 USD budget does not cap actual losses.",
        ),
    ),
    "131_market_neighbors": (
        (
            "Feature / label",
            "A feature is an input known at the decision time; a label is the later outcome used to learn or evaluate. Here trailing stock/bond features describe today, while the label is next-session SPY return.",
        ),
        (
            "Standardization / distance",
            "Subtract a training mean and divide by a training scale before measuring distance. Fitting these scales only on eligible earlier observations prevents later information from changing which days look similar.",
        ),
        (
            "Nearest neighbours",
            "Earlier feature rows closest to the query under the chosen distance. The lab averages five neighbours’ later outcomes; similarity in these inputs does not guarantee a similar next return.",
        ),
    ),
    "132_ridge_returns": (
        (
            "Ridge regression",
            "A linear prediction model fitted with a penalty on squared coefficients. Shrinking coefficients can stabilize correlated inputs, but it does not ensure better holdout forecasts.",
        ),
        (
            "Pipeline / training-only fit",
            "A sequence of transformations and an estimator fitted together. The scaler learns only from training dates, and its fixed transformation is then applied to later test inputs.",
        ),
        (
            "MAE / baseline",
            "Mean absolute error averages the magnitude of forecast errors. Compare ridge with zero and training-mean forecasts on identical dates; errors shown in return percentage points are not strategy profits.",
        ),
    ),
    "133_direction_calibration": (
        (
            "Binary label / logistic regression",
            "The label is one for a strictly positive next return and zero otherwise. Logistic regression maps the input features to a probability of that positive-return label.",
        ),
        (
            "Probability calibration",
            "Agreement between forecast probabilities and observed event frequencies. For predictions near 55%, an up frequency near 55% supports calibration in that band, subject to its sample size.",
        ),
        (
            "Reliability versus discrimination",
            "Reliability checks probability accuracy; discrimination asks whether cases are usefully ranked. A constant historical up rate can be calibrated while separating no individual days and providing no trading profit.",
        ),
    ),
    "134_forest_move_size": (
        (
            "Absolute-return target",
            "The magnitude of the next return, ignoring direction. A +2% and a −2% return both give a 2% target, so this model cannot directly forecast up versus down.",
        ),
        (
            "Random forest / shallow tree",
            "An ensemble averages predictions from randomized decision trees. Limiting tree depth restricts how finely each tree partitions training inputs and helps constrain sample-specific fitting.",
        ),
        (
            "Magnitude error / forecast bias",
            "MAE measures average absolute prediction error; mean forecast minus outcome measures signed bias. A forecast can have small average bias while still making large errors on individual days.",
        ),
    ),
    "135_frozen_market_states": (
        (
            "Unsupervised learning / k-means",
            "Grouping inputs without using future-return labels to fit the groups. K-means assigns observations to nearby fitted centers; the lab uses two centers from earlier standardized features.",
        ),
        (
            "Frozen state centers",
            "Centers and input scales held fixed after training. Later sessions are assigned by proximity without refitting, so future observations cannot rewrite the original state definitions.",
        ),
        (
            "State name versus forecast",
            "Names based on training volatility describe the centers. Examining next-day move sizes after assignment evaluates those groups; a high-volatility name is not a guaranteed prediction for every assigned day.",
        ),
    ),
    "136_walkforward_probabilities": (
        (
            "Expanding-window refit / fold",
            "At each new evaluation block, retrain using eligible earlier outcomes, then freeze the fit within that block. Training labels must end before the first test close; old feature dates alone are insufficient.",
        ),
        (
            "Brier loss",
            "The average squared difference between a predicted probability and its zero-or-one outcome. Predicting 0.7 when the outcome is one contributes \\((0.7-1)^2=0.09\\); lower average loss is better.",
        ),
        (
            "Brier skill / pooled loss",
            "Skill is \\(1-\\frac{\\mathrm{Brier}_{\\mathrm{model}}}{\\mathrm{Brier}_{\\mathrm{baseline}}}\\), shown as a percentage. Pool fold losses using test counts before computing skill; averaging fold skill percentages gives a different result. Negative skill means worse probability loss than the baseline.",
        ),
    ),
    "138_ridge_cost_hurdle": (
        (
            "Cost hurdle",
            "The predicted return needed to offset assumed entry and exit costs. A positive forecast can still fall below this hurdle and therefore lead to no order.",
        ),
        (
            "Per-side / round-trip fee",
            "Per-side cost applies separately when buying and selling. The exact break-even gross price ratio accounts for both sides; simply doubling the rate is only an approximation.",
        ),
        (
            "Signal close / execution session",
            "The close is when trailing inputs become known; the next observed session supplies the modeled entry and exit prices. Separating these clocks prevents the signal from earning an already completed session.",
        ),
    ),
    "139_sparse_entry": (
        (
            "Lasso / L1 penalty",
            "A regression fitted with a penalty on the sum of absolute coefficients. Unlike ridge’s squared penalty, it can set some coefficients exactly to zero.",
        ),
        (
            "Sparse model",
            "A model with relatively few nonzero coefficients. A removed input contributes nothing under this fitted penalty and predictor set, rather than being universally irrelevant.",
        ),
        (
            "Standardized predictor",
            "An input centered and scaled using training observations. Scaling matters because a coefficient penalty otherwise treats the same underlying feature differently when expressed in different units.",
        ),
    ),
    "140_robust_entry": (
        (
            "Huber loss",
            "A fitting objective that is quadratic for small residuals and approximately linear for large ones. It reduces extreme errors’ influence relative to ordinary least squares.",
        ),
        (
            "Residual / outlier",
            "A residual is actual outcome minus fitted prediction. An unusually large residual can be an outlier for the model, but may still represent an economically important market move.",
        ),
        (
            "Robust fit versus risk control",
            "Downweighting extremes changes model estimation. It does not remove those sessions from the execution ledger, cap their realized losses or guarantee a safer position.",
        ),
    ),
    "141_tree_leaf": (
        (
            "Decision tree / split",
            "A model that partitions inputs through threshold questions. A depth-three tree can follow up to three successive splits before reaching a terminal group.",
        ),
        (
            "Leaf prediction",
            "A regression tree’s fitted outcome for a terminal group, here its mean training next-session return. Different test dates entering the same leaf receive the same forecast.",
        ),
        (
            "Minimum leaf size",
            "The required number of training observations in a terminal group. Requiring 40 observations limits small groups but does not make their outcomes independent or their forecast certain.",
        ),
    ),
    "142_neighbor_vote": (
        (
            "Nearest-neighbour classification",
            "Predict a category from outcomes of nearby training feature rows. Here the category is whether the following session return exceeded the fee hurdle.",
        ),
        (
            "Distance-weighted vote",
            "Closer neighbours contribute more weight than distant ones. The resulting weighted success fraction is a model score, not independent votes from separate market experiments.",
        ),
        (
            "Decision threshold",
            "The score cutoff that permits an entry. Requiring more than 55% changes the action rule; it does not establish that accepted sessions truly have a 55% success rate.",
        ),
    ),
    "143_random_splits": (
        (
            "Extremely randomized trees",
            "An ensemble of trees that adds randomness to candidate split thresholds. It differs from a single optimized tree while still learning predictions from the training outcomes.",
        ),
        (
            "Ensemble average",
            "The mean prediction from multiple fitted models. Averaging can reduce tree-specific variation, but errors shared by the trees can persist.",
        ),
        (
            "Random seed",
            "The setting that makes pseudorandom choices reproducible. Sensitivity to a seed measures one form of model instability, rather than uncertainty about every future outcome.",
        ),
    ),
    "144_boosted_residuals": (
        (
            "Gradient boosting",
            "An additive model built in successive corrections. For squared-error regression, each new shallow tree learns residual errors left by the current prediction.",
        ),
        (
            "Learning rate",
            "The fraction of each new tree’s prediction added to the ensemble. A smaller rate makes each correction smaller, usually interacting with the number of fitted stages.",
        ),
        (
            "Stage / holdout reuse",
            "A stage is one added correction model. Choosing the stage count repeatedly by the final test year makes that year part of model selection and weakens its independent evaluation role.",
        ),
    ),
    "145_consensus_entry": (
        (
            "Consensus gate",
            "An entry rule requiring agreement from two forecasts. Taking the smaller of ridge and tree predictions means both must clear the same cost hurdle.",
        ),
        (
            "Minimum versus average score",
            "An average can pass when one forecast is high enough to offset the other’s low value. A minimum implements a veto: either model can prevent entry.",
        ),
        (
            "Participation / selection",
            "Participation is how often or how much capital is invested; selection is which opportunities are chosen. A stricter gate can reduce exposure without improving the quality of accepted trades.",
        ),
    ),
    "146_logistic_budget": (
        (
            "Probability-to-budget rule",
            "A chosen mapping from model score to intended capital allocation. Here 55% permits 25% of the budget and 70% or more permits the full budget; this mapping is a teaching assumption.",
        ),
        (
            "Allocation versus share count",
            "An allocation specifies a desired fraction of capital. Whole-share rounding, entry limits and fees can make the fraction actually invested smaller.",
        ),
        (
            "Utility optimum",
            "A position selected to optimize a stated preference over uncertain outcomes. A linear probability-to-budget mapping does not become such an optimum without a payoff model and explicit preferences.",
        ),
    ),
    "147_bayes_evidence": (
        (
            "Gaussian naive Bayes",
            "A classifier that models each feature with a Gaussian distribution inside each class and combines the evidence under conditional independence. The classes here distinguish sessions that beat fees from those that did not.",
        ),
        (
            "Prior / likelihood / posterior",
            "The prior is the training class frequency; likelihood measures how compatible observed features are with a class; the posterior combines them into the model’s updated class probability.",
        ),
        (
            "Conditional independence",
            "The assumption that features are independent after conditioning on the class. Overlapping day and week indicators can violate it, causing correlated clues to be counted as stronger evidence than warranted.",
        ),
    ),
    "148_covariance_boundary": (
        (
            "Linear Discriminant Analysis (LDA)",
            "A classifier using class means and a shared within-class covariance to form a linear separating boundary. Accounting for covariance changes how correlated predictors contribute to separation.",
        ),
        (
            "Shared covariance",
            "One estimate of feature co-movement used for both classes. This is a modeling restriction, rather than proof that winning and nonwinning sessions have identical dispersion.",
        ),
        (
            "Covariance shrinkage",
            "Pulling a noisy covariance estimate toward a simpler structure to improve stability. It can stabilize the class boundary while leaving predictive accuracy to be evaluated separately.",
        ),
    ),
    "149_calibrated_margin": (
        (
            "SVM / radial-basis kernel",
            "A support vector machine learns a classification boundary; a radial-basis kernel allows nonlinear separation by similarity. Its raw signed margin is not a probability.",
        ),
        (
            "Sigmoid calibration",
            "A fitted mapping from model margins to probabilities. It is learned on a later calibration block rather than on the final evaluation year.",
        ),
        (
            "Purged calibration block",
            "A separate block with overlapping outcome windows removed at its boundary. This keeps training labels from reaching into calibration decisions and preserves the intended information order.",
        ),
    ),
    "150_payoff_asymmetry": (
        (
            "Payoff asymmetry",
            "Gains and losses can differ in size. A 60% win probability with average gain 1 and average loss 2 gives \\(0.6\\times1-0.4\\times2=-0.2\\) before costs.",
        ),
        (
            "Expected payoff",
            "Probability-weighted gain plus probability-weighted non-up outcome. This lab estimates those outcome sizes from training and combines them with the forecast probability before deducting fees.",
        ),
        (
            "Conditional payoff assumption",
            "The average outcome within each sign group is held fixed. Future large losses or changing payoff sizes can invalidate that simplification even when directional probabilities look reasonable.",
        ),
    ),
    "151_quantile_sizing": (
        (
            "Conditional quantile",
            "A percentile of the outcome distribution conditional on inputs. The learned tenth percentile aims to describe a lower-tail next-session return for those features, rather than the unconditional sample cutoff.",
        ),
        (
            "Tail-based allocation",
            "Convert an estimated downside move plus approximate fees into a position consistent with a chosen account-risk scale, then apply the cash cap. A larger estimated loss leads to a smaller intended allocation.",
        ),
        (
            "Risk target versus maximum loss",
            "A one-percent account-risk target is an input to sizing. The realized move can be worse than the predicted tenth percentile, so the target does not cap actual loss.",
        ),
    ),
    "152_residual_buffer": (
        (
            "Overprediction residual",
            "Forecast minus realized return when measuring how far a prediction was too optimistic. Its upper-tail percentile supplies the lab’s one-sided error buffer.",
        ),
        (
            "Buffered forecast",
            "The point forecast minus the calibration error buffer. This adjusts for estimated forecast misses rather than treating the predicted mean as a safe downside bound.",
        ),
        (
            "Empirical coverage",
            "The fraction of calibration outcomes accommodated by a chosen buffer. Historical coverage does not guarantee future coverage when observations are dependent or market conditions change.",
        ),
    ),
    "153_neighbor_tail": (
        (
            "Local analogue",
            "A training observation near the query in standardized feature space. Its following session provides one historical outcome from a selected local comparison group.",
        ),
        (
            "Local tail mean",
            "Here the average of the worst six outcomes among 60 neighbours. It summarizes bad selected analogues, rather than a guaranteed lower bound for the next session.",
        ),
        (
            "Effective sample size",
            "The amount of independent evidence supporting an estimate. Six tail observations, especially with overlapping histories or recurring neighbours, provide less information than their raw count might suggest.",
        ),
    ),
    "154_novelty_veto": (
        (
            "Isolation forest",
            "An unsupervised ensemble that scores how readily observations are isolated through randomized partitions. Unusual feature combinations tend to be separated in fewer steps.",
        ),
        (
            "Contamination boundary",
            "A training-score threshold associated with a chosen outlier fraction. It identifies unusual inputs under the fit, rather than an observed probability of a losing session.",
        ),
        (
            "Novelty veto",
            "A rule that withholds an otherwise planned order when inputs fall beyond the novelty threshold. Unusual conditions can precede gains as well as losses, so veto quality requires later evaluation.",
        ),
    ),
    "155_state_policy": (
        (
            "Cluster / state assignment",
            "A group of similar training inputs with a fitted center. Later inputs are assigned to frozen centers; numeric cluster IDs have no inherent economic ordering.",
        ),
        (
            "State payoff",
            "The average training next-session return associated with a cluster. Attaching payoffs uses outcomes after the input-only grouping step and does not make the cluster an established economic regime.",
        ),
        (
            "Frozen policy",
            "A retained mapping from assigned state to action or budget. Freezing both centers and payoffs keeps later outcomes from rewriting the rule being tested.",
        ),
    ),
    "156_component_forecast": (
        (
            "Principal component regression",
            "Regress outcomes on a selected subset of principal components instead of the original inputs. Here the first three components summarize six standardized features.",
        ),
        (
            "Rotation / dimensionality reduction",
            "PCA rotates inputs into uncorrelated sample directions; retaining only some directions reduces dimension. Training-derived scales and rotations remain fixed for later observations.",
        ),
        (
            "Variance versus predictability",
            "PCA orders directions by input variance, without using return labels. A discarded low-variance direction may contain useful predictive information.",
        ),
    ),
    "157_rolling_refresh": (
        (
            "Rolling training window",
            "A fixed-length set of the most recent eligible observations, here 252 labels. Unlike an expanding window, it drops older rows as the evaluation origin advances.",
        ),
        (
            "Refit cadence",
            "How often model parameters are re-estimated. This classifier is refreshed at 21-session block boundaries and held unchanged within each block.",
        ),
        (
            "Last fit outcome",
            "The latest outcome date allowed into a fit. Recording it makes label availability auditable: a feature can be old enough while its future outcome is still unavailable.",
        ),
    ),
    "158_validation_gate": (
        (
            "Training / validation / test",
            "Three roles: fit the classifier, choose its entry threshold, then evaluate the frozen choice. Using the final trading year to select the threshold would spend its test role.",
        ),
        (
            "Threshold search",
            "Compare a prespecified set of decision cutoffs under common execution and cash rules. The selected cutoff is a tuned action parameter, separate from the classifier’s coefficients.",
        ),
        (
            "Validation selection risk",
            "Even a small search can choose a threshold that was lucky in validation. An untouched test period provides a later check rather than removing selection risk entirely.",
        ),
    ),
    "159_decay_weighted": (
        (
            "Exponential decay / half-life",
            "Observation weights decline with age. With a 126-session half-life, an observation 126 sessions older receives half the relative weight of a newer one.",
        ),
        (
            "Weighted fit",
            "Training observations influence the scaler and regression according to their weights. Weighting both stages keeps feature normalization consistent with the regression’s emphasis.",
        ),
        (
            "Recency versus sample size",
            "Stronger decay emphasizes recent conditions but reduces the effective amount of historical evidence. A longer half-life gives older labels more influence without changing evaluation dates.",
        ),
    ),
    "160_two_model_budget": (
        (
            "Direction gate / risk model",
            "One model decides whether to enter; another forecasts absolute move size to set exposure. Separating these tasks distinguishes opportunity selection from position sizing.",
        ),
        (
            "Inverse-move sizing",
            "Allocation decreases as predicted move size increases, up to the cash cap. A 200 bp predicted move receives half the uncapped exposure of a 100 bp move under the stated rule.",
        ),
        (
            "Mean absolute move versus loss quantile",
            "An average magnitude includes gains and losses and is not a lower-tail loss forecast. The 100 bp budget is therefore a sizing scale rather than a guaranteed account-loss limit.",
        ),
    ),
    "161_execution_stress": (
        (
            "Equal-weight forecast ensemble",
            "Average the ridge and boosting predictions with equal influence. These are model weights, distinct from weights in an asset portfolio.",
        ),
        (
            "Fixed signal / cost stress",
            "Apply the base-cost decision gate once, then replay its allocations at higher per-side costs. Holding decisions fixed isolates execution assumptions from retuning the entry rule.",
        ),
        (
            "Whole-share path dependence",
            "Higher costs reduce cash and can change later affordable share counts. Thus identical allocation decisions can lead to different later quantities as well as different fees.",
        ),
    ),
    "162_mean_reversion_zscore": (
        (
            "Mean reversion",
            "The hypothesis that a price far from a recent reference level may move back toward it. The level is not a fair-value estimate or a promised exit.",
        ),
        (
            "Prior-window z-score",
            "Subtract the preceding 20 adjusted closes’ mean from today’s adjusted close and divide by their sample standard deviation. A reading of −1.5 means 1.5 historical standard deviations below the reference mean.",
        ),
    ),
    "163_rsi2_reversal": (
        (
            "Relative strength index",
            "An oscillator comparing upward with total absolute price changes, on a scale from zero to 100. It compares a security with its own history, not with an index.",
        ),
        (
            "Simple-window RSI",
            "Both changes in this two-session version have equal weight. Older changes do not gradually decay as they would under Wilder smoothing.",
        ),
    ),
    "164_three_down_closes": (
        (
            "Losing streak",
            "Successive lower adjusted closes. Three declines require four closing prices.",
        ),
        (
            "Repeated signal",
            "A continuing run can qualify again. Each daily order is separate because this simulation sells at every session close.",
        ),
    ),
    "165_lower_band_reentry": (
        (
            "Lower volatility band",
            "A moving average minus two trailing sample standard deviations; its location changes with price level and dispersion.",
        ),
        (
            "Re-entry",
            "A transition from outside the band to inside it. Each price is compared with its own date’s band, not today’s band applied backward.",
        ),
    ),
    "166_weak_range_close": (
        (
            "Internal bar strength",
            "The fraction of the daily low-to-high range below the closing price. A value of 0.20 means the close finished one fifth of the way up the range.",
        ),
        (
            "Zero-range bar",
            "A session with identical high and low. There is no meaningful position within that range; an unavailable reading is not a reading of zero.",
        ),
    ),
    "167_gap_recovery": (
        (
            "Opening gap",
            "The percentage difference between today’s opening price and the previous observed closing price. This happens before today’s intraday trading.",
        ),
        (
            "Half-gap reclaim",
            "On a gap down, closing at the midpoint between the prior close and today’s open recovers half the dollar gap.",
        ),
    ),
    "168_volume_weighted_anchor": (
        (
            "Volume-weighted moving average",
            "A trailing average of daily closes in which higher-volume days have more weight. It cannot reconstruct the prices of individual transactions.",
        ),
        (
            "Discount to anchor",
            "One hundred times close divided by the weighted average, minus one hundred. A negative reading puts price below the anchor.",
        ),
    ),
    "169_failed_breakdown": (
        (
            "Prior floor",
            "The lowest observed low over the preceding ten sessions; today cannot lower its own hurdle.",
        ),
        (
            "Failed breakdown",
            "Price trades below support but closes back on or above it. A recovery above the floor alone does not show that the floor was breached.",
        ),
    ),
    "170_uptrend_pullback": (
        (
            "Trend filter",
            "A condition that allows a separate entry rule to operate. Here price must be above its 200-session simple average.",
        ),
        (
            "Pullback",
            "A short-term decline measured against the adjusted close three sessions earlier. It does not imply that the longer-term trend will survive.",
        ),
    ),
    "171_volume_flush": (
        (
            "Relative volume",
            "Today’s volume divided by the prior 20-session median. A value of 1.5 means volume is 50% higher than that reference.",
        ),
        (
            "Capitulation hypothesis",
            "The idea that heavy selling may exhaust near-term supply. A large loss and high volume are observable; seller motives are not.",
        ),
    ),
    "172_channel_breakout": (
        (
            "Upper price channel",
            "The highest high of the preceding 20 sessions. Excluding the signal bar allows its close to exceed that level.",
        ),
        (
            "Breakout margin",
            "The percentage distance from the prior ceiling to the current close. Exactly touching resistance does not pass a strictly positive test.",
        ),
    ),
    "173_ema_cross_event": (
        (
            "Exponential moving average",
            "A recursively smoothed price that gives newer closes more weight. A shorter span changes faster.",
        ),
        (
            "Event versus state",
            "Fast above slow is a state. Moving from fast at or below slow to fast above slow is a one-day crossing event.",
        ),
    ),
    "174_narrow_range_release": (
        (
            "Narrow range seven",
            "A day whose high minus low is the smallest of seven consecutive daily ranges ending on that day. This example includes ties.",
        ),
        (
            "Closing confirmation",
            "Require the following close to exceed the narrow day’s high. An intraday touch is not sufficient and execution is one session later.",
        ),
    ),
    "175_dual_horizon_momentum": (
        (
            "Time-series momentum",
            "Use the sign of an asset’s own past return rather than ranking it against other assets.",
        ),
        (
            "Horizon agreement",
            "Both the 21-session and 63-session returns must be positive. The two returns overlap and are not independent votes.",
        ),
    ),
    "176_regime_switch": (
        (
            "Regime switch",
            "A rule selects one of two different entry conditions from a trailing market measure. Only the chosen condition can generate a trade.",
        ),
        (
            "Moving-average slope",
            "Here the percentage change of the 100-session simple moving average over 20 sessions, not the coefficient of a fitted trend line.",
        ),
        (
            "Branch attribution",
            "Separate trade outcomes by the rule active on the signal date. Summing the branches’ dollar P/L recovers the combined account P/L.",
        ),
    ),
    "125_execution_labels": (
        (
            "Named column level",
            "With this download shape, Price identifies a field and Ticker identifies the instrument. Selecting SPY by its level does not depend on column order.",
        ),
        (
            "Adjusted overnight leg",
            "Compare tomorrow’s open multiplied by tomorrow’s Adj Close / Close factor with today’s adjusted close. This isolates the overnight part on a consistent basis; it is not an auction price.",
        ),
        (
            "Basis point (bp)",
            "One hundredth of a percentage point. Divide a return in basis points by 10,000 before using it as a decimal return.",
        ),
    ),
    "130_trend_tickets": (
        (
            "Signal date vs trade date",
            "The five-session return is known at the signal close. Only the next observed session is eligible for a simulated fill and exit.",
        ),
        (
            "Opening limit",
            "The maximum acceptable opening price. It is set before the open, used to size whole shares including the buy fee, and expires if the open is too high.",
        ),
        (
            "Matched daily entry",
            "A separate account that submits every day but uses the same cash, limit, prices and fee rules. It does not hold the fund overnight.",
        ),
    ),
    "137_forecast_target_audit": (
        (
            "Target comparison",
            "Fit the same predictor twice. The only changed training input is the outcome column: adjusted close-to-close versus open-to-close return.",
        ),
        (
            "Session RMSE",
            "Root mean squared error in basis points against the actual open-to-close return on every evaluation date. A yes/no entry rule does not supply a numeric forecast to score.",
        ),
        (
            "Fee hurdle",
            "The return needed for selling proceeds after the sell fee to exceed entry cost including the buy fee. For one-way decimal fee f the threshold is \\(\\frac{1+f}{1-f}-1\\), not simply f.",
        ),
    ),
    "72_tail_contributions": (
        (
            "Expected shortfall (ES)",
            "Average loss in precisely the worst α fraction of scenario probability. It is neither the single worst loss nor a ceiling on loss.",
        ),
        (
            "Fractional tail mass",
            "Five percent of 125 equal-weight days is 6.25 day-equivalents. Count six full worst days and a quarter of the next, sharing any cutoff mass equally across tied days.",
        ),
        (
            "Component ES",
            "Capital weight times the sleeve’s average signed loss on portfolio-tail scenarios. Its unit is percentage points of portfolio value, not percent of the risk budget.",
        ),
    ),
    "73_filtered_tail": (
        (
            "Value-at-risk (VaR)",
            "The loss threshold for the stated horizon and probability. Here it is the last included loss in the empirical 5% tail; a larger realized loss breaches it.",
        ),
        (
            "Filtered historical simulation",
            "Divide a past loss by its own ex-ante daily volatility, then multiply that standardized shock by the ex-ante volatility for the new horizon.",
        ),
        (
            "EWMA variance",
            "Exponentially weighted moving average of squared portfolio losses. Here 94% of the previous variance is retained. The daily standard deviation is its square root.",
        ),
    ),
    "74_breach_clusters": (
        (
            "Unconditional coverage",
            "Compare the overall frequency of strict loss-limit breaches with 5%, ignoring their dates. Expected hits can be fractional; the observed count cannot.",
        ),
        (
            "Transition n01",
            "Number of adjacent evaluated days whose first state is quiet (0) and second state is a breach (1). There is no transition into the first evaluated day.",
        ),
        (
            "Likelihood ratio (LR)",
            "Twice the improvement in log likelihood under the more flexible model. A larger value indicates a worse relative fit for the restricted model, not a probability.",
        ),
    ),
    "75_joint_tail_score": (
        (
            "FZ0",
            "A joint scoring rule for VaR and ES. It evaluates a threshold and a tail mean together. In this loss convention ES must be positive and no smaller than VaR.",
        ),
        (
            "Paired difference",
            "Filtered score minus raw score for the same realized portfolio loss. Pair first: resampling model histories separately would destroy the shared shock.",
        ),
        (
            "Circular block interval",
            "Resample contiguous runs of daily differences, wrapping at the end, then take percentiles of their means. Block length is a dependence assumption, not a model selected by the experiment.",
        ),
    ),
    "76_vix_implied_move": (
        (
            "Spot VIX",
            "The published Cboe volatility index derived from S&P 500 options. It is not a VIX futures contract, an ETF price or the return of a stock portfolio.",
        ),
        (
            "Annualized volatility point",
            "A quote of 20 denotes 20% annualized volatility, or 0.20 in decimal units. It does not denote a 20% move during the next month.",
        ),
        (
            "SPX point move",
            "Multiply the S&P 500 cash-index level by the horizon volatility expressed as a fraction. The answer is index points, not dollars per option contract.",
        ),
    ),
    "77_kospi_realized_range": (
        (
            "KOSPI Composite",
            "The broad Korean price index identified here by ^KS11. It is not the narrower KOSPI 200 basket underlying the options used for VKOSPI.",
        ),
        (
            "Log range",
            "The natural logarithm of session high divided by low. Squaring removes units and gives more weight to a wide range than a narrow one.",
        ),
        (
            "Percentage-point gap",
            "Close-based volatility minus range-based volatility, both annualized. Two estimates of 18% and 13% differ by five points, not five percent of 13.",
        ),
    ),
    "78_vkospi_forward_variance": (
        (
            "VKOSPI (V-KOSPI 200)",
            "The volatility index derived from KOSPI 200 options. KRVKOSPI identifies the published series at KRED; KPI200 identifies the cash price index at Naver.",
        ),
        (
            "Realized variance proxy",
            "Sum squared close-to-close log returns in percentage units over the subsequent window. A reversal does not undo the squared move that came before it.",
        ),
        (
            "Squared volatility points (pt²)",
            "The unit after squaring a volatility quote stated in percent. A level of 20 implies 400 pt², or 0.04 in squared decimal-return units.",
        ),
    ),
    "79_vix_at_seoul_close": (
        (
            "Backward as-of join",
            "Match each Korean session to the last observed US closing mark strictly before its local date. A US-only session can therefore be a valid source.",
        ),
        (
            "Calendar age",
            "Days between the two local date labels, including weekends. A Friday mark paired with Monday is three calendar days old; this is not elapsed time in hours.",
        ),
        (
            "Stale comparison",
            "The last US mark is displayed with its date, but no spread is calculated after four calendar days. No prior mark and a genuine zero spread are different results.",
        ),
    ),
    "182_chain_iv_vs_rv": (
        (
            "At-the-money (ATM) IV",
            "Mean of screened call and put IV at the listed strike nearest the chain’s SPY spot, at one expiry. Raw 0.20 means 20% annualized. This is not an across-strike index.",
        ),
        (
            "Trailing realized volatility (RV)",
            "Sample standard deviation of earlier daily log price returns, scaled by \\(\\sqrt{252}\\). The quote-session close and all subsequent closes are deliberately excluded.",
        ),
        (
            "Volatility vs variance spread",
            "IV minus RV uses percentage points. IV² minus RV² uses squared points. Neither is a cash flow. A zero spread is different from missing inputs.",
        ),
    ),
    "183_long_straddle": (
        (
            "Long straddle",
            "Buy one call and one put with identical strike and expiry on the same underlying. At expiry only the distance from the strike determines the combined intrinsic value.",
        ),
        (
            "All-in debit",
            "Premiums paid at the asks times 100, plus the two opening fees. Quotes are per share; the debit and P/L are for the pair of standard contracts.",
        ),
        (
            "Expiration break-even",
            "A terminal underlying price at which the intrinsic value exactly recovers the all-in debit. A negative underlying price is not an attainable downside break-even.",
        ),
    ),
    "184_credit_iron_condor": (
        (
            "Short strikes and wings",
            "Sell the inner put and call and buy further-out protection. A wing width is the distance between the two strikes on one side, not the distance between the short put and short call.",
        ),
        (
            "Net credit",
            "Short-leg bids less long-leg asks and four fees, expressed per share. A nonpositive credit is not treated as a successful credit ticket.",
        ),
        (
            "Assignment risk",
            "A short option can be exercised against its writer before expiry. The resulting shares and funding needs are not represented by an intact four-leg payoff.",
        ),
    ),
    "185_protective_collar": (
        (
            "Protective put",
            "One long put offsets downside risk on 100 shares below its strike. The buyer pays the ask and one opening fee.",
        ),
        (
            "Covered call",
            "The investor owns the shares deliverable if the written call is assigned. In a collar this income partly funds the protective put, but upside is capped.",
        ),
        (
            "Wing IV difference",
            "Put IV minus call IV in volatility points at the selected out-of-the-money strikes. The strikes are chosen by price distance, not option delta; the difference is not the net hedge debit.",
        ),
    ),
}
