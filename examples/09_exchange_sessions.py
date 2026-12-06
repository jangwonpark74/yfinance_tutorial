"""Look up exchange trading hours

When does the regular session begin and end in the exchange’s own timezone?

Request SPY history metadata and read exchangeTimezoneName. Reading this field alone does not require the extra trading-periods request.
Access tradingPeriods when you need session hours. Keep the regular start and end, not premarket and postmarket.
Subtract start from end to measure the scheduled regular session length in hours.
Display the same instants in Seoul as well, without changing the exchange's session date.

Compare a winter and summer session. Why can the same New York clock time be one hour
earlier in Seoul, even when the regular session length is unchanged?

Do not hard-code New York offsets: daylight saving rules and shortened sessions matter. Provider hours are not an authoritative holiday calendar.

Theory
------
Compare trading pace, not just the number of shares. If 600 shares trade in six hours on one day and
300 in three on another, the total halves but the hourly pace is unchanged. To measure the hours
correctly, put both the opening and closing instants on the same clock (UTC) and subtract. Use the
exchange's local clock to identify which trading day those hours belong to.

Convert the instant to Asia/Seoul rather than adding a fixed number of hours to
the New York clock. An example 09:30–16:00 New York session at UTC−05:00 is
23:30 to 06:00 in Seoul; with UTC−04:00 it is 22:30 to 05:00. In both cases
the Seoul close falls on the following local date, but the session key is still
the New York date. Use that key to join U.S. market data, not the Seoul close date.
An unknown endpoint stays unknown in both displays.
"""

import lab
import yfinance as yf


def fetch():
    meta = yf.Ticker("SPY").get_history_metadata()
    zone = meta.get("exchangeTimezoneName")
    sessions = lab.check(meta.get("tradingPeriods"))[["start", "end"]].tail(5).copy()
    for field in ["start", "end"]:
        sessions[field] = sessions[field].map(
            lambda ts: ts.isoformat(), na_action="ignore"
        )
    return lab.dated(sessions.assign(Zone=zone))


def explore(frame):
    days = lab.daily_panel(frame)
    zones = days["Zone"].unique()
    if len(zones) != 1 or not isinstance(zones[0], str) or not zones[0].strip():
        raise ValueError("need one named exchange timezone for the SPY schedule")
    start = lab.exchange_times(days["start"], zones[0], match_session=True)
    end = lab.exchange_times(days["end"], zones[0], match_session=True)
    if (end <= start).any():
        raise ValueError("regular session end must be later than its start")
    days["start"] = start.map(lambda t: t.isoformat(), na_action="ignore")
    days["end"] = end.map(lambda t: t.isoformat(), na_action="ignore")
    return days.assign(
        **{
            "Regular hours": (end - start).dt.total_seconds() / 3600,
            "Seoul open": start.dt.tz_convert("Asia/Seoul").map(
                lambda t: t.isoformat(), na_action="ignore"
            ),
            "Seoul close": end.dt.tz_convert("Asia/Seoul").map(
                lambda t: t.isoformat(), na_action="ignore"
            ),
        }
    ).reset_index()


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
