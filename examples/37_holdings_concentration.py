r"""Measure concentration in disclosed holdings

How much of QQQ is accounted for by its first three disclosed positions?

Retrieve top_holdings and keep Yahoo’s symbol index and fractional weights.
Sort disclosed holdings by weight. Do not rescale them to sum to one.
Accumulate the known weights. If every disclosed weight is available, the third row shows the fund share accounted for by the three largest disclosed positions.

Compare the first and fifth cumulative values. Would normalizing the top list to 100% answer the same question? Then run --missing-case. Can the 8% position be called the largest disclosed position when another weight is unknown?

Only a published subset is visible. Do not treat this list as the fund’s complete portfolio. An unavailable weight can change the ranking even when other weights are valid.

Theory
------
How much of a fund dollar rests on just a few names? If its two largest disclosed holdings weigh 8%
and 5%, they account for 13 cents of each dollar invested in the whole fund. The first holding
represents \(\frac{8}{13}\) of that two-name slice, but only 8% of the fund. Read down the
cumulative column to see how quickly the disclosed names add up; don't change the denominator as you
go.

In the synthetic replay, A is 8%, B is 5%, and C is unreported. A and B still
account for 13% of fund weight. That is the sum of two named positions, not
proof that 13% is the weight of the largest two disclosed positions: C may be
above either. The table shows the running total of known positions, withholds
the ranked total whenever any disclosed weight is unknown, and never treats
missing weight as a zero-weight position. An explicit zero is still a known
weight. For this long-only example, reject booleans, impossible fractions and duplicate
ticker labels rather than choosing one row or double-counting a position.
Also check the total: two individually plausible weights of 60% and 50%
cannot describe distinct holdings in this unlevered long-only fund. A missing
third weight cannot repair the 110% total. Reject the input rather than
rescaling the numbers or reporting a concentration above 100%.
"""

import sys

import lab
import pandas as pd
import yfinance as yf

CAPABILITY = ("funds_data.top_holdings", "Cumulative disclosed weight", 2)


def fetch():
    top = lab.check(yf.Ticker("QQQ").funds_data.top_holdings)
    return top[["Name", "Holding Percent"]].rename_axis("Ticker").reset_index()


def explore(frame):
    rows = frame.copy()
    ticker = rows["Ticker"].astype("string").str.strip().str.upper()
    if ticker.isna().any() or ticker.eq("").any() or ticker.duplicated().any():
        raise ValueError("each disclosed holding needs a unique nonblank ticker")
    raw_weight = rows.pop("Holding Percent")
    if raw_weight.map(pd.api.types.is_bool).any():
        raise ValueError("disclosed weights must be numeric fractions, not booleans")
    weight = pd.to_numeric(raw_weight, errors="raise")
    if not weight.dropna().between(0, 1).all():
        raise ValueError("disclosed weights must be fractions from zero to one")
    if weight.sum() > 1 + 1e-9:  # Allow only a small numerical tolerance.
        raise ValueError("disclosed weights cannot exceed the whole fund")
    rows["Fund weight %"] = 100 * weight
    rows = rows.sort_values("Fund weight %", ascending=False, kind="stable")
    known = rows["Fund weight %"]
    rows["Known cumulative %"] = known.cumsum()
    rows["Cumulative %"] = known.cumsum() if known.notna().all() else float("nan")
    return rows


def missing_case():
    rows = pd.DataFrame(
        {
            "Ticker": ["A", "B", "C"],
            "Holding Percent": [0.08, 0.05, None],
        }
    )
    return explore(rows)


if __name__ == "__main__":
    if sys.argv[1:] == ["--missing-case"]:
        print(missing_case().to_string(index=False, float_format="{:.2f}".format))
    else:
        lab.run(__file__, fetch, explore)
