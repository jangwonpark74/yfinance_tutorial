"""Did an earnings beat survive the next opening bell?

Before holding MSFT through earnings, compare what it reported with how its shares actually opened relative to QQQ.

Align Yahoo's earnings timestamps to New York dates. Keep reports marked at or after 16:00 with reported EPS, not scheduled events.
Measure each adjusted close-to-next-open gap on the same two observed sessions. Subtract QQQ's gap in percentage points, not dollars.

Find a beat that did not outperform QQQ at the open, if one exists. Which missing evidence would you check in the earnings release before blaming guidance?

These are retrospective associations. The fixed 16:00 New York screen misses earlier after-close releases on shortened sessions; the next observed row is not proof that no session was omitted. Verify the release timestamp independently. QQQ contains MSFT, and subtracting its gap does not isolate the effect of earnings.

Theory
------
For an after-close announcement, use the close before the news and the next session’s open;
comparing two quarter-end prices would mix in months of unrelated trading. If the stock gaps
−2% while QQQ gaps −3%, its relative gap is +1 percentage point despite an absolute loss.
Subtraction uses a benchmark sensitivity of one, not an estimated market model. Even a
matched positive EPS surprise cannot separate guidance, broader news and what was already
priced in.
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
    days = lab.daily_panel(frame)
    release = lab.exchange_times(days["Event time"], "America/New_York", match_session=True)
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
        close = lab.usable_prices(days[f"{ticker} Close"])
        opening = lab.usable_prices(days[f"{ticker} Open"]).shift(-1)
        result[f"{ticker} gap %"] = 100 * (opening / close - 1)
    result["Relative gap pp"] = result["MSFT gap %"] - result["QQQ gap %"]
    return lab.check(result.loc[keep]).sort_index(ascending=False).reset_index()


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
