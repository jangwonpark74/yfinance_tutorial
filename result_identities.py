"""Independent row identities for connecting the published result to its inputs."""

from dataclasses import dataclass
from typing import Callable


@dataclass(frozen=True)
class Identity:
    inputs: tuple[str, ...]
    calculate: Callable[..., float]
    tex: str
    meaning: str


def difference(a, b):
    return a - b


def growth(a, b):
    return 100 * (a / b - 1)


IDENTITIES = {
    1: Identity(
        ("High", "Low"),
        difference,
        "A-B",
        "Subtract the low from the high. The range has no direction.",
    ),
    8: Identity(
        ("Close to open %", "Session %"),
        lambda a, b: a + b + a * b / 100,
        r"A+B+\frac{AB}{100}",
        "The session return acts on the opening balance, so include the interaction term.",
    ),
    12: Identity(
        ("005930.KS", "KRW=X"),
        lambda a, b: a / b,
        r"\frac{A}{B}",
        "Divide won per share by won per dollar to obtain dollars per share.",
    ),
    16: Identity(
        ("Volume", "Prior median"),
        lambda a, b: a / b,
        r"\frac{A}{B}",
        "A multiple of one means ordinary volume relative to the prior window. Today is excluded from its own benchmark.",
    ),
    22: Identity(
        ("normalized", "gaap"),
        difference,
        r"A-B",
        "A positive gap means normalized earnings exceed GAAP earnings for this period.",
    ),
    24: Identity(
        ("Sales USD bn", "Prior sales USD bn"),
        growth,
        r"100(\frac{A}{B}-1)",
        "Use the matched prior fiscal year as the base, not simply the previous row.",
    ),
    25: Identity(
        ("Gross margin %", "Operating margin %"),
        difference,
        r"A-B",
        "The gap measures the share of sales absorbed between gross and operating profit.",
    ),
    27: Identity(
        ("Rebuilt FCF USD bn", "Reported FCF USD bn"),
        difference,
        "A-B",
        "A positive difference means the reconstruction exceeds reported free cash flow.",
    ),
    28: Identity(
        ("Diluted shares mn", "Basic shares mn"),
        growth,
        r"100(\frac{A}{B}-1)",
        "This measures the increase in shares, not the percentage decline in earnings per share.",
    ),
    29: Identity(
        ("Operating cash USD bn", "Net income USD bn"),
        lambda a, b: a / b,
        r"\frac{A}{B}",
        "Read the ratio as operating cash per dollar of positive earnings.",
    ),
    30: Identity(
        ("high", "low", "avg"),
        lambda a, b, c: 100 * (a - b) / c,
        r"100\frac{A-B}{C}",
        "Scale the analyst range by the positive consensus. This is dispersion, not a confidence interval.",
    ),
    31: Identity(
        ("current", "30daysAgo"),
        difference,
        r"A-B",
        "Keep the same forecast horizon. This is a change in estimated earnings, not an earnings surprise.",
    ),
    32: Identity(
        ("upLast30days", "downLast30days", "Activity"),
        lambda a, b, c: 100 * (a - b) / c,
        r"100\frac{A-B}{C}",
        "Divide net revisions by all revisions. Equal counts mean zero breadth; no activity leaves breadth undefined.",
    ),
    33: Identity(
        ("EPS surprise", "epsEstimate"),
        lambda a, b: 100 * a / abs(b),
        r"100\frac{A}{|B|}",
        "Using the magnitude of the estimate keeps the sign of the surprise even when expected earnings are negative.",
    ),
    34: Identity(
        ("strongBuy", "buy", "Coverage"),
        lambda a, b, c: 100 * (a + b) / c,
        r"100\frac{A+B}{C}",
        "The numerator combines both favorable categories. The denominator includes all reported recommendations.",
    ),
    35: Identity(
        ("Target", "Current"),
        growth,
        r"100(\frac{A}{B}-1)",
        "The current price is the base. A target is not a promised future sale price.",
    ),
    38: Identity(
        ("QQQ %", "SPY %"),
        difference,
        "A-B",
        "The difference in sector weights is in percentage points, not percent growth.",
    ),
    41: Identity(
        ("Forward P/E", "Other two P/E"),
        growth,
        r"100(\frac{A}{B}-1)",
        "Compare the stock with the median of the other two stocks. The stock itself is excluded from its benchmark.",
    ),
    42: Identity(
        ("Close USD", "Assumed P/E"),
        lambda a, b: a / b,
        r"\frac{A}{B}",
        "This is the earnings per share needed to justify the close at the assumed multiple.",
    ),
    43: Identity(
        ("After dividend USD bn", "Buybacks USD bn"),
        difference,
        r"A-B",
        "Dividends were already deducted. Subtract only the repurchase outflow here.",
    ),
    44: Identity(
        ("MSFT gap %", "QQQ gap %"),
        difference,
        r"A-B",
        "Compare the two opening gaps over the same dates. The difference does not establish causation.",
    ),
    45: Identity(
        ("Exit USD", "Trigger USD", "Cost bp/side", "Shares"),
        lambda a, b, c, d: d * (a * (1 - c / 10000) - b * (1 + c / 10000)),
        r"D[A(1-\frac{C}{10000})-B(1+\frac{C}{10000})]",
        "Apply the cost to each side separately. This scenario assumes a purchase at the trigger and a sale at the stated exit.",
    ),
    47: Identity(
        ("Adj Close", "Running peak"),
        growth,
        r"100(\frac{A}{B}-1)",
        "Use the highest adjusted close observed so far, not the eventual sample high.",
    ),
    48: Identity(
        ("High", "Low", "Prior close used"),
        lambda a, b, c: max(a, c) - min(b, c),
        r"\max(A,C)-\min(B,C)",
        "Include the prior close in the span. A gap can make the true range larger than today’s high minus low.",
    ),
    52: Identity(
        ("Mean daily bp", "Geometric daily bp"),
        difference,
        r"A-B",
        "The arithmetic average and compound growth rate refer to the same daily interval.",
    ),
    53: Identity(
        ("Mean bp", "Win contribution bp"),
        difference,
        r"A-B",
        "Flat days add zero. Subtract the contribution of gains to isolate losses across all days.",
    ),
    62: Identity(
        ("EWMA QLIKE", "Expanding QLIKE"),
        difference,
        r"A-B",
        "Lower loss is better. A negative difference favors the exponentially weighted forecast on these dates.",
    ),
    65: Identity(
        ("Signed gap share %",),
        lambda a: max(a, 0),
        r"\max(A,0)",
        "Keep only positive differences. A negative signed gap cannot be interpreted as negative jump variation.",
    ),
    72: Identity(
        ("Weight %", "Loss in portfolio tail %"),
        lambda a, b: a * b / 100,
        r"\frac{AB}{100}",
        "Use the loss on the portfolio’s tail dates, not the asset’s own worst dates.",
    ),
    74: Identity(
        ("Sessions", "Hit rate %"),
        lambda a, b: a * b / 100,
        r"\frac{AB}{100}",
        "Recover the number of breaches by multiplying the unrounded rate by the evaluated session count.",
    ),
    75: Identity(
        ("Filtered mean FZ0", "Raw mean FZ0"),
        difference,
        r"A-B",
        "The order matters: a positive difference means higher average loss for the filtered method.",
    ),
    76: Identity(
        ("VIX pts",),
        lambda a: a * (30 / 365) ** 0.5,
        r"A\sqrt{\frac{30}{365}}",
        "Scale annualized volatility to 30 calendar days. The result gives a move size, not a direction.",
    ),
    77: Identity(
        ("Close vol %", "Range vol %"),
        difference,
        r"A-B",
        "Both estimates use a common annualized scale. The gap is measured in percentage points.",
    ),
    78: Identity(
        ("Implied var pt²", "Realized var pt²"),
        difference,
        r"A-B",
        "Subtract variances, not volatility levels. The unit is squared volatility points.",
    ),
    79: Identity(
        ("VKOSPI pts", "Last VIX pts"),
        difference,
        r"A-B",
        "Use the last available US observation at the Seoul cutoff, not a later same-date close.",
    ),
    80: Identity(
        ("SPY contribution pp", "TLT contribution pp", "GLD contribution pp"),
        lambda a, b, c: a + b + c,
        "A+B+C",
        "Each contribution already includes its portfolio weight. Do not weight it again.",
    ),
    84: Identity(
        ("End %", "Start %"),
        difference,
        r"A-B",
        "This weight change comes from relative performance before another rebalance.",
    ),
    87: Identity(
        ("Vol contribution pp", "Portfolio vol %"),
        lambda a, b: 100 * a / b,
        r"100\frac{A}{B}",
        "Divide the holding’s volatility contribution by total portfolio volatility, not by invested capital.",
    ),
    88: Identity(
        ("Vol at +1 correlation %", "Vol %"),
        lambda a, b: a / b,
        r"\frac{A}{B}",
        "Under perfect positive correlation, the weighted standalone volatilities add. Compare that value with actual portfolio volatility.",
    ),
    93: Identity(
        ("Start weight %", "Asset return %"),
        lambda a, b: a * b / 100,
        r"\frac{AB}{100}",
        "Apply the weight held before the stress move. A positive contribution offsets losses elsewhere.",
    ),
    99: Identity(
        ("Mean %", "Cash rate %", "Vol %"),
        lambda a, b, c: (a - b) / c,
        r"\frac{A-B}{C}",
        "Divide the risky portfolio’s excess return by its volatility. A cash-only book has no defined slope.",
    ),
    101: Identity(
        ("Cash %",),
        lambda a: 100 - a,
        r"100-A",
        "The portfolio budget is 100%. Cash and risky holdings must exhaust that budget.",
    ),
    104: Identity(
        ("Historical mean %", "CAPM mean %"),
        difference,
        r"A-B",
        "The historical mean is the observed side of the comparison. A positive gap is not a forecast of alpha.",
    ),
    106: Identity(
        ("Upper %", "Lower %"),
        lambda a, b: (a - b) / 3.92,
        r"\frac{A-B}{3.92}",
        "The interval extends 1.96 standard errors on each side. Divide its full width by twice that multiplier.",
    ),
    115: Identity(
        ("Signed log move %", "Travelled log %"),
        lambda a, b: abs(a) / b,
        r"\frac{|A|}{B}",
        "Take the magnitude of the net move before dividing by total distance. Reversals lower this ratio.",
    ),
    120: Identity(
        ("RMSE bp", "Baseline RMSE bp"),
        lambda a, b: 1 - (a / b) ** 2,
        r"1-(\frac{A}{B})^2",
        "Squaring the error ratio compares mean squared errors. A negative result favors the frozen baseline.",
    ),
    122: Identity(
        ("At boundary", "Beyond boundary"),
        lambda a, b: a + b,
        r"A+B",
        "An outcome on the boundary is already too late under the strict timing rule.",
    ),
    125: Identity(
        ("Close USD", "Open USD"),
        lambda a, b: 10000 * (a / b - 1),
        r"10000(\frac{A}{B}-1)",
        "Only the move after entry belongs to this session. One basis point is one hundredth of a percent.",
    ),
    126: Identity(
        ("Bought %", "Sold %"),
        lambda a, b: a + b,
        "A+B",
        "Both purchases and sales use trading capacity. Netting them would hide a rebalance.",
    ),
    127: Identity(
        ("Gross return %", "Net return %"),
        difference,
        "A-B",
        "Ending return drag includes the effect of money no longer available to compound.",
    ),
    129: Identity(
        ("Fees paid per 100", "One-way fee bp"),
        lambda a, b: 10000 * a / b,
        r"10000\frac{A}{B}",
        "Recover traded dollars from fees and the one-way rate. This is a dollar volume, not a count of rebalances.",
    ),
    134: Identity(
        ("Mean predicted %", "Mean observed %"),
        difference,
        r"A-B",
        "A positive average error means overprediction. Large positive and negative errors can cancel.",
    ),
    137: Identity(
        ("Ending USD",),
        lambda a: 100 * (a / 10000 - 1),
        r"100(\frac{A}{10000}-1)",
        "Compare ending wealth with the initial $10,000. Fees are already reflected in the balance.",
    ),
    173: Identity(
        ("EMA 10", "EMA 30"),
        difference,
        "A-B",
        "A positive spread alone is not a crossover. The prior spread must also have been nonpositive.",
    ),
    177: Identity(
        ("bid", "ask"),
        lambda a, b: (a + b) / 2,
        r"\frac{A+B}{2}",
        "The midpoint is a quote reference, not a transaction.",
    ),
    178: Identity(
        ("ask", "bid"),
        lambda a, b: 200 * (a - b) / (a + b),
        r"200\frac{A-B}{A+B}",
        "Divide the full spread by the midpoint, not the ask. Only screened quotes are comparable.",
    ),
    179: Identity(
        ("Volume", "Open interest"),
        lambda a, b: a / b,
        r"\frac{A}{B}",
        "Trading volume is a flow; open interest is an outstanding stock. The ratio can exceed one.",
    ),
    182: Identity(
        ("ATM IV %", "Trailing RV %"),
        difference,
        "A-B",
        "The difference compares forward implied volatility with a backward estimate, in percentage points.",
    ),
    183: Identity(
        ("Scenario spot USD", "Strike USD", "Max loss USD"),
        lambda a, b, c: 100 * abs(a - b) - c,
        r"100|A-B|-C",
        "The pair pays for distance from the strike. The debit already includes entry fees.",
    ),
    184: Identity(
        (
            "Scenario spot USD",
            "Net credit/share",
            "Long put K",
            "Short put K",
            "Short call K",
            "Long call K",
        ),
        lambda a, b, c, d, e, f: 100
        * (b + max(c - a, 0) - max(d - a, 0) - max(a - e, 0) + max(a - f, 0)),
        r"100[B+(C-A)^+-(D-A)^+-(A-E)^++(A-F)^+]",
        "A superscript plus means keep the positive part, otherwise use zero. Add the net credit to both long payoffs and subtract both short payoffs. Multiply the per-share amount by 100. The credit already includes fees.",
    ),
    185: Identity(
        ("Put-only P/L USD", "Collar less put-only USD"),
        lambda a, b: a + b,
        r"A+B",
        "Add the incremental effect of the short call to the protected position.",
    ),
    187: Identity(
        ("30Y yield %", "5Y yield %"),
        lambda a, b: 100 * (a - b),
        "100(A-B)",
        "One percentage point of yield difference is 100 basis points.",
    ),
    188: Identity(
        ("10Y yield %", "Interpolated %"),
        lambda a, b: 100 * (a - b),
        r"100(A-B)",
        "The residual is in basis points. Positive means the ten-year yield lies above the interpolated curve.",
    ),
    189: Identity(
        ("30Y change bp", "5Y change bp"),
        difference,
        r"A-B",
        "Subtract the short-end move from the long-end move. A positive change steepens this spread.",
    ),
    190: Identity(
        ("5Y residual bp", "10Y residual bp", "30Y residual bp"),
        lambda a, b, c: max(abs(a), abs(b), abs(c)),
        r"\max(|A|,|B|,|C|)",
        "Use magnitudes to find the maturity least well described by the parallel shock.",
    ),
    191: Identity(
        ("10Y yield %",),
        lambda a: 100 / (1 + a / 100) ** 10,
        r"\frac{100}{(1+A/100)^{10}}",
        "Convert the quoted percent to a decimal and discount the $100 payment for ten years.",
    ),
    192: Identity(
        ("Coupon PV USD", "Principal PV USD"),
        lambda a, b: a + b,
        r"A+B",
        "Both legs are already discounted. Do not discount the total a second time.",
    ),
    193: Identity(
        ("Price USD", "Modified duration years"),
        lambda a, b: a * b / 10000,
        r"\frac{AB}{10000}",
        "A one-basis-point yield change is 0.0001 in decimal units. This is a local loss estimate.",
    ),
    195: Identity(
        ("Coupon return %", "Price return %"),
        lambda a, b: a + b,
        r"A+B",
        "Both components use the initial price as their denominator, so add rather than compound them.",
    ),
    196: Identity(
        ("5Y claim USD", "10Y claim USD"),
        lambda a, b: a + b,
        "A+B",
        "Add the two discounted claims. The payments are already expressed in today’s dollars.",
    ),
    197: Identity(
        ("Surplus USD", "Liability PV USD"),
        lambda a, b: 100 * (1 + a / b),
        r"100(1+\frac{A}{B})",
        "Surplus is assets minus liabilities. Add it back before dividing by the obligation.",
    ),
    198: Identity(
        ("Liability DV01 USD", "Asset minus liability DV01 USD"),
        lambda a, b: a + b,
        r"A+B",
        "Recover asset sensitivity by adding the signed mismatch to liability sensitivity.",
    ),
    201: Identity(
        ("Manager %", "Policy %"),
        difference,
        "A-B",
        "Subtract the policy return for the same period. Relative wealth growth uses a different denominator.",
    ),
    202: Identity(
        ("Manager mean %", "Policy mean %"),
        lambda a, b: 100 * a / b,
        r"100\frac{A}{B}",
        "Use means from the same regime. In a falling market, both means can be negative.",
    ),
    203: Identity(
        ("Positive contribution pp", "Negative contribution pp"),
        lambda a, b: a + b,
        r"A+B",
        "Both contributions use the full observation count. The loss contribution already carries its sign.",
    ),
    205: Identity(
        ("Manager USD", "Policy USD"),
        difference,
        r"A-B",
        "Compare wealth on the same date rather than summing periodic active returns.",
    ),
    206: Identity(
        ("Policy equity %", "Policy bonds %"),
        lambda a, b: 0.1 * (a - b),
        r"0.10(A-B)",
        "Moving ten percentage points from bonds to equities earns one tenth of the return difference.",
    ),
    207: Identity(
        ("Equity selection pp", "Bond selection pp"),
        lambda a, b: a + b,
        r"A+B",
        "Combine the two sleeve effects using the selection convention in this lab.",
    ),
    208: Identity(
        ("Equity interaction pp", "Bond interaction pp"),
        lambda a, b: a + b,
        r"A+B",
        "The interaction captures the joint effect of differing weights and sleeve returns.",
    ),
    209: Identity(
        ("Allocation pp", "Policy-weight selection pp", "Interaction pp"),
        lambda a, b, c: a + b + c,
        r"A+B+C",
        "Policy-weight selection requires the separate interaction term. Do not add it twice.",
    ),
    210: Identity(
        ("Linked allocation pp", "Linked selection pp", "Linked interaction pp"),
        lambda a, b, c: a + b + c,
        r"A+B+C",
        "Add effects only after linking them to the same terminal date.",
    ),
    215: Identity(
        ("Paid USD", "Unpaid USD"),
        lambda a, b: a + b,
        r"A+B",
        "Authorization includes the amount that could not be funded. Paid cash alone understates the request.",
    ),
    216: Identity(
        ("Reserve invested USD",),
        lambda a: 100 - a,
        r"100-A",
        "The reserve takes priority. Only the remainder of the $100 starting budget can bear risk.",
    ),
    217: Identity(
        ("10Y proxy %", "Hurdle gap pp"),
        lambda a, b: a + b,
        r"A+B",
        "Add the excess hurdle in percentage points to the reference yield to recover the annual requirement.",
    ),
    218: Identity(
        ("Asset change USD", "Liability change USD"),
        difference,
        r"A-B",
        "An increase in liabilities consumes surplus even if the asset book rises.",
    ),
    219: Identity(
        ("Target assets USD", "Assets USD"),
        lambda a, b: max(a - b, 0),
        r"\max(A-B,0)",
        "Only a shortfall requires new cash. Ignore numerical noise at the funding boundary.",
    ),
    220: Identity(
        ("Stressed surplus USD",),
        lambda a: max(-a, 0),
        r"\max(-A,0)",
        "A negative surplus becomes a positive funding need. A positive surplus requires no call.",
    ),
    223: Identity(
        ("Unique headlines", "Unscored"),
        lambda a, b: 100 * (a - b) / a,
        r"100\frac{A-B}{A}",
        "Keep unscored titles in the denominator. A low coverage rate limits what the tone average describes.",
    ),
}
