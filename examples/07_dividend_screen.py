"""Build a dividend screen

How do you ask Yahoo for five matching stocks instead of downloading hundreds?

Build a region-equals-US condition and a trailing-dividend-per-share-greater-than-zero condition. Join them with AND.
Submit the query with size=5. Take selected fields from each returned quote, rather than assuming every quote has a name.
Inspect the matching symbols and exchanges. These are five returned matches, not the five highest-yield stocks.

Raise the dividend-per-share threshold and rerun live. Why does filtering on cash per share differ from filtering on yield?

A trailing payment is not a promise of a future dividend. A missing response is not evidence that no companies pay dividends.
"""

import pandas as pd
import yfinance as yf
import lab


def fetch():
    Q = yf.EquityQuery
    query = Q(
        "and",
        [Q("eq", ["region", "us"]), Q("gt", ["dividendpershare.lasttwelvemonths", 0])],
    )
    quotes = yf.screen(query, size=5)["quotes"]
    return pd.DataFrame(quotes).reindex(columns=["symbol", "shortName", "exchange"])


def explore(frame):
    return frame.rename(
        columns={"symbol": "Symbol", "shortName": "Name", "exchange": "Exchange"}
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
