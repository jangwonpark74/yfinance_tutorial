"""Estimate overlap from two top-holdings lists

What shared weight can you document for SPY and QQQ, and how much more might the undisclosed holdings add?

Fetch each disclosed top-holdings list and align symbols exactly. Reject blank identifiers and invalid weights before measuring overlap.
For shared symbols take the smaller fund weight. It is the amount both funds report holding.
Sum the documented matches, then bound the most overlap the undisclosed weight could add under a long-only, same-date assumption.

In the student tape, explain why 30% overlap is documented but even the most favorable completion cannot reach 100%. Then replay two disjoint lists and compare their coverage with the overlap bounds.

These bounds are conditional on exact whole-fund weights for the same date and comparable identifiers in fully invested, long-only portfolios. The provider snapshot does not establish those conditions.

Theory
------
Do two fund names actually buy different investments? Put one dollar in each fund and pair the cents
invested in the same security. If SPY puts eight cents into one company and QQQ puts three there,
only three cents match. Add the smaller weight for each shared holding, not both weights. With only
the top holdings disclosed, this counts overlap you can see. For long-only funds measured on the
same date, the true overlap can be larger, because undisclosed holdings may also match.

To find the largest possible overlap, let each fund's undisclosed weight
first match names shown only by the other fund. Then match whatever unknown
weight remains on both sides. This is an upper bound because matching a
disclosed holding uses unknown weight from only one side; matching two
unknown holdings consumes it on both sides. A missing weight is never a
confirmed zero. A Boolean is not a disclosed holding weight, and an unnamed row
cannot identify a shared security. Reject either instead of reporting a misleading
bound. The classroom lists cover 85% of SPY and 65% of QQQ: 30%
is documented, and at most 80% can overlap under these assumptions.

Zero jointly disclosed names does not prove zero portfolio overlap. If
one list reports 60% in X and the other 70% in Z, the undocumented 40% and
30% can match the other fund’s known holdings: documented overlap is 0%,
but the conditional maximum is 70%. If both lists instead account for 100%
and share no names, both bounds are zero. With no common rows the output is
a summary, not a security. If either side supplies no usable weight at all,
stop instead of interpreting a failed disclosure as a zero-match result.
"""

import lab
import pandas as pd
import yfinance as yf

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
    symbols = frame["Symbol"]
    named = symbols.map(lambda s: isinstance(s, str) and bool(s) and s == s.strip())
    if not named.all() or symbols.duplicated().any():
        raise ValueError(
            "need a unique symbol without blanks or surrounding spaces for each holding"
        )
    raw = frame[["SPY", "QQQ"]]
    weights = raw.apply(pd.to_numeric, errors="coerce")
    valid_weight = weights.notna() & weights.ge(0) & weights.le(1)
    valid_weight = valid_weight.fillna(False) & ~raw.map(pd.api.types.is_bool)
    if (raw.notna() & ~valid_weight).any().any():
        raise ValueError("reported weights must be fractions between zero and one")
    if not valid_weight.any().all():
        raise ValueError("each fund needs at least one valid disclosed weight")
    disclosed = weights.sum()
    if disclosed.gt(1 + 1e-9).any():
        raise ValueError("disclosed weights cannot exceed the whole fund")
    shared = frame.dropna(subset=["SPY", "QQQ"]).copy()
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
    if shared.empty:
        # Keep the fund-level result without inventing a ticker or per-name overlap.
        shared = shared.reindex([0]).assign(
            **{"Row type": "Summary: no jointly disclosed holdings"}
        )
    else:
        shared = shared.assign(**{"Row type": "Shared holding"})
    return shared.assign(
        **{
            "SPY disclosed %": 100 * disclosed["SPY"],
            "QQQ disclosed %": 100 * disclosed["QQQ"],
            "Documented overlap %": lower,
            "Conditional max overlap %": upper,
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
