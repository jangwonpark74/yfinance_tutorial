"""Compare two funds’ sector allocations

Where does QQQ have more or less sector exposure than SPY?

Read the sector-weight mapping separately for each fund.
Outer-align sector names, leaving an undisclosed sector missing instead of silently assigning zero.
Subtract SPY’s weight from QQQ’s and convert the difference to percentage points.

Find a sector with negative tilt. Does that imply QQQ holds a short position in that sector?

Weights are provider snapshots, not necessarily from exactly the same reporting date. This is a relative allocation, not return attribution.
"""

import pandas as pd
import yfinance as yf
import lab

CAPABILITY = ("funds_data.sector_weightings", "Sector tilts in percentage points", 2)


def fetch():
    weights = {
        s: pd.Series(yf.Ticker(s).funds_data.sector_weightings, dtype=float)
        for s in ("SPY", "QQQ")
    }
    return lab.check(pd.DataFrame(weights)).rename_axis("Sector").reset_index()


def explore(frame):
    rows = frame.assign(
        **{
            "SPY %": frame["SPY"] * 100,
            "QQQ %": frame["QQQ"] * 100,
            "Tilt pp": 100 * (frame["QQQ"] - frame["SPY"]),
        }
    )
    return rows.drop(columns=["QQQ", "SPY"]).sort_values("Tilt pp", ascending=False)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
