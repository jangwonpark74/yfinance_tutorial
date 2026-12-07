"""Normalize yfinance's distinct ticker and search news payloads for replay."""

import re
from datetime import datetime, timezone

import pandas as pd

POSITIVE = {
    "beat",
    "beats",
    "gain",
    "gains",
    "growth",
    "profit",
    "profits",
    "raise",
    "raises",
    "raised",
    "surge",
    "surges",
    "upgrade",
    "upgrades",
}
NEGATIVE = {
    "cut",
    "cuts",
    "downgrade",
    "downgrades",
    "drop",
    "drops",
    "fall",
    "falls",
    "loss",
    "losses",
    "miss",
    "misses",
    "slump",
    "slumps",
}
NEGATIONS = {"no", "not", "never", "without"}


def _text(value):
    return value.strip() or None if isinstance(value, str) else None


def _published(value, *, epoch=False):
    """Leave an absent or invalid provider time missing; never substitute fetch time."""
    try:
        if epoch:
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                return None
            stamp = datetime.fromtimestamp(value, timezone.utc)
        else:
            stamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
            if stamp.tzinfo is None:
                return None
        return stamp.astimezone(timezone.utc).isoformat()
    except (AttributeError, OverflowError, TypeError, ValueError):
        return None


def normalize(articles, *, source, observed_at):
    """Keep every provider item, its UTC publication and the later retrieval instant."""
    if source not in {"ticker", "search"}:
        raise ValueError("unknown news source")
    if observed_at.tzinfo is None or observed_at.utcoffset() is None:
        raise ValueError("need a UTC observation time")
    if not articles:
        raise ValueError(
            "no news items returned; an empty result is not a neutral tone"
        )
    observed = observed_at.astimezone(timezone.utc).isoformat()
    rows = []
    for article in articles:
        if not isinstance(article, dict):
            raise ValueError("news item must be an object")
        if source == "ticker":
            content = article.get("content") or {}
            if not isinstance(content, dict):
                raise ValueError("news content must be an object")
            provider = content.get("provider") or {}
            url = content.get("canonicalUrl") or content.get("clickThroughUrl") or {}
            finance = content.get("finance") or {}
            tags = finance.get("stockTickers") if isinstance(finance, dict) else None
            names = (
                [tag.get("symbol") for tag in tags if isinstance(tag, dict)]
                if isinstance(tags, list)
                else None
            )
            values = (
                article.get("id") or content.get("id"),
                content.get("title"),
                provider.get("displayName") if isinstance(provider, dict) else None,
                _published(content.get("pubDate")),
                url.get("url") if isinstance(url, dict) else None,
                names,
            )
        else:
            values = (
                article.get("uuid"),
                article.get("title"),
                article.get("publisher"),
                _published(article.get("providerPublishTime"), epoch=True),
                article.get("link"),
                article.get("relatedTickers"),
            )
        identity, title, publisher, published, link, tags = values
        if tags is not None and not isinstance(tags, list):
            tags = None
        rows.append(
            {
                "Article ID": _text(identity),
                "Headline": _text(title),
                "Publisher": _text(publisher),
                "Published UTC": published,
                "Link": _text(link),
                "Related tickers": (
                    ", ".join(
                        tag for tag in tags if isinstance(tag, str) and tag.strip()
                    )
                    if tags is not None
                    else None
                ),
                "Observed UTC": observed,
            }
        )
    return pd.DataFrame(rows)


def ticker_tag(value, ticker="MSFT"):
    """A search match is not proof that the article is about the stock."""
    if not isinstance(value, str):
        return "unverified ticker"
    return (
        "tagged"
        if ticker in {part.strip() for part in value.split(",")}
        else "other ticker"
    )


def score(headline):
    """A transparent headline-word baseline, not a sentiment model or forecast."""
    if not isinstance(headline, str) or not headline.strip():
        return "unscored", None
    words = re.findall(r"[a-z]+(?:'[a-z]+)?", headline.lower())
    signals = []
    for index, word in enumerate(words):
        if word in POSITIVE or word in NEGATIVE:
            if any(
                neg in NEGATIONS or neg.endswith("n't")
                for neg in words[max(0, index - 3) : index]
            ):
                return "ambiguous", None
            signals.append(1 if word in POSITIVE else -1)
    if not signals:
        return "unscored", None
    if min(signals) != max(signals):
        return "mixed", None
    return ("positive", 1) if signals[0] > 0 else ("negative", -1)
