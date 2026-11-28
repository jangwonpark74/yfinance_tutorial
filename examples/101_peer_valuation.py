"""Does Microsoft trade at a premium to two alternatives?

A note calls Microsoft expensive. Does that still hold when you compare what one dollar of next-year earnings costs at Microsoft, Apple and Alphabet?

Read each company's ordinary USD close and next-fiscal-year normalized EPS estimate.
Divide close by positive EPS. Compare each multiple with the median of the other two companies, never with itself.

Replace Alphabet with another US technology stock. Before running live, write down why its business mix and fiscal calendar make it a better or worse comparison.

This is a three-company comparison, not a sector percentile or a Seeking Alpha grade. Fiscal year ends differ, and a premium can reflect growth, margins or risk rather than mispricing.

Theory
------
Leave the company being evaluated out of its own reference multiple. If the two other
companies trade at 18× and 22× forward earnings, their median is 20×; a 30× company carries a
50% premium to that reference. Adding the expensive company to its own comparison changes the
benchmark. Matching price sessions and using positive FY+1 EPS makes the units comparable,
but a premium can still reflect different growth, capital needs or risk rather than
mispricing.
"""

import pandas as pd

import lab
from equity_input import snapshot

CAPABILITY = ("history + get_earnings_estimate", "Leave-one-out forward valuation", 2)


def fetch():
    return pd.DataFrame([snapshot(symbol) for symbol in ("MSFT", "AAPL", "GOOGL")])


def explore(frame):
    if frame["Session"].nunique(dropna=False) != 1 or frame["Session"].isna().any():
        raise ValueError("need a common price session for all three companies")
    if len(frame) != 3 or not frame["Ticker"].is_unique:
        raise ValueError("need three distinct companies")
    firms = frame.set_index("Ticker")
    close = firms.Close.where(firms.Close.gt(0) & firms.Close.lt(float("inf")))
    eps = firms.avg.where(firms.avg.gt(0) & firms.avg.lt(float("inf")))
    pe = close / eps
    peers = {}
    for ticker in firms.index:
        others = pe.drop(ticker).dropna()
        peers[ticker] = others.median() if len(others) == 2 else float("nan")
    median = pd.Series(peers)
    return (
        firms[["Session", "Close", "avg"]]
        .rename(columns={"avg": "FY+1 EPS USD"})
        .assign(
            **{
                "Forward P/E": pe,
                "Other two P/E": median,
                "Premium %": 100 * (pe / median - 1),
            }
        )
        .reset_index()
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
