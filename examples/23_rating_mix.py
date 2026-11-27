"""Turn rating counts into a distribution

What share of published recommendations are buys or strong buys?

Read the recommendation-count table without converting ordinal labels into arbitrary scores.
Sum all five buckets per period, requiring all counts to be present.
Divide buy plus strong-buy counts by total coverage. Compare the ratio to the raw headcount.

Change one hold to a buy without changing total coverage. How many percentage points does the mix move?

These are snapshots of a changing analyst population; a change in the mix does not identify a particular upgrade.
"""

import yfinance as yf
import lab

CAPABILITY = ("get_recommendations", "Rating mix by period", 2)


def fetch():
    data = yf.Ticker("MSFT").get_recommendations()
    return lab.check(data)[["period", "strongBuy", "buy", "hold", "sell", "strongSell"]]


def explore(frame):
    coverage = frame.drop(columns="period").sum(axis=1, min_count=5)
    buy = frame["strongBuy"] + frame["buy"]
    return frame.assign(
        Coverage=coverage, **{"Buy share %": 100 * buy / coverage.where(coverage > 0)}
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
