"""Resolve a company name to a tradable symbol

Which search hit denotes the listing you actually meant?

Search for Toyota with news disabled. Keep the provider’s ranked hits rather than assuming the first is correct.
Expose each symbol, exchange and instrument type side by side.
Mark equity hits for manual review; exchange and listing identity still require a human choice.

Look for the Tokyo listing and a US listing. Why would keeping the company name alone be ambiguous?

A ranked search hit is not proof of identity, liquidity, market-data coverage or historical listing continuity.

Theory
------
**Match the security before using its price.** Start with the symbol, exchange and security
type. An EQUITY result narrows the search, but the same business can have several listings,
currencies and share classes.

Before comparing price with earnings per share, confirm how many underlying shares each quoted
unit represents. Search rank alone cannot establish that match.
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
