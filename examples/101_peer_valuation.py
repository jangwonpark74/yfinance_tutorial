"""Does Microsoft trade at a premium to two alternatives?

A note calls Microsoft expensive. Does that still hold when you compare what one dollar of next-year earnings costs at Microsoft, Apple and Alphabet?

Read each company's ordinary USD close and next-fiscal-year normalized EPS estimate.
Divide close by positive EPS. Compare each multiple with the median of the other two companies, never with itself.

Compare each stock with the range spanned by both peers. Can a stock trade at a premium
to the peer midpoint without being more expensive than both peers?

This is a three-company comparison, not a sector percentile or a Seeking Alpha grade. Fiscal year ends differ, and a premium can reflect growth, margins or risk rather than mispricing.

Theory
------
Leave the company being evaluated out of its own reference multiple. If the two other
companies trade at 18× and 22× forward earnings, their median is 20×; a 30× company carries a
50% premium to that reference. Adding the expensive company to its own comparison changes the
benchmark. Matching price sessions and using positive FY+1 EPS makes the units comparable,
but a premium can still reflect different growth, capital needs or risk rather than
mispricing.

With only two peers, their median is their midpoint. At peer multiples of 18× and
30×, a 27× stock is 12.5% above the midpoint of 24× while still within the peer
range. The reported span exposes that distinction and is withheld if either peer
lacks a meaningful multiple. The input check matches the stated normalized USD
basis and FY+1 horizon label. That label does not make the firms' fiscal
year-ends identical or turn a recent estimate into a point-in-time observation.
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
    for field, expected in (("Horizon", "+1y"), ("Basis", "normalized USD")):
        if field not in frame or not frame[field].eq(expected).fillna(False).all():
            raise ValueError("need matching FY+1 horizon and normalized USD EPS basis")
    firms = frame.set_index("Ticker")
    close = firms.Close.where(firms.Close.gt(0) & firms.Close.lt(float("inf")))
    eps = firms.avg.where(firms.avg.gt(0) & firms.avg.lt(float("inf")))
    pe = close / eps
    peers = {}
    for ticker in firms.index:
        others = pe.drop(ticker).dropna()
        peers[ticker] = (
            (others.min(), others.median(), others.max())
            if len(others) == 2 else (float("nan"),) * 3
        )
    low, median, high = (pd.Series({k: v[i] for k, v in peers.items()}) for i in range(3))
    relative = pd.Series(pd.NA, index=firms.index, dtype="string")
    valid = pe.notna() & median.notna()
    relative.loc[valid] = "Within peer range"
    relative.loc[valid & pe.lt(low)] = "Below both"
    relative.loc[valid & pe.gt(high)] = "Above both"
    return (
        firms[["Session", "Horizon", "Basis", "Close", "avg"]]
        .rename(columns={"avg": "FY+1 EPS USD"})
        .assign(
            **{
                "Forward P/E": pe,
                "Other two P/E": median,
                "Premium %": 100 * (pe / median - 1),
                "Peer low P/E": low,
                "Peer high P/E": high,
                "Peer range position": relative,
            }
        )
        .reset_index()
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
