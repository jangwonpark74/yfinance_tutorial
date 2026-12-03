r"""Buy a dip only above the long-term average

How does a long-term trend filter change a short-term pullback strategy?

Require SPY’s adjusted close to be above its trailing 200-session average. In that uptrend, enter only after a three-session adjusted return of −2% or worse. Both conditions must hold at the signal close.
If the rule qualifies at the close, request whole shares for the next opening auction; otherwise stay in cash. Exit any fill at that session’s close.

Run --trend-filter-case to compare the filtered and unfiltered tickets for the same three-session return and next-session prices.

Long moving averages react slowly at turning points. Filtering losses can also discard profitable rebounds.

Theory
------
Would you interpret the same three-day dip differently in a fund trading above its long-term
average? This rule tests that idea rather than assuming it's true. First require at least a 2% fall
over three sessions. Then compare today's adjusted close with its 200-session average. A qualifying
dip above the average can prompt an order; the same dip below it cannot. The average itself need not
be rising. To judge the filter, compare with buying the same dips without it on the same eligible
dates and after the same fees.

For adjusted close \(C_t\) and current trailing average \(M_t\), write the
three-session return as \(r_t=C_t/C_{t-3}-1\). The filtered policy requires
\[
r_t\le -0.02,\qquad C_t>M_t.
\]
The unfiltered comparator removes only the inequality involving \(M_t\).
It still waits for both indicators to be available so neither policy gets
earlier opportunities simply because it needs less history. A move from
$5.00 to $4.90 is exactly a 2% pullback in decimal prices. The signal
compares the two price levels with only enough slack for floating-point
roundoff, not a one-cent tolerance. Both books
use the same opening rule and fees but compound independently.

In the offline exercise, each fictional path has the same $100 to $97
three-session decline, followed by the same $97 opening price and $99 close.
An earlier $90 baseline puts the signal above its 200-session average;
an earlier $110 baseline puts it below. The unfiltered book takes both
trades. The filtered book skips the below-average one and misses that
rebound in the simulated ledger. This isolates the filter on these tapes;
it does not establish a general advantage for either policy.
"""

import sys

import lab
import pandas as pd
import strategy_replay as sr
import trade_replay as tr

CAPABILITY = ("yf.download + uptrend pullback", "SPY rule readings and trade ledger", 3)
SCORE = "Three-session return %"


def fetch():
    return tr.bars("SPY")


def decide(b, *, trend_filter=True):
    c = b["Adj Close"]
    r = 100 * c.pct_change(3, fill_method=None)
    trend = 100 * (c / c.rolling(200).mean() - 1)
    prior = c.shift(3)
    pullback = sr.at_most_with_roundoff(c, 0.98 * prior, scale=prior)
    entry = pullback & (trend > 0) if trend_filter else pullback
    return sr.signal(entry, **{SCORE: r, "Above SMA200 %": trend})


def explore(frame, *, trend_filter=True, expected_sessions=None):
    return sr.replay(
        frame,
        lambda bars: decide(bars, trend_filter=trend_filter),
        expected_sessions=expected_sessions,
    )


def trend_filter_case():
    """Hold the pullback and execution prices fixed, change only older history."""
    dates = pd.bdate_range(end="2025-01-10", periods=202).strftime("%Y-%m-%d")
    rows = []
    for context, baseline in (("Above average", 90), ("Below average", 110)):
        close = pd.Series([baseline] * 196 + [100, 100, 99, 99, 97, 99])
        opening = close.shift(fill_value=baseline)
        bars = pd.DataFrame(
            {
                "Date": dates,
                "Ticker": "DEMO",
                "Open": opening,
                "Close": close,
                "High": pd.concat([opening, close], axis=1).max(axis=1),
                "Low": pd.concat([opening, close], axis=1).min(axis=1),
                "Adj Close": close,
                "Volume": 1000,
            }
        )
        filtered = explore(bars).iloc[-1]
        unfiltered = explore(bars, trend_filter=False).iloc[-1]
        rows.append(
            (
                context,
                filtered[SCORE],
                filtered["Above SMA200 %"],
                filtered.Shares,
                unfiltered.Shares,
                filtered["Net USD"],
                unfiltered["Net USD"],
            )
        )
    return pd.DataFrame(
        rows,
        columns=[
            "Context",
            SCORE,
            "Above SMA200 %",
            "Filtered shares",
            "Unfiltered shares",
            "Filtered net USD",
            "Unfiltered net USD",
        ],
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--trend-filter-case"]:
        print("Original synthetic teaching data | same pullback and execution marks")
        print(trend_filter_case().to_string(index=False, float_format="{:.3f}".format))
    else:
        lab.run(__file__, fetch, explore)
