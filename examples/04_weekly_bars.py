r"""Build weekly OHLCV from daily bars

How would you summarize several trading sessions without losing the high or low?

Start with daily MSFT bars. Sort them by date and group them into Friday-ending weeks.
For each week, take the first open, highest high, lowest low, last close and total volume.
Count the daily rows separately from the usable prices and volumes.

Start with the first week in the saved input. Find its highest daily High and check it against the weekly High.
Then try the optional coverage case: can four observed bars be enough for one week but not another?

Week ending is a bucket label, not necessarily a trading date. Boundary weeks and holiday weeks may have fewer than five observations.

Theory
------
To make one weekly bar, imagine assembling the week's trading diary. Use the first open and last
close for the endpoints, the highest high and lowest low for the extremes, and add the shares traded
for volume. Averaging the closes would give neither the week's closing price nor its high.

Suppose 100 shares trade each session. A four-session holiday week totals 400 shares: less volume
than a five-session week, but the same pace per session. The Friday date labels the week even if the
exchange was closed that Friday.

A row can be present without being usable. Suppose a daily High is $99 and its
Low is $101. That range is impossible, so the weekly price fields stay blank
rather than combining inconsistent daily prices. Keep the session in the count
and total volume independently if each daily volume is a nonnegative whole
number. Zero is a reported count; a negative, fractional or missing count is
not zero. A missing price by itself withholds only its own weekly field.

**Optional: check which sessions should be present.** Run `python examples/04_weekly_bars.py --coverage-case`. The fictional schedule has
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

import lab
import pandas as pd
import yfinance as yf


def fetch():
    bars = yf.Ticker("MSFT").history(
        start="2025-01-01", end="2025-02-01", auto_adjust=False
    )
    return lab.dated(bars[["Open", "High", "Low", "Close", "Volume"]])


def clean_daily_fields(daily):
    """Treat unusable fields as blank without removing their session rows."""
    price_fields = ["Open", "High", "Low", "Close"]
    prices = lab.usable_prices(
        daily[price_fields].apply(pd.to_numeric, errors="coerce")
    )
    high, low = prices["High"], prices["Low"]
    endpoints = prices[["Open", "Close"]]
    below_low = endpoints.lt(low, axis=0).any(axis=1)
    above_high = endpoints.gt(high, axis=0).any(axis=1)
    inconsistent = high.lt(low) | below_low | above_high
    prices.loc[inconsistent] = float("nan")
    return prices.assign(Volume=lab.whole_counts(daily["Volume"]))


def explore(frame, expected=None):
    """Summarize observed daily bars into one row per Friday-ending week."""
    if expected is not None:
        return audit_schedule(frame, expected)

    daily = clean_daily_fields(lab.daily_panel(frame))
    daily.index = pd.to_datetime(daily.index)
    weeks = daily.resample("W-FRI")
    weekly = weeks.agg(
        {
            "Open": "first",
            "High": "max",
            "Low": "min",
            "Close": "last",
            "Volume": "sum",
        }
    )

    session_count = weeks.size()
    # These aggregations skip blank values. Keep a field only if every daily row supplies it.
    for field in weekly:
        values_in_week = weeks[field].count()
        weekly[field] = weekly[field].where(values_in_week == session_count)
    weekly["Sessions"] = session_count
    weekly = weekly.loc[session_count > 0]  # Drop weeks with no rows.
    weekly.index = weekly.index.strftime("%Y-%m-%d")
    return weekly.rename_axis("Week ending").reset_index()


def audit_schedule(frame, expected):
    """Optional coverage check: distinguish missing bars from unscheduled dates."""
    schedule = lab.daily_panel(pd.DataFrame({"Date": expected})).index
    # A schedule can be audited even before the first observed bar arrives.
    daily = frame.set_index("Date") if frame.empty else lab.daily_panel(frame)
    if not daily.index.isin(schedule).all():
        raise ValueError("bar lies outside the supplied session schedule")

    # Insert a blank row for each missing session, so its OHLCV is withheld.
    aligned = daily.reindex(schedule).rename_axis("Date").reset_index()
    weekly = explore(aligned)
    weekly["Expected sessions"] = weekly["Sessions"]

    seen = pd.Series(schedule.isin(daily.index), index=pd.to_datetime(schedule))
    observed = seen.resample("W-FRI").sum()
    observed.index = observed.index.strftime("%Y-%m-%d")
    weekly["Sessions"] = weekly["Week ending"].map(observed)
    complete = weekly["Sessions"].eq(weekly["Expected sessions"])
    weekly["Session coverage"] = complete.map(
        {
            True: "Complete dates",
            False: "Missing scheduled bar",
        }
    )
    return weekly


def coverage_fixture():
    schedule = [
        "2026-01-05",
        "2026-01-06",
        "2026-01-07",
        "2026-01-08",
        "2026-01-12",
        "2026-01-13",
        "2026-01-14",
        "2026-01-15",
        "2026-01-16",
    ]
    dates = [date for date in schedule if date != "2026-01-14"]
    bars = pd.DataFrame(
        {
            "Date": dates,
            "Open": 100,
            "High": 103,
            "Low": 99,
            "Close": 102,
            "Volume": 100,
        }
    )
    return bars, schedule


def availability_case():
    bars, schedule = coverage_fixture()
    schedule = schedule[:4]
    bars = bars.loc[bars["Date"].isin(schedule)].copy()
    bars.loc[bars["Date"].eq(schedule[-1]), ["High", "Close", "Volume"]] = [
        105,
        104,
        150,
    ]
    scheduled_close = pd.Timestamp("2026-01-08 18:00", tz="UTC")
    bars["Arrived"] = pd.to_datetime(bars["Date"] + " 18:04", utc=True)
    rows = []
    for as_of in (
        scheduled_close - pd.Timedelta(minutes=1),
        scheduled_close,
        bars["Arrived"].max(),
    ):
        visible = bars.loc[bars["Arrived"].le(as_of)]
        week = audit_schedule(visible, schedule).iloc[0].to_dict()
        if as_of < scheduled_close:
            status = "Week still open"
            for field in ("Open", "High", "Low", "Close", "Volume"):
                week[field] = float("nan")
        elif week["Sessions"] < week["Expected sessions"]:
            status = "Awaiting scheduled bar"
        else:
            status = "Ready"
        del week["Session coverage"]
        rows.append(
            {"As of (UTC)": as_of.strftime("%Y-%m-%d %H:%M"), **week, "Status": status}
        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    if sys.argv[1:] == ["--coverage-case"]:
        print("Original synthetic teaching data | supplied fictional trading schedule")
        print(
            audit_schedule(*coverage_fixture()).to_string(
                index=False, na_rep="Withheld"
            )
        )
    elif sys.argv[1:] == ["--asof-case"]:
        print(
            "Original synthetic data: a fictional holiday week with a delayed final daily bar."
        )
        print(availability_case().to_string(index=False, na_rep="Withheld"))
    else:
        lab.run(__file__, fetch, explore)
