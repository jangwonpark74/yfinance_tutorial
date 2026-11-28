"""Build a dividend screen

How do you ask Yahoo for five matching stocks instead of downloading hundreds?

Build a region-equals-US condition and a trailing-dividend-per-share-greater-than-zero condition. Join them with AND.
Submit the query with size=5. Take selected fields from each returned quote, rather than assuming every quote has a name.
Inspect the matching symbols and exchanges. These are five returned matches, not the five highest-yield stocks.

Raise the dividend-per-share threshold and rerun live. Why does filtering on cash per share differ from filtering on yield?

A trailing payment is not a promise of a future dividend. A missing response is not evidence that no companies pay dividends.

Theory
------
The dividend filter is a yes/no historical condition, not an income estimate. For example, a
$10 share that paid $0.50 and a $100 share that paid $1 both pass. Their trailing cash yields
would be 5% and 1% respectively; the filter never performs that division. Taking the first
five matches therefore gives neither the five largest yields nor evidence that any of the
payments will recur.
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
