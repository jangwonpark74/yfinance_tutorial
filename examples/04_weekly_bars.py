r"""Build weekly OHLCV from daily bars

How would you summarize several trading sessions without losing the high or low?

Fetch daily MSFT bars over a fixed month. Convert the exchange-local date labels into a pandas DatetimeIndex.
Group days into weeks ending Friday. Take first open, maximum high, minimum low, last close and summed volume.
Count observed sessions in each group. Leave an aggregate field unknown if any of its daily values is missing.

Run the offline coverage case. Both weeks have four observed sessions. Which one has
a missing scheduled bar, and why can't the record count alone tell you?

Week ending is a bucket label, not necessarily a trading date. Boundary weeks and holiday weeks may have fewer than five observations.

Theory
------
Aggregation depends on what the field measures. Volume is a flow: add the shares traded. High
and low are extremes: keep the maximum and minimum, even if they happened midweek. Open and
close are endpoints, so averaging the daily closes would answer a different question. In a
four-session holiday week, 100 shares each day means 400 shares, not weaker daily activity
than a five-session week at the same pace. The Friday label names a bucket; it need not be a
trading date.

Run python examples/04_weekly_bars.py --coverage-case. The fictional schedule has
four planned sessions in one week and five in the next. Four bars complete the first
week. A missing Wednesday in the second leaves its aggregate fields blank, even though
it also has four bars. Reindex to separately supplied expected dates before aggregation
so a vanished row cannot look like a holiday. The default example uses only observed
rows and cannot verify schedule completeness. This synthetic calendar is not an exchange
holiday source. If no bars arrive at all, the schedule still identifies the missing
weeks: show zero observed sessions and withhold every OHLCV field, including volume.

**Worked case: when is the holiday-week bar usable?** Run `--asof-case` to see the first
fictional week at three cutoffs. Friday's bucket is labeled January 9, but Thursday
is the final scheduled session and closes at 18:00 UTC. Its daily bar reaches the
desk at 18:04 UTC. Earlier bars have already arrived.

\[
t_{\mathrm{ready}}=\max\!\left(t_{\mathrm{last\ scheduled\ close}},
                  \max_{d\in D_w}t_{\mathrm{arrival},d}\right).
\]

Here \(D_w\) is the set of scheduled sessions in the week. The rule assumes each
session delivers a completed bar with valid fields. If a required bar has no arrival,
the weekly OHLCV remains withheld. At 17:59 the week is still open; at 18:00 the
session has closed but the last bar is still missing from the desk's view. At
18:04 the completed week reports a close of 104 and volume of 450, still under
Friday's label. Real backtests need timestamps from the actual feed or an explicit
availability assumption. Date labels alone cannot recover arrival times.
"""

import sys

import pandas as pd
import yfinance as yf
import lab


def fetch():
    bars = yf.Ticker("MSFT").history(
        start="2025-01-01", end="2025-02-01", auto_adjust=False
    )
    return lab.dated(bars[["Open", "High", "Low", "Close", "Volume"]])


def explore(frame, expected=None):
    # A declared schedule can still be audited before the first bar arrives.
    daily = (frame.set_index("Date") if frame.empty and expected is not None
             else lab.daily_panel(frame))
    daily.index = pd.to_datetime(daily.index)
    observed = pd.Series(1, index=daily.index)
    if expected is not None:
        planned = pd.to_datetime(lab.daily_panel(pd.DataFrame({"Date": expected})).index)
        if not daily.index.isin(planned).all():
            raise ValueError("bar lies outside the supplied session schedule")
        daily = daily.reindex(planned)
        observed = observed.reindex(planned, fill_value=0)
    weeks = daily.resample("W-FRI")
    result = weeks.agg(
        {"Open": "first", "High": "max", "Low": "min", "Close": "last", "Volume": "sum"}
    )
    for field in result.columns:
        result[field] = result[field].where(weeks[field].count().eq(weeks.size()))
    result["Sessions"] = observed.resample("W-FRI").sum()
    if expected is not None:
        result["Expected sessions"] = weeks.size()
        result["Session coverage"] = result["Sessions"].eq(result["Expected sessions"]).map(
            {True: "Complete dates", False: "Missing scheduled bar"}
        )
    result = result.loc[weeks.size() > 0]
    result.index = result.index.strftime("%Y-%m-%d")
    return result.rename_axis("Week ending").reset_index()


def coverage_fixture():
    schedule = [
        "2026-01-05", "2026-01-06", "2026-01-07", "2026-01-08",
        "2026-01-12", "2026-01-13", "2026-01-14", "2026-01-15", "2026-01-16",
    ]
    dates = [date for date in schedule if date != "2026-01-14"]
    bars = pd.DataFrame({"Date": dates, "Open": 100, "High": 103,
                         "Low": 99, "Close": 102, "Volume": 100})
    return bars, schedule


def availability_case():
    bars, schedule = coverage_fixture()
    schedule = schedule[:4]
    bars = bars.loc[bars["Date"].isin(schedule)].copy()
    bars.loc[bars["Date"].eq(schedule[-1]), ["High", "Close", "Volume"]] = [105, 104, 150]
    scheduled_close = pd.Timestamp("2026-01-08 18:00", tz="UTC")
    bars["Arrived"] = pd.to_datetime(bars["Date"] + " 18:04", utc=True)
    rows = []
    for as_of in (scheduled_close - pd.Timedelta(minutes=1), scheduled_close, bars["Arrived"].max()):
        visible = bars.loc[bars["Arrived"].le(as_of)]
        week = explore(visible, schedule).iloc[0].to_dict()
        if as_of < scheduled_close:
            status = "Week still open"
            for field in ("Open", "High", "Low", "Close", "Volume"):
                week[field] = float("nan")
        elif week["Sessions"] < week["Expected sessions"]:
            status = "Awaiting scheduled bar"
        else:
            status = "Ready"
        del week["Session coverage"]
        rows.append({"As of (UTC)": as_of.strftime("%Y-%m-%d %H:%M"), **week, "Status": status})
    return pd.DataFrame(rows)


if __name__ == "__main__":
    if sys.argv[1:] == ["--coverage-case"]:
        print("Original synthetic teaching data | supplied fictional trading schedule")
        print(explore(*coverage_fixture()).to_string(index=False, na_rep="Withheld"))
    elif sys.argv[1:] == ["--asof-case"]:
        print("Original synthetic data: a fictional holiday week with a delayed final daily bar.")
        print(availability_case().to_string(index=False, na_rep="Withheld"))
    else:
        lab.run(__file__, fetch, explore)
