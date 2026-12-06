"""Resolve a company name to a tradable symbol

Which search hit denotes the listing you actually meant?

Search for Toyota with news disabled. Keep the provider’s ranked hits rather than assuming the first is correct.
Expose each symbol, exchange and instrument type side by side.
Mark equity hits for manual review; exchange and listing identity still require a human choice.

Look for the Tokyo listing and a US listing. Why would keeping the company name alone be ambiguous?

A ranked search hit is not proof of identity, liquidity, market-data coverage or historical listing continuity.

Theory
------
Finding the right company is only the first step to finding a price. The same business can have
listings on different exchanges, quoted in different currencies or representing different numbers of
underlying shares. An EQUITY label tells you that a result is stock, not that it is the listing you
want. Check the symbol and exchange before attaching a price to the company's earnings. A high
search rank is no substitute for that match.
"""

import lab
import pandas as pd
import yfinance as yf

CAPABILITY = ("yf.Search", "Listing identity candidates", 1)


def fetch():
    hits = yf.Search("Toyota", max_results=8, news_count=0).quotes
    return lab.check(pd.DataFrame(hits)).reindex(
        columns=["symbol", "shortname", "exchange", "quoteType"]
    )


def explore(frame):
    rows = frame.copy()
    rows.insert(0, "Search rank", range(1, len(rows) + 1))
    rows["Equity candidate"] = (
        rows["quoteType"].eq("EQUITY").where(rows["quoteType"].notna())
    )
    return rows


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
