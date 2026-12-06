r"""Measure range including overnight gaps

What does true range capture that high minus low misses?

Fetch ordinary high, low and close for SPY. Check each close against its available same-session high and low, then shift usable closes by one row.
Compute three distances: high minus low, high to prior close, and low to prior close. Retain the largest of the three.
Average 14 complete true ranges. Leave the first range and incomplete windows missing under this strict definition.

Run the optional --atr-case. Compare when one unusually wide bar stops affecting a simple 14-bar mean and how it decays under Wilder smoothing.

This is a simple 14-session average in price units, not Wilder’s smoothed ATR. Price jumps around corporate actions need investigation.

Theory
------
Yesterday's $100 close matters even if today's first trades are far above it. Suppose today's low is
$105 and its high is $108. The session covered $3 between its trades, but the interval containing
both those prices and yesterday's close is $8 wide. That wider measure is true range. It includes
the overnight gap; it does not imply you could have bought at $100 today. Averaging these ranges
gives dollars per share, not a percentage return.

Use a close as tomorrow’s anchor only if it is finite, positive, and does not
contradict either available bound from its own bar. If a $120 close is printed
on a $99–$101 bar, do not turn the next day’s $99–$101 range into an apparent
$21 shock. Keep that close visible as raw input but withhold the next day’s true
range. Today's range can still be calculated from its valid high and low and
yesterday's usable close; today's close is not one of those inputs. A missing
high or low does not by itself invalidate an otherwise usable close.

The previous observed close may not be the previous scheduled close.
Pass an independent exchange calendar as expected_sessions to retain
missing sessions as blank rows. The next day's high-minus-low is still
known, but true range is unavailable until a usable scheduled prior
close is present again. Omit exchange closures from that calendar.

The optional comparison seeds Wilder's 14-bar average with the same first 14 complete
true ranges as the simple mean. Each later value is \(\frac{13\,\mathrm{ATR}_{t-1}+\mathrm{TR}_t}{14}\). After fourteen quiet $2 ranges, one $16 range raises both averages to $3.
Thirteen quiet bars later the simple average is still $3. The next quiet bar removes the
shock from that window, returning the mean to $2, while Wilder smoothing retains about
$0.35 of the shock. These are distinct indicators, not alternative names for the same
size estimate. This comparison reseeds after a missing range rather than bridging it.
"""

import sys

import lab
import pandas as pd
import yfinance as yf

CAPABILITY = ("history + lagged close", "Gap-aware range & average", 2)


def fetch():
    bars = yf.Ticker("SPY").history(period="3mo", auto_adjust=False)
    return lab.dated(lab.check(bars)[["High", "Low", "Close"]])


def range_table(frame, *, expected_sessions=None):
    daily = lab.daily_panel(frame)
    if expected_sessions is not None:
        schedule = lab.daily_panel(pd.DataFrame({"Date": expected_sessions})).index
        if not daily.index.isin(schedule).all():
            raise ValueError("observed bar lies outside the supplied schedule")
        daily = daily.reindex(schedule)
    frame = daily.reset_index()
    prices = lab.usable_prices(frame[["High", "Low", "Close"]])
    high, low, close = (prices[col] for col in ("High", "Low", "Close"))
    contradicts_bar = close.gt(high).fillna(False) | close.lt(low).fillna(False)
    previous = close.mask(contradicts_bar).shift()
    frame["Day range"] = (high - low).where(high.ge(low))
    frame["Prior close used"] = previous
    parts = pd.concat(
        [
            frame["Day range"],
            (high - previous).abs(),
            (low - previous).abs(),
        ],
        axis=1,
    )
    frame["True range"] = parts.max(axis=1, skipna=False)
    frame["14-bar mean"] = frame["True range"].rolling(14).mean()
    return frame


def explore(frame, *, expected_sessions=None):
    return range_table(frame, expected_sessions=expected_sessions).tail(6)


def wilder_14(ranges):
    """Seed with a complete 14-bar mean; a missing range invalidates the running state."""
    seeds = ranges.rolling(14, min_periods=14).mean()
    previous = float("nan")
    values = []
    for current, seed in zip(ranges, seeds):
        if pd.isna(current):
            previous = float("nan")
        elif pd.isna(previous):
            previous = seed
        else:
            previous = (13 * previous + current) / 14
        values.append(previous)
    return pd.Series(values, index=ranges.index, dtype=float)


def atr_case():
    """Isolate one shock in an otherwise constant synthetic bar series."""
    dates = pd.bdate_range("2025-01-06", periods=30).strftime("%Y-%m-%d")
    bars = pd.DataFrame({"Date": dates, "High": 101, "Low": 99, "Close": 100})
    bars.loc[15, ["High", "Low"]] = [108, 92]
    out = range_table(bars)
    out["Wilder 14-bar"] = wilder_14(out["True range"])
    rows = out.loc[
        [14, 15, 28, 29], ["True range", "14-bar mean", "Wilder 14-bar"]
    ].copy()
    rows.insert(0, "Stage", ["Seed", "Shock", "Quiet bar 13", "Quiet bar 14"])
    return rows


if __name__ == "__main__":
    if sys.argv[1:] == ["--atr-case"]:
        print(atr_case().to_string(index=False, float_format=lambda x: f"{x:.4f}"))
    else:
        lab.run(__file__, fetch, explore)
