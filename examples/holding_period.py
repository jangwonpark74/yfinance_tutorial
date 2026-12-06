"""One signal clock, two forecast targets, and a fixed benchmark for Labs 125, 130 and 137."""

import lab
import numpy as np
import pandas as pd
from trade_replay import require_session_schedule

PRICES = ["Open", "Close", "Adj Close"]
FEATURES = ["Trailing 1d bp", "Trailing 5d bp", "Trailing 20d vol bp"]


def panel(frame, *, expected_sessions=None):
    """Index by signal close t. Only the three trailing columns may enter a model."""
    if expected_sessions is not None:
        require_session_schedule(frame, expected_sessions)
    p = lab.daily_panel(frame)[PRICES].astype(float)
    if len(p) < 2 or not (np.isfinite(p) & p.gt(0)).all().all():
        raise ValueError("need at least two complete, positive, finite price bars")
    adj = p["Adj Close"]
    day = 10000 * adj.pct_change(fill_method=None)
    adjusted_open = p.Open * (
        adj / p.Close
    )  # for attribution, NEVER an execution price
    rows = pd.DataFrame(
        {
            "Trade date": p.index.to_series().shift(-1),
            "Signal close USD": p.Close,
            "Open USD": p.Open.shift(-1),
            "Close USD": p.Close.shift(-1),
            "Adjusted overnight bp": 10000 * (adjusted_open.shift(-1) / adj - 1),
            "Session bp": 10000 * (p.Close / p.Open - 1).shift(-1),
            "Next adjusted bp": day.shift(-1),
            "Trailing 1d bp": day,
            "Trailing 5d bp": 10000 * adj.pct_change(5, fill_method=None),
            "Trailing 20d vol bp": day.rolling(20).std(),
        }
    )
    return rows.iloc[:-1].rename_axis("Signal date")  # no outcome after the final bar


def test_year(rows):
    test = rows.loc[rows["Trade date"].between("2025-01-01", "2025-12-31")]
    if test.empty or test[FEATURES].isna().any().any():
        raise ValueError(
            "need 2025 evaluation sessions and earlier training/warm-up prices"
        )
    return test


def trend(days):
    """At close t: submit an order only after a strictly positive five-session move."""
    return days["Trailing 5d bp"].gt(0)
