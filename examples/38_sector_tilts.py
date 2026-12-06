"""Compare two funds’ sector allocations

Where does QQQ have more or less sector exposure than SPY?

Read the sector-weight mapping separately for each fund.
Outer-align sector names and leave missing or unusable weights blank. Keep any valid weight reported by the other fund.
Subtract SPY’s weight from QQQ’s and convert the difference to percentage points.

Find a sector with negative tilt. Does that imply QQQ holds a short position in that sector? Then run --allocation-case. Can the same positive tilt help in one market and hurt in another? Run --reporting-case to compare contribution, attribution and compounded active return.

Two funds can report their weights on different dates. A difference in sector weights compares allocations; it does not tell you how much that sector contributed to either fund’s return.

Theory
------
If you put a dollar into the fund rather than the benchmark, where does that dollar go differently?
A 30% technology weight versus 20% puts ten extra cents into technology. The tilt is +10 percentage
points, even though the fund's technology position is 50% larger relative to the benchmark's. A tilt
describes a bet, not its payoff. For that you need to know how the sector and the particular
holdings performed.

A reported 0% is a real input, but a blank or a malformed weight is not zero. If either side is
unusable, show the other side if known and leave the tilt blank. These long-only allocation weights
are fractions from zero through one. A negative tilt can be valid; a negative allocation weight or a
reported fraction above one is outside this comparison. Do not guess whether an out-of-range value
was supplied in percentage units.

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

The two-month reporting case resets beginning weights at no cost: 60% tech in
the fund, 50% in the benchmark, and the rest in another sector. In month two,
technology rises 1%, contributing +0.60 pp to the fund's absolute return.
But the benchmark earns 6%, so overweighting technology detracts −0.50 pp
from relative performance for that sector. The arithmetic sector effects are
computed within each month only.

Starting with $100 each and no flows, compound the fund's +16% and +5% and
the benchmark's +15% and +6% separately. The ending values are $121.80 and
$121.90. Monthly active returns sum to zero, but the cumulative return gap
is −0.10 pp, and relative wealth is about −0.0820%. The latter divides
ending fund wealth by ending benchmark wealth, then subtracts one. Neither
number is obtained by summing monthly sector effects; linking those effects
is a separate method. CFA Institute's Guide for Return Attribution Reporting
discusses why to present absolute contribution and benchmark-relative
attribution side by side, and state the method used:
https://rpc.cfainstitute.org/research/reports/2026/guide-return-attribution-reporting
"""

import sys

import lab
import pandas as pd
import yfinance as yf

CAPABILITY = ("funds_data.sector_weightings", "Sector tilts in percentage points", 2)


def fetch():
    weights = {
        s: pd.Series(yf.Ticker(s).funds_data.sector_weightings, dtype=object)
        for s in ("SPY", "QQQ")
    }
    return lab.check(pd.DataFrame(weights)).rename_axis("Sector").reset_index()


def explore(frame):
    weights = frame.reindex(columns=["SPY", "QQQ"])
    spy = numeric_weights(weights["SPY"])
    qqq = numeric_weights(weights["QQQ"])
    rows = frame.drop(columns=["SPY", "QQQ"], errors="ignore").assign(
        **{
            "SPY %": spy * 100,
            "QQQ %": qqq * 100,
            "Tilt pp": (qqq - spy) * 100,
        }
    )
    return rows.sort_values("Tilt pp", ascending=False)


def numeric_weights(raw):
    """Keep only usable long-only fund weights in fractional units."""
    fractions = pd.to_numeric(
        raw.mask(raw.map(pd.api.types.is_bool)), errors="coerce"
    ).astype(float)
    return fractions.where(fractions.between(0, 1))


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
        rows.append(
            {
                "Case": name,
                "Tech tilt pp": 100 * tilts["Technology"],
                "Fund %": 100 * fund,
                "Benchmark %": 100 * benchmark,
                "Tech allocation pp": 100 * effects["Technology"],
                "Other allocation pp": 100 * effects["Other"],
                "Total allocation pp": 100 * effects.sum(),
                "Active return pp": 100 * (fund - benchmark),
            }
        )
    return pd.DataFrame(rows)


def reporting_case():
    """Two fictional months with frictionless resets and no fees or flows."""
    sector_returns = pd.DataFrame(
        {"Technology": [0.20, 0.01], "Other": [0.10, 0.11]},
        index=pd.Index(["Month 1", "Month 2"], name="Period"),
    )
    fund_weights = pd.Series({"Technology": 0.60, "Other": 0.40})
    benchmark_weights = pd.Series({"Technology": 0.50, "Other": 0.50})
    contributions = sector_returns * fund_weights
    fund = contributions.sum(axis=1)
    benchmark = sector_returns @ benchmark_weights
    effects = sector_returns.sub(benchmark, axis=0) * (fund_weights - benchmark_weights)
    rows = pd.DataFrame(
        {
            "Fund %": fund * 100,
            "Benchmark %": benchmark * 100,
            "Tech absolute contribution pp": contributions["Technology"] * 100,
            "Tech allocation pp": effects["Technology"] * 100,
            "Other allocation pp": effects["Other"] * 100,
            "Active return pp": (fund - benchmark) * 100,
        }
    ).reset_index()
    fund_end = 100 * (1 + fund).prod()
    benchmark_end = 100 * (1 + benchmark).prod()
    return rows, fund_end, benchmark_end


def print_reporting_case():
    rows, fund, benchmark = reporting_case()
    print(rows.to_string(index=False, float_format="{:.2f}".format))
    monthly_sum = round(rows["Active return pp"].sum(), 10) + 0.0
    print(f"Sum of monthly active returns (not compounded): {monthly_sum:.2f} pp")
    print(f"Ending wealth per $100: fund ${fund:.2f}, benchmark ${benchmark:.2f}")
    print(f"Cumulative return difference: {(fund - benchmark) / 100 * 100:.2f} pp")
    print(f"Relative wealth: {(fund / benchmark - 1) * 100:.4f}%")


if __name__ == "__main__":
    if sys.argv[1:] == ["--allocation-case"]:
        print(allocation_case().to_string(index=False, float_format="{:.2f}".format))
    elif sys.argv[1:] == ["--reporting-case"]:
        print_reporting_case()
    else:
        lab.run(__file__, fetch, explore)
