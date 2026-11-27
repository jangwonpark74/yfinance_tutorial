"""Reconcile overnight and session moves

How does an opening gap combine with the open-to-close move?

Fetch SPY ordinary open and close for consecutive daily bars.
Divide the open by prior close for the overnight leg, and close by open for the regular-session leg.
Multiply the two gross factors. Compare the resulting move with the direct close-to-close price change.

Find a day where the two legs have opposite signs. Why is simply adding their percentages only approximate?

These are price moves, not implementable strategy returns. Spreads, execution, dividends and missing sessions matter.
"""

import yfinance as yf
import lab

CAPABILITY = ("history + return decomposition", "Overnight and intraday legs", 2)


def fetch():
    bars = yf.Ticker("SPY").history(period="1mo", auto_adjust=False)
    return lab.dated(lab.check(bars)[["Open", "Close"]])


def explore(frame):
    opening, close = frame["Open"], frame["Close"]
    prior = close.shift()
    gap = opening / prior.where(prior > 0)
    session = close / opening.where(opening > 0)
    return (
        frame[["Date"]]
        .assign(
            **{
                "Overnight %": (gap - 1) * 100,
                "Session %": (session - 1) * 100,
                "Compounded %": (gap * session - 1) * 100,
                "Close move %": close.pct_change(fill_method=None) * 100,
            }
        )
        .tail(6)
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
