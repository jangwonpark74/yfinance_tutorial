"""Compare modeled sector rebalance legs with decision-time dollar-volume proxies."""

import argparse
from pathlib import Path

import lab
import numpy as np
import pandas as pd
import quant_input as q
from ml_research import METHODS, dataset, experiment, export
from sector_replay import SECTORS, load_panel

SCENARIO_NAV = (10_000_000, 50_000_000, 100_000_000)
SCREEN_PCT = 5.0
FEE_BP = 5


def median_dollar_volume(panel):
    """Raw Close times share volume, trailing 20 reported bars per sector."""
    dollars = panel["Close"] * panel["Volume"]
    return (
        panel.assign(Dollars=dollars)
        .pivot(index="Date", columns="Ticker", values="Dollars")
        .sort_index()
        .rolling(20, min_periods=20)
        .median()
    )


def order_fractions(returns, weights):
    """Signed trade legs as fractions of pre-fee NAV, from the shared ledger."""
    book = q.account(
        returns, weights, cost_bps=FEE_BP, trade_legs=True, exact_funding=True
    )
    equity_after_fee = (1 + book.Net) / (1 + book.Gross)
    held = weights.mul(1 + returns).div(1 + book.Gross, axis=0).shift(fill_value=0.0)
    signed = weights.mul(equity_after_fee, axis=0) - held
    opening = (1 + book.Net).cumprod().shift(fill_value=1.0)
    return signed, opening


def trade_legs(predictions, dollar_volume):
    """Calculate dimensionless trades; the decision-date proxy uses no later bars."""

    def wide(column):
        return predictions.pivot(
            index="Exit", columns="Ticker", values=column
        ).sort_index()

    moves = wide("Return")
    clock = (
        predictions[["Exit", "Signal date", "Entry"]]
        .drop_duplicates()
        .set_index("Exit")
    ).sort_index()
    if (
        set(moves.columns) != set(SECTORS)
        or not clock.index.equals(moves.index)
        or not all(
            lab.valid_session_dates(dates).all()
            for dates in (clock.index.to_series(), clock["Signal date"], clock["Entry"])
        )
        or not (
            clock["Signal date"].lt(clock["Entry"])
            & clock["Entry"].lt(clock.index.to_series())
        ).all()
    ):
        raise ValueError(
            "need one ordered signal, entry and exit for each sector window"
        )
    proxies = dollar_volume.reindex(
        index=clock["Signal date"], columns=moves.columns
    ).set_axis(moves.index)
    if not (np.isfinite(proxies) & proxies.gt(0)).fillna(False).all().all():
        raise ValueError(
            "need a positive prior dollar-volume proxy for every order leg"
        )

    rows = []
    for method in METHODS:
        fractions, opening = order_fractions(moves, wide(f"{method} weight"))
        notional = (
            fractions.mul(opening, axis=0).stack().rename("Notional per initial USD")
        )
        proxy = proxies.stack().rename("Prior median daily dollar volume USD")
        rows.append(
            pd.concat([notional, proxy], axis=1)
            .reset_index()
            .join(clock, on="Exit")
            .assign(Method=method)
        )
    return pd.concat(rows, ignore_index=True)


def audit_size(legs, nav):
    """Scale the cash-balanced path without claiming that these fills were feasible."""
    if not np.isfinite(nav) or nav <= 0:
        raise ValueError("need a positive finite starting NAV")
    return legs.assign(
        **{
            "Starting NAV USD": nav,
            "Signed order USD": nav * legs["Notional per initial USD"],
            "Size vs daily proxy %": (
                100
                * nav
                * legs["Notional per initial USD"].abs()
                / legs["Prior median daily dollar volume USD"]
            ),
        }
    )


def summarize(legs):
    rows = []
    for nav in SCENARIO_NAV:
        for method, group in audit_size(legs, nav).groupby("Method", sort=False):
            ratios = group["Size vs daily proxy %"]
            maximum = group.loc[ratios.idxmax()]
            peak_by_exit = group.groupby("Exit")["Size vs daily proxy %"].max()
            rows.append(
                {
                    "Starting NAV USD": nav,
                    "Method": method,
                    "Rebalances": len(peak_by_exit),
                    "Rebalances above 5% proxy": int(peak_by_exit.gt(SCREEN_PCT).sum()),
                    "Largest leg % of proxy": maximum["Size vs daily proxy %"],
                    "Largest leg ticker": maximum["Ticker"],
                    "Largest leg signal": maximum["Signal date"],
                    "Largest leg entry": maximum["Entry"],
                    "Largest signed leg USD": maximum["Signed order USD"],
                    "Prior median daily dollar volume USD": maximum[
                        "Prior median daily dollar volume USD"
                    ],
                }
            )
    return pd.DataFrame(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("output/sector_trade_size"))
    args = parser.parse_args()
    panel, stamp = load_panel()
    predictions = experiment(dataset(panel))["predictions"]
    legs = trade_legs(predictions, median_dollar_volume(panel))
    summary = summarize(legs)
    export(
        {"summary": summary, "legs_100m": audit_size(legs, SCENARIO_NAV[-1])},
        stamp,
        args.output,
    )
    print(summary.to_string(index=False, float_format=lambda x: f"{x:,.2f}"))
    print("Scenario only: daily dollar volume is not auction depth or capacity.")


if __name__ == "__main__":
    main()
