"""Estimate overlap from two top-holdings lists

What shared weight can you document for SPY and QQQ, and how much more might the undisclosed holdings add?

Fetch each disclosed top-holdings list and align symbols exactly.
For shared symbols take the smaller fund weight. It is the amount both funds report holding.
Sum the documented matches, then bound the most overlap the undisclosed weight could add under a long-only, same-date assumption.

In the student tape, explain why 30% overlap is documented but even the most favorable completion cannot reach 100%.

These bounds are conditional on exact whole-fund weights for the same date and comparable identifiers in fully invested, long-only portfolios. The provider snapshot does not establish those conditions.

Theory
------
Imagine investing one dollar in each fund and matching the dollars held in the same security.
If a name gets eight cents in SPY and three in QQQ, only three cents can be paired; the other
five have no counterpart in QQQ. Summing these smaller weights counts matched exposure once.
Applied only to jointly disclosed top holdings, this is a lower bound for long-only full
portfolios on a common date, not evidence that the undisclosed names differ.

To find the largest possible overlap, let each fund's undisclosed weight
first match names shown only by the other fund. Then match whatever unknown
weight remains on both sides. This is an upper bound because matching a
disclosed holding uses unknown weight from only one side; matching two
unknown holdings consumes it on both sides. A missing weight is never a
confirmed zero. The classroom lists cover 85% of SPY and 65% of QQQ: 30%
is documented, and at most 80% can overlap under these assumptions.
"""

import pandas as pd
import yfinance as yf
import lab

CAPABILITY = ("funds_data.top_holdings", "Disclosed common weight", 2)


def fetch():
    weights = {}
    for name in ("SPY", "QQQ"):
        weights[name] = lab.check(yf.Ticker(name).funds_data.top_holdings)[
            "Holding Percent"
        ]
    return pd.DataFrame(weights).rename_axis("Symbol").reset_index()


def explore(frame):
    frame = frame.reset_index(drop=True)
    if frame["Symbol"].isna().any() or frame["Symbol"].duplicated().any():
        raise ValueError("need a unique symbol for each holding")
    raw = frame[["SPY", "QQQ"]]
    weights = raw.apply(pd.to_numeric, errors="coerce")
    valid_weight = weights.notna() & weights.ge(0) & weights.le(1)
    if (raw.notna() & ~valid_weight).any().any():
        raise ValueError("reported weights must be fractions between zero and one")
    disclosed = weights.sum()
    if disclosed.gt(1 + 1e-9).any():
        raise ValueError("disclosed weights cannot exceed the whole fund")
    shared = frame.dropna(subset=["SPY", "QQQ"]).copy()
    if shared.empty:
        raise ValueError("no jointly disclosed weighted holdings")
    shared["Shared weight %"] = 100 * weights.loc[shared.index].min(axis=1)
    shared = shared.sort_values("Shared weight %", ascending=False, kind="stable")
    shared["Cumulative overlap %"] = shared["Shared weight %"].cumsum()

    unknown = (1 - disclosed).clip(lower=0)
    spy_only = weights.loc[weights["QQQ"].isna(), "SPY"].sum()
    qqq_only = weights.loc[weights["SPY"].isna(), "QQQ"].sum()
    match_spy = min(spy_only, unknown["QQQ"])
    match_qqq = min(qqq_only, unknown["SPY"])
    match_unknown = min(unknown["QQQ"] - match_spy, unknown["SPY"] - match_qqq)
    lower = shared["Shared weight %"].sum()
    upper = min(100, lower + 100 * (match_spy + match_qqq + match_unknown))
    return shared.assign(**{"SPY disclosed %": 100 * disclosed["SPY"],
                            "QQQ disclosed %": 100 * disclosed["QQQ"],
                            "Documented overlap %": lower,
                            "Conditional max overlap %": upper})


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
