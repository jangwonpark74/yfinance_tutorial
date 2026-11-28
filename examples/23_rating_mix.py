"""Turn rating counts into a distribution

What share of published recommendations are buys or strong buys?

Read the recommendation-count table without converting ordinal labels into arbitrary scores.
Sum all five buckets per period, requiring all counts to be present.
Divide buy plus strong-buy counts by total coverage. Compare the ratio to the raw headcount.

Change one hold to a buy without changing total coverage. How many percentage points does the mix move?

These are snapshots of a changing analyst population; a change in the mix does not identify a particular upgrade.

Theory
------
A rating mix describes the stock of opinions at a snapshot, not the flow of upgrades. Four
favorable ratings out of five yield 80%; the same four among ten give 40%. The share can fall
simply because additional neutral analysts joined coverage. To infer a downgrade you would
need matched analyst histories, not just successive totals in five categories.
"""

import yfinance as yf
import lab

CAPABILITY = ("get_recommendations", "Rating mix by period", 2)
BUCKETS = ["strongBuy", "buy", "hold", "sell", "strongSell"]


def fetch():
    data = yf.Ticker("MSFT").get_recommendations()
    return lab.check(data).reindex(columns=["period", *BUCKETS])


def explore(frame):
    counts = lab.whole_counts(frame.reindex(columns=BUCKETS))
    coverage = counts.sum(axis=1, min_count=len(BUCKETS))
    buy = counts["strongBuy"] + counts["buy"]
    return frame.assign(
        Coverage=coverage, **{"Buy share %": 100 * buy / coverage.where(coverage > 0)}
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
