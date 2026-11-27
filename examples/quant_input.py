"""Common input and accounting conventions for Labs 51–100. No network on import."""

import numpy as np
import pandas as pd
import yfinance as yf

import lab


def adjusted(*symbols):
    """One fixed historical window; end is exclusive. Never forward-fill quotes."""
    raw = yf.download(
        list(symbols),
        start="2023-01-01",
        end="2025-01-01",
        auto_adjust=False,
        group_by="column",
        multi_level_index=True,
        progress=False,
        threads=False,
    )
    return lab.dated(lab.check(raw)["Adj Close"].reindex(columns=list(symbols)))


def prices(frame):
    """Fail on duplicate dates or missing/nonpositive prices, not silently shorter intervals."""
    p = frame.set_index("Date").sort_index().astype(float)
    if p.empty or p.index.has_duplicates or p.index.hasnans or not p.columns.is_unique:
        raise ValueError("need unique, nonempty observation dates and unique asset columns")
    dates = pd.to_datetime(p.index, format="%Y-%m-%d", errors="coerce")
    if dates.hasnans or not (p.index == dates.strftime("%Y-%m-%d")).all():
        raise ValueError("observation dates must be real ISO YYYY-MM-DD labels")
    if not (np.isfinite(p) & p.gt(0)).all().all():
        raise ValueError(
            "quant labs require a complete finite positive adjusted-close panel"
        )
    return p


def returns(frame):
    p = prices(frame)
    if len(p) < 3:
        raise ValueError("need at least three closes for two observed returns")
    return p.pct_change(fill_method=None).iloc[1:]


def by_asset(columns):
    """Align named Series by ticker, then expose ticker labels in CSV and HTML."""
    return pd.DataFrame(columns).rename_axis("Asset").reset_index()


def account(returns, targets, cost_bps=0.0):
    """Apply a sparse, pre-decided opening allocation to close-to-close returns.

    Start in cash. Targets are post-fee weights; missing target dates mean hold,
    not rebalance. Fees model bps per dollar of absolute risky notional change
    against pre-fee wealth (a proportional turnover approximation). Cash earns 0.
    """
    if (
        returns.empty
        or not returns.index.is_unique
        or returns.index.hasnans
        or not returns.index.is_monotonic_increasing
        or not returns.columns.is_unique
        or not np.isfinite(returns).all().all()
        or (returns <= -1).any().any()
    ):
        raise ValueError("need unique ordered dates and finite returns greater than -1")
    if (
        not targets.columns.equals(returns.columns)
        or not targets.index.isin(returns.index).all()
    ):
        raise ValueError(
            "targets must identify return dates and use the same asset columns"
        )
    if (
        targets.index.has_duplicates
        or not np.isfinite(targets).all().all()
        or (targets < 0).any().any()
        or (targets.sum(axis=1) > 1 + 1e-10).any()
    ):
        raise ValueError("expected finite long-only weights with total at most one")
    if not np.isfinite(cost_bps) or not 0 <= cost_bps < 5000:
        raise ValueError("invalid one-way cost")
    w = np.zeros(len(returns.columns))
    records = []
    for date, moves in zip(returns.index, returns.to_numpy()):
        target = targets.loc[date].to_numpy() if date in targets.index else w
        traded = np.abs(target - w).sum()
        fee = traded * cost_bps / 10000
        gross = target @ moves
        net = (1 - fee) * (1 + gross) - 1
        records.append((date, gross, net, traded))
        w = target * (1 + moves) / (1 + gross)
    return pd.DataFrame(records, columns=["Date", "Gross", "Net", "Traded"]).set_index(
        "Date"
    )
