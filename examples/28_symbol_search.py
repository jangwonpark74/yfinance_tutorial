"""Resolve a company name to a tradable symbol

Which search hit denotes the listing you actually meant?

Search for Toyota with news disabled. Keep the provider’s ranked hits rather than assuming the first is correct.
Expose each symbol, exchange and instrument type side by side.
Mark equity hits for manual review; exchange and listing identity still require a human choice.

Look for the Tokyo listing and a US listing. Why would keeping the company name alone be ambiguous?

A ranked search hit is not proof of identity, liquidity, market-data coverage or historical listing continuity.

Theory
------
A search term identifies a business imperfectly; an investable price belongs to a particular
listing. Two results for the same company can trade on different exchanges, in different
currencies or in different share units. An EQUITY flag narrows the instrument type but does
not resolve those distinctions. Verify the symbol and exchange before joining its price to
fundamentals; a top search rank cannot make a wrong join valid.
"""

import pandas as pd
import yfinance as yf
import lab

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
