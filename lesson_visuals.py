"""Static, sample-backed visual explanations for the yfinance field guide."""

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
from quant_notes import QUANT_VIEWS


@dataclass(frozen=True)
class View:
    kind: str
    title: str
    key: str
    fields: tuple[str, ...]
    unit: str
    guide: str


# Specify what to compare, not just which columns happen to be numeric. Each
# axis has one unit; quantities with different units get independent views.
VIEWS = {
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
        "bars",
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
        "lines",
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
    101: View("bars", "Who pays more for the same dollar of estimated earnings?", "Ticker",
              ("Forward P/E", "Other two P/E"), "Price / next fiscal year EPS · times",
              "Compare within each pair. A shorter company bar means a discount to these two alternatives, not necessarily to its industry."),
    102: View("bars", "What do the assumptions imply relative to the observed close?", "Case",
              ("Price gap %",), "Implied price versus close · %",
              "The zero line is the observed close. Moving from bear to bull changes both the assumed P/E and the EPS input; these are not confidence intervals."),
    103: View("bars", "How much cash survives each payout?", "Fiscal end",
              ("FCF USD bn", "After dividend USD bn", "Cash left USD bn"), "USD billions",
              "Read the three levels within a fiscal year in order. The first step down is dividends, the second is repurchases. Do not add the three bars."),
    104: View("bars", "How did MSFT open compared with its benchmark?", "Date",
              ("MSFT gap %", "QQQ gap %"), "Adjusted close to next open · %",
              "The label is the release date, not the opening date. Compare the two moves, then check the reported EPS surprise in the result table."),
    105: View("bars", "How much can one gap change the paper result?", "Exit case",
              ("Net P/L USD",), "Hypothetical net profit or loss · USD",
              "Every bar assumes the same entry price and share count. Compare the gap loss with the stop loss and the $50 budget; none of these exits was observed."),
    147: View("ema_cross", "Which closes produced a bullish crossover?", "Signal date",
              ("EMA 10", "EMA 30", "Rule state"), "EMA of adjusted close · USD/share",
              "Read the solid 10-session line against the dashed 30-session line. A triangle marks a close where the fast EMA moved from at or below the slow EMA to above it. It marks a signal, not a purchase."),
    151: View("lines", "Which part of the move could the opening buyer earn?", "Trade date",
              ("Adjusted overnight bp", "Session bp", "Next adjusted bp"), "Return · bp",
              "Read down one trade date. Only the session move occurs after the open. The adjusted whole-day return compounds both legs rather than adding them."),
    152: View("lines", "Did the trend account beat both alternatives?", "Trade date",
              ("Equity USD", "Daily entry USD", "Cash USD"), "Closing account value · USD",
              "All three start with the same cash. A lead over daily entry can still be a loss; check the cash line and the number of shares actually filled."),
    153: View("bars", "Which accounts preserved capital after fees?", "Policy",
              ("Net return %",), "Net return on starting cash · %",
              "Zero is unchanged cash. Compare the two ridge rows to isolate the choice of training label, then check both against the fixed rule and the training mean."),
    154: View("bars", "Who contributed to the portfolio tail?", "Asset",
              ("Component ES pp", "Weighted standalone pp"), "Contribution · percentage points of portfolio value",
              "Compare measuring both funds on the portfolio’s worst days with measuring each on its own worst days. Only the first series adds to portfolio expected shortfall."),
    155: View("lines", "When did the realized loss cross a forecast limit?", "Outcome date",
              ("Loss %", "Raw VaR %", "Filtered VaR %"), "One-session portfolio loss · %",
              "A loss above a limit is a breach for that model. A negative loss is a gain. The limits plotted on an outcome date were known at the preceding close."),
    156: View("bars", "Does the previous breach change the rate?", "Model",
              ("Hit rate %", "Hit after quiet %", "Hit after hit %"), "Observed breach frequency · %",
              "Compare the overall rate to the two conditional rates. A zero is a measured rate; n/a means there was no predecessor of that kind. Use the counts to judge how noisy each percentage is."),
    157: View("interval", "Does the score difference distinguish the two forecasts?", "Block (days)",
              ("Lower 95%", "Mean difference", "Upper 95%"), "Mean FZ0 difference · filtered minus raw",
              "The dot is the observed mean; the line spans the paired bootstrap interval. Left of zero favors the filter. The three rows change the assumed block length, not the models or dates."),
    158: View("lines", "How large a 30-day S&P 500 move is priced?", "Date",
              ("30d move %",), "30-calendar-day implied move scale · %",
              "A higher point means a larger priced move in either direction. The output table also expresses each percentage in S&P 500 index points at that day’s cash level."),
    159: View("lines", "Do closing returns and intraday ranges tell the same story?", "Date",
              ("Close vol %", "Range vol %"), "Trailing 20-session volatility · annualized %",
              "Both estimates end on the date shown. The high–low estimate sees intraday excursions but not a gap between sessions. The close estimate can miss an excursion that reverses before the close."),
    160: View("lines", "What was priced, and what happened afterward?", "Origin",
              ("VKOSPI pts", "Realized vol %"), "30-day volatility in annualized points",
              "Only VKOSPI was observed at the origin. The second line shows the later 30-day outcome plotted back at its origin for comparison. A gap in that line is an unscored origin, not zero volatility."),
    161: View("lines", "How different were the two readings available in Seoul?", "Seoul date",
              ("Gap pts",), "VKOSPI minus earlier US VIX · volatility points",
              "Above zero means the Korean mark was higher than the eligible US closing mark. Check its source date and age in the result table. A missing comparison is not equality."),
    162: View("bars", "Does the same option look expensive over both lookbacks?", "RV window",
              ("ATM IV %", "Trailing RV %"), "Annualized volatility · %",
              "Each pair uses one backwards-looking window (10 or 20 returns) and the same forward-looking ATM quote. Compare bar lengths, not their sum. Missing is not zero."),
    163: View("payoff", "How far from the strike does the straddle recover its cost?", "Scenario spot USD",
              ("Straddle P/L USD",), "One long straddle at expiry · USD",
              "The vertex is the strike, not necessarily today’s spot. The dotted zero line marks recovery of both asks and both opening fees. Each dot is a hypothetical price, not a later market observation."),
    164: View("payoff", "Which wing sets the worst expiration loss?", "Scenario spot USD",
              ("Condor P/L USD",), "One short iron condor at expiry · USD",
              "Between short strikes the package keeps its credit. Beyond each long strike the loss flattens at that wing’s width less credit. These are terminal payoffs, not a path of trades."),
    165: View("payoff", "Where does the collar protect shares, and where does it cap them?", "Scenario spot USD",
              ("Shares P/L USD", "Put-only P/L USD", "Collar P/L USD"), "P/L from the same starting share mark · USD",
              "Compare the three positions at one horizontal price. The collar has two flat tails; put-only protection leaves the rally uncapped. The quoted stock mark is the comparison basis for all three."),
}

SECOND_VIEWS = {
    162: View("bars", "Would an RV-sized terminal move pay for the straddle?", "RV window",
              ("Down case P/L USD", "Up case P/L USD"), "Hypothetical expiration P/L · USD per straddle",
              "Use the quoted asks and two fees in both cases. Only the assumed terminal move depends on the lookback. Neither bar is a realized profit or probability-weighted average."),
    155: View("lines", "How severe were losses expected to be in the tail?", "Outcome date",
              ("Raw ES %", "Filtered ES %"), "One-session expected shortfall · %",
              "These are forecasts of the average loss in the tail, not additional limits with a 5% breach target. Compare them on the same dates as the VaR chart."),
    153: View("bars", "Which forecast missed the daytime return by less?", "Policy",
              ("Session RMSE bp",), "Open-to-close RMSE · bp",
              "Shorter is better on this axis. The fixed rule has no numeric prediction, so its error is unavailable, not zero. The most accurate forecast need not produce the best account."),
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
    return lab.number == 163 and getattr(lab, "source_mode", "") == "Saved Yahoo sample"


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
    frame = lab.result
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


def _bars(ax, frame, spec, labels):
    positions = np.arange(len(frame))
    width = 0.73 / len(spec.fields)
    for i, field in enumerate(spec.fields):
        y = positions + (i - (len(spec.fields) - 1) / 2) * width
        values = _number_column(frame, field)
        valid = np.isfinite(values)
        ax.barh(
            y[valid],
            values[valid],
            height=width * 0.87,
            color=COLORS[i],
            hatch=("", "//", "..")[i],
            edgecolor="white",
            linewidth=0.35,
        )
        # Distinguish measured zero from a missing observation at the baseline.
        zero = values == 0
        ax.scatter(np.zeros(zero.sum()), y[zero], s=16, color=COLORS[i], zorder=3)
        for pos in y[~valid]:
            ax.annotate(
                "n/a",
                (0, pos),
                xytext=(4, 0),
                textcoords="offset points",
                va="center",
                fontsize=9,
            )
    ax.set_yticks(positions, labels)
    ax.invert_yaxis()
    ax.axvline(0, color="#657e77", lw=0.9, zorder=0)
    ax.set_xlabel(spec.unit)
    ax.set_ylabel(spec.key if spec.key in ("Days", "strike") else "")
    if spec.kind == "pairs":
        ax.set_xlim(-1, 1)
    elif spec.unit.endswith("count"):
        ax.xaxis.set_major_locator(MaxNLocator(integer=True, nbins=5))
    ax.grid(axis="x")


def _series(ax, frame, spec, labels):
    x = np.arange(len(frame))
    fields = spec.fields
    if spec.kind == "ohlc":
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
            ax.scatter(x[crossed], _number_column(frame, "EMA 10")[crossed], marker="^", s=78,
                       color=COLORS[2], edgecolors="white", linewidths=0.8, zorder=4, gid="bullish-crossovers")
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
    horizontal = spec.kind in ("bars", "exchange_counts", "pairs", "quotes")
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
        if spec.kind in ("bars", "exchange_counts", "pairs"):
            _bars(ax, frame, spec, labels)
            if lab.number in QUANT_VIEWS:
                ax.set_ylabel(spec.key)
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
        elif spec.kind == "payoff":
            x = _number_column(frame, spec.key)  # unequal strike distances must occupy unequal space
            for i, field in enumerate(spec.fields):
                ax.plot(x, _number_column(frame, field), color=COLORS[i], marker=MARKERS[i],
                        linestyle=("-", "--", ":")[i], ms=4)
            ax.axhline(0, color="#657e77", lw=1, ls=":")
            if saved_straddle(lab):
                for label, price, pnl in straddle_landmarks(lab.result):
                    precision = 2 if label == "Strike" else 3
                    ax.annotate(
                        f"{label}\n${price:,.{precision}f}",
                        (price, pnl), xytext=(0, 10), textcoords="offset points",
                        ha="center", va="bottom", fontsize=8, color="#263b35",
                        bbox={"facecolor": "white", "edgecolor": "none", "pad": 1.5},
                    )
            ax.set(xlabel="Assumed SPY price at expiry · USD/share", ylabel=spec.unit)
            ax.grid(axis="y")
        else:
            _series(ax, frame, spec, labels)
        if spec.unit == "Shares traded":
            ax.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
        buffer = BytesIO()
        fig.savefig(buffer, format="svg", metadata={"Date": None})
    encoded = b64encode(buffer.getvalue()).decode("ascii")
    title = escape(spec.title)
    return f'''<div class="plot-shell"><label class="zoom-control"><input type="checkbox" class="plot-zoom"> Enlarge chart</label>
<div class="plot-area" role="region" aria-label="{title}, scroll horizontally when enlarged" tabindex="0">
<img class="chart-img" alt="{title}. Values are listed under Inspect visual data." src="data:image/svg+xml;base64,{encoded}"></div></div>'''


def _legend(spec):
    if spec.kind not in ("lines", "listings", "bars", "ema_cross", "payoff") or len(spec.fields) < 2:
        return ""
    labels = (*spec.fields[:2], "▲ Bullish crossover") if spec.kind == "ema_cross" else spec.fields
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
    drawing = _cards(frame, spec) if spec.kind == "cards" else _image(lab, frame, spec)
    tickets = '<p><a href="#crossover-tickets">Match each signal to its next-session order →</a></p>' if spec.kind == 'ema_cross' else ''
    reference = ""
    if saved_straddle(lab):
        reference = (
            "<p><strong>Saved chain, not the fictional $100 strike.</strong> "
            f"{escape(straddle_sample_explanation(lab.result))}</p>"
        )
    return f"""<figure class="case-chart"><figcaption><h3>{escape(spec.title)}</h3><p>{escape(spec.guide)}</p>{reference}</figcaption>
{_legend(spec)}{drawing}{tickets}
<details><summary>Inspect visual data · {len(frame)} rows</summary>{table(frame, spec.title)}</details></figure>"""


def visual_section(lab, table):
    other = SECOND_VIEWS.get(lab.number)
    if lab.decision_code:
        fields = ('Equity USD', 'Benchmark USD')
        if 'Stress equity USD' in lab.result:
            fields += ('Stress equity USD',)
        spec = View('lines', f'{lab.result.Ticker.iloc[0]}: what happened to the $10,000?',
                    'Trade date', fields, 'Closing account value · USD',
                    'Compare equity after costs with an opening order every session. A flat stretch can mean the signal stayed in cash or the opening price exceeded its limit. Compare Requested with Shares in the ledger to tell which.')
        if lab.number in VIEWS:
            spec, other = VIEWS[lab.number], spec  # show signal evidence first; retain the execution comparison
    else:
        spec = View(*QUANT_VIEWS[lab.number]) if lab.number in QUANT_VIEWS else VIEWS[lab.number]
    primary = lesson_visual(lab, spec, table)
    extra = (
        (
            f'<details class="second-view"><summary>Another view: {escape(other.title)}</summary>'
            f"{lesson_visual(lab, other, table)}</details>"
        )
        if other
        else ""
    )
    return f"""<section id="visual" aria-labelledby="visual-heading"><p class="kicker">VISUAL FIELD NOTE / LAB {lab.number:02d}</p>
<h2 id="visual-heading">See the saved sample</h2>{primary}{extra}</section>"""
