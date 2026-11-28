"""Reconcile opening gaps and session moves

How does an opening gap combine with the open-to-close move?

Fetch SPY ordinary opens and closes and order the observed daily bars by date.
Show the prior close date and the number of calendar days to the current open. Divide the open by that prior observed close, and the close by the same day's open.
Multiply the two gross factors. Compare the resulting move with the direct close-to-close price change.

Remove the second-to-last row from a copy. Which close date does the final opening gap refer to now? Why does the final session return stay the same even if the compounded move changes?

The close-to-open leg is an overnight return only if the two bars are consecutive trading sessions. Calendar days reveal the span, not whether an exchange holiday or an omitted bar explains it. These price moves exclude dividends, spreads and execution costs.

Theory
------
Follow one dollar carried from the previous observed close through today’s open and close. Its value is
multiplied first by open / prior close and then by close / open; the intermediate open
cancels. A 10% gap up followed by a 10% session loss leaves 1.10 × 0.90 = 0.99 dollars, not
one dollar. Only the second leg belongs to someone who enters at the open. This calculation
uses price moves, not cash dividends.
"""

import pandas as pd
import yfinance as yf
import lab

CAPABILITY = ("history + return decomposition", "Dated close-to-open and session legs", 2)


def fetch():
    bars = yf.Ticker("SPY").history(period="1mo", auto_adjust=False)
    return lab.dated(lab.check(bars)[["Open", "Close"]])


def explore(frame):
    frame = lab.daily_panel(frame).reset_index()
    opening, close = lab.usable_prices(frame["Open"]), lab.usable_prices(frame["Close"])
    gap = opening / close.shift()
    session = close / opening
    return (
        frame[["Date"]]
        .assign(
            **{
                "From close date": frame["Date"].shift(),
                "Calendar days": pd.to_datetime(frame["Date"]).diff().dt.days.astype('Int64'),
                "Close to open %": (gap - 1) * 100,
                "Session %": (session - 1) * 100,
                "Compounded %": (gap * session - 1) * 100,
                "Close move %": close.pct_change(fill_method=None) * 100,
            }
        )
        .tail(6)
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
