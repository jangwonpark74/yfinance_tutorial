"""Look up exchange trading hours

When does the regular session begin and end in the exchange’s own timezone?

Request SPY history metadata and read exchangeTimezoneName. Reading this field alone does not require the extra trading-periods request.
Access tradingPeriods when you need session hours. Keep the regular start and end, not premarket and postmarket.
Subtract start from end to measure the scheduled regular session length in hours. A shortened session should have a smaller value.

Compare session lengths across dates. If the sample spans an early close, which row differs?

Do not hard-code New York offsets: daylight saving rules and shortened sessions matter. Provider hours are not an authoritative holiday calendar.
"""

import pandas as pd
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
    start = pd.to_datetime(frame["start"], utc=True)
    end = pd.to_datetime(frame["end"], utc=True)
    return frame.assign(**{"Regular hours": (end - start).dt.total_seconds() / 3600})


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
