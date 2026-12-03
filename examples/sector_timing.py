"""Keep forecasts and targets fixed while shifting their execution closes."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import quant_input as q
from ml_research import METHODS, dataset, experiment, export
from sector_replay import SECTORS, load_panel

DELAYS = (0, 1, 2)
FEES_BP = (5, 15)


def shifted_windows(clock, prices, delay):
    """Move both endpoints by the same number of observed sessions."""
    entry = prices.index.get_indexer(clock["Entry"])
    exit_ = prices.index.get_indexer(clock.index)
    if (
        (entry < 0).any()
        or (exit_ < 0).any()
        or (entry >= exit_).any()
        or not np.array_equal(entry[1:], exit_[:-1])
    ):
        raise ValueError("need contiguous holding windows on the price calendar")
    if (exit_ + delay >= len(prices)).any():
        raise ValueError("need all shifted exit marks; do not trim the paired sample")
    after_entry = prices.iloc[entry + delay].to_numpy()
    after_exit = prices.iloc[exit_ + delay].to_numpy()
    moves = pd.DataFrame(
        after_exit / after_entry - 1, index=clock.index, columns=prices.columns
    )
    dates = clock.rename(columns={"Entry": "Original entry"}).assign(
        **{
            "Executed entry": prices.index[entry + delay],
            "Executed exit": prices.index[exit_ + delay],
            "Holding sessions": exit_ - entry,
        }
    )
    return moves, dates


def compare(predictions, prices):
    """Price every method, including equal weight, on each common shifted clock."""

    def wide(field):
        return predictions.pivot(index="Exit", columns="Ticker", values=field)

    saved = wide("Return").sort_index()
    prices = prices.sort_index().reindex(columns=saved.columns)
    if (
        set(saved.columns) != set(SECTORS)
        or not np.isfinite(prices.to_numpy(dtype=float, na_value=np.nan)).all()
        or not prices.gt(0).all().all()
    ):
        raise ValueError("need a complete positive adjusted-close sector panel")
    clock = (
        predictions[["Signal date", "Entry", "Exit"]]
        .drop_duplicates()
        .set_index("Exit")
        .sort_index()
    )
    if (
        not clock.index.equals(saved.index)
        or not (clock["Signal date"] < clock["Entry"]).all()
    ):
        raise ValueError("need one ordered clock per weekly signal")
    targets = {name: wide(f"{name} weight").reindex_like(saved) for name in METHODS}

    rows, ledgers = [], []
    for delay in DELAYS:
        moves, dates = shifted_windows(clock, prices, delay)
        if delay == 0:
            pd.testing.assert_frame_equal(moves, saved, check_exact=True)
        for fee in FEES_BP:
            for name, target in targets.items():
                book = q.account(moves, target, cost_bps=fee, exact_funding=True)
                net = 100 * ((1 + book.Net).cumprod().iloc[-1] - 1)
                rows.append((delay, fee, name, len(book), net))
                ledgers.append(
                    dates.join(book)
                    .assign(**{"Extra sessions": delay, "Fee bp": fee, "Method": name})
                    .rename_axis("Original exit")
                    .reset_index()
                )
    summary = pd.DataFrame(
        rows, columns=["Extra sessions", "Fee bp", "Method", "Weeks", "Net return %"]
    )
    benchmark = summary.loc[summary.Method.eq("Equal weight")].set_index(
        ["Extra sessions", "Fee bp"]
    )["Net return %"]
    keys = pd.MultiIndex.from_frame(summary[["Extra sessions", "Fee bp"]])
    summary["Excess vs matched equal weight pp"] = (
        summary["Net return %"] - benchmark.reindex(keys).to_numpy()
    )
    return summary, pd.concat(ledgers, ignore_index=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("output/sector_timing"))
    args = parser.parse_args()
    panel, stamp = load_panel()
    predictions = experiment(dataset(panel))["predictions"]
    prices = panel.pivot(index="Date", columns="Ticker", values="Adj Close")
    summary, ledger = compare(predictions, prices)
    export({"summary": summary, "weekly_timing": ledger}, stamp, args.output)
    print(summary.to_string(index=False, float_format=lambda x: f"{x:.3f}"))
    print("Timing sensitivity on saved marks; not a policy for picking a delay.")


if __name__ == "__main__":
    main()
