"""Reconstruct an earnings surprise

By how much did reported GAAP EPS differ from its estimate?

Request earnings history on an explicit GAAP basis.
Subtract consensus EPS from actual EPS for each quarter.
Divide the difference by the absolute estimate to keep the beat direction interpretable for negative forecasts.

Set an estimate to zero. Which of the dollar surprise and percentage surprise remains meaningful?

The quarter label is not the release timestamp. A surprise computed here was not actionable at that quarter’s closing price.
"""

import yfinance as yf
import lab

CAPABILITY = ("get_earnings_history", "EPS surprise in dollars and percent", 2)


def fetch():
    data = yf.Ticker("MSFT").get_earnings_history(methodology="gaap")
    return lab.dated(lab.check(data)[["epsActual", "epsEstimate"]]).rename(
        columns={"Date": "Quarter"}
    )


def explore(frame):
    diff = frame["epsActual"] - frame["epsEstimate"]
    base = frame["epsEstimate"].abs()
    return frame.assign(
        **{"EPS surprise": diff, "Surprise %": 100 * diff / base.where(base > 0)}
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
