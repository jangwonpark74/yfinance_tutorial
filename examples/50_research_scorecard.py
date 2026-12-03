r"""Build a coverage-gated ETF research scorecard

Can you export comparative risk and return without hiding incomplete price histories?

Fetch adjusted closes for SPY, QQQ, IWM and TLT. Select the final 21 shared panel date labels, not the last 21 valid prices separately for each asset.
Require 21 finite positive prices for a 20-interval return and sample volatility. Keep partial assets in the report with a reason and no performance figures.
Subtract the benchmark’s ending return and estimate tracking error on matched daily returns only if SPY also passes. Export all rows with --csv output/research_scorecard.csv, including the capture timestamp.

Blank an interior QQQ price, then blank an interior SPY price. Which absolute metrics survive and which benchmark-relative metrics disappear?

Panel coverage is not an exchange-calendar audit. Volatility is annualized using 252 observations; adjusted-price changes are descriptive, not simulated or executable portfolio returns.

Theory
------
Two funds can start and end at the same prices yet take very different routes. For a fair 20-session
comparison you need 21 consecutive usable closes: two endpoints and all the steps in between. The
endpoint prices give the holding-period return; the daily changes show how bumpy the journey was.

If the fund gained 4% and SPY gained 1%, the fund finished ahead by three percentage points. That
difference is not the return on a financed long–short trade. Tracking error asks a different
question: how much did the daily fund-minus-SPY return vary? The lab measures its standard deviation
over the same 20 intervals and puts it on a yearly scale using 252 sessions. A small ending gap
needn't mean the paths stayed close.

A status flag such as True is not a $1 close. Treat it as a missing observation before counting
coverage or calculating either return series.

Run python examples/50_research_scorecard.py --matched-window-case for a separate
year-end reporting exercise. Earliest source data, earliest eligible valuation
after warm-up, and requested report start need not be the same. Rebase both
histories at the first common eligible year-end. The first scored return runs
from that base to the next year-end, not from an earlier mark. An apparent
strategy advantage on separate histories becomes a 10.55 percentage point
shortfall over the same two years. Annualizing the separate series does not
make their periods comparable. One common mark has no return, and an interior
gap is not bridged. Use whole calendar years for the year-end marks and
report cutoffs. A label such as 2023.5 is not a year-end observation; do not
round it down or count its mark as a full-year return. The levels are invented
and contain no external cash flows.

The optional synthetic tracking case shows the reverse distinction too:
constant underperformance can have zero tracking error. On each of 20
sessions the benchmark gains 0.20%, and Fund A gains 0.10%. The daily
shortfall is constant, so its sample standard deviation is zero. Yet the
difference between the compounded ending returns is about −2.06 percentage
points:
\[
\Delta R=(1.001)^{20}-(1.002)^{20}\approx-0.0206.
\]
Fund B alternates between a higher and a lower return. The product of its
two gross return factors exactly matches the benchmark’s over each pair. Its ending difference is zero,
but its daily deviations vary. Zero tracking error is not the same as
matching benchmark performance; report both statistics, their window and
the benchmark. This is not a model of fees or implementable fund returns.

Run `uv run --offline --no-sync python examples/50_research_scorecard.py --tracking-case`
to compare the same complete 20-session window for both funds.

"""

import sys
from numbers import Real

import lab
import numpy as np
import pandas as pd
import yfinance as yf

CAPABILITY = ("yf.download + coverage gate", "Benchmark-relative ETF research CSV", 3)


def fetch():
    symbols = ["SPY", "QQQ", "IWM", "TLT"]
    raw = yf.download(
        symbols,
        period="3mo",
        auto_adjust=False,
        group_by="column",
        threads=2,
        progress=False,
        ignore_tz=True,
    )
    return lab.dated(lab.check(raw)["Adj Close"].reindex(columns=symbols))


def explore(frame):
    symbols = ["SPY", "QQQ", "IWM", "TLT"]
    prices = lab.daily_panel(frame).reindex(columns=symbols).tail(21)
    rows = []
    close_returns = pd.DataFrame(index=prices.index)
    for ticker, price in prices.items():
        price = lab.usable_prices(price.mask(price.map(pd.api.types.is_bool)))
        n = int(price.count())
        ready = n == 21
        ret = (price.iloc[-1] / price.iloc[0] - 1) * 100 if ready else None
        vol = None
        if ready:
            close_returns[ticker] = price.pct_change(fill_method=None)
            vol = close_returns[ticker].std(ddof=1) * 252**0.5 * 100
        rows.append(
            {
                "Ticker": ticker,
                "From": prices.index[0],
                "Through": prices.index[-1],
                "Usable closes": n,
                "Status": "complete" if ready else "insufficient coverage",
                "20-interval return %": ret,
                "Annualized vol %": vol,
            }
        )
    result = pd.DataFrame(rows).set_index("Ticker")
    returns = pd.to_numeric(result["20-interval return %"], errors="coerce")
    result["Excess vs SPY pp"] = returns - returns.loc["SPY"]
    tracking = None
    if "SPY" in close_returns:
        active = close_returns.sub(close_returns["SPY"], axis="index")
        tracking = active.std(ddof=1) * 252**0.5 * 100
    result["Annualized tracking error %"] = tracking
    return result.reset_index()


def year_label(value):
    if (
        not isinstance(value, Real)
        or pd.api.types.is_bool(value)
        or not 1 <= value <= 9999
        or int(value) != value
    ):
        raise ValueError("year-end inputs require whole calendar years")
    return int(value)


def year_end_marks(marks):
    years = pd.Index(
        [year_label(value) for value in marks.index], name=marks.index.name
    )
    if not years.is_unique:
        raise ValueError("need one valuation per year")
    return marks.set_axis(years)


def year_end_summary(marks):
    marks = year_end_marks(marks)
    if len(marks) < 2:
        return None
    start, end = marks.index.min(), marks.index.max()
    section = marks.reindex(range(start, end + 1))
    if section.isna().any().any():
        return None
    rebased = 100 * section / section.iloc[0]
    return {
        "base": start,
        "first return through": start + 1,
        "through": end,
        "rebased": rebased,
        "total %": rebased.iloc[-1] - 100,
        "CAGR %": 100 * ((rebased.iloc[-1] / 100) ** (1 / (end - start)) - 1),
    }


def window_audit(marks, eligible, requested_start):
    """Report on year-end levels; eligibility is fixed before filtering the report."""
    marks = year_end_marks(marks).sort_index().astype(float)
    requested_start = year_label(requested_start)
    eligible = {name: year_label(eligible[name]) for name in marks}
    observed = marks.where(np.isfinite(marks) & marks.gt(0))
    ready = observed.copy()
    coverage, standalone = {}, {}
    for name in ready:
        prior = ready[name].loc[ready.index >= eligible[name]].dropna()
        coverage[name] = (observed[name].first_valid_index(), prior.first_valid_index())
        ready.loc[ready.index < max(eligible[name], requested_start), name] = np.nan
        standalone[name] = year_end_summary(ready[[name]].dropna())
    matched = year_end_summary(ready.dropna())
    return coverage, standalone, matched


def window_case():
    marks = pd.DataFrame(
        {
            "Strategy": [95, 100, 120, 144, 148.32, 152.7696],
            "Benchmark": [None, None, None, 100, 108, 116.64],
        },
        index=range(2019, 2025),
    )
    return marks, {"Strategy": 2020, "Benchmark": 2022}


def print_window_case():
    marks, eligible = window_case()
    requested = 2020
    coverage, standalone, matched = window_audit(marks, eligible, requested)
    print(f"Original synthetic teaching data | requested base: {requested} year-end")
    for name, (source, first) in coverage.items():
        reason = "source coverage" if source == first else "warm-up"
        print(f"{name}: first source {source}; eligible from {first} ({reason})")
    print("Separate windows (not comparable)")
    for name, stats in standalone.items():
        print(
            f"{name}: {stats['base']} to {stats['through']}, "
            f"total {stats['total %'][name]:+.2f}%, CAGR {stats['CAGR %'][name]:+.2f}%"
        )
    print(
        f"Matched base {matched['base']} at 100; first return through "
        f"{matched['first return through']}; last valuation {matched['through']}"
    )
    for name, value in matched["total %"].items():
        print(
            f"{name}: matched total {value:+.2f}%, CAGR {matched['CAGR %'][name]:+.2f}%"
        )
    excess = matched["total %"]["Strategy"] - matched["total %"]["Benchmark"]
    print(f"Matched excess: {excess:+.2f} pp")


def tracking_case():
    """Use the standard scorecard on equally covered synthetic fund paths."""
    benchmark = 1.002
    upper = 1.012
    lower = benchmark**2 / upper  # Match cumulative wealth over each two-session pair.
    factors = pd.DataFrame(
        {
            "SPY": [1.0] + [benchmark] * 20,
            "QQQ": [1.0] + [1.001] * 20,
            "IWM": [1.0] + [upper, lower] * 10,
        }
    )
    frame = (
        factors.cumprod()
        .mul(100)
        .assign(
            Date=pd.bdate_range("2025-03-03", periods=21).strftime("%Y-%m-%d"),
        )
    )
    rows = explore(frame).set_index("Ticker").loc[["SPY", "QQQ", "IWM"]]
    rows = rows.rename(index={"SPY": "Benchmark", "QQQ": "Fund A", "IWM": "Fund B"})
    return (
        rows[
            [
                "Usable closes",
                "20-interval return %",
                "Excess vs SPY pp",
                "Annualized tracking error %",
            ]
        ]
        .rename(
            columns={"Excess vs SPY pp": "Ending difference vs benchmark pp"},
        )
        .rename_axis("Synthetic path")
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--matched-window-case"]:
        print_window_case()
    elif sys.argv[1:] == ["--tracking-case"]:
        print(
            "Original synthetic data: equally covered fund and benchmark price paths."
        )
        print(tracking_case().round(8).to_string(float_format="{:.4f}".format))
    else:
        lab.run(__file__, fetch, explore)
