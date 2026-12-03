"""One loss convention, portfolio and forecast calendar for the risk-desk labs."""

from decimal import Decimal

import numpy as np
import pandas as pd
import quant_input as q
from lab import require_session_schedule

WEIGHTS = pd.Series({"SPY": 0.60, "TLT": 0.40})
ALPHA = 0.05  # tail probability, not confidence level
WINDOW, SEED, DECAY = 125, 20, 0.94


def asset_losses(frame, *, expected_sessions=None):
    """Percent of each sleeve; verify the full input calendar if supplied."""
    if expected_sessions is not None:
        require_session_schedule(frame, expected_sessions)
    return -100 * q.returns(frame)[WEIGHTS.index]


def evaluation_dates(dates):
    positions = np.flatnonzero((dates >= "2024-01-01") & (dates < "2025-01-01"))
    if not len(positions) or positions[0] < SEED + WINDOW:
        raise ValueError(
            "need 2024 outcomes and enough earlier history for the seed and scenario window"
        )
    return positions


def empirical_tail(losses, alpha=ALPHA):
    """Tail cutoff, ES and normalized scenario weights, including fractional ties."""
    x = np.asarray(losses, dtype=float)
    if x.ndim != 1 or not x.size or not np.isfinite(x).all() or not 0 < alpha < 1:
        raise ValueError(
            "need finite loss scenarios and a tail probability between zero and one"
        )
    # Honor the quoted decimal level: 7% of 100 is exactly 7, not 7.000000000000001.
    mass = float(Decimal(str(alpha)) * len(x))
    cutoff = np.sort(x)[-int(np.ceil(mass))]  # last loss admitted, ranked worst first
    worse, tied = x > cutoff, x == cutoff
    weights = (worse + tied * ((mass - worse.sum()) / tied.sum())) / mass
    es = cutoff + weights @ np.maximum(x - cutoff, 0.0)
    return cutoff, es, weights


def prior_sigma(losses):
    """sigma[i] is available BEFORE loss[i]; the first SEED losses initialize it."""
    x = np.asarray(losses, dtype=float)
    if x.ndim != 1 or len(x) <= SEED or not np.isfinite(x).all():
        raise ValueError(
            "need finite losses and enough history to initialize volatility"
        )
    variance = np.mean(x[:SEED] ** 2)  # zero-mean daily loss model; no annualization
    sigma = np.full(len(x), np.nan)
    for i in range(SEED, len(x)):
        if not np.isfinite(variance) or variance <= 0:
            raise ValueError(
                "cannot standardize shocks with zero or nonfinite prior volatility"
            )
        sigma[i] = np.sqrt(variance)
        variance = DECAY * variance + (1 - DECAY) * x[i] ** 2
    return sigma


def scale_scenarios(losses, prior_vol, forecast_vol):
    """Standardize each historical shock, then apply the common target scale."""
    return (losses / prior_vol) * forecast_vol


def forecasts(frame, *, expected_sessions=None):
    """Walk forward over common observed closes, with an optional calendar check."""
    portfolio = asset_losses(frame, expected_sessions=expected_sessions) @ WEIGHTS
    dates, losses = portfolio.index, portfolio.to_numpy()
    positions = evaluation_dates(dates)
    sigma = prior_sigma(losses)
    rows = []
    for i in positions:
        past = slice(i - WINDOW, i)  # excludes the outcome being scored
        raw_var, raw_es, _ = empirical_tail(losses[past])
        scenarios = scale_scenarios(losses[past], sigma[past], sigma[i])
        filtered_var, filtered_es, _ = empirical_tail(scenarios)
        rows.append(
            {
                "As of": dates[i - 1],
                "Outcome date": dates[i],
                "Window start": dates[i - WINDOW],
                "Scenarios": WINDOW,
                "Forecast vol %": sigma[i],
                "Raw VaR %": raw_var,
                "Raw ES %": raw_es,
                "Filtered VaR %": filtered_var,
                "Filtered ES %": filtered_es,
                "Loss %": losses[i],
            }
        )
    return pd.DataFrame(rows)
