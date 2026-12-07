"""Score search-news headlines with a transparent abstaining rule

Can a keyword match in a news headline be interpreted as a stock forecast?

Use `yf.Search("Microsoft earnings", news_count=12).news` to find articles. Unlike `Ticker.get_news()`, Search returns flat `uuid`, `providerPublishTime` (Unix seconds), `relatedTickers` and `publisher` fields. Normalize before comparing them.
For explicitly MSFT-tagged headlines, classify positive and negative finance words, leaving negated or conflicting words ambiguous. Export the headline, source, time, tone and signed score with --csv.

Edit a copy of an input headline from “beats estimates” to “does not beat estimates.” Why should the +1 disappear rather than become an automatic −1?

This small English dictionary is an inspectable teaching baseline, not VADER, a language model, entity-aware NLP, an estimate of market sentiment or evidence of profitable trades. Search results may be incomplete, unrelated or duplicated.

Theory
------
The Search API offers a query-based discovery route that is not the same as the ticker's nested news endpoint. Convert its Unix seconds to an explicit UTC instant, retain the link and publisher, and check returned ticker tags before scoring. An article found by searching “Microsoft” is not necessarily about Microsoft's earnings or its share price.

A word like “beats” is assigned +1, while “misses” is −1. The score is missing when the headline supplies no matched word, contains both signs, negates a keyword, or lacks confirmed MSFT association. Missing is not a neutral zero: only the directly matched one-sided language gets a score. Headlines omit context and can quote competitors, so even a positive keyword is not a positive expected return.
"""

from datetime import datetime, timezone

import lab
import yfinance as yf
from news_input import normalize, score, ticker_tag

CAPABILITY = ("Search.news", "Scoped headline tone with abstentions", 34)


def fetch():
    articles = yf.Search(
        "Microsoft earnings",
        max_results=0,
        news_count=12,
        lists_count=0,
        include_cb=False,
    ).news
    return normalize(articles, source="search", observed_at=datetime.now(timezone.utc))


def explore(frame):
    rows = frame.copy()
    tags = rows["Related tickers"].map(ticker_tag)
    labels = [
        score(title) if tag == "tagged" else (tag, None)
        for title, tag in zip(rows["Headline"], tags)
    ]
    rows["Ticker tag"] = tags
    rows["Tone"] = [label for label, _ in labels]
    rows["Score"] = [value for _, value in labels]
    return rows


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
