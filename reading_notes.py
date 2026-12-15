"""Editorial bridges between topics and hand calculations for the lab reader."""

TOPIC_BRIEFS = {
    1: "Start with the prices inside one trading day. Then follow a shareholder across days, keeping dividends and splits separate from price moves.",
    9: "Read the exchange clock before counting bars. An early close shortens a session without making the data incomplete.",
    10: "Identify the listing, the currency and the local close. Two rows with the same date may represent different information sets.",
    15: "Check the bar itself first. Then compare it with a baseline built only from observations available before that bar.",
    17: "Build the watchlist before scoring it. Keep failed coverage checks visible so the ranking has a clear denominator.",
    19: "Move from one company’s valuation to a group of peers. Check which companies the screen could actually see.",
    22: "Match the definition of earnings to the date it became available. The fiscal period and the announcement date serve different purposes.",
    24: "Follow sales through the statements to cash and then to each share. Keep fiscal periods, reporting units and share counts aligned.",
    30: "Separate what analysts expect, how much they disagree and how their forecasts changed. Check coverage before reading a consensus.",
    36: "Look through fund names to the underlying positions. Compare weights on the same basis before adding a second fund.",
    41: "Turn a valuation assumption into a price scenario, then trace what an order and an exit would cost. Keep the thesis separate from the fill.",
    46: "Read variability, loss from a peak and co-movement separately. Each describes a different way the same price path can matter.",
    51: "Compound the returns first. Then examine the size, timing and persistence of losses that the final balance hides.",
    61: "Freeze the forecast before its outcome. Compare methods on the same dates and check how much evidence the sample provides.",
    72: "Start with losses on the portfolio’s worst days. Then compare the forecast threshold with the losses that crossed it.",
    76: "Align the forecast date, market close and future measurement window before comparing implied and realized volatility.",
    80: "Build one portfolio return from weighted contributions. Then use covariance to see why its risk is not a weighted average of individual risks.",
    84: "Distinguish money invested from risk contributed. Change the weights and covariance assumptions separately to see which drives the result.",
    94: "Start with portfolios the constraints allow. Compare their risk at a common return target before choosing a point on the frontier.",
    100: "Introduce cash as an alternative to risky assets. Separate the return a model implies from the return the sample delivered.",
    105: "Estimate weights on earlier observations, freeze them and evaluate later wealth after costs against a simple allocation.",
    110: "Define the signal using information available at the time. Compare the ranking with later outcomes and check for common exposures.",
    120: "Set aside later dates before selecting a model. Use simple alternatives and deliberately broken comparisons to challenge the result.",
    125: "Mark the first tradable price, then follow the holdings and fees. A return label is only useful if the account can earn it.",
    131: "Move the training cutoff forward one forecast at a time. Compare predictive error and trading results separately.",
    138: "Follow a forecast through the entry rule to the opening order. Check whether the expected move clears trading costs.",
    146: "Compare the chance of winning with the size of gains and losses. Then examine how position size changes account exposure.",
    154: "Check which observations determined the regime or model fit. Compare the resulting trades under less favorable cost assumptions.",
    162: "Separate a move away from a reference level from the rule that triggers an order. Track the sessions that remain in cash.",
    172: "Distinguish a persistent trend from the day a rule changes state. Follow that change to the next eligible order.",
    177: "Read both sides of one quote. A midpoint summarizes the spread but does not guarantee an execution at that price.",
    178: "Screen for usable quotes before comparing strikes or expiries. Keep missing pairs out of the measured volatility gap.",
    182: "Compare volatility horizons first. Then translate each position into cash paid today and profit or loss at expiry.",
    186: "Separate the level of yields from changes in slope and curvature. Keep maturity labels and basis points attached to every shock.",
    191: "Discount a payment to today, then move the yield. Compare the repriced bond with a local sensitivity estimate.",
    196: "Price the obligation before sizing its hedge. Move individual maturities to reveal exposures that an overall duration match can hide.",
    201: "Define the benchmark and the period first. Compare the manager’s outcome with what the mandate required over that same period.",
    206: "Separate the effect of choosing different weights from choosing different securities. Reconcile the pieces to the multi-period result.",
    211: "Follow withdrawals through the account in time order. The same returns in a different sequence can support different spending.",
    216: "Compare assets and obligations under the same shocks. Carry the remaining funding gap and its assumptions into the decision memo.",
    221: "Check publication time and remove duplicate stories before averaging tone. Report how many distinct headlines could be scored.",
}

# These are hypothetical arithmetic examples, never quoted provider observations.
CALCULATIONS = {
    1: (
        "Subtract the low from the high, in dollars per share.",
        r"105-95=10",
        "The range is $10. Buying and selling at $100 still earns $0 before costs.",
    ),
    24: (
        "Divide the change in sales by last year’s sales. Both amounts are in billions.",
        r"\frac{110-100}{100}=0.10",
        "Sales rose 10%. The billions cancel because both periods use the same unit.",
    ),
    51: (
        "Start with $100. Apply the loss to the balance after the gain.",
        r"100(1.10)(0.90)=99",
        "The ending balance is $99. Equal percentage moves in opposite directions cost 1% here.",
    ),
    80: (
        "Multiply each weight by its return in percent. Gold contributes zero in this example.",
        r"0.5(2)+0.3(-1)+0.2(0)=0.7",
        "Stocks add 1 percentage point and bonds subtract 0.3. The account gains 0.7%.",
    ),
    125: (
        "The fund closed at $100 yesterday. Today it opens and closes at $105.",
        r"\frac{105}{105}-1=0",
        "The overnight holder gained 5%. A buyer at the open earned 0% before costs.",
    ),
    126: (
        "Move from 60/40 back to 50/50. Count the sale and purchase separately.",
        r"|50-60|+|50-40|=20",
        "For each $100 held, $10 is sold and $10 bought. Both legs together trade 20% of wealth.",
    ),
    138: (
        "Write a five-basis-point fee as 0.0005. Divide the entry cost factor by the exit proceeds factor.",
        r"\frac{1.0005}{0.9995}-1\approx0.0010005",
        "The price must rise about 10.005 basis points just to break even. A forecast is not a fill.",
    ),
    173: (
        "For a 10-session EMA, start at $100 and use a new adjusted close of $111.",
        r"100+\frac{2}{11}(111-100)=102",
        "The fast average moves $2. A crossover also needs the slow average and the prior ordering of both lines.",
    ),
    177: (
        "Divide the bid–ask spread by the midpoint, using dollars per share throughout.",
        r"\frac{2.10-1.90}{2.00}=0.10",
        "The spread is 10% of the midpoint. Neither the midpoint nor the last trade guarantees an executable price.",
    ),
    183: (
        "Use the fictional $100 strike. At $104 expiry, only the call pays. One contract covers 100 shares.",
        r"100(4)-411.30=-11.30",
        "The pair loses $11.30 after entry fees. The chart uses its own sample, not these assumed premiums.",
    ),
    186: (
        "Subtract the earlier yield from the later one. Both quotes are already in percent.",
        r"100(4.32-4.20)=12",
        "The yield rose 12 basis points, or 0.12 percentage points. This is not a bond return.",
    ),
    191: (
        "Discount a single $100 payment due in one year at an annual rate of 5%.",
        r"\frac{100}{1+0.05}\approx95.24",
        "About $95.24 invested today grows to $100 in one year. A higher discount rate lowers today’s value.",
    ),
    223: (
        "Remove the duplicate first. Two of the three distinct titles receive a score.",
        r"100\times\frac{2}{3}\approx66.67",
        "Scored coverage is 66.67%. The two scores cancel, but the third title has no score at all.",
    ),
}

CHAPTER_CLOSE = {
    "data": "A price only makes sense with its listing, adjustment policy and timestamp. Apply the same discipline to company reports: the period end is not the day an investor learned the result.",
    "research": "A thesis connects an assumption to a price and an order. Now set the story aside and measure how far the position could fall and how long a loss could last.",
    "risk": "A forecast must be judged against later losses over the same horizon. For a portfolio, keep the dates aligned and account for how holdings move together.",
    "portfolio": "A portfolio fitted to earlier prices earns its evidence on later dates, after fees. Give every new signal the same separation between selection and evaluation.",
    "inference": "Forecast error and trading profit answer different questions. Carry the forecast timestamp, entry rule and costs into the next comparison so that a model cannot trade on information it did not have.",
    "strategies": "An order can remain unfilled even when the signal is right. In an option chain, that distinction starts with the bid and ask: the midpoint is not an offer to trade.",
    "options": "A payoff at expiry is a future cash flow. To compare payments due at different dates, the next chapter brings them back to a common valuation date.",
    "institutional": "A funding decision depends on which obligations and market observations were known at the time. Apply the same timing check to news: publication and retrieval can differ.",
    "news": "A score summarizes only the distinct headlines that could be scored. Keep the timestamps, missing observations and denominator with the result. These checks apply to every dataset in the course.",
}

# Each chapter has one entry requirement and one three-step research diagram.
CHAPTER_START = {
    "data": (
        "No finance background required. Start with one row of prices.",
        ("Quote", "Trading session", "Usable return"),
    ),
    "research": (
        "Bring the distinction between the date of an event and the date you could observe it.",
        ("Filing", "Estimate", "Valuation"),
    ),
    "risk": (
        "Start with comparable returns over matching intervals, not raw price levels.",
        ("Return path", "Loss estimate", "Later losses"),
    ),
    "portfolio": (
        "Review how two assets move together. A weight is a share of capital, not a share count.",
        ("Asset returns", "Weights", "Holdout wealth"),
    ),
    "inference": (
        "Use a dated return panel. Separate the observation date from the first possible trade.",
        ("Signal", "Later outcome", "Baseline comparison"),
    ),
    "strategies": (
        "Know when a forecast becomes available and which costs apply on each side of a trade.",
        ("Forecast", "Order and fill", "Net account"),
    ),
    "options": (
        "Distinguish a quote from a fill. Check whether the price is per share or per contract.",
        ("Bid and ask", "Premium paid", "Expiry profit"),
    ),
    "institutional": (
        "Review compounding and the difference between a percentage point and a basis point.",
        ("Yield curve", "Cash flows", "Funding gap"),
    ),
    "news": (
        "Start with a retrieval timestamp and a ticker. A publisher’s timestamp alone is not an availability record.",
        ("Article feed", "Unique titles", "Scored coverage"),
    ),
}
