"""Shared quant price, accounting and resampling conventions. No network on import."""

import lab
import numpy as np
import pandas as pd
import yfinance as yf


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
    p = lab.daily_panel(frame)
    if not p.columns.is_unique:
        raise ValueError("need unique asset columns")
    numeric = p.mask(p.map(pd.api.types.is_bool))
    p = numeric.apply(pd.to_numeric, errors="coerce").astype(float)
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


def paired_interval(values, block=5):
    """Circular block-bootstrap percentile interval for a mean of paired differences."""
    x = np.asarray(values, dtype=float)
    if x.ndim != 1 or block < 1 or len(x) < 2 * block or not np.isfinite(x).all():
        raise ValueError(
            "need finite paired observations and at least two complete blocks"
        )
    rng = np.random.default_rng(913)
    starts = rng.integers(len(x), size=(2000, (len(x) + block - 1) // block))
    indices = (starts[:, :, None] + np.arange(block)) % len(x)
    means = x[indices.reshape(2000, -1)[:, : len(x)]].mean(axis=1)
    return np.quantile(means, [0.025, 0.975])


def _funded_trade(held, target, fee_rate):
    """Return modeled trades and equity remaining after proportional fees."""
    if fee_rate == 0 or np.array_equal(held, target):
        return target - held, 1.0
    # Post-fee equity plus fees must equal opening equity, normalized to one.
    low, high = 0.0, 1.0
    for _ in range(54):
        remaining = (low + high) / 2
        change = remaining * target - held
        if remaining + fee_rate * np.abs(change).sum() > 1.0:
            high = remaining
        else:
            low = remaining
    remaining = (low + high) / 2
    return remaining * target - held, remaining


def account(returns, targets, cost_bps=0.0, *, trade_legs=False, exact_funding=False):
    """Apply a sparse, pre-decided opening allocation to close-to-close returns.

    Start in cash. Targets are post-fee weights; missing target dates mean hold,
    not rebalance. A missing return or a missing weight inside a supplied target
    row is invalid. Fees model bps per dollar of absolute risky notional change
    against pre-fee wealth (a proportional turnover approximation). With
    exact_funding, solve for trades that fund fees and reach post-fee weights
    simultaneously. Cash earns 0.
    Optionally expose the positive buy and sell legs on the same wealth base.
    """
    if (
        returns.empty
        or not returns.index.is_unique
        or returns.index.hasnans
        or not returns.index.is_monotonic_increasing
        or not returns.columns.is_unique
        or not np.isfinite(returns).fillna(False).all().all()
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
        or not np.isfinite(targets).fillna(False).all().all()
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
        if exact_funding:
            change, remaining = _funded_trade(w, target, cost_bps / 10000)
            traded = np.abs(change).sum()
        else:
            change = target - w
            traded = np.abs(change).sum()
            remaining = 1 - traded * cost_bps / 10000
        gross = target @ moves
        net = remaining * (1 + gross) - 1
        record = (date, gross, net, traded)
        if trade_legs:
            record += (change.clip(min=0).sum(), (-change).clip(min=0).sum())
        records.append(record)
        w = target * (1 + moves) / (1 + gross)
    columns = ["Date", "Gross", "Net", "Traded"]
    if trade_legs:
        columns += ["Bought", "Sold"]
    return pd.DataFrame(records, columns=columns).set_index("Date")
