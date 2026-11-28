"""Look up exchange trading hours

When does the regular session begin and end in the exchange’s own timezone?

Request SPY history metadata and read exchangeTimezoneName. Reading this field alone does not require the extra trading-periods request.
Access tradingPeriods when you need session hours. Keep the regular start and end, not premarket and postmarket.
Subtract start from end to measure the scheduled regular session length in hours. A shortened session should have a smaller value.

Compare session lengths across dates. If the sample spans an early close, which row differs?

Do not hard-code New York offsets: daylight saving rules and shortened sessions matter. Provider hours are not an authoritative holiday calendar.

Theory
------
A session has a start instant and an end instant. Subtracting those instants after converting
both to UTC gives elapsed hours, while the exchange zone tells you which local trading day
they belong to. This distinction matters when comparing activity: 600 shares in six hours and
300 in three have the same average trading rate. A half-length session can therefore halve
the daily total without any fall in trading intensity.
"""

import yfinance as yf
import lab


def fetch():
    meta = yf.Ticker("SPY").get_history_metadata()
    zone = meta.get("exchangeTimezoneName")
    sessions = lab.check(meta.get("tradingPeriods"))[["start", "end"]].tail(5).copy()
    for field in ["start", "end"]:
        sessions[field] = sessions[field].map(lambda ts: ts.isoformat())
    return lab.dated(sessions.assign(Zone=zone))


def explore(frame):
    days = lab.daily_panel(frame)
    zones = days['Zone'].unique()
    if len(zones) != 1 or not isinstance(zones[0], str) or not zones[0].strip():
        raise ValueError('need one named exchange timezone for the SPY schedule')
    start = lab.exchange_times(days['start'], zones[0], match_session=True)
    end = lab.exchange_times(days['end'], zones[0], match_session=True)
    if (end <= start).any():
        raise ValueError('regular session end must be later than its start')
    days['start'] = start.map(lambda t: t.isoformat(), na_action='ignore')
    days['end'] = end.map(lambda t: t.isoformat(), na_action='ignore')
    return days.assign(**{'Regular hours': (end - start).dt.total_seconds() / 3600}).reset_index()


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
