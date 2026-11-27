"""Reconcile a frozen signal against cash and daily entry on the same synthetic sessions."""
from pathlib import Path
import runpy
import sys

import numpy as np
import pandas as pd

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"
sys.path.insert(0, str(EXAMPLES))
import trade_replay as tr
from practice_data import practice_frame, SCENARIO


def paired_interval(active_bp, block=5):
    """Circular moving-block percentile interval for the paired mean, in bp/session."""
    values = np.asarray(active_bp, dtype=float)
    if block < 1 or len(values) < 2 * block or not np.isfinite(values).all():
        raise ValueError("need finite paired observations and at least two complete blocks")
    rng = np.random.default_rng(913)
    starts = rng.integers(len(values), size=(2000, (len(values) + block - 1) // block))
    indices = (starts[:, :, None] + np.arange(block)) % len(values)
    means = values[indices.reshape(2000, -1)[:, :len(values)]].mean(axis=1)
    return np.quantile(means, [0.025, 0.975])


def audit():
    example = runpy.run_path(str(EXAMPLES / "136_mean_reversion_zscore.py"))
    ledger = example["explore"](practice_frame(136)).set_index("Signal date")
    rows = []
    for fee in (5, 15):
        benchmark = tr.account(ledger, np.ones(len(ledger)), fee)
        benchmark_returns = benchmark["Net USD"] / benchmark["Equity USD"].shift(fill_value=tr.START_USD)
        for name, allocation in [("Dip rule", ledger.Allocation), ("Daily entry", np.ones(len(ledger))), ("Cash", np.zeros(len(ledger)))]:
            book = tr.account(ledger, allocation, fee)
            equity = book["Equity USD"]
            daily = book["Net USD"] / equity.shift(fill_value=tr.START_USD)
            active_bp = 10_000 * (daily - benchmark_returns)
            lower, upper = paired_interval(active_bp)
            rows.append({
                "Policy": name, "Fee bp/side": fee, "Sessions": len(book), "Fills": int(book.Shares.gt(0).sum()),
                "Gross USD": book["Gross USD"].sum(), "Fees USD": book["Costs USD"].sum(),
                "Ending USD": equity.iloc[-1], "Net return %": 100 * (equity.iloc[-1] / tr.START_USD - 1),
                "Worst drawdown %": 100 * (equity / equity.cummax().clip(lower=tr.START_USD) - 1).min(),
                "Paired mean bp": active_bp.mean(), "Lower bp": lower, "Upper bp": upper,
            })
    return pd.DataFrame(rows)


if __name__ == "__main__":
    print(f"Original synthetic teaching data | {SCENARIO} | $10,000 per account")
    print(audit().to_string(index=False, float_format=lambda n: f"{n:.3f}"))
