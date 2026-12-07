"""Audit one observed news snapshot before averaging headline tone

What happens to a headline average if the same story appears twice or lacks a publication time?

Get up to thirty MSFT articles through `Ticker.get_news()`. Record the retrieval instant after the response, alongside each item's UTC publication time and ticker tags.
Within the 24 hours ending at retrieval, keep explicitly MSFT-tagged stories, then deduplicate exactly matching case-insensitive headlines. Count scored and unscored unique titles separately; average only the scored +1 and −1 headlines.

Copy the input, duplicate a positive title under a second publisher, and then remove the negative story's publication time. Which count changes, and why should the average not become a historical trading signal?

This is a one-request descriptive snapshot, not a backtest. The feed is not an exhaustive news database; publication time is not proof of earliest availability, and an average of two keywords has neither statistical precision nor predictive validity.

Theory
------
Suppose four recent items include two copies of “beats estimates,” one “misses estimates,” and one headline without a matched word. There are three distinct titles but only two scored observations: +1 and −1. Their mean is zero, and scored coverage is two out of three. The unscored title must stay in the coverage denominator; the duplicate should not vote twice.

A story's published UTC timestamp must be no later than the instant this snapshot was retrieved and at most 24 hours earlier. This filter avoids counting clearly future or old records in the descriptive window. It does not reconstruct when an earlier researcher first saw the article: a current feed and retrieval timestamp cannot be used to simulate a trade on an earlier publication date.
"""

from datetime import datetime, timedelta, timezone

import lab
import pandas as pd
import yfinance as yf
from news_input import normalize, score, ticker_tag

CAPABILITY = (
    "Ticker.get_news + headline audit",
    "Deduplicated 24-hour tone and coverage",
    33,
)


def fetch():
    articles = yf.Ticker("MSFT").get_news(count=30, tab="news")
    return normalize(articles, source="ticker", observed_at=datetime.now(timezone.utc))


def _utc(value):
    if not isinstance(value, str):
        raise ValueError("need a UTC observation timestamp")
    try:
        stamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError("need a UTC observation timestamp") from exc
    if stamp.utcoffset() != timedelta(0):
        raise ValueError("need a UTC observation timestamp")
    return stamp


def explore(frame):
    observed = frame["Observed UTC"].map(_utc)
    if observed.nunique() != 1:
        raise ValueError("need one UTC observation for this snapshot")
    cutoff = observed.iloc[0]
    published = frame["Published UTC"].map(
        lambda value: _utc(value) if isinstance(value, str) else None
    )
    tagged = frame["Related tickers"].map(ticker_tag).eq("tagged")
    recent = tagged & published.map(
        lambda stamp: stamp is not None
        and cutoff - timedelta(hours=24) <= stamp <= cutoff
    )
    subset = frame.loc[recent].copy()
    subset["Title key"] = subset["Headline"].map(
        lambda title: (
            " ".join(title.casefold().split())
            if isinstance(title, str) and title.strip()
            else None
        )
    )
    # An unnamed story cannot be classified or deduplicated by its headline.
    subset = subset.dropna(subset=["Title key"]).drop_duplicates("Title key")
    tones = subset["Headline"].map(score)
    scores = [value for _, value in tones if value is not None]
    unique = len(subset)
    return pd.DataFrame(
        [
            {
                "Ticker": "MSFT",
                "Observed UTC": cutoff.isoformat(),
                "Items": len(frame),
                "Recent tagged": int(recent.sum()),
                "Unique headlines": unique,
                "Positive": scores.count(1),
                "Negative": scores.count(-1),
                "Unscored": unique - len(scores),
                "Scored coverage %": 100 * len(scores) / unique if unique else None,
                "Mean tone": sum(scores) / len(scores) if scores else None,
            }
        ]
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
