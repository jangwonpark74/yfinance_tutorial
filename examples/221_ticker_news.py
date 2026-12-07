"""Read ticker-linked news without losing article provenance

What does `Ticker.get_news()` actually return for a stock?

Request twelve MSFT news items. Keep the article ID, headline, publisher, canonical link, UTC publication time, ticker tags and later retrieval time as separate columns.
Inspect which articles are explicitly tagged MSFT. A missing publication time or ticker list is unknown, not a zero or a confirmed non-match.

On a copied input, remove one article's `Related tickers` cell. Does its ticker status become “other ticker,” or “unverified ticker”?

Yahoo's latest-news feed is a snapshot, not a complete historical archive. A ticker tag indicates association, not the direction of any effect on Microsoft shares.

Theory
------
A news feed is a list of articles, not a price series. The 1.8.0 ticker endpoint nests useful fields under `content`, including `pubDate` and `finance.stockTickers`. Keep both the article's claimed publication time and the instant when your own request observed it. Publishing at 21:00 UTC and collecting at 22:00 UTC does not establish that you could have traded at 21:00 UTC.

A ticker query may return a story about several companies. Mark an article “tagged” only if its returned ticker list contains the exact instrument. If no list was supplied, say “unverified ticker”; if a supplied list excludes it, say “other ticker.” Neither the count nor its order measures investor opinion.
"""

from datetime import datetime, timezone

import lab
import yfinance as yf
from news_input import normalize, ticker_tag

CAPABILITY = ("Ticker.get_news", "Dated article and ticker-tag audit", 33)


def fetch():
    articles = yf.Ticker("MSFT").get_news(count=12, tab="news")
    return normalize(articles, source="ticker", observed_at=datetime.now(timezone.utc))


def explore(frame):
    rows = frame.copy()
    rows["Ticker tag"] = rows["Related tickers"].map(ticker_tag)
    return rows


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
