"""Reconcile opening gaps and session moves

How does an opening gap combine with the open-to-close move?

Fetch SPY ordinary opens and closes and order the observed daily bars by date.
Show the prior close date and the number of calendar days to the current open. Divide the open by that prior observed close, and the close by the same day's open.
Multiply the two gross factors. Compare the resulting move with the direct close-to-close price change.

Run --schedule-case with identical observed closes and opens. Which calendar warrants calling the gap overnight, and what evidence survives when it does not?

The close-to-open leg is an overnight return only if the two bars are consecutive trading sessions. Calendar days reveal the span, not whether an exchange holiday or an omitted bar explains it. These price moves exclude dividends, spreads and execution costs.

Theory
------
Follow one dollar carried from the previous observed close through today’s open and close. Its value is
multiplied first by open / prior close and then by close / open; the intermediate open
cancels. A 10% gap up followed by a 10% session loss leaves 1.10 × 0.90 = 0.99 dollars, not
one dollar. Only the second leg belongs to someone who enters at the open. This calculation
uses price moves, not cash dividends.

The optional example uses fictional calendar labels. The same Tuesday close at $100
and Thursday open at $105 give a 5% move across two calendar days. If Wednesday was
closed, these are consecutive scheduled sessions and the overnight gap is 5%.
If Wednesday was a session whose bar is missing, keep the observed 5% multi-session
bridge but withhold a Thursday overnight return. The Thursday open-to-close return
still uses only Thursday prices. Supply a complete schedule from an independent source;
the bars themselves cannot distinguish these calendars.
"""

import sys

import pandas as pd
import yfinance as yf
import lab

CAPABILITY = ("history + return decomposition", "Dated close-to-open and session legs", 2)


def fetch():
    bars = yf.Ticker("SPY").history(period="1mo", auto_adjust=False)
    return lab.dated(lab.check(bars)[["Open", "Close"]])


def explore(frame, expected_sessions=None):
    frame = lab.daily_panel(frame).reset_index()
    opening, close = lab.usable_prices(frame["Open"]), lab.usable_prices(frame["Close"])
    gap = opening / close.shift()
    session = close / opening
    result = frame[["Date"]].assign(
        **{
            "From close date": frame["Date"].shift(),
            "Calendar days": pd.to_datetime(frame["Date"]).diff().dt.days.astype("Int64"),
            "Close to open %": (gap - 1) * 100,
            "Session %": (session - 1) * 100,
            "Compounded %": (gap * session - 1) * 100,
            "Close move %": close.pct_change(fill_method=None) * 100,
        }
    )
    if expected_sessions is not None:
        schedule = lab.daily_panel(pd.DataFrame({"Date": expected_sessions})).index
        positions = frame["Date"].map({label: i for i, label in enumerate(schedule)})
        if positions.isna().any():
            raise ValueError("observed bar lies outside the supplied session schedule")
        skipped = positions.diff().sub(1).astype("Int64")
        result["Skipped scheduled sessions"] = skipped
        result["Overnight on consecutive sessions %"] = result["Close to open %"].where(skipped.eq(0))
    return result.tail(6)


def schedule_case():
    """Hold observed prices fixed and change only the independent fictional calendar."""
    dates = ["2025-01-07", "2025-01-09"]
    bars = pd.DataFrame({"Date": dates, "Open": [100, 105], "Close": [100, 110.25]})
    rows = []
    for label, calendar in (
        ("Closed Wednesday", dates),
        ("Missing Wednesday bar", [dates[0], "2025-01-08", dates[1]]),
    ):
        last = explore(bars, expected_sessions=calendar).iloc[-1].to_dict()
        rows.append({"Calendar": label, **last})
    return pd.DataFrame(rows)


if __name__ == "__main__":
    if sys.argv[1:] == ["--schedule-case"]:
        print(schedule_case().to_string(index=False, float_format=lambda x: f"{x:.2f}"))
    else:
        lab.run(__file__, fetch, explore)
