r"""Track a drawdown from its running peak

How far below its earlier high did QQQ trade inside this sample?

Keep adjusted closes in chronological order.
At each date take the highest price observed so far; divide the current price by that peak and subtract one.
Rank only observations with a usable close. A new observed high has zero drawdown relative to the observed peak.

Run --peak-case. Compare drawdown calculated from the first displayed price with drawdown using a high-water mark already known before the report opened.

The default window has no knowledge of preceding peaks. This is sample drawdown, not lifetime maximum drawdown.

Theory
------
Imagine watching your account climb to 100 and then fall to 80. You're 20% below the best value
you've seen. Recovering needs a 25% gain because you're now starting from 80. Drawdown makes that
comparison at every date: \(P_t/H_t-1\), where \(P_t\) is today's adjusted close and \(H_t\) is the
highest adjusted close seen so far.

Several deeply negative rows may all describe one long fall, not several crashes. If the chart
starts after your actual peak, it can understate how far underwater you are.

A report can begin while a position is already underwater. In the optional case the same
visible path starts at $100 and falls to $90. Starting the high-water mark at the first
visible close gives a 10% drawdown at $90; carrying in a documented earlier $120 peak
gives 25%. Both reset to zero when $125 becomes a new high. Use the carry-in only if
it was known before the first displayed observation and uses the same price basis.
The final $125 is never used to revise earlier drawdowns. If no prior mark is available,
describe the calculation as window-relative.

A true/false status flag is not a price. Treat it as a missing close,
not as 1 or 0 dollars. A missing close does not erase a known peak. Carry the peak statistic, not the
price: there is no drawdown observation for that date. A missing close could
also hide a higher peak. Subsequent drawdowns use the visible path and can
understate the depth of a drawdown on the full path.
"""

import math
import sys
from numbers import Real

import lab
import pandas as pd
import yfinance as yf

CAPABILITY = ("history + cummax", "Underwater observations", 2)


def fetch():
    bars = yf.Ticker("QQQ").history(period="3mo", auto_adjust=False)
    return lab.dated(lab.check(bars)[["Adj Close"]])


def drawdown_table(frame, opening_peak=None):
    rows = lab.daily_panel(frame).reset_index()
    marks = rows["Adj Close"]
    numeric = pd.to_numeric(
        marks.mask(marks.map(pd.api.types.is_bool)), errors="coerce"
    )
    price = lab.usable_prices(numeric).astype(float)
    # Carry the observed high, never an assumed current close.
    peak = price.cummax().ffill()
    if opening_peak is not None:
        if (
            isinstance(opening_peak, bool)
            or not isinstance(opening_peak, Real)
            or not math.isfinite(opening_peak)
            or opening_peak <= 0
        ):
            raise ValueError("prior peak must be a finite positive price")
        peak = peak.fillna(opening_peak).clip(lower=opening_peak)
    rows["Running peak"] = peak
    rows["Drawdown %"] = 100 * (price / peak - 1)
    return rows


def explore(frame):
    rows = drawdown_table(frame).dropna(subset=["Drawdown %"])
    return rows.sort_values("Drawdown %", kind="stable").head(6)


def peak_case():
    """Show two valid reporting windows on the same chronological set of marks."""
    tape = pd.DataFrame(
        {
            "Date": ["2025-01-06", "2025-01-07", "2025-01-08", "2025-01-09"],
            "Adj Close": [100, 90, 95, 125],
        }
    )
    window = drawdown_table(tape)
    carried = drawdown_table(tape, opening_peak=120)
    return pd.DataFrame(
        {
            "Date": window["Date"],
            "Close": window["Adj Close"],
            "Window peak": window["Running peak"],
            "With prior peak": carried["Running peak"],
            "Window drawdown %": window["Drawdown %"],
            "Drawdown with prior peak %": carried["Drawdown %"],
        }
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--peak-case"]:
        prices = ("Close", "Window peak", "With prior peak")
        print(
            peak_case().to_string(
                index=False,
                formatters={name: "{:g}".format for name in prices},
                float_format="{:.2f}".format,
            )
        )
    else:
        lab.run(__file__, fetch, explore)
