"""Track a drawdown from its running peak

How far below its earlier high did QQQ trade inside this sample?

Keep adjusted closes in chronological order.
At each date take the highest price observed so far; divide the current price by that peak and subtract one.
Sort by drawdown to see the deepest observations. A new high has zero drawdown.

Run --peak-case. Compare drawdown calculated from the first displayed price with drawdown using a high-water mark already known before the report opened.

The default window has no knowledge of preceding peaks. This is sample drawdown, not lifetime maximum drawdown.

Theory
------
The reference for a drawdown is the highest value reached so far, not the initial investment
or the preceding close. A slide from 100 to 80 is a 20% drawdown; getting back to 100 then
takes a 25% gain on the smaller base. Several of the worst rows can belong to that one spell
below the peak. They are not necessarily separate crashes, and an earlier peak outside the
sample can make the true holding-period drawdown deeper.

A report can begin while a position is already underwater. In the optional case the same
visible path starts at $100 and falls to $90. Starting the high-water mark at the first
visible close gives a 10% drawdown at $90; carrying in a documented earlier $120 peak
gives 25%. Both reset to zero when $125 becomes a new high. Use the carry-in only if
it was known before the first displayed observation and uses the same price basis.
The final $125 is never used to revise earlier drawdowns. If no prior mark is available,
describe the calculation as window-relative.
"""

import math
import sys
from numbers import Real

import pandas as pd
import yfinance as yf
import lab

CAPABILITY = ("history + cummax", "Underwater observations", 2)


def fetch():
    bars = yf.Ticker("QQQ").history(period="3mo", auto_adjust=False)
    return lab.dated(lab.check(bars)[["Adj Close"]])


def drawdown_table(frame, opening_peak=None):
    rows = lab.daily_panel(frame).reset_index()
    price = lab.usable_prices(rows["Adj Close"])
    rows["Running peak"] = price.cummax()
    if opening_peak is not None:
        if (isinstance(opening_peak, bool) or not isinstance(opening_peak, Real)
                or not math.isfinite(opening_peak) or opening_peak <= 0):
            raise ValueError("prior peak must be a finite positive price")
        rows["Running peak"] = rows["Running peak"].clip(lower=opening_peak)
    rows["Drawdown %"] = 100 * (
        price / rows["Running peak"].where(rows["Running peak"] > 0) - 1
    )
    return rows


def explore(frame):
    return drawdown_table(frame).sort_values("Drawdown %").head(6)


def peak_case():
    """Show two valid reporting windows on the same chronological set of marks."""
    tape = pd.DataFrame({
        "Date": ["2025-01-06", "2025-01-07", "2025-01-08", "2025-01-09"],
        "Adj Close": [100, 90, 95, 125],
    })
    window = drawdown_table(tape)
    carried = drawdown_table(tape, opening_peak=120)
    return pd.DataFrame({
        "Date": window["Date"],
        "Close": window["Adj Close"],
        "Window peak": window["Running peak"],
        "With prior peak": carried["Running peak"],
        "Window drawdown %": window["Drawdown %"],
        "Drawdown with prior peak %": carried["Drawdown %"],
    })


if __name__ == "__main__":
    if sys.argv[1:] == ["--peak-case"]:
        print(peak_case().to_string(index=False, float_format=lambda x: f"{x:.2f}"))
    else:
        lab.run(__file__, fetch, explore)
