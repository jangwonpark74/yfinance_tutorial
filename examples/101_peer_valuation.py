"""Does Microsoft trade at a premium to two alternatives?

A note calls Microsoft expensive. Does that still hold when you compare what one dollar of next-year earnings costs at Microsoft, Apple and Alphabet?

Read each company's ordinary USD close and next-fiscal-year normalized EPS estimate.
Divide close by positive EPS. Compare each multiple with the median of the other two companies, never with itself.

Compare each stock with the range spanned by both peers. Can a stock trade at a premium
to the peer midpoint without being more expensive than both peers?

This is a three-company comparison, not a sector percentile or a Seeking Alpha grade. Fiscal year ends differ, and a premium can reflect growth, margins or risk rather than mispricing.

Theory
------
When asking whether a share looks expensive next to its peers, don't let it set its own yardstick.
Two other companies at 18 and 22 times next fiscal year's expected earnings have a median multiple
of 20. A company at 30 times earnings costs 50% more per expected earnings dollar than that
benchmark. Use prices from matching sessions and positive earnings estimates for the same horizon.
The premium can reflect different growth prospects or risk; it is not proof of overpricing.

With only two peers, their median is their midpoint. At peer multiples of 18× and
30×, a 27× stock is 12.5% above the midpoint of 24× while still within the peer
range. The reported span exposes that distinction and is withheld if either peer
lacks a meaningful multiple. The input check matches the stated normalized USD
basis and FY+1 horizon label. That label does not make the firms' fiscal
year-ends identical or turn a recent estimate into a point-in-time observation.
An input flag such as True is not a one-dollar price or EPS. Leave that
company's P/E blank instead of letting it change the other peer comparisons.

Run python examples/101_peer_valuation.py --vintage-case. At the fictional
16:00 New York close, A’s last available EPS estimate is $10, so its $300
close gives 30× and a 20% premium to its unchanged peers’ 25× midpoint.
The $15 revision arrives at 16:30. Pairing it with the same close yields
20× and an apparent 20% discount, but that discount was not knowable at
the close. Match on availability time, not just the calendar date or
the fiscal horizon label. The live snapshot does not reconstruct this history.
"""

import sys

import lab
import pandas as pd
from equity_input import positive_amount, snapshot

CAPABILITY = ("history + get_earnings_estimate", "Leave-one-out forward valuation", 2)


def fetch():
    return pd.DataFrame([snapshot(symbol) for symbol in ("MSFT", "AAPL", "GOOGL")])


def explore(frame):
    if (
        "Session" not in frame
        or frame["Session"].nunique(dropna=False) != 1
        or not lab.valid_session_dates(frame["Session"]).all()
    ):
        raise ValueError("need a common valid price session in YYYY-MM-DD format")
    if len(frame) != 3 or not frame["Ticker"].is_unique:
        raise ValueError("need three distinct companies")
    for field, expected in (("Horizon", "+1y"), ("Basis", "normalized USD")):
        if field not in frame or not frame[field].eq(expected).fillna(False).all():
            raise ValueError("need matching FY+1 horizon and normalized USD EPS basis")
    firms = frame.set_index("Ticker")
    close = firms["Close"].map(positive_amount)
    eps = firms["avg"].map(positive_amount)
    pe = close / eps
    peers = {}
    for ticker in firms.index:
        others = pe.drop(ticker).dropna()
        peers[ticker] = (
            (others.min(), others.median(), others.max())
            if len(others) == 2
            else (float("nan"),) * 3
        )
    low, median, high = (
        pd.Series({k: v[i] for k, v in peers.items()}) for i in range(3)
    )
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


def vintage_case():
    """Compare the same fictional price snapshot with two EPS availability cutoffs."""
    frame = pd.DataFrame(
        {
            "Ticker": ["A", "B", "C"],
            "Session": "2025-01-10",
            "Horizon": "+1y",
            "Basis": "normalized USD",
            "Close": [300, 200, 300],
            "avg": 10.0,
        }
    )
    close_time = pd.Timestamp("2025-01-10T16:00:00-05:00")
    releases = pd.Series(
        [10.0, 15.0],
        index=pd.DatetimeIndex(
            ["2025-01-10T15:30:00-05:00", "2025-01-10T16:30:00-05:00"]
        ),
    )
    records = []
    for label, cutoff in (
        ("Available at close", close_time),
        ("Includes post-close revision", releases.index[-1]),
    ):
        known = releases.loc[:cutoff]
        estimate = known.iloc[-1]
        current = frame.assign(avg=frame["avg"].where(frame.Ticker.ne("A"), estimate))
        result = explore(current).set_index("Ticker").loc["A"]
        records.append(
            (
                label,
                known.index[-1].isoformat(),
                bool(known.index[-1] <= close_time),
                estimate,
                result["Forward P/E"],
                result["Other two P/E"],
                result["Premium %"],
            )
        )
    return pd.DataFrame(
        records,
        columns=[
            "Case",
            "A EPS available at",
            "Known at close",
            "A EPS USD",
            "A P/E",
            "Peer midpoint",
            "Premium %",
        ],
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--vintage-case"]:
        print(
            "Original synthetic data: same 2025-01-10 16:00 New York close and peers."
        )
        print(vintage_case().to_string(index=False, float_format="{:.2f}".format))
    else:
        lab.run(__file__, fetch, explore)
