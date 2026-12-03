"""Replay a hypothetical order cap; carry the shares that actually fill."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import quant_input as q
from ml_research import METHODS, dataset, experiment, export
from sector_replay import load_panel
from sector_trade_size import SCREEN_PCT, median_dollar_volume, trade_legs

START_NAV = 100_000_000


def replay(returns, weights, *, nav, fee_bp, cap_usd=None):
    """Sell first, fund capped buys pro rata, cancel the rest and mark positions."""
    if not np.isfinite(nav) or nav <= 0:
        raise ValueError("need a positive finite starting NAV")
    # Reuse the ordinary book's date, weights, costs and return validation.
    q.account(returns, weights, cost_bps=fee_bp)
    if not weights.index.equals(returns.index):
        raise ValueError("need a stated target for each rebalance date")
    if cap_usd is None:
        cap = np.full(returns.shape, np.inf)
    else:
        if not cap_usd.index.equals(returns.index) or not cap_usd.columns.equals(
            returns.columns
        ):
            raise ValueError("order caps must align with the outcome dates and assets")
        cap = cap_usd.to_numpy(dtype=float)
        if not np.isfinite(cap).all() or (cap < 0).any():
            raise ValueError("order caps must be finite and nonnegative")

    fee = fee_bp / 10_000
    cash = float(nav)
    risky = np.zeros(len(returns.columns))
    snapshots = []
    for target, change, limit in zip(
        weights.to_numpy(), returns.to_numpy(), cap, strict=True
    ):
        before = risky.sum() + cash
        desired, _ = q._funded_trade(risky / before, target, fee)
        desired *= before
        sold = np.minimum(np.maximum(-desired, 0), limit)
        wanted = np.minimum(np.maximum(desired, 0), limit)
        spendable = (cash + (1 - fee) * sold.sum()) / (1 + fee)
        funding = min(1.0, spendable / wanted.sum()) if wanted.sum() > 0 else 1.0
        bought = wanted * funding
        fees = fee * (sold + bought).sum()
        cash += sold.sum() - bought.sum() - fees
        if cash < -1e-12 * before:
            raise ArithmeticError("modeled buys exceeded available cash")
        cash = max(0.0, cash)
        risky = risky + (bought - sold)
        canceled = np.abs(desired - (bought - sold)).sum()
        risky *= 1 + change
        ending = cash + risky.sum()
        snapshots.append(
            (
                before,
                sold.sum(),
                bought.sum(),
                fees,
                cash,
                100 * cash / (before - fees),
                100 * funding if wanted.sum() > 0 else np.nan,
                canceled,
                canceled > 1e-12 * before,
                ending,
            )
        )
    return pd.DataFrame(
        snapshots,
        index=returns.index,
        columns=[
            "Opening NAV USD",
            "Sold USD",
            "Bought USD",
            "Fees USD",
            "Post-fill cash USD",
            "Post-fill cash %",
            "Capped buys funded %",
            "Canceled notional USD",
            "Constrained",
            "Ending NAV USD",
        ],
    )


def experiment_at_cap(predictions, dollar_volume):
    planned = trade_legs(predictions, dollar_volume)
    clocks = planned[["Exit", "Entry", "Signal date"]].drop_duplicates()
    clocks = clocks.sort_values("Exit").set_index("Exit")
    if clocks["Entry"].iloc[1:].tolist() != clocks.index[:-1].tolist():
        raise ValueError("need contiguous holdings intervals to carry funded positions")
    proxies = planned[planned.Method.eq(METHODS[0])].pivot(
        index="Exit", columns="Ticker", values="Prior median daily dollar volume USD"
    )
    caps = proxies * (SCREEN_PCT / 100)
    moves = predictions.pivot(index="Exit", columns="Ticker", values="Return")
    rows, ledgers = [], []
    for fee in (5, 15):
        for label, limit in (("Uncapped", None), ("5% daily proxy", caps)):
            for method in METHODS:
                weights = predictions.pivot(
                    index="Exit", columns="Ticker", values=f"{method} weight"
                )
                path = replay(moves, weights, nav=START_NAV, fee_bp=fee, cap_usd=limit)
                ledgers.append(
                    path.join(clocks)
                    .assign(
                        Method=method,
                        Scenario=label,
                        **{"Fee bp per traded dollar": fee},
                    )
                    .reset_index()
                )
                rows.append(
                    {
                        "Method": method,
                        "Scenario": label,
                        "Fee bp per traded dollar": fee,
                        "Net return %": 100
                        * (path["Ending NAV USD"].iloc[-1] / START_NAV - 1),
                        "Constrained rebalances": path.Constrained.sum(),
                        "Peak post-fill cash %": path["Post-fill cash %"].max(),
                    }
                )
    return pd.DataFrame(rows), pd.concat(ledgers, ignore_index=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output", type=Path, default=Path("output/sector_partial_fills")
    )
    args = parser.parse_args()
    panel, stamp = load_panel()
    predictions = experiment(dataset(panel))["predictions"]
    summary, ledger = experiment_at_cap(predictions, median_dollar_volume(panel))
    export({"summary": summary, "weekly_fills": ledger}, stamp, args.output)
    print(summary.to_string(index=False, float_format=lambda x: f"{x:.3f}"))
    print("Hypothetical fill policy only; the daily proxy does not establish capacity.")


if __name__ == "__main__":
    main()
