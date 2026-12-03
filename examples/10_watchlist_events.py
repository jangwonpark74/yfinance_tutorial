"""Read a watchlist calendar

Can you see which calendar fields Yahoo supplied for each requested ticker?

Create one Tickers object for MSFT and AMZN. Ask for the calendar with two workers rather than firing unbounded parallel requests.
Keep one row for each requested ticker, even when Yahoo returned no event for it. Earnings Date can contain a range, not just one day.
Count the populated date fields. A blank means this response did not supply the field, not that no future event exists.

Replace one ticker with an ETF and run live. Which calendar fields would you expect to be less meaningful for a fund?

Calendars are vendor estimates and can move. Repeated parallel metadata fetches can trigger rate limits; work with short lists.

Theory
------
Think of the watchlist as a form with boxes to fill, not a count of upcoming announcements. An
earnings window with two possible dates fills one box because the date is uncertain. A single
dividend can fill two boxes: the ex-dividend date tells you which buyers qualify, and the payment
date tells you when the cash is due. More filled boxes mean more information, not necessarily more
events.
"""

import pandas as pd
import yfinance as yf
import lab


SYMBOLS = ["MSFT", "AMZN"]
FIELDS = ["Earnings Date", "Ex-Dividend Date", "Dividend Date"]


def date_text(value):
    if isinstance(value, (tuple, list)):
        return " / ".join(str(v) for v in value if pd.notna(v)) or None
    return str(value) if pd.notna(value) else None


def fetch():
    raw = yf.Tickers(SYMBOLS).get_calendar(threads=2)
    table = raw.reindex(index=SYMBOLS, columns=FIELDS)
    table = table.apply(lambda column: column.map(date_text))
    if table.isna().all().all():
        raise ValueError("no watchlist calendar dates were available")
    return table.rename_axis("Ticker").reset_index()


def explore(frame):
    return frame.assign(**{"Date fields supplied": frame[FIELDS].notna().sum(axis=1)})


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
