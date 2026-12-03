"""Replay fixed end-of-day trading rules. There is no fitted model or future label."""

import numpy as np
import pandas as pd
import trade_replay as tr


def at_most_with_roundoff(value, cutoff, *, scale):
    """Inclusive comparison: allow arithmetic roundoff, not a price tick."""
    slack = 4 * np.finfo(float).eps * scale
    return value <= cutoff + slack


def signal(enter, **evidence):
    """Keep the indicator readings, including unavailable rolling windows."""
    values = pd.DataFrame(evidence).replace([np.inf, -np.inf], np.nan)
    ready = values.notna().all(axis=1) & enter.notna()
    take = ready & enter
    values["Rule state"] = np.select(
        [~ready, take], ["Unavailable", "Enter"], default="Cash"
    )
    values["Allocation"] = take.astype(float)
    return values


def crossover_evidence(rows):
    """Summarize the EMA ledger without dropping signals whose orders did not fill."""
    events = rows["Rule state"].eq("Enter")
    counts = {
        "Positive EMA spreads": rows["EMA spread"].gt(0).sum(),
        "Bullish crossovers": events.sum(),
        "Opening orders submitted": rows.Requested.gt(0).sum(),
        "Filled round trips": rows.Shares.gt(0).sum(),
    }
    tickets = rows.loc[
        events,
        [
            "Signal date",
            "Prior EMA spread",
            "EMA spread",
            "Trade date",
            "Requested",
            "Shares",
            "Net USD",
        ],
    ]
    return counts, tickets


def replay(frame, decide, *, expected_sessions=None):
    if expected_sessions is not None:
        tr.require_session_schedule(frame, expected_sessions)
    bars = tr.checked_bars(frame)
    signal_rows = decide(bars)  # only backward-looking operations in each rule
    if not signal_rows.index.equals(bars.index):
        raise ValueError("rule must retain every observed date, including warm-up")
    days = pd.DataFrame(
        {
            "Ticker": bars.Ticker,
            "Trade date": bars.index.to_series().shift(-1),
            "Signal close USD": bars.Close,
            "Open USD": bars.Open.shift(-1),
            "Close USD": bars.Close.shift(-1),
        }
    ).join(signal_rows)
    test = days.loc[days["Trade date"].between("2025-01-01", "2025-12-31")]
    if test.empty:
        raise ValueError("no observed trading sessions in the evaluation year")
    return tr.settle(test)
