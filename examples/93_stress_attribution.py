"""Attribute a portfolio’s worst observed session

On the worst portfolio day, did every sleeve lose money? Does the stress date change when starting weights differ from equal weight?

Read adjusted closes in date order. The historical replay uses equal weights; the student replay uses the weights known at the prior observed close.
Select the worst portfolio date first; only then extract each asset’s contribution on that same date.

Compare the two stress dates in the student exercise and sum the contributions on the portfolio’s own date. Why are end-of-day weights the wrong inputs?

Historical worst day is selected after the fact, not a future loss bound. This is one-period attribution, not a trading ledger; unallocated cash earns zero and trading costs are omitted.

Theory
------
First find the day the whole portfolio did worst. Then ask what each holding did on that same day. A
holding that began at 25% of the account and fell 4% cost the account one percentage point. Another
25% holding that gained 2% offset half a point. Adding these signed contributions explains the day's
return. Combining each holding's worst loss from a different date would answer a different question:
what if those losses had all happened together?

In the student tape, columns named Weight plus the asset label record assumed
weights at that close. Shift them one row before multiplying by each next
observed close-to-close return. A 60% SPY weight against a 10% SPY loss gives
−6 percentage points. In this exercise that is the portfolio’s worst return;
the equal-weight comparator is worst on a different date. Unallocated weight
is zero-return cash, not redistributed across other assets. The observed dates
do not certify the exchange calendar.
"""

import lab
import numpy as np
import pandas as pd
import quant_input as q

CAPABILITY = (
    "yf.download + stress attribution",
    "Attribute a portfolio’s worst observed session",
    3,
)


def fetch():
    return q.adjusted("SPY", "QQQ", "TLT", "GLD")


def explore(frame):
    columns = [name for name in frame if name.startswith("Weight ")]
    r = q.returns(frame.drop(columns=columns))
    equal = r.mean(axis=1)
    if columns:
        labels = [f"Weight {asset}" for asset in r.columns]
        if len(columns) != len(labels) or set(columns) != set(labels):
            raise ValueError("provide one weight column for every asset")
        source = frame.set_index("Date")[labels].sort_index()
        weights = source.shift().reindex(r.index).apply(pd.to_numeric, errors="coerce")
        weights.columns = r.columns
        if (
            weights.isna().any().any()
            or not np.isfinite(weights).all().all()
            or weights.lt(0).any().any()
            or weights.sum(axis=1).gt(1 + 1e-10).any()
        ):
            raise ValueError(
                "start weights must be finite, long-only and total at most one"
            )
        weight_dates = source.index.to_series().shift()
        basis = "Prior observed close"
    else:
        weights = pd.DataFrame(1 / len(r.columns), index=r.index, columns=r.columns)
        basis = "Equal weight assumption"
    portfolio = (r * weights).sum(axis=1)
    date = portfolio.idxmin()
    start = weights.loc[date]
    return q.by_asset(
        {
            "Stress date": date,
            "Asset return %": 100 * r.loc[date],
            "Contribution pp": 100 * r.loc[date] * start,
            "Portfolio return %": 100 * portfolio.loc[date],
            "Start weight %": 100 * start,
            "Cash weight %": 100 * max(0, 1 - start.sum()),
            "Weight basis": basis,
            "Weights as of": weight_dates.at[date] if columns else None,
            "Equal-weight worst date": equal.idxmin(),
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
