"""Lesson-specific financial intuition for beginners, independent of the code walkthrough.

Each pair gives economic context, then an interpretation with its limits.
"""

FINANCIAL_MEANING = {
    "80_weighted_returns": (
        "A $300 bond share does not make a portfolio safer than a $100 bond share. What matters here is the fraction of the account exposed to each return.",
        "Read the contributions across a single date: their signed sum is the change in the whole account.",
    ),
    "81_mean_vs_growth": (
        "A spending plan and a one-period optimizer need not ask the same question about a return history.",
        "Use arithmetic means for the mean–variance trade-off and compounded growth to describe the path of a dollar.",
    ),
    "82_covariance_bridge": (
        "A hedge works through its relationship with the rest of the account.",
        "Pairs that offset one another can reduce total variance even if both assets have positive individual variances.",
    ),
    "83_correlation_worlds": (
        "An apparent hedge can weaken without either ETF becoming more volatile on its own.",
        "Changing only co-movement isolates the part of portfolio risk that standalone risk reports miss.",
    ),
    "94_two_fund_locus": (
        "Replacing a little equity with bonds can initially lower risk. Past a certain point, adding still more bonds can raise it.",
        "Trace the whole path rather than assuming the bond-only endpoint is always the safest.",
    ),
    "95_expand_feasible_set": (
        "Permission to hold an asset is different from a mandate to buy it.",
        "The risk comparison measures the value of the option to use gold, not a forecast of gold returns.",
    ),
    "96_efficient_frontier": (
        "An investor need not decide how much risk to take before ruling out plainly inferior combinations.",
        "Every point shown survives the comparison, but choosing among them still requires an investor preference.",
    ),
    "97_return_floor": (
        "A required return can be too ambitious for the available assets.",
        "Count the eligible mixes before interpreting the lowest risk; no solution is a valid finding.",
    ),
    "98_variance_utility": (
        "Two savers can agree on the data and disagree about how costly a volatile year would be.",
        "The preferred book maximizes a score. It need not have either the largest mean or the smallest variance.",
    ),
    "99_tangency_rate": (
        "A cash alternative sets the hurdle a risky investment must clear.",
        "Compare the return above that hurdle per unit of estimated volatility, not the largest raw mean.",
    ),
    "100_capital_allocation_line": (
        "Holding cash changes the size of exposure without changing what the risky fund owns.",
        "Total return has a cash intercept, while risky volatility starts at zero.",
    ),
    "101_two_fund_separation": (
        "Designing the risky sleeve and deciding how much of the client account to put in it are separate decisions.",
        "Look inside the risky sleeve before concluding that clients hold different investment strategies.",
    ),
    "102_weight_cap": (
        "An investor can prefer a concentration limit even when it gives up some estimated reward per unit of risk.",
        "Compare the same objective before and after the rule. The loss of flexibility is distinct from its potential governance benefit.",
    ),
    "103_implied_premia": (
        "A policy portfolio embeds a view about which risks deserve compensation.",
        "Reverse optimization makes that view visible without claiming that the sample average is the true premium.",
    ),
    "104_security_market_line": (
        "A market-sensitive risk and a standalone risk are not the same exposure.",
        "Read the model gap only relative to the chosen SPY proxy and the stated cash assumption.",
    ),
    "105_mean_shrinkage": (
        "An apparently superior ETF may get too much capital because its estimated mean is noisy.",
        "Shrinking the means tests how much the allocation relies on believing their differences.",
    ),
    "106_premium_uncertainty": (
        "The return number with the most decimal places may still be the least certain input.",
        "Compare the estimated premium with uncertainty about its mean, not with the size of a typical daily move.",
    ),
    "107_estimation_window": (
        "Two identical mandates can hold different assets if their researchers choose different lookbacks.",
        "A large shift calls for investigating estimate stability before treating small weight differences as precise.",
    ),
    "108_frozen_risk": (
        "The easiest period in which to look low risk is the one used to select the weights.",
        "The later sample can overturn the fitted risk ranking without any arithmetic error.",
    ),
    "109_portfolio_holdout": (
        "A simple benchmark can be a serious competitor once both accounts have to fund their trades.",
        "The net dollar difference is a historical comparison. It does not tell you which rule will win the next holdout.",
    ),
    "186_yield_changes": (
        "A rates blotter and a performance report answer different questions.",
        "Keep the move in basis points until you have specified the cash flows it reprices.",
    ),
    "187_curve_slope": (
        "A dealer can change both quotes without changing the long-end yield pickup.",
        "Look at both endpoints before calling a higher long yield a steeper curve.",
    ),
    "188_curve_belly": (
        "A relative-value screen needs a comparison maturity as well as two wings.",
        "Weight by distance in years; a ten-year bond is much closer to five than to thirty.",
    ),
    "189_curve_twist": (
        "A fixed-income briefing should distinguish direction from shape.",
        "Read the short and long columns before calling a steepening a selloff.",
    ),
    "190_parallel_residual": (
        "A single rate shock is convenient for a risk meeting, but it can hide a large local move.",
        "Compare the common shift with the biggest residual, not the sum of signed residuals.",
    ),
    "191_discount_dollar": (
        "The face amount tells a treasurer what will be paid, not what it costs to fund today.",
        "Keep the modeled zero-coupon price separate from the observed index quote.",
    ),
    "192_coupon_par": (
        "Investors buy a stream of dollars rather than a coupon percentage.",
        "Compare the discounted coupon stream with redemption before interpreting a premium.",
    ),
    "193_duration_dv01": (
        "A hedge order needs dollars of rate sensitivity rather than just years to maturity.",
        "Compare the local estimate with the cash loss on an actual model reprice.",
    ),
    "194_convexity_error": (
        "A large stress is a test of the approximation as well as the position.",
        "Judge the estimates by their signed errors against the fully repriced bond.",
    ),
    "195_bond_carry": (
        "A holder can collect income and still see the bond mark decline.",
        "Add the coupon and price components before comparing the total with the starting yield.",
    ),
    "196_liability_strip": (
        "A sponsor owes dollars at two different dates.",
        "Discounting the sum at an average maturity would value a different promise.",
    ),
    "197_funded_status": (
        "An investment team and an actuary can both explain a change in funding.",
        "Here assets never move, so all variation in coverage comes from the liability mark.",
    ),
    "198_surplus_dv01": (
        "Surplus has rate exposure on both sides of the balance sheet.",
        "A rate move that hurts the asset position can help the plan if its debt loses more value.",
    ),
    "199_barbell_match": (
        "One asset can match today’s liability value without matching its slope.",
        "Two distinct maturity exposures can meet both conditions, but still leave other risks.",
    ),
    "200_key_rate_twist": (
        "A committee should challenge even a perfectly balanced duration report.",
        "Choose a stress the hedge was not designed to match and keep its original holdings fixed.",
    ),
    "201_active_return": (
        "A manager can beat policy and disappoint the client in dollars.",
        "Read the manager and benchmark returns before interpreting their difference.",
    ),
    "202_market_capture": (
        "A defensive manager can participate in rallies and selloffs by very different amounts.",
        "Small groups or a denominator close to zero make capture hard to interpret.",
    ),
    "203_active_payoff": (
        "A scorecard that pays for win rate alone ignores the cost of infrequent misses.",
        "Read the contributions of all wins and losses on the same denominator.",
    ),
    "204_tracking_variance": (
        "A sleeve can be volatile without causing the account to diverge from policy.",
        "Attribute the variation of the difference rather than the variation of the asset alone.",
    ),
    "205_active_wealth": (
        "The sponsor ultimately spends dollars, not isolated performance points.",
        "A zero-active-return day can change the size of an existing dollar lead.",
    ),
    "206_allocation_effect": (
        "An overweight has a funding source as well as a destination.",
        "The relevant equity move is its advantage over the Treasury sleeve it displaces.",
    ),
    "207_selection_effect": (
        "A fair fund-choice comparison first fixes how much capital each role receives.",
        "Compare the substitutions within equity and Treasury before combining them.",
    ),
    "208_interaction_effect": (
        "Tilting toward a substitute changes the amount exposed to its relative result.",
        "Compare the signs of the weight difference and the return difference in each sleeve.",
    ),
    "209_attribution_bridge": (
        "Two competent reporting desks can use different labels for the same performance.",
        "Check the nonoverlapping effects against the observed total before comparing manager narratives.",
    ),
    "210_linked_attribution": (
        "The sponsor needs one attribution for the whole reporting window.",
        "Earlier decisions should carry the wealth base and subsequent market growth that affected their terminal value.",
    ),
    "211_draw_timing": (
        "The same distribution instruction has a different market exposure depending on its settlement convention.",
        "Compare funded dollars after each check, not just the size of the checks.",
    ),
    "212_sequence_risk": (
        "Spending can turn an early drawdown into a permanent loss of units.",
        "Hold cash requests fixed when reversing returns so the experiment changes only their sequence.",
    ),
    "213_variable_spending": (
        "An apparently resilient spending account may have passed the loss on to its beneficiaries.",
        "Read the payment columns before celebrating a larger terminal balance.",
    ),
    "214_cash_runway": (
        "A cash bucket buys time before equity must be liquidated.",
        "Read the first forced-sale row alongside the last positive reserve balance.",
    ),
    "215_spending_guardrail": (
        "A budget authorized before the close cannot depend on the closing mark.",
        "Trace one loss through today’s payment and the following interval’s smaller authorization.",
    ),
    "216_reserve_first": (
        "Cash committed to a near liability cannot also finance the growth portfolio.",
        "Reserve cost is what a full match would take. Only the amount actually invested plus the risk budget must add back to the original $100.",
    ),
    "217_funding_hurdle": (
        "A funding gap can be expressed as a required return, but that does not make the return achievable.",
        "Compare the hurdle with the rate proxy before proposing more risk.",
    ),
    "218_surplus_bridge": (
        "A sponsor can lose ground even in a profitable investment quarter.",
        "Read the asset and liability changes with the same sign convention and in the same currency.",
    ),
    "219_funding_buffer": (
        "Full funding is a different mandate from maintaining a cushion.",
        "Compute the dollar gap against the specified target, not an arbitrary percentage of assets.",
    ),
    "220_committee_stress": (
        "A useful committee memo says which promise is at risk, under which shock and by how much.",
        "Separate the stressed coverage verdict from any forecast about the probability of that event.",
    ),
    "221_ticker_news": (
        "A news article that mentions a company can be useful evidence for a research question, but a ticker feed also includes stories about suppliers, rivals and the broad market.",
        "Read the title, publisher, link and claimed publication time alongside the exact MSFT ticker tag. The saved capture proves later observation, not when the article first reached traders.",
    ),
    "222_search_sentiment": (
        "The same word can describe a company's results, a competitor's results or a quotation. Search terms alone do not identify whose prospects changed.",
        "Score only explicitly MSFT-tagged headlines with one-sided, unnegated matched language. An unscored or ambiguous title is unknown, not zero expected return.",
    ),
    "223_news_snapshot": (
        "Repeating one syndicated story can make a simple news average look more certain than it is. Old and future-dated articles cannot describe the same collected 24-hour window.",
        "Read scored coverage and eligible unique titles before the mean. A current, selectively returned snapshot is not a historical news tape or a market-timing signal.",
    ),
    "01_first_bars": (
        "Two investors can own the same fund on the same day and have different experiences. One "
        "bought at the open and held until the close; the other bought during a brief price "
        "spike. A daily bar records the opening and closing prices and the extremes in between.",
        "Compare the high and low to see how far apart traded prices were. A wide range can occur "
        "even if the fund ends where it started. It does not mean anyone earned that range, and "
        "the bar does not tell you whether the high or the low came first.",
    ),
    "02_prices_and_dividends": (
        "Owning a share gives you two ways to receive value: the share can become more valuable, "
        "and it can pay you cash. Imagine a $100 fund share trading at $99 after it goes "
        "ex-dividend: new buyers are no longer entitled to the $1 payment. An eligible holder "
        "has a $99 share plus $1 coming, still $100 before taxes.",
        "The ordinary close is Yahoo’s reported share price and may already be split-restated; "
        "it is not proof of an original historical quote. Use the change in adjusted close to "
        "study returns with distributions accounted for. Adding the "
        "dividend again would give the same cash payment credit twice.",
    ),
    "03_batch_returns": (
        "A bigger dollar move need not mean a better investment. A one-dollar gain matters much "
        "more on a low-priced share than on an expensive one. A percentage return asks what "
        "happened to the same starting amount invested in each fund.",
        "Read across a date to compare SPY with QQQ over the same interval. A blank means there "
        "is no valid comparison for that fund on that row. Calling it a flat day would invent a "
        "price and could make the fund look safer than it was.",
    ),
    "04_weekly_bars": (
        "A weekly price bar is a summary of a journey. A shareholder might end Friday close to "
        "Monday’s opening price yet have seen a sharp fall on Wednesday. Keeping only Friday’s "
        "closing price hides that experience.",
        "Read the opening and closing prices for the week’s endpoints, then the high and low for "
        "the extremes. Check how many sessions contributed before comparing trading volume: a "
        "holiday week had fewer opportunities to trade, even if interest in the stock was "
        "unchanged.",
    ),
    "19_valuations": (
        "Buying a share means buying a claim on part of a business. The price-to-earnings ratio "
        "asks how much the market charges today for a dollar of annual profit per share. This "
        "gives you a common unit: for example, a $120 share with $6 in annual earnings per "
        "share costs 20 times earnings. That is not a promise to pay the buyer $6 each year.",
        "If the forward ratio is lower than the trailing ratio at the same price, expected "
        "earnings are higher than past earnings, assuming both are positive. That is an "
        "expectation, not a discount you can lock in: profit estimates can be cut.",
    ),
    "20_regional_sector": (
        "A sector list answers “Which companies am I comparing?” before it answers “Which company "
        "is attractive?” A UK technology company competes in a different group from a US "
        "technology company, even when the industry labels sound alike.",
        "A large market weight means a company represents a large part of the provider’s regional "
        "sector measure. It does not mean the company has the best products or growth prospects. "
        "Changing the region changes the comparison group and the meaning of the weight.",
    ),
    "21_dividend_screen": (
        "An investor looking for cash income might first remove companies with no recent "
        "dividend. That makes a long research list manageable, but the screen asks only whether a "
        "payment occurred, not whether the income is large or dependable.",
        "A company that paid one small dividend can pass alongside a regular payer. Look at the "
        "payment history, the share price and the company’s ability to fund the next payment "
        "before drawing an income conclusion. The first results are matches, not a ranking of the "
        "best yields.",
    ),
    "09_exchange_sessions": (
        "The time on a clock matters when you compare prices or plan an order. A regular closing "
        "price ends the exchange’s main trading session; a quote from later in the evening can "
        "come from a thinner market with different prices.",
        "Read the start and end in the exchange’s local time. A short session can have less total "
        "volume simply because there were fewer trading hours. A published schedule tells you "
        "when trading was scheduled, not whether your order would have filled.",
    ),
    "22_eps_basis": (
        "Earnings per share is the portion of a company’s profit attributed to one share. "
        "Standard accounting earnings include items that analysts may leave out when estimating "
        "ongoing earnings. Two forecasts for the same quarter can therefore disagree without "
        "either analyst predicting different sales.",
        "Compare the two estimates for the same fiscal period. A higher normalized figure invites "
        "a question: which expenses were excluded, and might they recur? It is not automatically "
        "the more accurate figure, and it should not be compared to a later result prepared on a "
        "different basis.",
    ),
    "23_watchlist_events": (
        "A company can release earnings between one day’s close and the next day’s open. Someone "
        "holding the shares overnight may see a different price before there is a chance to "
        "react. A watchlist calendar helps identify when that risk deserves attention.",
        "Read a date range as a window to monitor, not a confirmed appointment. If one company’s "
        "field is blank, check its investor-relations calendar before assuming the week is quiet. "
        "A count of available fields measures information coverage, not the importance of the "
        "events.",
    ),
    "177_option_chain": (
        "A call option gives its buyer the right, but not the obligation, to buy at a stated "
        "price by expiration. Two calls on the same fund can have different prices because their "
        "purchase prices, called strikes, differ. This lab looks near the fund’s quoted price to "
        "make the comparison concrete.",
        "The bid is what a buyer is quoting; the ask is what a seller is quoting. The midpoint is "
        "a reference between them, not a price someone has agreed to give you. A missing or "
        "contradictory quote is a reason to withhold that reference.",
    ),
    "17_watchlist": (
        "A watchlist can look complete even when its prices come from different days. Comparing "
        "today’s stock move with a price left over from yesterday can make a quiet-looking "
        "investment appear to be holding up in a falling market.",
        "Check the date of each price before reading the change column. The time the report was "
        "collected is not the time every instrument traded. A stale or missing price means “we "
        "cannot compare this move yet,” not “the investor broke even.”",
    ),
    "24_revenue_growth": (
        "Revenue is the money a business records from selling goods or services, before paying "
        "its expenses. Rising revenue can suggest stronger demand, higher prices or an "
        "acquisition. It does not by itself say what shareholders kept.",
        "Read the sales amount alongside the change from the same fiscal end a year earlier. A "
        "large growth rate on a small starting business can add fewer dollars than modest growth "
        "on a large one. To see whether growth helped profits, compare margins next.",
    ),
    "25_profit_margins": (
        "Think of one dollar paid by a customer. Some pays for making or delivering the product. "
        "More goes toward running the business, such as sales staff and research. Gross and "
        "operating margins show how much of that same dollar remains at two different points.",
        "If gross margin holds up but operating margin falls, look first at spending between "
        "those stages rather than blaming production costs. The gap is a difference in shares of "
        "revenue. It is not a cash balance, and neither margin tells you when customers paid.",
    ),
    "26_liquidity": (
        "A profitable company can still have bills due before customers pay. Current assets and "
        "current liabilities compare resources expected in the near term with obligations due "
        "soon. Their difference describes a dollar cushion; their ratio describes the cushion "
        "relative to the bills.",
        "A growing business can have more spare dollars and less coverage per dollar owed at the "
        "same time. Also ask what those assets consist of: cash can pay a supplier now, while "
        "inventory must usually be sold first.",
    ),
    "27_free_cash_flow": (
        "Cash collected by running a business is not all available to distribute to shareholders. "
        "Replacing machines or building data centers uses some of it. Free cash flow estimates "
        "what remains after that investment, before deciding whether to repay debt, buy back "
        "shares or pay a dividend.",
        "Look at the sign on investment spending. If the statement already records it as a cash "
        "outflow, subtracting the negative figure would turn spending into imaginary cash. A "
        "mismatch with the reported total is a reason to check definitions rather than force the "
        "numbers to agree.",
    ),
    "28_share_dilution": (
        "A share is a slice of a business. If employees or other holders can convert awards or "
        "securities into more shares, the same company profit may be spread over more slices. "
        "Diluted earnings per share considers that possibility.",
        "Compare the basic and diluted average share counts for the same year. A gap shows the "
        "extra shares included in the earnings calculation, not necessarily shares issued that "
        "year. An annual average is also different from the number outstanding on the last day.",
    ),
    "29_cash_conversion": (
        "Recording a sale and receiving its cash are different events. A company can report "
        "profit while waiting for customers to pay, or collect cash for work it has not finished. "
        "That is why investors compare earnings with cash from operations.",
        "More than one dollar of operating cash per dollar of profit means cash exceeded "
        "accounting profit in that period. It does not make every sale high quality: collecting "
        "old invoices or postponing supplier payments can temporarily lift the ratio.",
    ),
    "30_sales_estimates": (
        "Analysts may agree that sales will grow and still disagree sharply about how much. A "
        "wide gap between low and high estimates means that relying on the average alone could "
        "hide very different business outcomes.",
        "Compare the spread with the size of expected sales and read the analyst count beside it. "
        "Extreme estimates from a handful of people do not have the same meaning as a large "
        "survey. The range describes submitted opinions, not guaranteed bounds on revenue.",
    ),
    "31_eps_vintages": (
        "An investor hears “earnings are expected to rise,” but that can mean two things: next "
        "year may be better than this year, or analysts have raised their estimate for the very "
        "same year. This lab isolates the second question.",
        "Follow one fiscal horizon from the earlier snapshot to the current estimate. A positive "
        "change means the consensus became more optimistic about that period. It is a change in "
        "expected profit per share, not profit already earned or a prediction that the share "
        "price will follow.",
    ),
    "32_revision_breadth": (
        "A consensus forecast can climb because one analyst made a large upgrade or because many "
        "analysts made small upgrades. Revision breadth gives each change a vote and asks how "
        "widely the change in outlook is shared.",
        "Read the number of revisions as well as their balance. One upgrade and no downgrades is "
        "unanimous among revisers, but it is thin evidence. No revisions is different from an "
        "equal number of upgrades and downgrades: only the latter shows opposing opinions.",
    ),
    "33_earnings_surprises": (
        "Markets often react to the difference between what was expected and what happened, not "
        "just to whether a company made money. Reporting a smaller loss than analysts forecast "
        "can be an earnings beat even though the business remains unprofitable.",
        "Read actual and expected earnings per share on the same accounting basis before reading "
        "the surprise percentage. A forecast close to zero makes the percentage unusually "
        "sensitive. A beat describes the report relative to expectations, not the direction of "
        "the next price move.",
    ),
    "34_rating_mix": (
        "Recommendations summarize analysts’ opinions, not the dollars they invested. Two "
        "companies might each have one “buy,” but that means something different if one has two "
        "analysts covering it and the other has twenty.",
        "Read the fraction of positive recommendations with its total count. A large fraction "
        "indicates agreement among the analysts represented, not the probability of making money. "
        "Analysts can share assumptions, and a rating can remain in place while its supporting "
        "forecast grows old.",
    ),
    "35_target_range": (
        "A price target is an analyst’s estimate of what a share might be worth, not an offer to "
        "buy it from you. Comparing low, middle and high targets with the same current quote "
        "shows how differently analysts value the business.",
        "Read the distance to each target as a conditional change from the quote. The high target "
        "is an optimistic case, not the expected return; the middle target is not a guaranteed "
        "floor. A wide range is a prompt to inspect the assumptions behind it.",
    ),
    "36_asset_mix": (
        "A fund’s name describes its aim, not exactly what it owned on a particular date. Even an "
        "equity fund may hold cash for redemptions or for small timing differences between "
        "receiving money and buying shares.",
        "Read each weight as a share of the whole fund. If the disclosed categories do not sum "
        "exactly to the whole, do not silently stretch them to fit. A small cash holding is not "
        "proof the manager expects a crash.",
    ),
    "37_holdings_concentration": (
        "A fund can hold many names while relying heavily on a few large companies. If one large "
        "holding drops, its effect on the fund can outweigh price changes in many small holdings. "
        "Counting names alone hides that concentration.",
        "Add the disclosed weights of the largest positions to see how much of the fund they "
        "represent. Do not treat the displayed list as the entire portfolio: the other holdings "
        "still have weight even when they do not appear in this table.",
    ),
    "38_sector_tilts": (
        "Owning two stock funds need not mean owning the same mix of businesses. If QQQ allocates "
        "more to technology than SPY, a technology selloff can affect the two differently even "
        "when many of their company names overlap.",
        "Read a positive difference as more of each invested dollar going to that sector in QQQ "
        "than in SPY. It is a difference between two portfolio weights, not a forecast that the "
        "sector will outperform. An undisclosed weight is not necessarily zero.",
    ),
    "10_symbol_search": (
        "A company name is not a unique investment. A search may return its home-market shares, a "
        "foreign-listed receipt or an unrelated instrument. Choosing the wrong listing can change "
        "the trading currency, hours and price series you study.",
        "Before comparing any returns, match the company, security type and exchange to the "
        "investment you meant. The first search result reflects the provider’s ranking; it does "
        "not establish that two symbols are interchangeable claims on the same number of shares.",
    ),
    "39_industry_peers": (
        "An industry benchmark can be dominated by a handful of giants. A semiconductor firm may "
        "have important technology yet carry much less weight than the largest producer. Industry "
        "performance can therefore differ from the experience of the typical member.",
        "Compare a peer’s weight with the largest visible peer’s weight. Being half as large on "
        "that measure does not mean the firm sells half as many chips, earns half as much profit, "
        "or has half the investment risk.",
    ),
    "40_fund_overlap": (
        "Buying a second fund does not necessarily add a different investment. If both funds hold "
        "the same large company, part of each invested dollar depends on the same business. That "
        "shared exposure is easy to miss when fund names differ.",
        "For a shared company, only the smaller of the two weights is present in both funds. Add "
        "those common portions across the disclosed holdings. This is a documented minimum: names "
        "outside the published top lists can increase the true overlap.",
    ),
    "11_korean_listings": (
        "A Korean stock price and a Korean fund price are quoted in won per share, but they buy "
        "different claims. One may represent ownership of a single company; the other can "
        "represent a basket. A lower unit price does not make the basket cheaper in a valuation "
        "sense.",
        "Read the full identifier, exchange suffix, currency and date together. Leading zeros are "
        "part of the identifier. Comparing only the displayed numbers can quietly turn a "
        "comparison of two investments into a comparison of arbitrary share sizes.",
    ),
    "12_fx_translation": (
        "A dollar-based investor in Korean shares has two sources of change: the share price in "
        "won and the value of each won in dollars. Even if the company’s local price stays flat, "
        "the investment’s dollar value can move.",
        "The quote here is won needed to buy one US dollar. When that number rises, a fixed pile "
        "of won buys fewer dollars. Matching the date labels makes the conversion informative, "
        "but the equity and currency prices need not be simultaneous tradable quotes.",
    ),
    "05_split_events": (
        "A stock split is like cutting the same cake into more slices. A shareholder receives "
        "more shares, each representing a smaller part of the company; the split alone does not "
        "create a windfall or wipe out wealth.",
        "Check the split event beside the historical prices. A data provider may already restate "
        "earlier prices in today’s share units, even in its ordinary close column. Applying the "
        "split again would manufacture a jump that shareholders never experienced.",
    ),
    "13_intraday_vwap": (
        "Someone buying shares throughout a session wants a reference that gives busy periods "
        "more importance than quiet periods. A volume-weighted average does that. A single last "
        "trade might be far from where most of the day’s activity occurred.",
        "This estimate uses prices and volumes summarized in short intervals, not every "
        "individual trade. Compare it with a fill from the same session and reset it the next "
        "morning. Trading below the average describes a relative price; it does not prove the "
        "investment was profitable.",
    ),
    "06_cash_distributions": (
        "An investor studying fund income needs to distinguish recorded distributions from price "
        "gains. This ledger groups distributions by their ex-dividend dates, when a new buyer "
        "loses entitlement to the payment, rather than when cash arrives in the account.",
        "Read known positive events beside total cash per share and counts of missing or invalid dividend fields. An "
        "unusable field leaves the quarterly total unknown; an absent trading date "
        "cannot be detected here. Without a purchase price the total is not a yield, and "
        "without price changes it is not the investor’s total return.",
    ),
    "07_common_base": (
        "Two funds can start at very different share prices even if the same dollar investment in "
        "each grows equally fast. Starting both lines at the same reference level removes that "
        "distraction and lets you follow relative growth.",
        "A line above the other means more cumulative growth since the common starting date, not "
        "a more expensive share today. Changing the starting date can change the comparison. A "
        "gap in one series is missing evidence, not a day of zero growth.",
    ),
    "46_realized_volatility": (
        "Two funds can finish with similar gains while one gave its owner a much bumpier ride. "
        "Volatility measures the size of typical fluctuations around the average return, counting "
        "good surprises as well as bad ones.",
        "A short window reacts quickly to a turbulent week; a longer one also remembers quieter "
        "days. The annualized number puts them on a common scale. It is not a prediction of the "
        "amount the investor will lose over the next year.",
    ),
    "47_drawdown": (
        "Someone who bought at a recent peak may still be losing money while a longer-standing "
        "shareholder is ahead. Drawdown asks the first investor’s question: how far below the "
        "best level reached so far was the fund on a particular day?",
        "A negative reading measures the drop from the earlier peak, not the change from "
        "yesterday or from the start of the report. Reaching the old high ends that drawdown. A "
        "sample starting after a historic peak can understate the longer experience.",
    ),
    "48_true_range": (
        "A fund can open far below yesterday’s closing price and barely move for the rest of the "
        "day. Its high-to-low range looks small, but the person who held it overnight experienced "
        "a large price change.",
        "True range includes the distance to the previous close, so that opening jump is not "
        "ignored. A larger average range means prices have been travelling farther in dollars per "
        "share. It says nothing about whether the next move will be up or down.",
    ),
    "49_return_correlation": (
        "Diversification depends partly on whether investments move together, not just on how "
        "many you own. A Treasury fund and a stock fund can each fluctuate, yet their combination "
        "can be steadier if their bad days do not regularly coincide.",
        "Positive correlation means returns tended to move in the same direction relative to "
        "their averages; negative means they tended to move oppositely. It does not say how large "
        "either move was. Check how many shared days support the estimate before relying on it.",
    ),
    "50_benchmark_beta": (
        "An investor holding QQQ may want to know how much of its day-to-day movement usually "
        "accompanies a broad US stock-market move. Beta describes the size of that historical "
        "relationship, whereas correlation mainly describes how closely the moves line up.",
        "A beta above one suggests a larger fitted response to a market move in this sample. It "
        "does not mean QQQ rose on every rising-market day or earned a higher total return. News "
        "specific to its holdings can move it independently.",
    ),
    "08_overnight_session": (
        "Holding a fund from one close to the next includes two different bets: what happens "
        "while the exchange is closed and what happens after it reopens. A trader who buys at the "
        "open cannot earn a jump that already happened overnight.",
        "Start with the two dates. If a trading day is absent, the opening gap includes more "
        "than one session break. The daytime leg starts at the stated open either way; it "
        "does not include anything that happened before that price.",
    ),
    "178_option_spreads": (
        "An option buyer can lose money immediately without any change in the underlying stock: "
        "buying at the ask and selling back at the bid crosses the spread. The same few cents "
        "matter much more on a low-priced contract than on an expensive one.",
        "Compare each spread with the middle of its own two quotes. A wide percentage spread "
        "warns that entering and leaving could consume a meaningful part of a gain. A midpoint on "
        "the screen is not a promise that either order would fill there.",
    ),
    "179_option_activity": (
        "Option volume counts contracts traded today. Open interest counts outstanding contracts "
        "at the reporting point. A contract position can change hands repeatedly, much as a used "
        "share can be traded many times without the company issuing new shares.",
        "Volume larger than open interest is possible. It does not mean every trade opened a new "
        "position, and active calls do not automatically signal optimism: each transaction has "
        "both a buyer and a seller, with motives this table cannot reveal.",
    ),
    "180_paired_iv": (
        "Option prices contain a market price for uncertainty. Implied volatility translates a "
        "quoted option price into the amount of variability a pricing model would need to explain "
        "it. A call and a put can display different readings even on the same underlying share.",
        "Compare only the same strike and expiry. The gap is measured in volatility percentage "
        "points, not dollars of option profit. Stale quotes and pricing assumptions can create an "
        "apparent difference; it is not automatically a trade available at those prices.",
    ),
    "181_iv_term_structure": (
        "Uncertainty can have a calendar. A nearby event may matter greatly to a one-week option "
        "and less to an annualized reading over a longer interval. Comparing maturities asks when "
        "uncertainty is being priced, not which direction the stock will move.",
        "Read the actual days to expiry and the selected strikes before comparing the figures. A "
        "higher short-term annualized volatility does not by itself mean a larger total price "
        "move over the short contract’s life. The two contracts cover different lengths of time.",
    ),
    "15_bar_audit": (
        "One bad price can look like a crash, a spectacular gain or an attractive trading "
        "opportunity. A data check should come before any financial story: a reported close above "
        "the day’s high, for example, is inconsistent with a normal summary of that session.",
        "Treat a flag as a request to inspect the source, not permission to replace a number with "
        "zero or delete an inconvenient loss. Passing these checks establishes basic consistency; "
        "it cannot prove that every recorded price was correct.",
    ),
    "14_calendar_alignment": (
        "A US holiday need not be a Korean holiday. One market can react to news while the other "
        "is closed. Repeating the old price simply to fill a table would make the closed market "
        "look as though investors traded it at an unchanged price.",
        "Separate dates when both markets reported from dates when only one did. Even shared "
        "calendar dates do not mean the exchanges closed at the same instant. That matters "
        "particularly when asking which market reacted first to news.",
    ),
    "16_lagged_volume": (
        "A high share count means little without a reference: yesterday’s busiest fund might "
        "normally trade even more. Comparing today with a typical recent day asks whether "
        "participation was unusual for this instrument.",
        "Use earlier days for the reference so an exceptionally busy day cannot raise its own "
        "hurdle. Heavy trading means many shares changed hands, not that there were more buyers "
        "than sellers or that the price must rise.",
    ),
    "18_research_scorecard": (
        "A scorecard should put funds on the same starting line. A strong return over a different "
        "set of dates is not a fair comparison, and an asset with missing prices can look "
        "artificially calm if the missing moves are counted as zeros.",
        "Check coverage first, then compare return and variability. Beating SPY means doing "
        "better than SPY over the shared window; both funds could still have lost money. A blank "
        "with a coverage reason is more useful than a precise but unsupported ranking.",
    ),
    "51_log_compounding": (
        "Imagine starting with $100. A 10% gain takes you to $110. A 10% loss the next day "
        "costs $11, leaving $99, not the $100 you started with. The two percentages look "
        "equal and opposite, but they applied to different amounts of money.",
        "Ordinary returns describe the change in wealth over one interval. Log returns express "
        "that same growth in units that add across time. Convert the total back to ordinary "
        "growth before describing what happened to the investor’s money.",
    ),
    "52_growth_drag": (
        "A fund’s average daily return is not necessarily the steady rate that would have "
        "produced its ending balance. A deep drop leaves less money participating in the "
        "recovery. Two series with the same average daily change can produce different compounded "
        "growth.",
        "Compare the ordinary average with the equivalent constant growth rate. The gap "
        "represents the effect of uneven returns in this sample. It is not a management fee or an "
        "extra amount you should subtract again from the final balance.",
    ),
    "53_payoff_expectancy": (
        "Ask a trader not only how often they won, but how much they usually won and lost. Many "
        "small gains can be erased by a few large losses. The same reasoning applies to a fund’s "
        "daily returns even when there is no trading strategy involved.",
        "Read winning-day frequency beside the positive and negative contribution columns. Each "
        "contribution already includes its frequency across all observed days; together they "
        "explain the historical average daily return. This differs from compounded "
        "wealth, and frequent positive days alone are not a reason to buy.",
    ),
    "54_downside_deviation": (
        "A retiree worried about days when savings shrink may not regard an unexpectedly large "
        "gain as a problem. Ordinary volatility counts a surprise in either direction. Downside "
        "deviation in this example asks how much returns fell short of zero.",
        "Large negative days count more heavily than mild ones, while positive days contribute no "
        "shortfall. All days still count in the average. This is not the average loss conditional "
        "on losing, nor the worst loss a future investor can suffer.",
    ),
    "55_tail_losses": (
        "A loss threshold and the pain beyond that threshold answer different questions. One "
        "tells you where unusually bad days began in the historical sample. The other asks what "
        "the average loss looked like once you were already in that bad group.",
        "Read the 95% loss threshold beside the average loss in its tail. A fund with a similar "
        "threshold but a worse tail average had more severe losses beyond the cutoff. Neither "
        "figure is a ceiling: a future day can be worse than every day observed.",
    ),
    "56_multiday_loss": (
        "A bad week does not have to contain a dramatic crash. Several modest down days can "
        "compound into a loss that matters to someone who needs their money at the end of the "
        "week. One unusually bad day may also be partly reversed before then.",
        "Compare the worst measured five-session outcome with the worst single day. They answer "
        "different holding-period questions. Nearby five-session windows share most of their "
        "days, so several bad windows can be different views of the same selloff.",
    ),
    "57_underwater_duration": (
        "Imagine needing to withdraw savings before a fund recovers its previous high. A shallow "
        "loss lasting months can be harder to live with than a deeper loss repaired quickly. "
        "Duration measures that waiting experience separately from the size of the drop.",
        "Read the count as observed trading sessions below a prior high, not calendar days or the "
        "number of consecutive down days. There can be rallies while the fund is still "
        "underwater. A recovery after the sample ends is not yet observed here.",
    ),
    "58_ulcer_index": (
        "Two funds can have the same worst drop. One might touch bottom briefly; the other might "
        "spend many sessions far below its previous high. The second experience is harder to see "
        "if you report only the largest loss.",
        "The ulcer index summarizes the depth of those below-peak readings across the whole path "
        "and gives deeper losses more weight. A larger figure describes a more painful history by "
        "that measure. It is neither a typical daily price move nor a recovery timetable.",
    ),
    "59_serial_dependence": (
        "If a strong day tended to be followed by another strong day, recent returns might "
        "contain information about later ones. If strength tended to reverse, the relationship "
        "might point the other way. This is about the ordering of returns, not whether the market "
        "generally rose.",
        "Read each relationship at its stated delay. A reading near zero means little "
        "straight-line association at that delay, not complete unpredictability. Even a visible "
        "relationship may be too small or unstable to earn money after trading costs.",
    ),
    "60_variance_ratio": (
        "A common shortcut treats a week’s uncertainty as the accumulation of independent daily "
        "surprises. That shortcut can mislead if price moves tend to reinforce or undo one "
        "another. This comparison asks whether actual five-session swings matched the daily-based "
        "expectation.",
        "A ratio above one means the longer moves varied more than the shortcut suggested; below "
        "one means less. It is a clue about the path in this sample, not proof of a profitable "
        "trend or of an inevitable reversal.",
    ),
    "61_ewma_forecast": (
        "After a large market move, last year’s typical day may feel like a poor guide to "
        "tomorrow’s risk. This estimate gives recent moves more influence while letting older "
        "shocks fade gradually instead of disappearing on a single cutoff date.",
        "A sharp gain can raise the forecast just as a sharp loss can: the estimate concerns "
        "size, not direction. Match the forecast made before a session with the outcome of that "
        "session. Including the shock before “predicting” it would flatter the method.",
    ),
    "62_vol_clustering": (
        "After a turbulent week, should a risk manager put more weight on recent moves? "
        "A pattern in move sizes is not enough to choose a forecast. Ask both rules to predict "
        "the next session before either sees its return, then score them against the same outcomes.",
        "Read the loss difference and its interval together. A negative difference means recent "
        "weighting scored better on this history. If the interval spans zero, the data do not "
        "clearly distinguish the two rules. Neither score says whether to buy or sell.",
    ),
    "63_robust_scale": (
        "One exceptional day can dominate a measure of everyday risk. Imagine trying to describe "
        "an ordinary commute after one trip took all day: the exceptional trip matters, but it "
        "does not describe most mornings. The two risk estimates emphasize different parts of the "
        "record.",
        "If the usual volatility measure is much larger than the one based on the middle of the "
        "distribution, inspect extreme days. Do not discard them just because they are unusual; "
        "those may be precisely the losses that matter to a shareholder.",
    ),
    "64_partial_variance": (
        "Some assets do much of their moving on days when investors lose money; others have "
        "unusually large up days too. Counting up and down days misses that distinction because a "
        "tiny loss gets the same vote as a large one.",
        "The downside share in this lab measures how much of the total squared movement came from "
        "negative days. It is not the fraction of days that were losses. A few severe falls can "
        "account for a large share even if most days were positive.",
    ),
    "65_bipower_proxy": (
        "A single abrupt repricing and a run of repeatedly turbulent days can produce similar "
        "total movement. Comparing each day’s move with the sizes of its neighbors helps "
        "distinguish an isolated surge from turbulence that persisted.",
        "The part not matched by neighboring moves is a clue to inspect the price history. Daily "
        "closes cannot reveal the exact time, cause or even existence of a sudden intraday jump. "
        "Do not label the difference as a confirmed news event.",
    ),
    "66_hac_precision": (
        "Suppose a fund’s average daily gain looks positive. Is it estimated precisely, or could "
        "one prolonged market spell account for it? Neighboring days can share the same "
        "influences, so a long list of returns is not necessarily a long list of independent "
        "pieces of evidence.",
        "This comparison adjusts uncertainty about the estimated average for short-lived "
        "relationships between days. A larger standard error means less precision about the mean. "
        "It does not mean investors experienced bigger daily moves; the price history has not "
        "changed.",
    ),
    "67_block_bootstrap": (
        "There is only one observed SPY history. Rearranging short runs of consecutive days asks "
        "how different the measured average might look if quiet and turbulent stretches had "
        "occurred in a different mix. Keeping runs together preserves some of the market’s "
        "rhythm.",
        "A wide range of resampled averages is a warning against placing too much weight on the "
        "original average. These are alternative arrangements of observed returns, not "
        "independent market histories. They cannot create a crisis more novel than the data "
        "supplied.",
    ),
    "68_tail_dependence": (
        "An investment can diversify a portfolio in an ordinary month yet fall alongside stocks "
        "on the days protection matters most. Instead of asking how assets moved on average, this "
        "lab looks specifically at SPY’s unusually weak days.",
        "Read the fraction as “on SPY’s bad days, how often was this other fund also unusually "
        "weak by its own standards?” It is not the probability of a market crash on any day. A "
        "small number of bad days leaves considerable uncertainty.",
    ),
    "69_downside_beta": (
        "A fund that rises briskly in rallies may respond quite differently in market declines. "
        "One average market sensitivity can hide that asymmetry. For someone concerned about "
        "losses, the behavior during falling-market sessions deserves its own look.",
        "Compare QQQ’s estimated response to SPY on up-market and down-market days, alongside the "
        "number of observations behind each. A larger downside sensitivity describes a steeper "
        "historical relationship; it does not mean QQQ lost money on every down-market day.",
    ),
    "70_hedge_validation": (
        "To hedge means to offset part of one investment’s risk with another position. A QQQ "
        "investor might use broad-market exposure to offset the portion linked to SPY. The hard "
        "part is that the relationship used to choose the hedge can change.",
        "Compare the variability before and after the earlier hedge estimate is applied to later "
        "returns. Less variability means a steadier historical path by this measure. It does not "
        "mean higher profit, protection against every loss, or a costless hedge a broker would "
        "supply.",
    ),
    "84_weight_drift": (
        "Splitting your money equally at purchase does not keep it equally split. When one fund "
        "outgrows the others, its holding becomes a bigger part of your wealth without you buying "
        "another share. Your future exposure has changed even though your trades have not.",
        "Read a rising portfolio weight as the holding’s value growing relative to the rest. It "
        "can rise even when that fund loses money if the others lose more. The weight is a share "
        "of the portfolio, not the fund’s own return.",
    ),
    "85_rebalance_paths": (
        "Two savers can buy the same four funds in equal amounts and end up with different "
        "balances. One leaves the holdings alone. The other repeatedly sells a little of what has "
        "grown and buys what has fallen behind to restore equal shares.",
        "Compare the paths as two different policies, not two ways of writing the same "
        "arithmetic. Rebalancing can benefit from reversals but can lag persistent winners. "
        "Repeated trading also has costs in a real account; a gross comparison does not settle "
        "which policy is better.",
    ),
    "86_inverse_vol_weights": (
        "Equal dollars can buy very unequal exposure to price swings. A volatile fund may "
        "dominate the ride even if it receives the same starting dollars as a quiet one. An "
        "inverse-volatility allocation gives a smaller dollar share to the asset that has moved "
        "around more.",
        "A larger weight here means lower measured standalone variability, not higher expected "
        "return or guaranteed safety. The rule also does not ask whether two funds tend to fall "
        "together. That relationship matters to the risk of holding both.",
    ),
    "87_euler_risk": (
        "Ask which holding made the whole portfolio bumpier, not simply which holding was "
        "bumpiest on its own. A volatile investment can soften portfolio swings if it often moves "
        "against the others. A calmer investment may add risk if it moves with everything else.",
        "Each contribution combines the money invested with how the holding moves alongside the "
        "whole portfolio. The contributions add up to portfolio volatility under this "
        "calculation. They do not divide up investment profits or losses on one particular day.",
    ),
    "88_diversification_ratio": (
        "If stocks and bonds do not move in lockstep, holding both can soften their combined "
        "swings. This ratio compares the risk you might expect by adding their standalone risks "
        "with the smaller or equal risk actually estimated for the mix.",
        "A ratio closer to one means little reduction by this measure; a larger ratio means the "
        "assets offset more of one another’s movement. It does not tell you the expected return "
        "or guarantee bonds will cushion the next stock-market fall.",
    ),
    "89_covariance_shrinkage": (
        "Historical relationships between funds are estimates. When two funds have moved almost "
        "identically, a small revision to their measured relationship can lead to a large change "
        "in a portfolio calculation. Precise-looking weights can rest on surprisingly fragile "
        "inputs.",
        "This lab pulls estimated relationships partway toward zero while retaining each fund’s "
        "own measured variability. A better-behaved calculation is less sensitive to small input "
        "errors. That improvement does not prove that the revised relationships are the true "
        "ones.",
    ),
    "90_pca_concentration": (
        "Four fund names do not necessarily give an investor four independent bets. If several "
        "funds rise and fall together, a single shared pattern can explain much of their "
        "movement. This lab counts patterns rather than counting ticker symbols.",
        "Compare the first share with and without scaling on the same dates. A larger share "
        "without scaling can reflect one unusually volatile fund, not tighter co-movement. "
        "Neither method identifies the economic cause of a pattern.",
    ),
    "91_min_variance": (
        "Suppose your only goal is the steadiest historical combination of stocks and bonds, and "
        "you cannot borrow or sell short. Sometimes the best fit for that narrow goal uses only "
        "one of the two assets. That is a meaningful outcome, not necessarily a software error.",
        "Compare the estimated risk of the permitted mix with its endpoints. A zero weight means "
        "the asset was unnecessary for minimizing this sample’s volatility under these "
        "constraints. It does not mean the asset is worthless or that profit was maximized.",
    ),
    "92_equal_risk_budget": (
        "Equal-risk investing starts with a different idea of fairness: let each holding account "
        "for a similar share of portfolio swings, even if they receive very different dollar "
        "amounts. Both the asset’s own variability and its relationship to other holdings matter.",
        "Compare the capital weights with the estimated risk shares. A quiet fund can require "
        "more money to contribute similar risk. Equal risk shares are not equal expected gains, "
        "and the balance can change when markets start moving together differently.",
    ),
    "93_stress_attribution": (
        "After a bad portfolio day, looking up each fund’s worst loss of the year gives the wrong "
        "explanation: those losses may have happened on different days. The question is which "
        "holdings actually hurt or helped when the combined portfolio was at its worst.",
        "Read all contributions on the same selected date. A positive contribution means that "
        "holding cushioned the loss; a negative one deepened it. Their sum explains the portfolio "
        "move on that date, not which holding is permanently a good hedge.",
    ),
    "110_skip_month": (
        "A fund could lead over the past year mainly because it surged in the last few weeks. "
        "Another could have a longer record of strength despite a recent wobble. Leaving out the "
        "most recent month asks whether the ranking depends on that final burst.",
        "Compare the order of the funds with and without the last month. A ranking change tells "
        "you something about when performance occurred. It does not show that the recent move was "
        "a mistake, or that ignoring it will improve the next investment.",
    ),
    "111_residual_momentum": (
        "If the broad market rallied, some of QQQ’s gain might have been ordinary for a fund that "
        "usually moves with it. An investor looking for unusual strength wants to separate that "
        "familiar market response from what was left over.",
        "The leftover return is relative to a relationship estimated on earlier days. A positive "
        "remainder means QQQ did better than that model expected, not necessarily that it rose in "
        "absolute terms. An omitted influence can also explain the remainder.",
    ),
    "112_prior_zscore": (
        "A move that feels dramatic in a quiet market may be routine during a turbulent one. This "
        "reading puts today’s return on a scale set by the previous twenty returns, so the same "
        "percentage move can tell a different story at different times.",
        "A negative reading means today was below that earlier average; a large absolute reading "
        "means far away relative to recent variation. It is a description of surprise, not a "
        "countdown to a rebound. The day being assessed must not set its own reference level.",
    ),
    "113_trend_delay": (
        "A trading idea can appear to work if it earns a price change that was already over when "
        "its signal became known. You cannot wait to learn the final closing price and then "
        "quietly assume you already owned the fund during the move that produced it.",
        "Compare the two timing conventions on the same dates. If a delay changes the result "
        "sharply, execution timing is central to the story. Even the delayed illustration is not "
        "evidence of a real order filled at the assumed price.",
    ),
    "114_breakout_state": (
        "Buying after a new high is an entry decision. It does not answer whether someone who "
        "bought yesterday should sell today. A strategy with a separate exit level needs a "
        "memory: already invested and waiting to enter are financially different states.",
        "Follow a day between the entry and exit boundaries. The investor may still have exposure "
        "even though there is no new buy signal. Treating every quiet day as a sale invents extra "
        "trades; this lab tracks states, not actual broker fills.",
    ),
    "115_path_efficiency": (
        "Two investments can finish equally far from their starting prices after very different "
        "journeys. One can travel almost straight there, while the other repeatedly retraces its "
        "steps. Path efficiency compares the net distance with the total distance travelled.",
        "A high value means a more direct path, not necessarily a gain: a steady decline can be "
        "very efficient as well. Use the direction of the underlying return alongside the ratio "
        "before describing the path as favorable to a shareholder.",
    ),
    "116_rank_ic": (
        "A stock picker might be better at ordering choices than at predicting exact returns. If "
        "funds ranked strongest today also tend to rank strongest later, the ordering could carry "
        "information even when the size of future gains is unknown.",
        "Compare the ranking with the later ranking, not with returns already used to make it. "
        "Getting the winner right when every fund falls is still a relative success and an "
        "absolute loss. A few funds per comparison also give a noisy score.",
    ),
    "117_state_transitions": (
        "Traders sometimes call markets quiet or turbulent to decide how much exposure they can "
        "tolerate. Such a label is useful only if it has a clear meaning and some tendency to "
        "last. Here the dividing line comes from an earlier period rather than hindsight.",
        "In the transition counts, start from today’s state and ask where the next observation "
        "landed. Frequent high-to-high transitions describe persistence of large swings in this "
        "sample. They say nothing about whether the following price change will be positive.",
    ),
    "118_event_study": (
        "After a sharp selloff, it is tempting to point to the rally that followed as proof that "
        "buying dips works. During a prolonged decline, several signals may all lead into the "
        "very same rebound. Counting each as independent evidence would exaggerate the case.",
        "Read the number of distinct events and the distribution of subsequent outcomes, not just "
        "the average. The non-overlapping windows avoid counting the same recovery repeatedly. "
        "They cannot prove that the initial fall caused what happened next.",
    ),
    "119_factor_attribution": (
        "A fund’s performance can reflect broad movements in stocks, bonds or gold rather than a "
        "story unique to its holdings. Comparing all three influences together asks what portion "
        "of the average return can be associated with each, given the others.",
        "The unexplained portion is what this particular model leaves over. It is not "
        "automatically investing skill. The funds used as stand-ins are imperfect, and historical "
        "associations do not show what caused a given day’s return.",
    ),
    "120_forecast_holdout": (
        "A forecast should have to beat a simple alternative. If yesterday’s return is useful for "
        "predicting tomorrow, a rule using it should do better on later data than a plain "
        "estimate based on earlier average returns. Looking clever on the data used to build it "
        "is not enough.",
        "Compare errors on the later dates first; a smaller error means closer forecasts by that "
        "measure. It does not automatically mean a tradable profit, because the test scores "
        "predictions rather than buying shares and paying costs.",
    ),
    "121_rolling_origin": (
        "An investor learns about markets in sequence. A forecast that worked in one quiet "
        "stretch may fail in a selloff. Testing on one block at a time lets you see whether a "
        "reassuring overall average hides a run of poor forecasts.",
        "Compare the historical-average forecast with the zero-change forecast inside each later "
        "block. A win in one block does not undo a large miss elsewhere. The historical mean "
        "updates before every forecast using earlier observations, including within a block. "
        "The blocks group the scores; they do not freeze the forecasts.",
    ),
    "122_purged_labels": (
        "Imagine making a training card on Monday that says what happened over the following "
        "week. The date on the front says Monday, but the answer on the back is not known until "
        "later. Using it for a Wednesday practice test would give the model information from the "
        "future.",
        "Check the ending date of the outcome as well as the date of the signal. Removing "
        "training cards whose answers overlap the test keeps that information out. Fewer usable "
        "examples can be more honest than a larger, contaminated training set.",
    ),
    "123_block_placebo": (
        "A strategy may appear to beat a simple half-invested alternative because a few whole "
        "market spells favored it. The comparison here asks what that advantage would look like "
        "if those blocks could just as plausibly have helped the other side.",
        "The rearranged advantages form a reference for judging the observed one. They are not "
        "alternative trades anyone actually made. If the result looks ordinary under this "
        "exercise, a positive historical average alone is weak evidence of a repeatable "
        "advantage.",
    ),
    "126_drift_turnover": (
        "Even a portfolio manager who never changes the target mix has work to do. When stocks "
        "outgrow bonds, returning to the original mix means selling part of the larger holding "
        "and buying the smaller one. A constant target is not a no-trade policy.",
        "Compare the desired weights with the weights just before rebalancing, after prices "
        "moved. The difference determines the trading needed. Comparing today’s target only with "
        "last month’s target would miss those trades and understate costs.",
    ),
    "127_cost_sensitivity": (
        "A strategy earns its gross result from price changes, but the investor keeps what "
        "remains after paying to trade. When holdings are repeatedly brought back to target, even "
        "small costs on each exchange of assets can build up.",
        "Read each cost assumption as a charge on the amount traded, not a charge on the entire "
        "portfolio every day. Compare ending balances while keeping the underlying rule fixed. "
        "The assumed cost levels are scenarios, not quotes from a broker.",
    ),
    "128_capped_vol_target": (
        "A risk target is a speed limit for exposure, not a promised outcome. After large swings "
        "the rule holds less of the fund; after quiet periods it can hold more, but it never "
        "invests more than the available capital in this example.",
        "Compare the risk actually experienced with the target. Sudden shocks can arrive before "
        "the estimate responds, and the cash limit can prevent reaching the target in very quiet "
        "periods. Missing the target does not necessarily mean the rule was calculated "
        "incorrectly.",
    ),
    "71_var_exceptions": (
        "A risk forecast can be checked against what happened next. Before each day, this lab "
        "draws a loss threshold using only earlier observations. A worse loss is called an "
        "exception: it tests how often the forecast left the investor outside its stated range.",
        "Read the number of exceptions alongside the number of forecasts. A 95% threshold is not "
        "supposed to prevent every breach. Counting breaches alone also misses severity: barely "
        "crossing the line and suffering a much deeper loss each count once.",
    ),
    "124_frozen_selection": (
        "Choosing the most successful rule after looking at the whole price chart is like grading "
        "an exam with the answer key open. The selection itself uses information. A fairer "
        "question is what happened after the choice was fixed and the answer was still unknown.",
        "Separate the dates used to choose the lookback from the dates used to judge it. If the "
        "winning training rule disappoints later, that is a useful result. Choosing a different "
        "winner after inspecting the test would turn the test into another training round.",
    ),
    "129_walkforward_audit": (
        "To judge a portfolio rule, compare it with an alternative that faced the same market "
        "days, trading opportunities and costs. Otherwise an apparent advantage may come from "
        "starting earlier, taking different fees or using a price the investor could not yet "
        "know.",
        "Follow the sequence from historical risk estimates to target holdings, trades and later "
        "balances. Compare the after-cost result with equal weights. A higher balance in this "
        "replay is evidence about these dates and assumptions, not a guarantee the allocation "
        "rule will beat equal weights again.",
    ),
    "41_peer_valuation": (
        "Saying that one share costs more than another tells you little about which business is "
        "more expensive. The companies can divide ownership into different numbers of shares. A "
        "more meaningful comparison asks what buyers pay for one dollar of each company’s "
        "expected profit.",
        "Read Microsoft’s multiple beside those of its peers. A premium means investors pay more "
        "for the same estimated earnings dollar. It could reflect expected growth or lower risk, "
        "or simply optimistic pricing; it does not by itself prove the shares are overpriced.",
    ),
    "42_price_scenarios": (
        "A shareholder can be right that a company’s profits will grow and still lose money. "
        "There are two moving parts: how much the company earns per share, and how much other "
        "investors will pay for each dollar it earns.",
        "Read each scenario as an “if,” not a prediction. Keeping the earnings estimate fixed "
        "while lowering the price paid per earnings dollar isolates a change in valuation. The "
        "earnings needed to justify today’s price gives you a concrete assumption to question.",
    ),
    "43_payout_funding": (
        "Dividends send cash to shareholders; buybacks use company cash to purchase shares. Both "
        "compete for the money left after maintaining or expanding the business. A payout can "
        "continue temporarily even if operations do not fully pay for it that year.",
        "Deduct dividends first, then look at what remains for repurchases. If the remainder is "
        "negative, those payouts exceeded that year’s free cash flow. That raises a funding "
        "question; it does not establish insolvency or prove that a dividend cut is imminent.",
    ),
    "44_earnings_reaction": (
        "A company can beat the published earnings estimate and still open lower. Investors may "
        "already have expected the beat, disliked the outlook, or seen the whole market fall. The "
        "earnings result and the shareholder’s overnight price change are separate observations.",
        "Compare Microsoft’s change from the pre-report close to the next open with QQQ’s change "
        "across the same interval. The difference helps put the reaction in context. It cannot "
        "isolate the announcement’s exact effect, and a closing-time signal cannot earn an "
        "earlier move.",
    ),
    "45_paper_trade_ticket": (
        "Choosing how many shares to buy is different from deciding whether a company looks "
        "promising. An investor can afford an order and still face too much loss if the trade "
        "goes wrong. This paper ticket considers both available cash and a planned loss budget.",
        "Compare the modeled exit at the stop price with an opening gap below it. A stop is a "
        "plan to exit, not insurance at an exact price. A smaller position reduces the dollar "
        "risk but cannot make the assumed execution price certain.",
    ),
    "131_market_neighbors": (
        "Before trusting a forecast that says “markets like this usually rose,” ask what happened "
        "across the individual examples. Similar stock and bond conditions can precede both gains "
        "and losses. Averaging those outcomes can hide how different the experiences were.",
        "Read each earlier date as an analogy, then compare its next return with the others. "
        "“Nearest” means closest on the selected measurements, not the same news, economy or "
        "market participants. The spread of outcomes matters as much as their average.",
    ),
    "132_ridge_returns": (
        "It is easy to produce a precise-looking number for tomorrow’s return. The harder "
        "question is whether information about stocks and bonds improves it enough to beat "
        "guessing no change. This model limits how strongly it can react to any one historical "
        "pattern.",
        "Compare its typical miss with the misses of the simple alternatives on exactly the same "
        "later dates. A smaller miss is a forecasting improvement by that measure. It does not "
        "say the predicted moves were large enough to cover trading costs.",
    ),
    "133_direction_calibration": (
        "A forecast of an up day is a statement of uncertainty, not a promise. If a model "
        "routinely assigns a particular chance of a rise, days given similar chances should rise "
        "roughly that often over many observations. That agreement is called calibration.",
        "Compare the average forecast in each group with the fraction that actually rose, and "
        "check the group’s size. A good match in a tiny group is weak evidence. Even a "
        "well-calibrated chance of rising says nothing about how large the losses might be.",
    ),
    "134_forest_move_size": (
        "An investor deciding how much risk to carry may care more about a large move than about "
        "which direction it takes. A sharp rise and an equally sharp fall count alike in this "
        "lesson because the target is movement size, not the change in wealth from owning shares.",
        "Compare the model with a simple estimate based on recent typical moves. A closer size "
        "forecast can inform a risk discussion. It cannot tell the investor whether a long "
        "position would have earned money on the session being predicted.",
    ),
    "135_frozen_market_states": (
        "Calling a market “calm” or “turbulent” can be useful shorthand, but the label must mean "
        "the same thing when a new day arrives. This method groups earlier observations by stock "
        "volatility and bond momentum, then keeps those group definitions fixed.",
        "Compare the later move sizes of days assigned to each group. The group with greater "
        "historical volatility is not necessarily the one with worse returns; volatility includes "
        "rallies. The two labels describe similarities in measurements, not two proven economic "
        "regimes.",
    ),
    "136_walkforward_probabilities": (
        "A market that rises frequently already gives a forecaster an easy starting guess: use "
        "the fraction of earlier days that rose. A more elaborate model should earn its "
        "complexity by assigning better probabilities on days it has not yet seen.",
        "A confident forecast in the wrong direction receives a larger penalty than a cautious "
        "miss. Compare the model with the baseline on each time block and then across all "
        "observations. Beating the baseline in one short block need not improve the overall "
        "score.",
    ),
    "138_ridge_cost_hurdle": (
        "Predicting a small rise and making money from it are different things. An investor pays "
        "to enter and again to exit. A forecast can point in the right direction yet imply a move "
        "too small to justify placing an order.",
        "Look for a positive SPY forecast beside a zero allocation: it may simply have failed to "
        "clear the estimated costs. When an order does qualify, compare the forecast with the "
        "later open-to-close move. Only that later move and the assumed fills determine the "
        "simulated profit.",
    ),
    "139_sparse_entry": (
        "Several indicators may describe much the same Apple price move. Giving all of them a "
        "vote can make ordinary noise look like strong evidence. This model is allowed to ignore "
        "some indicators rather than building an entry on every available number.",
        "A coefficient reduced to zero means that input did not contribute under this particular "
        "fit and penalty. It does not mean volume or momentum never matters to investors. Judge "
        "the resulting entries by their later net outcomes, not by how short the list of inputs "
        "looks.",
    ),
    "140_robust_entry": (
        "An exceptional NVIDIA session can pull a forecast toward an event that ordinary days "
        "rarely resemble. This model lets unusual misses influence the fit less. It asks whether "
        "a forecast aimed at more typical conditions makes better entry decisions.",
        "Distinguish training from owning the trade: the model can downweight an extreme "
        "historical observation, but the account cannot downweight a real dollar loss after the "
        "fact. Large moves still count in full if the replay held shares that day.",
    ),
    "141_tree_leaf": (
        "Imagine sorting past IWM sessions with a few yes-or-no questions about their market "
        "conditions. A new session lands in one of those groups. Its forecast is the average "
        "outcome that followed earlier sessions in that group, not a personalized prediction for "
        "that day.",
        "Two signals can receive exactly the same forecast yet lead to very different profits or "
        "losses. The market need not repeat the group average, and the price of a share helps "
        "determine how many whole shares the account can request.",
    ),
    "142_neighbor_vote": (
        "A simple question for Nasdaq exposure is how often earlier sessions with similar "
        "conditions earned enough to cover costs. This method gives more influence to close "
        "matches than to distant ones. A high vote is evidence from the chosen comparisons, not "
        "an order from the market.",
        "Read the vote as a forecast about clearing the cost hurdle, not the percentage return on "
        "QQQ. Several similar days may come from the same market episode, so a crowd of agreeing "
        "neighbors need not be independent confirmation.",
    ),
    "143_random_splits": (
        "A single decision tree can turn a small change in an indicator into a very different "
        "forecast for Microsoft. Averaging many trees with different dividing lines makes the "
        "result less dependent on one arbitrary split. That is the economic reason for consulting "
        "the group.",
        "Read the group’s prediction as an estimated return, not the share of trees voting to "
        "buy. Averaging can reduce instability, but all the trees learned from the same history. "
        "They can still make the same mistake when conditions change.",
    ),
    "144_boosted_residuals": (
        "Suppose a first estimate routinely understates moves on volatile days. A second, small "
        "correction might help, followed by another for errors that remain. Boosting builds a "
        "forecast this way instead of asking one large set of rules to explain everything at "
        "once.",
        "The corrections adjust predicted returns; they are not a sequence of purchases or a plan "
        "to buy more after a loss. Compare the final forecast with the cost hurdle. Fitting past "
        "mistakes ever more closely can also teach the model patterns that do not recur.",
    ),
    "145_consensus_entry": (
        "Two models can disagree about whether Apple offers enough potential reward for the cost "
        "of trading. Here either one can veto the purchase. The practical effect is selective "
        "participation: the account may avoid some losses, but it may also sit out some gains.",
        "The displayed score is the more cautious of the two forecasts. If it misses the hurdle, "
        "a strong opinion from the other model does not trigger an order. Fewer trades or lower "
        "fees alone do not show that the remaining entries were better chosen.",
    ),
    "146_logistic_budget": (
        "A trading decision need not be an all-or-nothing bet. A Microsoft signal just above "
        "neutral can set aside only part of the available cash, while a stronger one can allow a "
        "larger position. This separates confidence in the forecast from dollars actually put at "
        "risk.",
        "Compare probability, allocation and filled shares as three different quantities. A "
        "probability is not a portfolio weight, and the weight is only a spending limit. "
        "Whole-share sizing and a price gap can leave more cash unused than the chosen fraction "
        "suggests.",
    ),
    "147_bayes_evidence": (
        "Nasdaq momentum, volatility and volume may each resemble conditions seen before "
        "profitable sessions. Combining those clues can raise an estimated chance of covering "
        "costs. The danger is counting the same piece of market news several times through "
        "closely related indicators.",
        "Read a high probability as the model’s assessment under its simplifying assumptions. It "
        "is not three independent confirmations simply because three measurements favor entry. "
        "Check what the simulated trades actually earned after costs rather than treating "
        "confidence as profit.",
    ),
    "148_covariance_boundary": (
        "Two indicators that usually rise together should not always count as two separate "
        "reasons to buy. This classifier compares today with earlier winning and nonwinning "
        "small-cap sessions while allowing for the way indicators tend to move together.",
        "A high score means the current combination looks more like the group that beat costs, "
        "under the model’s assumptions. It does not say how much the trade will make. The same "
        "probability can be followed by a small gain or a much larger loss.",
    ),
    "149_calibrated_margin": (
        "A model can rank one NVIDIA day as more promising than another without knowing whether "
        "either has a good chance of success. Turning that ranking into a probability needs a "
        "separate check against what actually happened on earlier dates not used to learn the "
        "ranking.",
        "A raw score of 0.6 is not itself a 60% chance. Read the calibrated probability as an "
        "estimate based on that separate check. If the market changes, even a carefully "
        "calibrated probability can become unreliable.",
    ),
    "150_payoff_asymmetry": (
        "Imagine ten trades: eight earn $1 each and two lose $5 each. You were right eight "
        "times, yet you lost $2 before fees. The size of the gains and losses matters just as "
        "much as how often each occurs.",
        "Here the probability of a positive Apple session weights the historical sizes of up and "
        "non-up sessions. The result is an estimated return, not another probability. If a future "
        "loss is much larger than the historical average loss, the forecast can be too "
        "optimistic.",
    ),
    "151_quantile_sizing": (
        "Two SPY sessions can offer similar upside but very different downside. To choose a "
        "position size, this lab asks what a relatively bad outcome looked like under similar "
        "conditions. More estimated downside means fewer dollars committed under the same account "
        "risk budget.",
        "The tenth percentile estimates a return that roughly one session in ten would fall "
        "below under similar conditions. It is not the worst possible loss. Using it to size "
        "a position can reduce exposure, but a sharp selloff can still take the account past "
        "its intended loss budget.",
    ),
    "152_residual_buffer": (
        "A forecast of a small Nasdaq gain may be less useful than knowing how badly such "
        "forecasts have missed. Look at cases where the model was too optimistic, then leave room "
        "for a similar miss before deciding how much of the account to expose.",
        "The buffered return is the point estimate after allowing for past overprediction. It is "
        "not a guaranteed minimum return or a stop order. If future misses are worse than those "
        "in the calibration period, the buffer can prove too small.",
    ),
    "153_neighbor_tail": (
        "To size a Microsoft position, a cautious investor might ask a different question from "
        "“What usually happened?”: “Among days like this one, how bad were the bad outcomes?” "
        "This method focuses on a handful of the worst historical comparisons.",
        "The tail average helps choose the fraction of cash to expose. It is not the single worst "
        "analogue, nor a bound on tomorrow’s loss. Closely spaced historical examples can all "
        "reflect one selloff, making the estimate less dependable than the neighbor count "
        "suggests.",
    ),
    "154_novelty_veto": (
        "Sometimes the issue is not whether the forecast is bullish, but whether today resembles "
        "anything the model has seen. This NVIDIA rule stays out when the combination of inputs "
        "looks unusually unfamiliar. Cash is an explicit decision rather than a missing "
        "prediction.",
        "Compare a skipped session with what the same-day benchmark actually experienced. Being "
        "unusual is not another way to say bearish. A filter that avoids unfamiliar conditions "
        "can miss a sharp rally just as easily as it can avoid a loss.",
    ),
    "155_state_policy": (
        "A small-cap fund can trade quietly on normal volume or swing widely amid heavy activity. "
        "This rule groups similar settings, then asks whether owning the next session "
        "historically paid enough to cover costs in each group. The group alone is not a buy "
        "signal.",
        "Read the payoff attached to the group rather than its arbitrary number. If no group "
        "clears costs, holding cash throughout is a valid result. Avoiding the losses of a "
        "trading benchmark can look good without the account earning a dollar.",
    ),
    "156_component_forecast": (
        "Many market indicators can move together because they describe the same underlying "
        "change. This model compresses them into a few broad patterns before forecasting QQQ. The "
        "idea is to avoid treating six related readings as six separate sources of useful "
        "information.",
        "The most prominent patterns explain variation in the inputs, not necessarily tomorrow’s "
        "return. A quiet but useful clue can be discarded. Judge whether the retained patterns "
        "helped by looking at later entries and net outcomes, not just how well they summarized "
        "the past.",
    ),
    "157_rolling_refresh": (
        "A rule learned in an old market can grow stale. This Microsoft classifier refreshes "
        "after a fixed number of sessions and lets older observations expire. Updating less often "
        "gives a steadier rule; updating more often may make it respond to temporary noise.",
        "The last training outcome should precede the signal that uses it. Inside a block, "
        "probabilities can change because new market inputs arrive even though the model has not "
        "been refitted. A fresh score is not the same thing as a newly trained rule.",
    ),
    "158_validation_gate": (
        "Even a model that estimates probabilities reasonably well needs a decision about when to "
        "spend money. A stricter entry threshold can save costs but pass up gains. Choosing that "
        "threshold by looking at the final trading year would give the rule an unfair advantage.",
        "Here alternative thresholds compete on an earlier practice period. A positive displayed "
        "margin means the later forecast exceeded the chosen threshold; it is not a predicted "
        "return. Doing best among a few earlier choices still leaves room for luck.",
    ),
    "159_decay_weighted": (
        "Yesterday’s market may be more relevant to Apple than a market several years ago, but "
        "erasing old observations entirely also discards useful history. This forecast fades "
        "their influence gradually. The weighting affects what the model learns, not how much an "
        "old gain was worth.",
        "A shorter half-life makes the model react more strongly to recent sessions. It does not "
        "give the account earlier knowledge of the next move. Check whether changed entry "
        "decisions actually helped after costs rather than assuming quicker adaptation is always "
        "better.",
    ),
    "160_two_model_budget": (
        "“Is the trade worth considering?” and “How much can I afford to expose?” are different "
        "questions. One model decides whether to buy NVIDIA shares. Another estimates how "
        "large a typical move might be so that a more volatile session receives a smaller budget.",
        "A large predicted move can shrink an otherwise favorable trade; it need not mean the "
        "direction forecast turned bearish. The sizing estimate counts up and down moves alike. "
        "It does not measure the worst loss the position could suffer.",
    ),
    "161_execution_stress": (
        "A backtest can look appealing until small execution charges accumulate. This lab keeps "
        "SPY entry decisions fixed and charges more for each purchase and sale. That isolates a "
        "question an investor can use: does the result depend on unusually cheap trading?",
        "Compare the two ending balances, not just the fee on the first order. Higher costs leave "
        "less cash for later trades and may reduce the number of whole shares bought. Both "
        "balances are simulations on observed prices, not broker statements.",
    ),
    "162_mean_reversion_zscore": (
        "Mean reversion is the idea that a price unusually far below its recent norm might move "
        "back toward it. Think of a temporary wave of selling. The hard part is distinguishing "
        "that wave from news that the fund’s holdings really are worth less.",
        "A negative z-score tells you how far SPY’s adjusted price is below its earlier average "
        "relative to its recent variability. It is not the percentage the fund owes you in a "
        "rebound. The signal forms at the close; only the next session’s move after a simulated "
        "entry counts.",
    ),
    "163_rsi2_reversal": (
        "Two recent sessions dominated by losses can suggest short-lived selling pressure. This "
        "quick version of the relative strength index asks what share of recent price movement "
        "was upward. It compares SPY with its own changes, not with another fund.",
        "A low reading can trigger a simulated purchase, but it does not mean shares are cheap "
        "relative to the profits of the companies inside SPY. A flat two-day period is different "
        "from two losing days: when nothing moved, there is no direction to measure.",
    ),
    "164_three_down_closes": (
        "After three down closes, a buyer might suspect sellers are tiring. But three small "
        "declines and three severe declines both count as a streak of three. This rule "
        "deliberately tests the sequence of losses rather than their size.",
        "One more down close can trigger a new order because the account exits every session. A "
        "streak is a reason to test a bounce, not a reason the market must reverse. Independent "
        "coin tosses do not become more favorable after a run of tails, either.",
    ),
    "165_lower_band_reentry": (
        "Some dip buyers prefer to see selling ease before they enter. This rule waits for SPY to "
        "return inside a lower price band after closing below it. Waiting can avoid buying during "
        "part of a decline, but it can also give up the first part of a recovery.",
        "Read the two days against their own bands, since the reference moves too. Price can be "
        "back inside partly because the boundary fell. A re-entry is an observed change of "
        "position relative to the band, not proof that buyers have taken control.",
    ),
    "166_weak_range_close": (
        "A fund can close up from yesterday and still finish near the bottom of today’s trading "
        "range. The first observation says owners gained overnight and through the day combined; "
        "the second says the finishing price was weak relative to prices available that session.",
        "Read range position as a location between the day’s low and high, not a daily return. "
        "The rule tests whether a weak finish is followed by a bounce. If high and low coincide "
        "there is no range to locate the close within, so no trade is justified by this measure.",
    ),
    "167_gap_recovery": (
        "A large overnight drop followed by a recovery during trading suggests that buyers "
        "absorbed at least some selling. The lesson asks whether that recovery continues into the "
        "following session. It does not pretend that the later investor bought at the already "
        "observed gap low.",
        "Compare the signal-day close with the halfway point between the preceding close and the "
        "gap open. Reclaiming half describes how far the recovery went. Some gaps reflect "
        "dividend payments or lasting news, so the pattern alone does not identify why the price "
        "fell.",
    ),
    "168_volume_weighted_anchor": (
        "Imagine choosing a reference price that gives more weight to days when many shares "
        "traded. A close below that reference may look like a discount relative to recent "
        "activity. It does not establish that the fund is inexpensive relative to its assets or "
        "earnings.",
        "Compare the close with the weighted average, remembering that each day’s trading is "
        "represented by its closing price. This is not the average price actually paid by all "
        "buyers. A high-volume day with important new information can move the reference itself.",
    ),
    "169_failed_breakdown": (
        "If a fund trades below a level where earlier selloffs stopped but regains it before the "
        "close, sellers did not hold that ground. A buyer might treat that as a different "
        "situation from a fund that breaks the same level and stays below it.",
        "Look for both pieces of evidence: today’s low breached the earlier floor and today’s "
        "close recovered it. The simulated entry is on the next session, not a bargain purchase "
        "at the floor. What looked like a failed breakdown can still resume tomorrow.",
    ),
    "170_uptrend_pullback": (
        "A short decline in a long rise can mean something different from a short decline in an "
        "extended slump. This rule buys weakness only while SPY remains above its long-term "
        "average. It is testing whether context helps distinguish a pullback from a persistent "
        "fall.",
        "Read the short return and the distance above the long average separately. A large "
        "pullback alone is insufficient. The long average is deliberately slow, so it may still "
        "signal an uptrend after conditions have started to deteriorate.",
    ),
    "171_volume_flush": (
        "A sharp fall on heavy volume might be a final rush of selling, or it might be many "
        "investors reacting rationally to bad news. Both stories can produce the same price and "
        "volume record. This lab tests the bounce hypothesis without claiming to know sellers’ "
        "motives.",
        "Compare the loss with the volume relative to typical earlier days. Neither high activity "
        "nor a down day alone qualifies. Heavy volume tells you many shares changed hands, not "
        "that more shares were sold than bought: every completed sale also had a buyer.",
    ),
    "172_channel_breakout": (
        "Instead of assuming a sharp move will reverse, a breakout buyer asks whether strength "
        "will continue. A close above every high in the earlier window means buying interest "
        "carried the price beyond a previously observed ceiling. The ceiling is a reference, not "
        "a physical barrier.",
        "Compare today’s close with highs known before today. Including today’s own high makes "
        "the test impossible for a valid price bar. Even a genuine breakout may reverse, and a "
        "trader entering tomorrow cannot earn the move that established today’s signal.",
    ),
    "173_ema_cross_event": (
        "A short average reacts more quickly to new prices than a long average. When the short "
        "one overtakes the long one, recent strength has changed their relative order. This rule "
        "tests that moment of change, not the entire period in which prices remain strong.",
        "The triangle on the EMA chart marks a signal close, not a purchase. Read the two spreads on "
        "its ticket: yesterday’s was zero or negative and today’s is positive. The account can earn "
        "only the next session’s open-to-close move, less fees, and only if the opening order fills.",
    ),
    "174_narrow_range_release": (
        "A quiet day can tempt traders to expect a large move, but quietness alone does not "
        "indicate direction. This rule waits for a later close above that quiet day’s high before "
        "it considers buying. Waiting distinguishes a confirmed upward move from a guess about "
        "where the range will break.",
        "Keep three sessions straight: the narrow day, the day that confirms the break, and the "
        "next day when the order can fill. The profit from a rise on the confirmation day was not "
        "available to someone who needed its closing price as evidence.",
    ),
    "175_dual_horizon_momentum": (
        "A strong recent month can be just a bounce inside a weak quarter. Requiring gains over "
        "two horizons tests for more persistent strength. The two measurements share some of the "
        "same days, so agreement is not two independent pieces of evidence.",
        "A positive signal gives permission to hold the next session only. The account sells at "
        "the close and pays again if it re-enters. Even if the closing-price trend is strong, "
        "overnight gains are missed and repeated costs can erase the daytime gains.",
    ),
    "176_regime_switch": (
        "A dip buyer and a breakout buyer can interpret the same sharp price move in opposite "
        "ways. This strategy first uses the direction of a long-term average to choose which "
        "question to ask: buy new strength in a rising regime, or look for an unusually deep dip "
        "otherwise.",
        "Read the branch name before the active reading. A breakout margin is a percentage beyond "
        "a prior high; a reversal reading counts standard deviations below a mean. Those numbers "
        "cannot be averaged as if they had the same units. Compare each branch’s actual "
        "contribution to simulated net profit instead.",
    ),
    "125_execution_labels": (
        "Suppose a fund jumps overnight, then falls from the open to the close. Yesterday’s shareholder and this morning’s buyer can honestly report opposite returns. Before forecasting a return, specify which of those people the model is supposed to help.",
        "Use the adjusted series to compare ownership across dates. Use the ordinary open and close to measure a same-session trade before fees. Multiplying the overnight and session factors should recover the adjusted holding return; it does not turn the overnight gain into money the opening buyer received.",
    ),
    "130_trend_tickets": (
        "A positive week is observable after the fifth price change. It does not entitle a trend follower to that week’s profit. The first question is what happens to the money put at risk in the following session.",
        "Follow one signal through requested shares, filled shares and closing cash. Compare the ending balance with doing nothing and with entering every session. Losing less than a busy trader is different from making money.",
    ),
    "137_forecast_target_audit": (
        "Changing both the market and the model makes it hard to tell why two backtests differ. Here the same ridge regression answers two questions about SPY: where does the fund finish relative to yesterday’s close, and where does it finish relative to today’s open?",
        "The opening buyer can capture only the second move. Compare both forecasts against that move on all evaluation dates, not just fills. Then compare the accounts: a small error on many days can matter less to profit than a large miss on one day the forecast actually triggered a trade.",
    ),
    "72_tail_contributions": (
        "Putting 40 cents of each dollar into bonds does not mean bonds account for 40 cents of every bad-day loss. To find out what hurt this portfolio, first identify its bad days. Only then look at what each holding did on those dates.",
        "The component column is in percentage points of portfolio value. Its two entries add to the average loss in the portfolio tail. The standalone column asks a different question: how bad was each holding when that holding itself was in trouble? Those days need not coincide.",
    ),
    "73_filtered_tail": (
        "A one-percent loss in a quiet market may be more unusual than a two-percent loss in a turbulent one. Yesterday’s percentages and yesterday’s surprises are two different libraries of scenarios. Which should set tomorrow’s risk limit?",
        "The raw model reuses actual percentage losses. The filtered model replays surprises in units of forecast volatility. Compare the two limits on the same outcome date. A limit can change even when no new worst observation enters the window.",
    ),
    "74_breach_clusters": (
        "Four limit breaches spread through a quarter give a desk time to recover. Four in one week put pressure on liquidity precisely when a risk limit should be useful. Counting four in each case misses the difference.",
        "Compare how often a breach follows a quiet day with how often it follows another breach. Read the denominators in the transition table: no observed consecutive breaches is different from having no prior breach on which to condition.",
    ),
    "75_joint_tail_score": (
        "Two desks can set the same loss limit but reserve very different amounts for the days it breaks. Counting breaches gives them identical marks. A joint score also asks what each desk forecast about the severity of the loss.",
        "Lower average FZ0 is better. A negative paired difference favors the filtered forecast, not the portfolio’s return. If plausible mean differences lie on both sides of zero, the sample does not settle which forecast to adopt.",
    ),
    "76_vix_implied_move": (
        "If a headline says VIX is up, it tells you that the size of S&P 500 fluctuations priced by options has changed. It does not tell you whether to subtract that number from the stock index. An options desk first asks: how big a move, over what period, and in what units?",
        "Read the 30-day percentage as a scale and the last column as that scale expressed in S&P 500 points. The same VIX reading implies more points at a higher stock-index level. Neither column is a promised maximum loss.",
    ),
    "77_kospi_realized_range": (
        "A Seoul investor can finish the day where they started after a large intraday swing. The opposite is possible too: a market can open far below yesterday’s close and then barely trade outside its opening level. A single volatility number can hide either experience.",
        "Compare the two annualized percentages on the same date. A positive gap means the close-based estimate was larger; it does not prove that overnight news caused the whole difference. This is the broad KOSPI Composite, not a measurement of what KOSPI 200 options cost.",
    ),
    "78_vkospi_forward_variance": (
        "An investor buying protection pays a price set before the coming month has happened. To judge how much movement was priced, keep the Korean option-market quote from that date and watch what the matching KOSPI 200 cash index actually does afterward.",
        "A positive variance gap means the option-implied variance exceeded this later close-based proxy; a negative gap means the path was rougher than the quote implied. A market can return to its starting level after large swings. The gap is not the profit on an option trade.",
    ),
    "79_vix_at_seoul_close": (
        "Suppose you write the Seoul closing note. You can compare the locally published VKOSPI with a US VIX close already on record. You cannot quote the US closing mark that will arrive while Korea sleeps, even if a spreadsheet puts it on the same row.",
        "Read the Korean date, US source date and age together. A positive gap means Korean options priced higher annualized volatility than that earlier US mark. It is a comparison of two countries’ index options, not a simultaneous quote or a tradeable price difference.",
    ),
    "182_chain_iv_vs_rv": (
        "Is protection expensive, or has the market simply had a quiet fortnight? You can change the answer by changing the slice of past prices without changing the price of either option. Start with the same underlying and write down which dates each measure sees.",
        "A positive gap means the option-implied annualized volatility exceeds measured trailing volatility. The two dollar cases ask what one long straddle would earn if SPY finished one illustrative RV-sized move up or down. Neither case is a forecast. The option debit comes from asks, not from subtracting volatility percentages.",
    ),
    "183_long_straddle": (
        "Being right that a market will move is not enough when you buy both directions. The winning option has to make back the premium on the losing option as well as its own. The question is how far SPY finishes from the strike, not how exciting the journey was.",
        "Read the bottom of the V as the entire debit at risk on one call and one put. The two zero crossings are terminal share prices in dollars; the vertical scale is dollar P/L for the complete position, including entry fees.",
    ),
    "184_credit_iron_condor": (
        "A trader sells a range but does not want an uncapped obligation if the market jumps. Buying a more distant option on either side sets a limit on the expiry loss. It also consumes part of the premium that made the sale attractive.",
        "The center plateau is the credit the trader keeps if SPY finishes between the short strikes. Read both tails: on an uneven strike grid one can lose more than the other. A bounded loss is not the same thing as a likely profit.",
    ),
    "185_protective_collar": (
        "Someone who owns shares can pay cash for a put or sell away some possible gains to help cover its price. The choice is easiest to see in the same rally and selloff, starting with the same 100 shares in each case.",
        "Read the difference between the three dollar outcomes at one expiry price. The put alone preserves the rally after its cost. The collar reduces that cost but stops gaining above the call strike. A difference in the two legs’ IVs is not the dollar cost of the hedge.",
    ),
}
