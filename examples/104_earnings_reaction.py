"""Did an earnings beat survive the next opening bell?

Before holding MSFT through earnings, compare what it reported with how its shares actually opened relative to QQQ.

Align the earnings timestamps to New York dates. Use the supplied session close and next scheduled date when both calendar fields are present.
Otherwise the live and historical inputs use a 16:00 screen and the next observed date. For supplied schedules, retain release/close timestamp ties but withhold their gaps. Subtract QQQ's gap in percentage points, not dollars.

Find a beat that did not outperform QQQ at the open, if one exists. Which missing evidence would you check in the earnings release before blaming guidance?

These are retrospective associations. Without explicit calendar fields, the fixed 16:00 screen misses earlier after-close releases on shortened sessions, and the next observed row can skip an omitted session. Supplied dates are checked for consistency, not verified against an exchange calendar. Verify the release timestamp independently. QQQ contains MSFT, and subtracting its gap does not isolate the effect of earnings.

Theory
------
For an after-close announcement, use the close before the news and the next session’s open;
comparing two quarter-end prices would mix in months of unrelated trading. If the stock gaps
−2% while QQQ gaps −3%, its relative gap is +1 percentage point despite an absolute loss.
Subtraction uses a benchmark sensitivity of one, not an estimated market model. Even a
matched positive EPS surprise cannot separate guidance, broader news and what was already
priced in.

The synthetic edition supplies `Session close` (an offset-aware timestamp) and
`Next scheduled session` (a New York date). The invented November 28 report at
13:05 follows the 13:00 Thanksgiving-week close. The next scheduled open is on
December 1, not the next row with a usable price. See Nasdaq's November 2025
holiday notice: https://m.nasdaqtrader.com/TraderNews.aspx?id=ETA2025-92
In an input copy, change the report to 12:55 and confirm it drops out. Then
restore 13:05, remove the entire December 1 price row, and confirm the report
remains visible with no gap rather than using the December 2 bar. Try 13:00
exactly with the December 1 prices restored. The EPS surprise stays visible,
but equal reported timestamps do not tell you whether the closing mark saw
the release. The gap is withheld even with both price legs. A finer timestamp
or an independent sequence of events would be needed to resolve the order.
This exact-timestamp rule uses the supplied schedule; the legacy 16:00 screen
remains an approximation.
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
    reports = release.notna() & days["Reported EPS"].notna()
    fields = {"Session close", "Next scheduled session"}
    supplied = fields.intersection(days.columns)
    if supplied and supplied != fields:
        raise ValueError("provide both Session close and Next scheduled session")
    close_tie = pd.Series(False, index=days.index)
    if supplied:
        close_at = lab.exchange_times(days["Session close"], "America/New_York", match_session=True)
        next_session = days["Next scheduled session"]
        specified = next_session.notna() | close_at.notna()
        valid_date = lab.valid_session_dates(next_session)
        valid_next = valid_date & next_session.where(valid_date).gt(days.index.to_series())
        if ((specified | reports) & (close_at.isna() | ~valid_next)).any():
            raise ValueError("a scheduled report needs a session close and a valid later next session")
        close_tie = reports & release.eq(close_at)
        keep = reports & release.ge(close_at)
    else:
        # Legacy approximation: shift the observed panel, never the selected reports.
        next_session = days.index.to_series().shift(-1)
        keep = reports & (release.dt.hour >= 16) & next_session.notna()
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
        observed_opens = lab.usable_prices(days[f"{ticker} Open"])
        opening = next_session.map(observed_opens)
        result[f"{ticker} gap %"] = (100 * (opening / close - 1)).mask(close_tie)
    result["Relative gap pp"] = result["MSFT gap %"] - result["QQQ gap %"]
    if supplied:
        result["Calendar basis"] = "Supplied schedule"
        result["Gap status"] = "Calculated"
        result.loc[result["Relative gap pp"].isna(), "Gap status"] = "Missing or unusable price"
        result.loc[~next_session.isin(days.index), "Gap status"] = "Missing scheduled opening row"
        result.loc[close_tie, "Gap status"] = "Release/close order unresolved"
    return lab.check(result.loc[keep]).sort_index(ascending=False).reset_index()


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
