r"""Estimate the average price paid so far today

If 100 shares trade around $10 and 300 around $20, what price best represents all 400 shares? The volume-weighted answer is $17.50, not $15.

Use SPY’s 15-minute bars during normal trading hours.
Estimate one price for each bar. Give bars with more shares traded more weight.
Start fresh each morning so yesterday’s trades do not affect today’s average.

Try removing the 09:30 bar, then try setting its volume to zero. A missing bar leaves the average unknown; a bar that reports zero shares adds nothing.

This estimates VWAP (volume-weighted average price) from bars, not individual trades. The latest bar is not necessarily the last bar of the session.

Theory
------
If 100 shares trade at $10 and 300 at $20, the average share traded for $17.50, not $15. More shares
changed hands at the higher price. That is the idea behind a volume-weighted average price (VWAP).
This lab has bars rather than individual trades: it uses \(\frac{H+L+C}{3}\), the average of each
bar's high, low and close, as the price for all of that bar's shares. Weighting that estimate by
volume is useful, but cannot recover the actual prices of trades inside the bar.

For each bar, the estimated traded value is \(P_i V_i\): its estimated price
times the number of shares traded. Divide the sum of those values by the
total shares traded so far that day. The timestamp marks the start of each
bar. Before reporting a value, check for missing 15-minute bars from 09:30 ET
through the current bar. A reported zero-volume bar adds no shares or value;
a missing bar is not proof of zero trading. This feed reports volume in whole
shares. A fractional or missing count makes the proxy unknown for the rest of
that session, even when all bar timestamps are present. The next session starts
fresh. This check does not use an
exchange holiday or halt calendar.

**Worked case: identical bars, different trade VWAPs.** Run `--trade-case` to compare two
fictional trade tapes. Both open and close at $100, touch $98 and
$102, and trade 100 shares. If 97 shares trade at the high, trade VWAP is $101.92.
If those shares trade at the low instead, it is $98.08. The bar proxy is exactly $100
for both tapes. A hypothetical $100 buy is below the first trade benchmark and above
the second. Even a full, gap-free bar cannot identify trade-level execution quality.
The optional synthetic availability case asks what the desk could calculate at
a decision time. The interval starting at 09:30 ends at 09:45, and the
completed record in this fixture arrives at 09:45:05. At 09:45:03 the
interval has ended but the bar is not available, so the observable proxy is
blank. At 10:00:03 only the first completed bar is visible and the proxy is
$100. The next bar arrives at 10:00:06 and moves it to $107.50. A join by bar
start alone would use that second bar even at 09:45:03. Equal arrival and
decision timestamps are included by convention in this fixture; a real feed
needs sufficiently precise ordering. The archived bars do not establish
delivery times, and this case does not reconstruct the trade tape.

Run `uv run --offline --no-sync python examples/13_intraday_vwap.py --availability-case`
and compare the two cutoffs on the same bars.

The optional synthetic closing case holds fourteen completed bars fixed, from
09:30 through 12:45 ET. If the independently supplied close is 13:00, the
last scheduled bar has arrived and the closing bar proxy is $100. If the
declared close is 16:00, the same $100 is only a session-to-date proxy:
the 15:45 bar is missing, so the closing proxy is withheld. Likewise,
an expected final bar cannot compensate for a missing interval earlier
in the session. The two close times are alternative schedules for the
same fictional tape, not claims about the actual exchange calendar.
This exercise assumes completed bars and does not infer receipt times.

Run `uv run --offline --no-sync python examples/13_intraday_vwap.py --closing-case`
to check the difference between the last observed proxy and the closing proxy.

"""

import sys

import lab
import pandas as pd
import yfinance as yf

CAPABILITY = ('history(interval="15m")', "Session-reset VWAP proxy", 2)


def fetch():
    bars = yf.Ticker("SPY").history(
        period="5d", interval="15m", prepost=False, auto_adjust=False
    )
    f = lab.check(bars)[["High", "Low", "Close", "Volume"]].copy()
    f.insert(0, "Bar start", f.index.map(lambda dt: dt.isoformat()))
    return f.reset_index(drop=True)


def explore(frame):
    starts = lab.exchange_times(frame["Bar start"], "America/New_York")
    if starts.isna().any() or starts.duplicated().any():
        raise ValueError("need one identified bar per observed instant")
    frame = frame.set_index(starts).sort_index()
    frame["Bar start"] = frame.index.map(lambda t: t.isoformat())
    session = frame.index.normalize()
    elapsed = frame.index - (session + pd.Timedelta(hours=9, minutes=30))
    interval = pd.Timedelta(minutes=15)
    slots = elapsed // interval  # 09:30 is slot zero; 15:45 is the last possible start
    if ((elapsed % interval != pd.Timedelta(0)) | (slots < 0) | (slots >= 26)).any():
        raise ValueError("expected a regular-session 15-minute SPY bar start")
    frame["Missing intervals"] = slots - frame.groupby(session).cumcount()
    prices = lab.usable_prices(frame[["High", "Low", "Close"]])
    price = prices.mean(axis=1, skipna=False).where(
        prices.Close.between(prices.Low, prices.High)
    )
    volume = lab.whole_counts(frame["Volume"])
    notional = (price * volume).where(
        volume.ne(0), 0.0
    )  # no shares means no traded value
    value = notional.groupby(session).cumsum(skipna=False)
    cumulative = volume.groupby(session).cumsum(skipna=False)
    frame["VWAP proxy"] = value / cumulative.where(
        (cumulative > 0) & frame["Missing intervals"].eq(0)
    )
    edges = ~session.duplicated(keep="first") | ~session.duplicated(keep="last")
    return frame.loc[edges].reset_index(drop=True)


def trade_case():
    """Aggregate matching fictional bars whose volume is allocated to different trades."""
    prices = pd.Series([100, 98, 102, 100])
    rows = []
    for label, quantities in (
        ("Volume at high", pd.Series([1, 1, 97, 1])),
        ("Volume at low", pd.Series([1, 97, 1, 1])),
    ):
        bar = pd.DataFrame(
            {
                "Bar start": ["2025-01-06T09:30:00-05:00"],
                "Open": [prices.iloc[0]],
                "High": [prices.max()],
                "Low": [prices.min()],
                "Close": [prices.iloc[-1]],
                "Volume": [quantities.sum()],
            }
        )
        proxy = explore(bar).at[0, "VWAP proxy"]
        trade_vwap = (prices * quantities).sum() / quantities.sum()
        rows.append(
            (
                label,
                *bar.loc[0, ["Open", "High", "Low", "Close", "Volume"]],
                proxy,
                trade_vwap,
                100 - trade_vwap,
            )
        )
    return pd.DataFrame(
        rows,
        columns=[
            "Tape",
            "Open",
            "High",
            "Low",
            "Close",
            "Volume",
            "Bar VWAP proxy",
            "Trade VWAP",
            "$100 fill minus trade VWAP",
        ],
    )


def availability_case():
    """Replay completed synthetic bars using explicit receipt times."""
    bars = pd.DataFrame(
        {
            "Bar start": ["2025-01-06T09:30:00-05:00", "2025-01-06T09:45:00-05:00"],
            "Arrived at": ["2025-01-06T09:45:05-05:00", "2025-01-06T10:00:06-05:00"],
            "High": [101, 111],
            "Low": [99, 109],
            "Close": [100, 110],
            "Volume": [100, 300],
        }
    )
    starts = lab.exchange_times(bars["Bar start"], "America/New_York")
    arrivals = lab.exchange_times(bars["Arrived at"], "America/New_York")
    completed = starts + pd.Timedelta(minutes=15)
    if arrivals.isna().any() or arrivals.lt(completed).any():
        raise ValueError("completed bars cannot arrive before the interval ends")

    def last_proxy(selection):
        return (
            explore(bars.loc[selection])["VWAP proxy"].iloc[-1]
            if selection.any()
            else float("nan")
        )

    rows = []
    for clock in ["09:45:03", "09:45:05", "10:00:03", "10:00:06"]:
        decision = pd.Timestamp(f"2025-01-06T{clock}-05:00")
        ready = arrivals.le(decision)
        rows.append(
            (clock, ready.sum(), last_proxy(ready), last_proxy(starts.le(decision)))
        )
    return pd.DataFrame(
        rows,
        columns=[
            "Decision time ET",
            "Completed bars received",
            "Available VWAP proxy",
            "Bar-start proxy (look-ahead)",
        ],
    )


def closing_proxy(frame, close_at):
    """Confirm one completed SPY session against an independently declared NY close."""
    zone = "America/New_York"
    close = lab.exchange_times(pd.Series([close_at]), zone).iloc[0]
    step = pd.Timedelta(minutes=15)
    if pd.isna(close):
        raise ValueError("need a declared session close")
    opening = close.normalize() + pd.Timedelta(hours=9, minutes=30)
    length = close - opening
    if not step <= length <= 26 * step or length % step:
        raise ValueError("declared close must be on the SPY 15-minute session grid")
    if frame.empty:
        return float("nan")

    summary = explore(frame)
    starts = lab.exchange_times(summary["Bar start"], zone)
    if (starts.lt(opening) | starts.ge(close)).any():
        raise ValueError("observed bar lies outside the declared session")
    final_start = close - step
    # explore() already withholds the proxy for a missing earlier interval.
    last = summary.iloc[-1]
    return last["VWAP proxy"] if starts.iloc[-1] == final_start else float("nan")


def closing_case():
    """Keep the completed bars fixed and vary only the fictional close."""
    starts = pd.date_range("2025-01-06T09:30:00-05:00", periods=14, freq="15min")
    bars = pd.DataFrame(
        {"Bar start": starts, "High": 101, "Low": 99, "Close": 100, "Volume": 100}
    )
    last_proxy = explore(bars)["VWAP proxy"].iloc[-1]
    return pd.DataFrame(
        [
            (
                clock,
                len(bars),
                last_proxy,
                closing_proxy(bars, f"2025-01-06T{clock}:00-05:00"),
            )
            for clock in ("13:00", "16:00")
        ],
        columns=[
            "Declared close ET",
            "Completed bars",
            "Last observed proxy",
            "Closing bar proxy",
        ],
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--trade-case"]:
        print(trade_case().to_string(index=False, float_format=lambda x: f"{x:.2f}"))
    elif sys.argv[1:] == ["--availability-case"]:
        print(
            "Original synthetic data: completed 15-minute bars with explicit arrival times."
        )
        print(
            availability_case().to_string(
                index=False, na_rep="Withheld", float_format="{:.2f}".format
            )
        )
    elif sys.argv[1:] == ["--closing-case"]:
        print("Original synthetic bars; two alternative session schedules.")
        print(
            closing_case().to_string(
                index=False, na_rep="Withheld", float_format="{:.2f}".format
            )
        )
    else:
        lab.run(__file__, fetch, explore)
