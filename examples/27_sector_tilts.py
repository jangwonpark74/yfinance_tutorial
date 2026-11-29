"""Compare two funds’ sector allocations

Where does QQQ have more or less sector exposure than SPY?

Read the sector-weight mapping separately for each fund.
Outer-align sector names, leaving an undisclosed sector missing instead of silently assigning zero.
Subtract SPY’s weight from QQQ’s and convert the difference to percentage points.

Find a sector with negative tilt. Does that imply QQQ holds a short position in that sector? Then run --allocation-case. Can the same positive tilt help in one market and hurt in another?

Two funds can report their weights on different dates. A difference in sector weights compares allocations; it does not tell you how much that sector contributed to either fund’s return.

Theory
------
A sector tilt subtracts benchmark weight from fund weight. A hypothetical 30% allocation
against 20% is +10 percentage points, not “10% more” (it is 50% larger relative to the
benchmark weight). The subtraction answers how many cents per invested dollar are
reallocated. It does not attribute performance: that also depends on sector returns and which
securities each fund held inside the sector.

The fictional attribution case starts with 30% technology in the fund versus
20% in the benchmark. The rest is invested in a second sector. Both portfolios
earn the same return within each sector, so the only difference is allocation.
If technology earns 10% and the other sector earns 0%, the benchmark earns 2%
and the fund 3%; if technology earns −10%, those returns are −2% and −3%.
The same +10 pp technology tilt therefore adds or subtracts 1 pp of total active
return. To break it down by sector, multiply each beginning weight difference
by that sector's return minus the benchmark's total return. The two sector
allocation effects sum to the fund return minus benchmark return. Current
yfinance weights are not beginning weights for a past attribution window.
"""

import sys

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


def allocation_case():
    """One period, fixed beginning weights and no within-sector selection."""
    fund_weights = pd.Series({"Technology": 0.30, "Other": 0.70})
    benchmark_weights = pd.Series({"Technology": 0.20, "Other": 0.80})
    rows = []
    for name, tech_return in (("Tech leads", 0.10), ("Tech lags", -0.10)):
        returns = pd.Series({"Technology": tech_return, "Other": 0.0})
        fund, benchmark = fund_weights @ returns, benchmark_weights @ returns
        tilts = fund_weights - benchmark_weights
        effects = tilts * (returns - benchmark)
        rows.append({
            "Case": name, "Tech tilt pp": 100 * tilts["Technology"],
            "Fund %": 100 * fund, "Benchmark %": 100 * benchmark,
            "Tech allocation pp": 100 * effects["Technology"],
            "Other allocation pp": 100 * effects["Other"],
            "Total allocation pp": 100 * effects.sum(),
            "Active return pp": 100 * (fund - benchmark),
        })
    return pd.DataFrame(rows)


if __name__ == "__main__":
    if sys.argv[1:] == ["--allocation-case"]:
        print(allocation_case().to_string(index=False, float_format="{:.2f}".format))
    else:
        lab.run(__file__, fetch, explore)
