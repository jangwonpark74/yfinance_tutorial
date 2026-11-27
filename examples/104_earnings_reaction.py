"""Did an earnings beat survive the next opening bell?

Before holding MSFT through earnings, compare what it reported with how its shares actually opened relative to QQQ.

Align Yahoo's earnings timestamps to New York dates. Keep reports marked at or after 16:00 with reported EPS, not scheduled events.
Measure each adjusted close-to-next-open gap on the same two observed sessions. Subtract QQQ's gap in percentage points, not dollars.

Find a beat that did not outperform QQQ at the open, if one exists. Which missing evidence would you check in the earnings release before blaming guidance?

These are retrospective associations. A provider timestamp may be a placeholder; verify the release before trading. QQQ contains MSFT, and subtracting its gap does not isolate the effect of earnings.
"""

import pandas as pd
import yfinance as yf

import lab

CAPABILITY = (
    "get_earnings_dates + yf.download",
    "Reported EPS versus benchmark-relative opening gap",
    2,
)


def fetch():
    events = lab.check(yf.Ticker("MSFT").get_earnings_dates(limit=12)).copy()
    times = events.index.tz_convert("America/New_York")
    events["Event time"] = [t.isoformat() for t in times]
    events.index = times.strftime("%Y-%m-%d")
    end = pd.Timestamp.now(tz="America/New_York").normalize()
    bars = lab.check(
        yf.download(
            ["MSFT", "QQQ"],
            start=(end - pd.DateOffset(years=1)).date(),
            end=end.date(),
            auto_adjust=True,
            group_by="column",
            threads=False,
            progress=False,
        )
    )
    prices = pd.DataFrame(
        {
            f"{ticker} {field}": bars[field][ticker]
            for ticker in ("MSFT", "QQQ")
            for field in ("Open", "Close")
        }
    )
    return lab.dated(prices).join(
        events[["Event time", "EPS Estimate", "Reported EPS"]],
        on="Date",
        validate="one_to_one",
    )


def explore(frame):
    days = frame.sort_values("Date").set_index("Date")
    if not days.index.is_unique:
        raise ValueError("expected one row per price session")
    release = pd.to_datetime(days["Event time"], utc=True).dt.tz_convert(
        "America/New_York"
    )
    # Shift on the whole price calendar before selecting events; never shift between quarters.
    next_session = days.index.to_series().shift(-1)
    keep = (release.dt.hour >= 16) & days["Reported EPS"].notna() & next_session.notna()
    estimate = days["EPS Estimate"]
    result = pd.DataFrame(
        {
            "Next session": next_session,
            "EPS surprise %": 100
            * (days["Reported EPS"] - estimate)
            / estimate.abs().where(estimate != 0),
        }
    )
    for ticker in ("MSFT", "QQQ"):
        close = days[f"{ticker} Close"]
        opening = days[f"{ticker} Open"].shift(-1)
        result[f"{ticker} gap %"] = 100 * (
            opening.where(opening > 0) / close.where(close > 0) - 1
        )
    result["Relative gap pp"] = result["MSFT gap %"] - result["QQQ gap %"]
    return lab.check(result.loc[keep]).sort_index(ascending=False).reset_index()


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
