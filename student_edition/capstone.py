"""Reconcile a frozen signal against cash and daily entry on the same synthetic sessions."""

import runpy
import sys
from pathlib import Path

import numpy as np
import pandas as pd

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"
sys.path[:0] = [
    str(EXAMPLES.parent),
    str(EXAMPLES),
]  # direct ZIP execution and numbered scripts' sibling imports
from examples import trade_replay as tr  # noqa: E402
from examples.lab_ids import new_id  # noqa: E402
from examples.practice_data import SCENARIO, practice_frame  # noqa: E402
from examples.quant_input import paired_interval  # noqa: E402


def audit():
    example = runpy.run_path(str(EXAMPLES / "162_mean_reversion_zscore.py"))
    ledger = example["explore"](practice_frame(new_id(136))).set_index("Signal date")
    rows = []
    for fee in (5, 15):
        benchmark = tr.account(ledger, np.ones(len(ledger)), fee)
        benchmark_returns = benchmark["Net USD"] / benchmark["Equity USD"].shift(
            fill_value=tr.START_USD
        )
        for name, allocation in [
            ("Dip rule", ledger.Allocation),
            ("Daily entry", np.ones(len(ledger))),
            ("Cash", np.zeros(len(ledger))),
        ]:
            book = tr.account(ledger, allocation, fee)
            equity = book["Equity USD"]
            daily = book["Net USD"] / equity.shift(fill_value=tr.START_USD)
            active_bp = 10_000 * (daily - benchmark_returns)
            lower, upper = paired_interval(active_bp)
            rows.append(
                {
                    "Policy": name,
                    "Fee bp/side": fee,
                    "Sessions": len(book),
                    "Fills": int(book.Shares.gt(0).sum()),
                    "Gross USD": book["Gross USD"].sum(),
                    "Fees USD": book["Costs USD"].sum(),
                    "Ending USD": equity.iloc[-1],
                    "Net return %": 100 * (equity.iloc[-1] / tr.START_USD - 1),
                    "Worst drawdown %": 100
                    * (equity / equity.cummax().clip(lower=tr.START_USD) - 1).min(),
                    "Paired mean bp": active_bp.mean(),
                    "Lower bp": lower,
                    "Upper bp": upper,
                }
            )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    print(f"Original synthetic teaching data | {SCENARIO} | $10,000 per account")
    print(audit().to_string(index=False, float_format=lambda n: f"{n:.3f}"))
