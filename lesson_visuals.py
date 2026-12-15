"""Static, sample-backed visual explanations for the yfinance research labs."""

from __future__ import annotations

from base64 import b64encode
from dataclasses import dataclass
from html import escape
from io import BytesIO
from math import isfinite

import matplotlib as mpl
import numpy as np
import pandas as pd
from matplotlib.figure import Figure
from matplotlib.ticker import MaxNLocator, StrMethodFormatter

from examples.lab_ids import new_id
from quant_notes import QUANT_VIEWS


@dataclass(frozen=True)
class View:
    kind: str
    title: str
    key: str
    fields: tuple[str, ...]
    unit: str
    guide: str
    skip_first: bool = False
    tab: str = ""


# Specify what to compare, not just which columns happen to be numeric. Each
# axis has one unit; quantities with different units get independent views.
VIEWS = {
    201: View(
        "lines",
        "Turn adjusted ETF closes into a portfolio return",
        "Date",
        ("Portfolio %",),
        "Daily return (%)",
        "Each point is one day’s weighted return. Switch to contributions to see when bonds or gold offset stocks.",
    ),
    202: View(
        "bars",
        "Choose a return estimate for the optimizer",
        "Asset",
        ("Arithmetic %", "Growth %"),
        "Annualized return (%)",
        "Compare two summaries of the same ETF rather than ranking the funds on mismatched horizons.",
    ),
    203: View(
        "bars",
        "Reconcile six terms to portfolio variance",
        "Pair",
        ("Variance term %²",),
        "Annual variance (percentage points squared)",
        "Read each bar as a signed addition; no individual bar is the portfolio volatility.",
    ),
    204: View(
        "bars",
        "Hold volatility fixed and change correlation",
        "Correlation",
        ("Vol %",),
        "Annualized volatility (%)",
        "The lockstep case is an upper bound for a long-only weighted mix with these marginal risks.",
    ),
    205: View(
        "numeric",
        "Trace the stock–bond opportunity set",
        "SPY %",
        ("Vol %",),
        "Annualized volatility (%)",
        "Read from all bonds on the left to all stocks on the right; the minimum need not be at an endpoint.",
    ),
    206: View(
        "bars",
        "Can adding gold raise the minimum attainable risk?",
        "Universe",
        ("Vol %",),
        "Annualized volatility (%)",
        "If the second bar is shorter, eligibility helped risk on this sample; it need not help realized returns.",
    ),
    207: View(
        "frontier",
        "Draw the efficient frontier",
        "Vol %",
        ("Mean %",),
        "Annual arithmetic mean (%)",
        "Moving right accepts more volatility; a surviving point must buy a higher estimated mean.",
    ),
    208: View(
        "bars",
        "Buy the least risk that clears a return floor",
        "Floor %",
        ("Vol %",),
        "Minimum annualized volatility (%)",
        "The final missing bar is marked n/a: failure to meet a target is not a risk-free investment.",
    ),
    209: View(
        "bars",
        "Put a price on variance",
        "Aversion",
        ("Vol %",),
        "Annualized volatility (%)",
        "Higher aversion may keep the same grid mix or select a less volatile one.",
    ),
    210: View(
        "bars",
        "Find the tangency fund for an assumed cash rate",
        "Cash rate %",
        ("Sharpe",),
        "Excess return / volatility",
        "A missing slope means there was no positive finite risky slope, not a measured Sharpe of zero.",
    ),
    211: View(
        "frontier",
        "Mix a risky fund with cash",
        "Vol %",
        ("Mean %",),
        "Annual arithmetic mean (%)",
        "The line starts at the assumed cash rate, not at the origin.",
    ),
    212: View(
        "bars",
        "Separate fund choice from client risk tolerance",
        "Aversion",
        ("Risky %", "Cash %"),
        "Share of capital (%)",
        "Compare the size of the sleeve, not the standalone ETF weights, when interpreting client preferences.",
    ),
    213: View(
        "bars",
        "Measure the cost of a concentration limit",
        "Cap %",
        ("Sharpe",),
        "Excess return / volatility",
        "Compare eligible counts as well as slopes: a rule may remove many portfolios but spare the best one.",
    ),
    214: View(
        "bars",
        "Infer the premia that would justify a policy",
        "Asset",
        ("Implied premium %", "Historical premium %"),
        "Annual excess return (%)",
        "Treat the difference as a disagreement between inputs, not evidence of mispricing.",
    ),
    215: View(
        "bars",
        "Compare a CAPM benchmark with realized returns",
        "Asset",
        ("CAPM mean %", "Historical mean %"),
        "Annual arithmetic mean (%)",
        "A difference between these bars is a sample residual to this proxy, not a forecast of next year.",
    ),
    216: View(
        "bars",
        "Shrink noisy means before choosing weights",
        "Shrinkage %",
        ("SPY %", "TLT %", "GLD %"),
        "Portfolio weight (%)",
        "Watch allocations move even though not a single observed price or covariance changed.",
    ),
    217: View(
        "interval",
        "Put uncertainty around the estimated mean",
        "Asset",
        ("Lower %", "Premium %", "Upper %"),
        "Annual premium (%)",
        "An interval crossing zero is compatible with premia of either sign under the stated assumptions.",
    ),
    218: View(
        "bars",
        "Change the estimation window, not the decision date",
        "Window",
        ("SPY %", "TLT %", "GLD %"),
        "Portfolio weight (%)",
        "Compare three weights across the two windows; neither fit uses a 2024 return.",
    ),
    219: View(
        "bars",
        "Test frozen risk estimates on later dates",
        "Book",
        ("Fit vol %", "Realized vol %"),
        "Annualized volatility (%)",
        "Compare each forecast with its own later realization before ranking one book against another.",
    ),
    220: View(
        "bars",
        "Defend an optimized portfolio against equal weight",
        "Book",
        ("Gross USD", "Net USD"),
        "Ending wealth (USD per initial $100)",
        "Compare net dollars across books, not a gross optimized balance against a net benchmark.",
    ),
    221: View(
        "cards",
        "Inspect the news item, not a supposed sentiment score",
        "Headline",
        ("Publisher", "Published UTC", "Ticker tag"),
        "Article metadata",
        "A tag means association. Compare publication with the later observed time in the output table.",
    ),
    222: View(
        "cards",
        "Separate scored and abstained headlines",
        "Headline",
        ("Tone", "Score", "Ticker tag"),
        "Keyword label, not expected return",
        "Missing score means the headline was ambiguous, unrelated, or outside the tiny dictionary.",
    ),
    223: View(
        "bars",
        "Audit snapshot coverage before reading the average",
        "Ticker",
        ("Items", "Recent tagged", "Unique headlines"),
        "Article count",
        "The number of scoreable titles can be smaller still; read it with scored coverage in the table.",
    ),
    166: View(
        "lines",
        "Read a Treasury yield move",
        "Date",
        ("10Y change bp", "5Y change bp", "30Y change bp"),
        "Basis points",
        "Keep the move in basis points until you have specified the cash flows it reprices.",
    ),
    167: View(
        "lines",
        "Measure the long–short yield spread",
        "Date",
        ("30Y minus 5Y bp",),
        "Basis points",
        "Look at both endpoints before calling a higher long yield a steeper curve.",
    ),
    168: View(
        "lines",
        "Is the ten-year point off the line?",
        "Date",
        ("Belly residual bp",),
        "Basis points",
        "Weight by distance in years; a ten-year bond is much closer to five than to thirty.",
    ),
    169: View(
        "lines",
        "Which end drove the steepening?",
        "Date",
        ("Slope change bp", "5Y change bp", "30Y change bp"),
        "Basis points",
        "Read the short and long columns before calling a steepening a selloff.",
    ),
    170: View(
        "lines",
        "Separate a common yield move from a twist",
        "Date",
        ("Largest miss bp", "Parallel bp"),
        "Basis points",
        "Compare the common shift with the biggest residual, not the sum of signed residuals.",
    ),
    171: View(
        "lines",
        "Price a future dollar",
        "Date",
        ("PV USD",),
        "USD",
        "Keep the modeled zero-coupon price separate from the observed index quote.",
    ),
    172: View(
        "lines",
        "Why does a bond trade away from par?",
        "Date",
        ("Price USD", "Principal PV USD"),
        "USD",
        "Compare the discounted coupon stream with redemption before interpreting a premium.",
    ),
    173: View(
        "lines",
        "Translate duration into dollars",
        "Date",
        ("DV01 USD", "Repriced 1bp loss USD"),
        "USD",
        "Compare the local estimate with the cash loss on an actual model reprice.",
    ),
    174: View(
        "lines",
        "When does the duration estimate miss?",
        "Date",
        ("Linear error USD", "Quadratic error USD"),
        "USD",
        "Judge the estimates by their signed errors against the fully repriced bond.",
    ),
    175: View(
        "lines",
        "Can price fall while a bond earns its yield?",
        "Date",
        ("Holding return %", "Coupon return %", "Price return %"),
        "Percent",
        "Add the coupon and price components before comparing the total with the starting yield.",
    ),
    176: View(
        "lines",
        "Put two promises on today’s balance sheet",
        "Date",
        ("Liability PV USD", "5Y claim USD", "10Y claim USD"),
        "USD",
        "Discounting the sum at an average maturity would value a different promise.",
    ),
    177: View(
        "lines",
        "When does a funded ratio improve without investment gains?",
        "Date",
        ("Funded %",),
        "Percent",
        "Here assets never move, so all variation in coverage comes from the liability mark.",
    ),
    178: View(
        "lines",
        "Measure the rate risk of a surplus",
        "Date",
        ("Asset DV01 USD", "Liability DV01 USD"),
        "USD",
        "A rate move that hurts the asset position can help the plan if its debt loses more value.",
    ),
    179: View(
        "lines",
        "Build a two-bond liability hedge",
        "Date",
        ("Short sleeve USD", "Long sleeve USD"),
        "USD",
        "Two distinct maturity exposures can meet both conditions, but still leave other risks.",
    ),
    180: View(
        "lines",
        "Break a duration hedge with a curve twist",
        "Date",
        ("After twist surplus USD", "Liability change USD"),
        "USD",
        "Choose a stress the hedge was not designed to match and keep its original holdings fixed.",
    ),
    181: View(
        "lines",
        "Measure the manager against the mandate",
        "Date",
        ("Active pp",),
        "Percentage points",
        "Read the manager and benchmark returns before interpreting their difference.",
    ),
    182: View(
        "bars",
        "Split participation into up and down markets",
        "Regime",
        ("Capture %",),
        "Percent",
        "Small groups or a denominator close to zero make capture hard to interpret.",
    ),
    183: View(
        "bars",
        "Can a frequent winner lose on average?",
        "Window",
        ("Mean active pp", "Positive contribution pp", "Negative contribution pp"),
        "Percentage points",
        "Read the contributions of all wins and losses on the same denominator.",
    ),
    184: View(
        "bars",
        "Which sleeve creates tracking risk?",
        "Sleeve",
        ("Variance contribution",),
        "Squared basis points per interval",
        "Attribute the variation of the difference rather than the variation of the asset alone.",
    ),
    185: View(
        "lines",
        "Reconcile active returns to a dollar gap",
        "Date",
        ("Wealth gap USD",),
        "USD",
        "A zero-active-return day can change the size of an existing dollar lead.",
    ),
    186: View(
        "lines",
        "Price the decision to overweight equity",
        "Date",
        ("Allocation pp",),
        "Percentage points",
        "The relevant equity move is its advantage over the Treasury sleeve it displaces.",
    ),
    187: View(
        "lines",
        "Price the choice of funds at policy weights",
        "Date",
        ("Selection pp", "Equity selection pp", "Bond selection pp"),
        "Percentage points",
        "Compare the substitutions within equity and Treasury before combining them.",
    ),
    188: View(
        "lines",
        "Who gets credit for sizing a winning pick?",
        "Date",
        ("Interaction pp", "Equity interaction pp", "Bond interaction pp"),
        "Percentage points",
        "Compare the signs of the weight difference and the return difference in each sleeve.",
    ),
    189: View(
        "lines",
        "Reconcile the manager’s active return",
        "Date",
        ("Active pp", "Allocation pp", "Manager-weight selection pp"),
        "Percentage points",
        "Check the nonoverlapping effects against the observed total before comparing manager narratives.",
    ),
    190: View(
        "lines",
        "Link daily attribution to the terminal gap",
        "Date",
        ("Linked allocation pp", "Linked selection pp", "Linked interaction pp"),
        "Percentage points",
        "Earlier decisions should carry the wealth base and subsequent market growth that affected their terminal value.",
    ),
    191: View(
        "lines",
        "Does the spending check clear before or after the market move?",
        "Date",
        ("Start draw balance USD", "End draw balance USD"),
        "USD",
        "Compare funded dollars after each check, not just the size of the checks.",
    ),
    192: View(
        "lines",
        "Reverse the market tape, not the spending plan",
        "Date",
        ("Forward USD", "Reversed USD"),
        "USD",
        "Hold cash requests fixed when reversing returns so the experiment changes only their sequence.",
    ),
    193: View(
        "lines",
        "Who bears the risk of a spending cut?",
        "Date",
        ("Fixed draw USD", "Fractional draw USD"),
        "USD",
        "Read the payment columns before celebrating a larger terminal balance.",
    ),
    194: View(
        "lines",
        "How long does a cash reserve prevent forced sales?",
        "Date",
        ("Cash reserve USD", "Equity sold USD"),
        "USD",
        "Read the first forced-sale row alongside the last positive reserve balance.",
    ),
    195: View(
        "lines",
        "When can the committee cut the check?",
        "Date",
        ("Authorized draw USD", "Paid USD"),
        "USD",
        "Trace one loss through today’s payment and the following interval’s smaller authorization.",
    ),
    196: View(
        "lines",
        "Reserve the first payment before allocating risk capital",
        "Date",
        ("Risk sleeve USD", "Reserve invested USD", "Reserve shortfall USD"),
        "USD",
        "Only risk capital plus dollars actually invested equals $100. A shortfall is additional cash needed today, not an investment.",
    ),
    197: View(
        "lines",
        "Solve the return the remaining capital must earn",
        "Date",
        ("Required annual %", "10Y proxy %"),
        "Percent",
        "Compare the hurdle with the rate proxy before proposing more risk.",
    ),
    198: View(
        "lines",
        "Explain why surplus changed",
        "Date",
        ("Surplus change USD", "Asset change USD", "Liability change USD"),
        "USD",
        "Read the asset and liability changes with the same sign convention and in the same currency.",
    ),
    199: View(
        "lines",
        "Price the sponsor’s funding buffer",
        "Date",
        ("Top-up USD",),
        "USD",
        "Compute the dollar gap against the specified target, not an arbitrary percentage of assets.",
    ),
    200: View(
        "lines",
        "Write the funding committee’s stress memo",
        "Date",
        ("Cash call USD", "Stressed surplus USD"),
        "USD",
        "Separate the stressed coverage verdict from any forecast about the probability of that event.",
    ),
    1: View(
        "ohlc",
        "What happened inside each SPY session?",
        "Date",
        ("Low", "High", "Open", "Close"),
        "Price · USD",
        "Read one vertical stroke as the whole low-to-high range. The left tick is the open and the right tick is the close. Their separation measures something different from the full range.",
    ),
    2: View(
        "bars",
        "Two returns on the same session",
        "Date",
        ("Close change %", "Adj Close change %"),
        "One-session change · %",
        "Compare the two bars for the same date, especially the dividend row. The first date has no prior close, so neither return can be measured.",
    ),
    3: View(
        "lines",
        "SPY and QQQ, one return per panel interval",
        "Date",
        ("SPY change %", "QQQ change %"),
        "Change · %",
        "Compare markers at the same date rather than the funds’ dollar prices. An absent return leaves a gap in that series.",
    ),
    4: View(
        "ohlc",
        "A week of trading in one price bar",
        "Week ending",
        ("Low", "High", "Open", "Close"),
        "Price · USD",
        "The ends of the stroke are the weekly low and high. The left tick is the first open and the right tick the last close, even in a short trading week.",
    ),
    5: View(
        "bars",
        "Trailing versus forward earnings multiples",
        "Observation",
        ("Trailing P/E", "Forward P/E"),
        "Price / earnings · times",
        "Compare each pair within one observation. One multiple uses past earnings and the other estimated earnings; Current is not another quarter-end.",
    ),
    6: View(
        "bars",
        "Weight in the UK technology sector",
        "Symbol",
        ("Market weight %",),
        "Reported sector weight · %",
        "Each bar is a share of the provider’s sector universe. The visible companies need not add to 100%.",
    ),
    7: View(
        "exchange_counts",
        "Where the dividend-screen matches are listed",
        "Exchange",
        ("Matches",),
        "Returned matches · count",
        "Each quote contributes once to its reported exchange. The counts describe this limited screen response, not all dividend-paying stocks.",
    ),
    8: View(
        "bars",
        "Length of each regular trading session",
        "Date",
        ("Regular hours",),
        "Elapsed time · hours",
        "Shorter bars mean less time between that day’s scheduled regular open and close. They are not measures of trading activity.",
    ),
    9: View(
        "bars",
        "Two EPS definitions, matched by horizon",
        "Period",
        ("gaap", "normalized"),
        "Estimated earnings · USD/share",
        "Compare the estimates within a pair. Moving from a quarter to a year changes the earnings horizon as well as the amounts.",
    ),
    10: View(
        "presence",
        "Which calendar fields did Yahoo supply?",
        "Ticker",
        ("Earnings Date", "Ex-Dividend Date", "Dividend Date"),
        "Calendar field",
        "A filled cell means that the field is present, even when it contains an earnings-date range. A dash means not supplied, not “no event”.",
    ),
    11: View(
        "quotes",
        "The midpoint sits between the bid and ask",
        "strike",
        ("bid", "ask", "Mid USD"),
        "Call premium · USD",
        "Each row is a strike. The horizontal interval spans a usable bid and ask; the dot is their midpoint. Narrow intervals can look like a single mark. None is an execution price.",
    ),
    12: View(
        "bars",
        "Latest measurable change by watchlist ticker",
        "Ticker",
        ("Latest change %",),
        "Ordinary close change · %",
        "Bars use adjacent dates at the end of the shared panel. A missing change is not a flat return; check Status and Last date in the results.",
    ),
    13: View(
        "bars",
        "Revenue growth at matched fiscal ends",
        "Fiscal end",
        ("YoY %",),
        "Year-over-year sales growth · %",
        "An unavailable bar means the same fiscal date a year earlier did not supply a usable comparison. It does not mean sales were unchanged.",
    ),
    14: View(
        "bars",
        "How much of a sales dollar remains?",
        "Fiscal end",
        ("Gross margin %", "Operating margin %"),
        "Profit / revenue · %",
        "Compare the ends of the two bars for one year. Their distance is the margin gap in percentage points, not a percentage change.",
    ),
    15: View(
        "bars",
        "Current assets per dollar of current liabilities",
        "Fiscal end",
        ("Current ratio",),
        "Current ratio · times",
        "A value of one means current assets equal current liabilities. The ratio is a multiple, unlike the dollar difference reported as working capital.",
    ),
    16: View(
        "bars",
        "Does the reconstructed cash flow match the reported figure?",
        "Fiscal end",
        ("Rebuilt FCF USD bn", "Reported FCF USD bn"),
        "Free cash flow · USD billions",
        "Equal bar lengths mean operating cash flow plus signed capital expenditure reconciles with the reported free cash flow for that year.",
    ),
    17: View(
        "bars",
        "Extra weighted shares in the diluted count",
        "Fiscal end",
        ("Extra shares mn",),
        "Diluted minus basic · million shares",
        "Read these as additional shares in the EPS denominator, not newly issued shares during the year.",
    ),
    18: View(
        "bars",
        "Operating cash and earnings on the same fiscal dates",
        "Fiscal end",
        ("Net income USD bn", "Operating cash USD bn"),
        "USD billions",
        "The ratio of the two bar lengths gives cash per dollar of earnings when net income is positive. A missing bar flags an unmatched or missing figure.",
    ),
    19: View(
        "bars",
        "How wide is the range of sales estimates?",
        "Horizon",
        ("Range / avg %",),
        "High–low range / consensus · %",
        "A longer bar indicates wider disagreement relative to the mean forecast, not a higher expected sales growth rate.",
    ),
    20: View(
        "bars",
        "How much did the EPS estimate move?",
        "Horizon",
        ("30-day EPS change", "7-day EPS change"),
        "Change in estimate · USD/share",
        "Both changes end at the current estimate. Compare their signs and magnitudes, but do not add these overlapping windows.",
    ),
    21: View(
        "bars",
        "Upward versus downward revisions in 30 days",
        "Horizon",
        ("upLast30days", "downLast30days"),
        "Reported revisions · count",
        "The difference between a pair of bars drives the sign of net breadth. Their sum is the activity denominator.",
    ),
    22: View(
        "bars",
        "Quarterly earnings beats and misses",
        "Quarter",
        ("Surprise %",),
        "EPS surprise · % of absolute estimate",
        "Right of zero is a beat and left of zero a miss. A zero estimate makes the percentage unavailable even if the dollar difference is known.",
    ),
    23: View(
        "bars",
        "Buy and strong-buy share of coverage",
        "period",
        ("Buy share %",),
        "Share of recommendations · %",
        "Read each period as its own snapshot. A change in this share need not mean the same analyst changed their rating.",
    ),
    24: View(
        "bars",
        "Analyst targets relative to the current quote",
        "Statistic",
        ("Distance %",),
        "Target distance · %",
        "Zero is the quoted price. The sign shows which side of it a target falls on, not the probability of reaching it.",
    ),
    25: View(
        "bars",
        "SPY’s disclosed asset mix",
        "Asset class",
        ("Weight %",),
        "Fund allocation · %",
        "Bars use reported fund weights without rescaling them. A zero is an actual reported value; an undisclosed category is not inferred.",
    ),
    26: View(
        "bars",
        "Individual versus cumulative holding weight",
        "Ticker",
        ("Fund weight %", "Cumulative %"),
        "Share of the fund · %",
        "Read downward in descending position size. Cumulative weight includes the position on that row; do not add the two bars together.",
    ),
    27: View(
        "bars",
        "QQQ’s sector tilts relative to SPY",
        "Sector",
        ("Tilt pp",),
        "QQQ minus SPY · percentage points",
        "A bar to the left of zero means QQQ holds less than SPY in that sector. It does not mean QQQ has a short position.",
    ),
    28: View(
        "cards",
        "Search hits are listings, not just company names",
        "symbol",
        ("Search rank", "exchange", "quoteType"),
        "",
        "Read each listing’s exchange and security type alongside the ticker. Search order is not proof that a hit is the intended security.",
    ),
    29: View(
        "bars",
        "Size relative to the largest disclosed peer",
        "Symbol",
        ("Leader = 1",),
        "Peer weight / leader weight · times",
        "One is the largest disclosed weight. A bar half as long represents half the leader’s weight, not half the entire industry.",
    ),
    30: View(
        "bars",
        "Which holdings contribute to disclosed overlap?",
        "Symbol",
        ("Shared weight %", "Cumulative overlap %"),
        "Shared fund weight · %",
        "Each holding contributes the smaller of its two fund weights. The running sum measures only documented overlap, not full portfolio overlap.",
    ),
    31: View(
        "listings",
        "Two Korean listings in their quoted currency",
        "Date",
        ("005930.KS", "069500.KS"),
        "Ordinary close · KRW/unit",
        "Both paths use won per unit. Compare dates and missing observations; the absolute levels do not tell you which asset performed better.",
    ),
    32: View(
        "lines",
        "Samsung’s translated US-dollar price",
        "Date",
        ("Indicative USD",),
        "Indicative price · USD/share",
        "Each point divides the local share price by won per dollar on the same date label. No point is drawn when either leg is unavailable.",
    ),
    33: View(
        "split",
        "Ordinary closes around the split event",
        "Date",
        ("Close", "Stock Splits"),
        "Ordinary close · USD",
        "A labelled diamond marks a positive split factor. The line uses the supplied closes as they are; it does not divide the pre-event price again.",
    ),
    34: View(
        "paired",
        "Session-edge close versus volume-weighted price",
        "Bar start",
        ("Close", "VWAP proxy"),
        "SPY price · USD",
        "Each pair shows the first or last observed bar on a New York date, not necessarily the closing bar. The proxy restarts at 09:30; a gap in the 15-minute sequence is not a zero-volume interval.",
    ),
    35: View(
        "bars",
        "Cash distributions per share by quarter",
        "Quarter",
        ("Cash / share USD",),
        "Cash distribution · USD/share",
        "Bar length is the cash total per share. Equal payment counts need not produce equal cash totals, and neither measure is a yield.",
    ),
    36: View(
        "lines",
        "Two price paths with one starting point",
        "Date",
        ("SPY index", "IWM index"),
        "Rebased index · starting value 100",
        "Both paths start at 100 on the same usable date. Subtract 100 from a later level to read the percentage change from that common start.",
    ),
    37: View(
        "lines",
        "Short and long windows of realized volatility",
        "Date",
        ("10-day vol %", "20-day vol %"),
        "Annualized volatility · %",
        "The lines use the same annualization rule but different trailing return windows. Compare how quickly they respond to the same new observation.",
    ),
    38: View(
        "bars",
        "The deepest underwater observations in the sample",
        "Date",
        ("Drawdown %",),
        "Distance from running peak · %",
        "The rows are ranked by depth, not date. A longer bar left of zero means a larger fall from the highest price observed by that session.",
    ),
    39: View(
        "lines",
        "When does a gap widen the measured range?",
        "Date",
        ("Day range", "True range", "14-bar mean"),
        "Price distance · USD",
        "The day and true ranges coincide when the prior close is inside the day’s range. The trailing mean smooths the gap-aware measure.",
    ),
    40: View(
        "pairs",
        "Return correlation for each ETF pair",
        "Pair",
        ("Correlation",),
        "Pearson correlation · −1 to +1",
        "The common scale runs from opposite to same-direction linear movement. Near zero does not imply independence; inspect the paired counts in the result.",
    ),
    41: View(
        "scatter",
        "QQQ returns against SPY returns",
        "SPY return %",
        ("QQQ return %",),
        "QQQ daily return · %",
        "Each dot is one paired daily return. The fitted line uses the lesson’s beta and passes through the sample means. A steeper slope means more QQQ sensitivity, not a better fit.",
    ),
    42: View(
        "bars",
        "Opening gap from the last observed close vs the daytime move",
        "Date",
        ("Close to open %", "Session %", "Compounded %"),
        "Price change · %",
        "Each date labels the opening session. Check the previous observed close date in the result table; the gap can span an omitted trading day. The two gross factors multiply rather than add.",
    ),
    43: View(
        "bars",
        "Spread as a share of the option midpoint",
        "strike",
        ("Spread / mid %",),
        "Bid–ask spread / midpoint · %",
        "A longer bar means a wider spread relative to that contract’s own midpoint. Invalid bid–ask pairs have no measured spread.",
    ),
    44: View(
        "bars",
        "Traded volume versus outstanding contracts",
        "Side",
        ("Volume", "Open interest"),
        "Contracts · count",
        "Compare turnover with the outstanding stock of contracts separately for calls and puts. One can exceed the other without implying net buying.",
    ),
    45: View(
        "numeric",
        "Which strikes have a comparable put–call IV gap?",
        "strike",
        ("Put minus call pp",),
        "Put minus call IV · percentage points",
        "A gap needs two IVs above the near-zero screen at the same expiry and strike. Missing points are not zero gaps; the table retains reported positive values.",
    ),
    46: View(
        "bars",
        "Near-spot call IV at actual listed maturities",
        "Days",
        ("Screened IV %",),
        "Screened implied volatility · %",
        "The row labels are actual days remaining, not the target horizons. No curve between the listed maturities has been estimated.",
    ),
    47: View(
        "cards",
        "Which bars need inspection?",
        "Date",
        ("Audit",),
        "",
        "Each tile is one returned bar with all its audit reasons. OK means the implemented checks passed, not that a missing session or an incorrect quote was ruled out.",
    ),
    48: View(
        "presence",
        "Cross-market coverage, one date at a time",
        "Date",
        ("SPY", "069500.KS"),
        "Listing",
        "Read down a date column: only two present cells give a paired date. A lone cell may reflect a holiday or missing data, not a simultaneous close.",
    ),
    49: View(
        "lines",
        "Today’s volume against its prior-only baseline",
        "Date",
        ("Volume", "Prior median"),
        "Shares traded",
        "Compare each observation with the median from its preceding five bars. The day under inspection cannot raise its own baseline.",
    ),
    50: View(
        "bars",
        "Which ETFs outpaced the benchmark?",
        "Ticker",
        ("Excess vs SPY pp",),
        "20-interval return minus SPY · pp",
        "Zero means matched SPY, not zero absolute return. A missing bar means the ETF or the benchmark failed the coverage check.",
    ),
    101: View(
        "bars",
        "Who pays more for the same dollar of estimated earnings?",
        "Ticker",
        ("Forward P/E", "Other two P/E"),
        "Price / next fiscal year EPS · times",
        "Compare within each pair. A shorter company bar means a discount to these two alternatives, not necessarily to its industry.",
    ),
    102: View(
        "bars",
        "What do the assumptions imply relative to the observed close?",
        "Case",
        ("Price gap %",),
        "Implied price versus close · %",
        "The zero line is the observed close. Moving from bear to bull changes both the assumed P/E and the EPS input; these are not confidence intervals.",
    ),
    103: View(
        "bars",
        "How much cash survives each payout?",
        "Fiscal end",
        ("FCF USD bn", "After dividend USD bn", "Cash left USD bn"),
        "USD billions",
        "Read the three levels within a fiscal year in order. The first step down is dividends, the second is repurchases. Do not add the three bars.",
    ),
    104: View(
        "bars",
        "How did MSFT open compared with its benchmark?",
        "Date",
        ("MSFT gap %", "QQQ gap %"),
        "Adjusted close to next open · %",
        "The label is the release date, not the opening date. Compare the two moves, then check the reported EPS surprise in the result table.",
    ),
    105: View(
        "bars",
        "How much can one gap change the paper result?",
        "Exit case",
        ("Net P/L USD",),
        "Hypothetical net profit or loss · USD",
        "Every bar assumes the same entry price and share count. Compare the gap loss with the stop loss and the $50 budget; none of these exits was observed.",
    ),
    147: View(
        "ema_cross",
        "Which closes produced a bullish crossover?",
        "Signal date",
        ("EMA 10", "EMA 30", "Rule state"),
        "EMA of adjusted close · USD/share",
        "Read the solid 10-session line against the dashed 30-session line. A triangle marks a close where the fast EMA moved from at or below the slow EMA to above it. It marks a signal, not a purchase.",
    ),
    151: View(
        "lines",
        "Which part of the move could the opening buyer earn?",
        "Trade date",
        ("Adjusted overnight bp", "Session bp", "Next adjusted bp"),
        "Return · bp",
        "Read down one trade date. Only the session move occurs after the open. The adjusted whole-day return compounds both legs rather than adding them.",
    ),
    152: View(
        "lines",
        "Did the trend account beat both alternatives?",
        "Trade date",
        ("Equity USD", "Daily entry USD", "Cash USD"),
        "Closing account value · USD",
        "All three start with the same cash. A lead over daily entry can still be a loss; check the cash line and the number of shares actually filled.",
    ),
    153: View(
        "bars",
        "Which accounts preserved capital after fees?",
        "Policy",
        ("Net return %",),
        "Net return on starting cash · %",
        "Zero is unchanged cash. Compare the two ridge rows to isolate the choice of training label, then check both against the fixed rule and the training mean.",
    ),
    154: View(
        "bars",
        "Who contributed to the portfolio tail?",
        "Asset",
        ("Component ES pp", "Weighted standalone pp"),
        "Contribution · percentage points of portfolio value",
        "Compare measuring both funds on the portfolio’s worst days with measuring each on its own worst days. Only the first series adds to portfolio expected shortfall.",
    ),
    155: View(
        "lines",
        "When did the realized loss cross a forecast limit?",
        "Outcome date",
        ("Loss %", "Raw VaR %", "Filtered VaR %"),
        "One-session portfolio loss · %",
        "A loss above a limit is a breach for that model. A negative loss is a gain. The limits plotted on an outcome date were known at the preceding close.",
    ),
    156: View(
        "bars",
        "Does the previous breach change the rate?",
        "Model",
        ("Hit rate %", "Hit after quiet %", "Hit after hit %"),
        "Observed breach frequency · %",
        "Compare the overall rate to the two conditional rates. A zero is a measured rate; n/a means there was no predecessor of that kind. Use the counts to judge how noisy each percentage is.",
    ),
    157: View(
        "interval",
        "Does the score difference distinguish the two forecasts?",
        "Block (days)",
        ("Lower 95%", "Mean difference", "Upper 95%"),
        "Mean FZ0 difference · filtered minus raw",
        "The dot is the observed mean; the line spans the paired bootstrap interval. Left of zero favors the filter. The three rows change the assumed block length, not the models or dates.",
    ),
    158: View(
        "lines",
        "How large a 30-day S&P 500 move is priced?",
        "Date",
        ("30d move %",),
        "30-calendar-day implied move scale · %",
        "A higher point means a larger priced move in either direction. The output table also expresses each percentage in S&P 500 index points at that day’s cash level.",
    ),
    159: View(
        "lines",
        "Do closing returns and intraday ranges tell the same story?",
        "Date",
        ("Close vol %", "Range vol %"),
        "Trailing 20-session volatility · annualized %",
        "Both estimates end on the date shown. The high–low estimate sees intraday excursions but not a gap between sessions. The close estimate can miss an excursion that reverses before the close.",
    ),
    160: View(
        "lines",
        "What was priced, and what happened afterward?",
        "Origin",
        ("VKOSPI pts", "Realized vol %"),
        "30-day volatility in annualized points",
        "Only VKOSPI was observed at the origin. The second line shows the later 30-day outcome plotted back at its origin for comparison. A gap in that line is an unscored origin, not zero volatility.",
    ),
    161: View(
        "lines",
        "How different were the two readings available in Seoul?",
        "Seoul date",
        ("Gap pts",),
        "VKOSPI minus earlier US VIX · volatility points",
        "Above zero means the Korean mark was higher than the eligible US closing mark. Check its source date and age in the result table. A missing comparison is not equality.",
    ),
    162: View(
        "bars",
        "Does the same option look expensive over both lookbacks?",
        "RV window",
        ("ATM IV %", "Trailing RV %"),
        "Annualized volatility · %",
        "Each pair uses one backwards-looking window (10 or 20 returns) and the same forward-looking ATM quote. Compare bar lengths, not their sum. Missing is not zero.",
    ),
    163: View(
        "payoff",
        "How far from the strike does the straddle recover its cost?",
        "Scenario spot USD",
        ("Straddle P/L USD",),
        "One long straddle at expiry · USD",
        "The vertex is the strike, not necessarily today’s spot. The dotted zero line marks recovery of both asks and both opening fees. Each dot is a hypothetical price, not a later market observation.",
    ),
    164: View(
        "payoff",
        "Which wing sets the worst expiration loss?",
        "Scenario spot USD",
        ("Condor P/L USD",),
        "One short iron condor at expiry · USD",
        "Between short strikes the package keeps its credit. Beyond each long strike the loss flattens at that wing’s width less credit. These are terminal payoffs, not a path of trades.",
    ),
    165: View(
        "payoff",
        "Where does the collar protect shares, and where does it cap them?",
        "Scenario spot USD",
        ("Shares P/L USD", "Put-only P/L USD", "Collar P/L USD"),
        "P/L from the same starting share mark · USD",
        "Compare the three positions at one horizontal price. The collar has two flat tails; put-only protection leaves the rally uncapped. The quoted stock mark is the comparison basis for all three.",
    ),
}

SECOND_VIEWS = {
    201: View(
        "lines",
        "Contributions by holding",
        "Date",
        ("SPY contribution pp", "TLT contribution pp", "GLD contribution pp"),
        "Contribution · percentage points",
        "Add the three contributions on the same date to recover the portfolio return. Opposite signs offset each other.",
    ),
    95: View(
        "lines",
        "Rebalancing after the initial purchase",
        "Date",
        ("Drift-aware traded %", "Target-change proxy %"),
        "Risky notional traded / wealth · %",
        "This scale excludes only the opening purchase. A fixed target can still require trading when holdings drift.",
        skip_first=True,
        tab="After purchase",
    ),
    162: View(
        "bars",
        "Would an RV-sized terminal move pay for the straddle?",
        "RV window",
        ("Down case P/L USD", "Up case P/L USD"),
        "Hypothetical expiration P/L · USD per straddle",
        "Use the quoted asks and two fees in both cases. Only the assumed terminal move depends on the lookback. Neither bar is a realized profit or probability-weighted average.",
    ),
    155: View(
        "lines",
        "How severe were losses expected to be in the tail?",
        "Outcome date",
        ("Raw ES %", "Filtered ES %"),
        "One-session expected shortfall · %",
        "These are forecasts of the average loss in the tail, not additional limits with a 5% breach target. Compare them on the same dates as the VaR chart.",
    ),
    153: View(
        "bars",
        "Which forecast missed the daytime return by less?",
        "Policy",
        ("Session RMSE bp",),
        "Open-to-close RMSE · bp",
        "Shorter is better on this axis. The fixed rule has no numeric prediction, so its error is unavailable, not zero. The most accurate forecast need not produce the best account.",
    ),
    4: View(
        "bars",
        "How many sessions formed each bar?",
        "Week ending",
        ("Sessions",),
        "Observed session bars · count",
        "A short bucket can be a holiday week or just the edge of the requested interval.",
    ),
    13: View(
        "bars",
        "The sales behind the growth rates",
        "Fiscal end",
        ("Sales USD bn",),
        "Sales · USD billions",
        "Compare matched fiscal ends. A sales level can be available even when growth has no prior-year base.",
    ),
    15: View(
        "bars",
        "Working capital in dollars",
        "Fiscal end",
        ("Working capital USD bn",),
        "Current assets minus liabilities · USD billions",
        "Unlike the current ratio, the dollar difference is sensitive to company scale.",
    ),
    19: View(
        "bars",
        "Forecast coverage behind the range",
        "Horizon",
        ("numberOfAnalysts",),
        "Contributors · count",
        "Read the size of the contributor set before interpreting a narrow range as agreement.",
    ),
    21: View(
        "bars",
        "Direction after scaling by activity",
        "Horizon",
        ("Net breadth %",),
        "Net revisions / activity · %",
        "Balanced counts give zero; no activity gives no defined breadth.",
    ),
    35: View(
        "bars",
        "Distribution events per quarter",
        "Quarter",
        ("Positive events",),
        "Positive dividend events · count",
        "This counts positive events without weighting them by their cash amounts.",
    ),
    43: View(
        "quotes",
        "The bid and ask behind the relative spread",
        "strike",
        ("bid", "ask"),
        "Call premium · USD",
        "The interval uses positive, non-crossed quotes only. The midpoint dot lies halfway between those endpoints.",
    ),
    50: View(
        "bars",
        "How many of the 21 closes were usable?",
        "Ticker",
        ("Usable closes",),
        "Finite positive closes · count",
        "The return calculation requires all 21. Coverage and performance belong on separate axes.",
    ),
}

VIEWS = {new_id(original): spec for original, spec in VIEWS.items()}
SECOND_VIEWS = {new_id(original): spec for original, spec in SECOND_VIEWS.items()}

COLORS = ("#126653", "#b04d21", "#495c9c")
MARKERS = ("o", "s", "^")


def straddle_landmarks(result):
    row = result.iloc[0]
    points = [
        ("Strike", row["Strike USD"], -row["Max loss USD"]),
        ("Upper break-even", row["Upper break-even USD"], 0.0),
    ]
    lower = row["Lower break-even USD"]
    if pd.notna(lower):
        points.insert(0, ("Lower break-even", lower, 0.0))
    return points


def saved_straddle(lab):
    return (
        lab.number == new_id(163)
        and getattr(lab, "source_mode", "") == "Saved Yahoo sample"
    )


def straddle_sample_explanation(result):
    """Read chart values from the same row used for the plotted payoff."""
    row = result.iloc[0]
    lower, upper = row["Lower break-even USD"], row["Upper break-even USD"]
    roots = (
        f"Break-even expiry prices: ${lower:,.3f} and ${upper:,.3f} per share."
        if pd.notna(lower)
        else f"There is no attainable lower break-even. The upper break-even is ${upper:,.3f} per share."
    )
    return (
        f"The saved SPY chain uses a ${row['Strike USD']:,.2f} strike and "
        f"a ${row['Spot USD']:,.2f} spot reference. The call and put asks are "
        f"${row['Call ask/share']:,.2f} and ${row['Put ask/share']:,.2f} per share. "
        f"Including ${row['Entry fees USD']:,.2f} in opening fees, the all-in debit is "
        f"${row['Max loss USD']:,.2f} for the pair. That is the loss if SPY expires "
        f"exactly at the strike. {roots}"
    )


def visual_data(lab, spec):
    """Return the actual chart data, also offered as an accessible table."""
    frame = lab.result.iloc[1:] if spec.skip_first else lab.result
    if spec.kind == "listings":
        frame = frame.pivot(
            index="Date", columns="Yahoo symbol", values="Close KRW"
        ).reset_index()
    elif spec.kind == "exchange_counts":
        frame = (
            frame["Exchange"]
            .fillna("Not supplied")
            .value_counts()
            .rename_axis("Exchange")
            .reset_index(name="Matches")
        )
    elif spec.kind == "pairs":
        frame = frame.assign(Pair=frame["Asset"] + " / " + frame["Peer"])
    elif spec.kind == "scatter":
        from examples.lab import daily_panel, usable_prices

        prices = usable_prices(daily_panel(lab.sample)[["SPY", "QQQ"]])
        returns = prices.pct_change(fill_method=None).dropna() * 100
        return returns.add_suffix(" return %").reset_index()
    return frame.loc[:, [spec.key, *spec.fields]]


def _label(value):
    if pd.isna(value):
        return "—"
    return str(value)


def _axis_labels(spec, frame):
    if spec.key == "Bar start":
        return frame[spec.key].str.slice(5, 16).str.replace("T", " ").tolist()
    return [_label(v).replace("_", " ") for v in frame[spec.key]]


def _number_column(frame, name):
    values = pd.to_numeric(frame[name], errors="coerce").to_numpy(
        dtype=float, na_value=np.nan
    )
    return np.where(np.isfinite(values), values, np.nan)


def _bars(frame, spec):
    """Signed, responsive tracks share one scale, including when a series is isolated."""
    values = np.column_stack([_number_column(frame, f) for f in spec.fields])
    valid = values[np.isfinite(values)]
    lo, hi = valid.min(initial=0), valid.max(initial=0)
    if spec.kind == "pairs":
        lo, hi = -1, 1
    scale = 100 / (hi - lo or 1)
    origin = abs(lo) * scale
    rows = []
    for label, row in zip(_axis_labels(spec, frame), values):
        tracks = []
        for i, value in enumerate(row):
            mark, text = "", "n/a"
            if isfinite(value):
                if value == 0:
                    mark = '<i class="bar-zero"></i>'
                else:
                    left = origin + min(value, 0) * scale
                    mark = f'<i style="left:{left:.3f}%;width:{abs(value)*scale:.3f}%"></i>'
                text = f"{value:,.3f}".rstrip("0").rstrip(".")
                if value and abs(value) < 0.001:
                    text = f"{value:.2g}"
            name = escape(spec.fields[i])
            tracks.append(
                f'<div class="bar-line" data-series="{i}"><span>{name}</span>'
                f'<div class="bar-track series-{i}">{mark}</div><b>{text}</b></div>'
            )
        rows.append(
            f'<li><strong>{escape(label)}</strong><div>{"".join(tracks)}</div></li>'
        )
    return (
        f'<div class="bar-panel" style="--origin:{origin:.3f}%">'
        f"<p>{escape(spec.key)} · {escape(spec.unit)} · Shared scale</p>"
        f'<ol>{"".join(rows)}</ol></div>'
    )


def _series(ax, frame, spec, labels):
    x = (
        _number_column(frame, spec.key)
        if spec.kind == "numeric"
        else np.arange(len(frame))
    )
    fields = spec.fields
    if spec.kind == "events":
        values = _number_column(frame, fields[0])
        ax.bar(x, values, color=np.where(values < 0, COLORS[1], COLORS[0]))
        ax.axhline(0, color="#657e77", lw=1)
    elif spec.kind == "ohlc":
        low, high, opening, close = (_number_column(frame, f) for f in fields)
        ax.vlines(x, low, high, lw=2, color=COLORS[0])
        ax.hlines(opening, x - 0.22, x, lw=2.5, color=COLORS[0])
        ax.hlines(close, x, x + 0.22, lw=2.5, color=COLORS[1])
    else:
        if spec.kind == "split":
            fields = ("Close",)
        elif spec.kind == "ema_cross":
            fields = spec.fields[:2]
        for i, field in enumerate(fields):
            ax.plot(
                x,
                _number_column(frame, field),
                color=COLORS[i],
                lw=1.8,
                marker=None if spec.kind == "ema_cross" else MARKERS[i],
                markevery=max(1, len(frame) // 12),
                ms=4,
                linestyle=("-", "--", ":")[i],
            )
        if spec.kind == "ema_cross":
            crossed = frame["Rule state"].eq("Enter").to_numpy(dtype=bool)
            ax.scatter(
                x[crossed],
                _number_column(frame, "EMA 10")[crossed],
                marker="^",
                s=78,
                color=COLORS[2],
                edgecolors="white",
                linewidths=0.8,
                zorder=4,
                gid="bullish-crossovers",
            )
        if spec.kind == "split":
            ax.margins(y=0.27)
            for pos, (close, factor) in enumerate(
                zip(frame["Close"], frame["Stock Splits"])
            ):
                if pd.notna(factor) and factor > 0 and pd.notna(close):
                    ax.plot(pos, close, "D", color=COLORS[1], ms=7)
                    ax.annotate(
                        f"{factor:g}:1 split",
                        (pos, close),
                        xytext=(0, 10),
                        ha="center",
                        textcoords="offset points",
                        fontsize=9,
                    )
    if spec.kind == "numeric":
        ax.xaxis.set_major_locator(MaxNLocator(nbins=6))
        ax.set(xlabel=spec.key, ylabel=spec.unit)
        ax.grid(axis="y")
        return
    # Known half-step margins let the reader map the SVG plot area to rows.
    ax.set_xlim(-0.5, len(frame) - 0.5)
    ticks = np.unique(np.linspace(0, len(x) - 1, min(4, len(x)), dtype=int))
    ax.set_xticks(x[ticks], [labels[i] for i in ticks], fontsize=9)
    ax.set_xlabel(f"{spec.key} · observation order")
    ax.set_ylabel(spec.unit)
    ax.grid(axis="y")


def _presence(ax, frame, spec, labels):
    for j, field in enumerate(spec.fields):
        for i, present in enumerate(frame[field].notna()):
            ax.scatter(
                i, j, s=400, marker="s", color=COLORS[0] if present else "#e5ebe7"
            )
            ax.text(
                i,
                j,
                "✓" if present else "–",
                ha="center",
                va="center",
                fontsize=14,
                color="white" if present else "#536c62",
            )
    ax.set_xlim(-0.5, len(labels) - 0.5)
    ax.set_ylim(len(spec.fields) - 0.5, -0.5)
    ax.set_yticks(range(len(spec.fields)), spec.fields)
    ax.set_xticks(
        range(len(labels)), labels, fontsize=9, rotation=30 if len(labels) > 4 else 0
    )
    ax.set_xlabel(spec.key)


def _quotes(ax, frame, spec, labels):
    bid, ask = (_number_column(frame, field) for field in ("bid", "ask"))
    valid = (bid > 0) & (ask >= bid)
    y = np.arange(len(frame))
    ax.hlines(y[valid], bid[valid], ask[valid], lw=3, color=COLORS[0])
    ax.scatter(
        np.r_[bid[valid], ask[valid]],
        np.tile(y[valid], 2),
        marker="|",
        s=80,
        color=COLORS[0],
    )
    ax.scatter((bid[valid] + ask[valid]) / 2, y[valid], color=COLORS[1], s=14, zorder=3)
    for pos in y[~valid]:
        ax.text(
            0.03,
            pos,
            "no usable quote",
            transform=ax.get_yaxis_transform(),
            va="center",
            fontsize=9,
        )
    ax.set_yticks(y, labels)
    ax.invert_yaxis()
    ax.set(xlabel=spec.unit, ylabel="Strike · USD")
    ax.grid(axis="x")


def _scatter(ax, lab, frame, spec):
    x, y = frame[spec.key], frame[spec.fields[0]]
    ax.scatter(x, y, color=COLORS[0], alpha=0.7, s=22)
    beta = lab.result["QQQ beta vs SPY"].iloc[0]
    if pd.notna(beta) and isfinite(beta):
        ends = np.array([x.min(), x.max()])
        ax.plot(ends, y.mean() + beta * (ends - x.mean()), color=COLORS[1], lw=2)
    ax.set(xlabel="SPY daily return · %", ylabel=spec.unit)
    ax.grid()


def _image(lab, frame, spec):
    horizontal = spec.kind in ("paired", "quotes")
    height = max(2.5, 0.39 * len(frame) + 0.9) if horizontal else 3.1
    labels = _axis_labels(spec, frame)
    style = {
        "font.size": 11,
        "font.family": "DejaVu Sans",
        "axes.labelsize": 10,
        "axes.edgecolor": "#a6b9ac",
        "axes.labelcolor": "#2a493f",
        "text.color": "#243b32",
        "xtick.color": "#3b5148",
        "ytick.color": "#3b5148",
        "grid.color": "#dce6de",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.axisbelow": True,
        "svg.fonttype": "none",
        "svg.hashsalt": f"field-guide-{lab.number}-{spec.title}",
        "text.parse_math": False,
    }
    with mpl.rc_context(style):
        fig = Figure(figsize=(5.9, height), layout="constrained")
        ax = fig.subplots()
        if spec.kind == "paired":
            y = np.arange(len(frame))
            a, b = (_number_column(frame, f) for f in spec.fields)
            ax.hlines(y, a, b, color="#91a49c", lw=2)
            ax.scatter(a, y, color=COLORS[0], s=55, zorder=3)
            ax.scatter(b, y, color=COLORS[1], marker="D", s=21, zorder=4)
            ax.set_yticks(y, labels)
            ax.invert_yaxis()
            ax.set_xlabel(spec.unit)
            ax.grid(axis="x")
        elif spec.kind == "quotes":
            _quotes(ax, frame, spec, labels)
        elif spec.kind == "interval":
            lo, center, hi = (_number_column(frame, field) for field in spec.fields)
            y = np.arange(len(frame))
            ax.axvline(0, color="#657e77", lw=1, ls="--")
            ax.hlines(y, lo, hi, color=COLORS[0], lw=3)
            ax.scatter(center, y, color=COLORS[1], zorder=3)
            ax.set_yticks(y, labels)
            ax.invert_yaxis()
            ax.set(xlabel=spec.unit, ylabel=spec.key)
            ax.grid(axis="x")
        elif spec.kind == "presence":
            _presence(ax, frame, spec, labels)
        elif spec.kind == "scatter":
            _scatter(ax, lab, frame, spec)
        elif spec.kind == "frontier":
            ax.plot(frame[spec.key], frame[spec.fields[0]], "o-", ms=4, color=COLORS[0])
            ax.set(xlabel="Annualized volatility (%)", ylabel=spec.unit)
            ax.grid(alpha=0.5)
        elif spec.kind == "payoff":
            x = _number_column(
                frame, spec.key
            )  # unequal strike distances must occupy unequal space
            for i, field in enumerate(spec.fields):
                ax.plot(
                    x,
                    _number_column(frame, field),
                    color=COLORS[i],
                    marker=MARKERS[i],
                    linestyle=("-", "--", ":")[i],
                    ms=4,
                )
            ax.axhline(0, color="#657e77", lw=1, ls=":")
            if saved_straddle(lab):
                for label, price, pnl in straddle_landmarks(lab.result):
                    precision = 2 if label == "Strike" else 3
                    ax.annotate(
                        f"{label}\n${price:,.{precision}f}",
                        (price, pnl),
                        xytext=(0, 10),
                        textcoords="offset points",
                        ha="center",
                        va="bottom",
                        fontsize=8,
                        color="#263b35",
                        bbox={"facecolor": "white", "edgecolor": "none", "pad": 1.5},
                    )
            ax.set(xlabel="Assumed SPY price at expiry · USD/share", ylabel=spec.unit)
            ax.grid(axis="y")
        else:
            _series(ax, frame, spec, labels)
        if spec.unit in ("Shares traded", "Closing account value · USD"):
            ax.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
        buffer = BytesIO()
        fig.savefig(buffer, format="svg", metadata={"Date": None})
    encoded = b64encode(buffer.getvalue()).decode("ascii")
    title = escape(spec.title)
    return f"""<div class="plot-shell"><label class="zoom-control"><input type="checkbox" class="plot-zoom"><span class="zoom-label">Enlarge chart</span><span class="fit-label">Fit whole chart</span></label>
<span class="plot-hint">Scroll sideways for the full chart</span>
<div class="plot-area" role="region" aria-label="{title}, scroll horizontally for the full chart" tabindex="0">
<div class="plot-canvas"><img class="chart-img" alt="{title}. Values are listed under Inspect visual data." src="data:image/svg+xml;base64,{encoded}"></div></div></div>"""


def _legend(spec):
    if (
        spec.kind not in ("lines", "listings", "paired", "ema_cross", "payoff")
        or len(spec.fields) < 2
    ):
        return ""
    labels = (
        (*spec.fields[:2], "▲ Bullish crossover")
        if spec.kind == "ema_cross"
        else spec.fields
    )
    items = "".join(
        f'<li><i class="series-{i}"></i>{escape(name)}</li>'
        for i, name in enumerate(labels)
    )
    return f'<ul class="chart-legend" aria-label="Series">{items}</ul>'


def _cards(frame, spec):
    cards = []
    for _, row in frame.iterrows():
        fields = " · ".join(
            f"{escape(name)}: {escape(_label(row[name]))}" for name in spec.fields
        )
        flagged = (
            " audit-flag" if "Audit" in row and _label(row["Audit"]) != "OK" else ""
        )
        cards.append(
            f'<li class="visual-tile{flagged}"><b>{escape(_label(row[spec.key]))}</b><span>{fields}</span></li>'
        )
    return '<ul class="visual-tiles">' + "".join(cards) + "</ul>"


def lesson_visual(lab, spec, table):
    frame = visual_data(lab, spec)
    if spec.kind == "cards":
        drawing = _cards(frame, spec)
    elif spec.kind in ("bars", "pairs", "exchange_counts"):
        drawing = _bars(frame, spec)
    else:
        drawing = _image(lab, frame, spec)
    tickets = (
        '<p><a href="#crossover-tickets">Match each signal to its next-session order →</a></p>'
        if spec.kind == "ema_cross"
        else ""
    )
    reference = ""
    if saved_straddle(lab):
        reference = (
            "<p><strong>Saved chain, not the fictional $100 strike.</strong> "
            f"{escape(straddle_sample_explanation(lab.result))}</p>"
        )
    tab = spec.tab or spec.unit.split(" · ")[0]
    return f"""<figure class="case-chart" data-kind="{spec.kind}" data-tab="{escape(tab)}"><figcaption><h3>{escape(spec.title)}</h3><p>{escape(spec.guide)}</p>{reference}</figcaption>
{_legend(spec)}{drawing}{tickets}
<details><summary>Inspect visual data · {len(frame)} {"row" if len(frame) == 1 else "rows"}</summary>{table(frame, spec.title)}</details></figure>"""


def visual_section(lab, table):
    other = SECOND_VIEWS.get(lab.number)
    views = []
    if lab.decision_code:
        fields = ("Equity USD", "Benchmark USD")
        if "Stress equity USD" in lab.result:
            fields += ("Stress equity USD",)
        spec = View(
            "lines",
            f"{lab.result.Ticker.iloc[0]}: what happened to the $10,000?",
            "Trade date",
            fields,
            "Closing account value · USD",
            "Compare equity after costs with an opening order every session. A flat stretch can mean the signal stayed in cash or the opening price exceeded its limit. Switch to Orders and fills to distinguish them.",
            tab="Account value",
        )
        views.append(
            View(
                "lines",
                "Orders and fills",
                "Trade date",
                ("Requested", "Shares"),
                "Shares per session",
                "Requested is the order size. Shares is the quantity filled. A positive request with zero shares means the order did not fill; two zeros mean no order. Matching lines overlap.",
                tab="Orders and fills",
            )
        )
        if lab.number in VIEWS:
            spec, other = (
                VIEWS[lab.number],
                spec,
            )  # show signal evidence first; retain the execution comparison
    else:
        spec = (
            View(*QUANT_VIEWS[lab.number])
            if lab.number in QUANT_VIEWS
            else VIEWS[lab.number]
        )
    primary = lesson_visual(lab, spec, table)
    if other:
        views.insert(0, other)
    extra = "".join(
        f'<details class="second-view"><summary>Another view: {escape(view.title)}</summary>'
        f"{lesson_visual(lab, view, table)}</details>"
        for view in views
    )
    return f"""<section id="visual" aria-labelledby="visual-heading"><p class="kicker">VISUAL FIELD NOTE / LAB {lab.number:02d}</p>
<h2 id="visual-heading">See the saved sample</h2>{primary}{extra}</section>"""
