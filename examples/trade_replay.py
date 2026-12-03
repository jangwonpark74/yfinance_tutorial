"""Dated US equity/ETF bars and a cash-only, next-session historical execution model."""

from fractions import Fraction
from math import floor

import lab
import numpy as np
import pandas as pd
import yfinance as yf
from lab import require_session_schedule
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

FIELDS = ["Open", "High", "Low", "Close", "Adj Close", "Volume"]
X = ["Day bp", "Week bp", "Gap bp", "Range bp", "Vol bp", "Relative volume"]
Y = "Next session bp"
FEE_BP = 5.0
START_USD = 10_000.0


def fee_hurdle(fee_bp):
    """Strict gross return threshold in bp for symmetric fees on both notionals."""
    if not 0 <= fee_bp < 10_000:
        raise ValueError("fee must be finite and between zero and 10000 bp, exclusive")
    fee = fee_bp / 10_000
    return 10_000 * ((1 + fee) / (1 - fee) - 1)


HURDLE = fee_hurdle(FEE_BP)


def bars(symbol):
    raw = yf.download(
        symbol,
        start="2022-01-01",
        end="2026-01-01",
        auto_adjust=False,
        group_by="column",
        multi_level_index=True,
        progress=False,
        threads=False,
    )
    data = lab.check(raw).xs(symbol, axis=1, level="Ticker")[FIELDS]
    return lab.dated(data).assign(Ticker=symbol)


def complete_positive(values):
    """Do not let nullable pandas boolean reductions skip a missing price."""
    finite_positive = (np.isfinite(values) & values.gt(0)).fillna(False)
    return finite_positive.all().all()


def checked_bars(frame):
    if frame.Ticker.nunique(dropna=False) != 1 or frame.Ticker.isna().any():
        raise ValueError("expected one identified ticker")
    p = lab.daily_panel(frame)
    if not complete_positive(p[FIELDS]):
        raise ValueError("need unique dates and complete positive market bars")
    if (
        (p.Low > p[["Open", "Close"]].min(axis=1))
        | (p.High < p[["Open", "Close"]].max(axis=1))
    ).any():
        raise ValueError("invalid OHLC range")
    return p


def panel(frame):
    p = checked_bars(frame)
    day = p["Adj Close"].pct_change(fill_method=None) * 10000
    rows = pd.DataFrame(
        {
            "Day bp": day,
            "Week bp": p["Adj Close"].pct_change(5, fill_method=None) * 10000,
            "Gap bp": (p.Open / p.Close.shift() - 1) * 10000,
            "Range bp": (p.High - p.Low) / p.Close * 10000,
            "Vol bp": day.rolling(20).std(),
            "Relative volume": p.Volume / p.Volume.rolling(20).median(),
            "Ticker": p.Ticker,
            "Signal close USD": p.Close,
            "Trade date": p.index.to_series().shift(-1),
            "Open USD": p.Open.shift(-1),
            "Close USD": p.Close.shift(-1),
            Y: ((p.Close / p.Open - 1) * 10000).shift(-1),
        }
    )
    return rows.dropna()


def inner_split(train):
    """Last quarter of prior history calibrates; labels touching its start are purged."""
    calibration = train.iloc[3 * len(train) // 4 :]
    return train.loc[train["Trade date"] < calibration.index[0]], calibration


def fee_clear_labels(returns_bp):
    """Label realized gross returns, treating machine-roundoff ties as non-clearing."""
    outcomes = returns_bp.to_numpy(dtype=float, na_value=np.nan)
    if not np.isfinite(outcomes).all():
        raise ValueError("fee labels need finite training returns")
    # Both the price-derived outcome and the fee hurdle subtract 1 from
    # a gross return ratio. Compare at that scale, not at the scale of bp.
    roundoff_bp = 4 * np.spacing(1 + HURDLE / 10_000) * 10_000
    return outcomes > HURDLE + roundoff_bp


def classifier(train, features):
    clears_fees = fee_clear_labels(train[Y])
    count = int(clears_fees.sum())
    if count == 0 or count == len(clears_fees):
        raise ValueError(
            f"logistic fit needs both fee-clearing and non-clearing training outcomes "
            f"({count} clear fees, {len(clears_fees) - count} do not)"
        )
    model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=500))
    model.fit(train[X], clears_fees)
    return model.predict_proba(features)[:, 1]


def signals(rows, decide, refit=None):
    test = rows.loc[rows["Trade date"].between("2025-01-01", "2025-12-31")].copy()
    if test.empty:
        raise ValueError("no evaluation sessions")
    blocks = []
    step = len(test) if refit is None else refit
    for start in range(0, len(test), step):
        block = test.iloc[start : start + step].copy()
        train = rows.loc[rows["Trade date"] < block.index[0]]
        if len(train) < 252:
            raise ValueError("need at least 252 earlier labeled sessions")
        score, fraction = decide(train, block[X])  # never pass test prices or outcomes
        block["Score"] = np.asarray(score, dtype=float)
        block["Allocation"] = np.asarray(fraction, dtype=float)
        if (
            not np.isfinite(block[["Score", "Allocation"]]).all().all()
            or not block.Allocation.between(0, 1).all()
        ):
            raise ValueError("expected finite scores and long-only allocations")
        block["Last fit outcome"] = train["Trade date"].iloc[-1]
        blocks.append(block)
    return pd.concat(blocks)


def account(days, fractions, fee_bp=FEE_BP, *, comparison_fee_bp=None):
    """Replay opening limits; an optional fee comparison uses the same starting cash."""
    prices = days[["Signal close USD", "Open USD", "Close USD"]]
    if not complete_positive(prices):
        raise ValueError("need finite positive signal and execution prices")
    if isinstance(fractions, pd.Series) and not fractions.index.equals(days.index):
        raise ValueError("allocation dates must match the execution rows in order")
    fractions = np.asarray(fractions, dtype=float)
    if (
        fractions.shape != (len(days),)
        or not np.isfinite(fractions).all()
        or ((fractions < 0) | (fractions > 1)).any()
    ):
        raise ValueError("need one finite allocation between zero and one per session")
    if not np.isfinite(fee_bp) or not 0 <= fee_bp < 10_000:
        raise ValueError("fee must be finite and between zero and 10000 bp, exclusive")
    fee = Fraction(str(fee_bp)) / 10_000
    comparison_fee = None
    if comparison_fee_bp is not None:
        if not np.isfinite(comparison_fee_bp) or not 0 <= comparison_fee_bp < 10_000:
            raise ValueError(
                "comparison fee must be finite and between zero and 10000 bp, exclusive"
            )
        comparison_fee = Fraction(str(comparison_fee_bp)) / 10_000

    def whole_shares(cash, weight, limit, fee):
        # Compare exact fee-inclusive costs before flooring, not within a tolerance.
        return (cash * weight) // (limit * (1 + fee))

    cash = Fraction(START_USD)
    records = []
    for prev, opening, close, weight in zip(
        days["Signal close USD"],
        days["Open USD"],
        days["Close USD"],
        fractions,
        strict=True,
    ):
        limit = floor(prev * 1.02 * 100 + 1e-8) / 100
        if limit <= 0:
            raise ValueError(
                "signal price is too small for a positive cent-rounded limit"
            )
        limit_amount, opening_amount, close_amount, allocation = (
            Fraction(str(value)) for value in (limit, opening, close, weight)
        )
        fills_at_open = opening_amount <= limit_amount
        requested = whole_shares(cash, allocation, limit_amount, fee)
        shares = requested if fills_at_open else 0
        comparison = ()
        if comparison_fee is not None:
            comparison = (
                (
                    whole_shares(cash, allocation, limit_amount, comparison_fee)
                    if fills_at_open
                    else 0
                ),
            )
        gross = shares * (close_amount - opening_amount)
        costs = shares * (opening_amount + close_amount) * fee
        net = gross - costs
        cash += net
        records.append(
            (
                limit,
                requested,
                shares,
                float(gross),
                float(costs),
                float(net),
                float(cash),
                *comparison,
            )
        )
    columns = [
        "Limit USD",
        "Requested",
        "Shares",
        "Gross USD",
        "Costs USD",
        "Net USD",
        "Equity USD",
    ]
    if comparison_fee is not None:
        columns.append("Comparison fee shares")
    return pd.DataFrame(records, columns=columns, index=days.index)


def replay(
    frame, decide, score_name, *, refit=None, stress=False, expected_sessions=None
):
    if expected_sessions is not None:
        require_session_schedule(frame, expected_sessions)
    days = signals(panel(frame), decide, refit)
    result = days[
        [
            "Ticker",
            "Trade date",
            "Last fit outcome",
            "Signal close USD",
            "Open USD",
            "Close USD",
            "Score",
            "Allocation",
        ]
    ].rename(columns={"Score": score_name})
    return settle(result, stress=stress)


def settle(result, *, stress=False):
    """Apply the same execution rules to each decision and the daily-entry benchmark."""
    book = account(result, result.Allocation)
    baseline = account(result, np.ones(len(result)))
    result = result.join(book).assign(
        **{"Benchmark USD": baseline["Equity USD"], "Fee bp/side": FEE_BP}
    )
    if stress:
        result["Stress equity USD"] = account(result, result.Allocation, fee_bp=15)[
            "Equity USD"
        ]
    return result.rename_axis("Signal date").reset_index()


def account_summary(r):
    """Absolute return, benchmark-relative result and risk for one funded account."""
    peak = r["Equity USD"].cummax().clip(lower=START_USD)
    ending, benchmark = r["Equity USD"].iloc[-1], r["Benchmark USD"].iloc[-1]
    filled = r.Shares.gt(0)
    return {
        "Ticker": r.Ticker.iloc[0],
        "From": r["Trade date"].iloc[0],
        "Through": r["Trade date"].iloc[-1],
        "Sessions": len(r),
        "Filled round trips": int(filled.sum()),
        "Sessions invested %": 100 * filled.mean(),
        "Starting USD": START_USD,
        "Gross USD": r["Gross USD"].sum(),
        "Costs USD": r["Costs USD"].sum(),
        "Net USD": r["Net USD"].sum(),
        "Ending USD": ending,
        "Net return %": 100 * (ending / START_USD - 1),
        "Worst drawdown %": 100 * (r["Equity USD"] / peak - 1).min(),
        "Benchmark ending USD": benchmark,
        "Excess vs daily entry pp": 100 * (ending - benchmark) / START_USD,
    }
