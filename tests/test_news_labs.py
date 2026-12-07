"""Offline contracts for the two yfinance news payloads and conservative tone."""

import unittest
from datetime import datetime, timezone
from unittest.mock import patch

import pandas as pd
from test_course import EXAMPLES, load

from examples import news_input

OBSERVED = datetime(2026, 12, 6, 22, 0, tzinfo=timezone.utc)


class NewsLabs(unittest.TestCase):
    def test_ticker_payload_keeps_identity_links_tags_and_utc_publication(self):
        rows = news_input.normalize(
            [
                {
                    "id": "a1",
                    "content": {
                        "title": "Microsoft beats estimates",
                        "pubDate": "2026-12-06T16:00:00-05:00",
                        "provider": {"displayName": "Wire"},
                        "canonicalUrl": {"url": "https://example.com/a1"},
                        "finance": {
                            "stockTickers": [{"symbol": "MSFT"}, {"symbol": "AAPL"}]
                        },
                    },
                },
                {"id": "a2", "content": {"title": "Other story"}},
            ],
            source="ticker",
            observed_at=OBSERVED,
        )
        self.assertEqual(rows.loc[0, "Published UTC"], "2026-12-06T21:00:00+00:00")
        self.assertEqual(rows.loc[0, "Related tickers"], "MSFT, AAPL")
        self.assertEqual(rows.loc[0, "Article ID"], "a1")
        self.assertEqual(rows.loc[0, "Link"], "https://example.com/a1")
        self.assertTrue(pd.isna(rows.loc[1, "Published UTC"]))
        self.assertTrue(pd.isna(rows.loc[1, "Related tickers"]))
        self.assertEqual(rows.loc[0, "Observed UTC"], OBSERVED.isoformat())

    def test_search_payload_uses_epoch_seconds_and_requires_real_news(self):
        rows = news_input.normalize(
            [
                {
                    "uuid": "b1",
                    "title": "Microsoft misses guidance",
                    "providerPublishTime": 1796591118,
                    "publisher": "Wire",
                    "link": "https://example.com/b1",
                    "relatedTickers": ["MSFT"],
                }
            ],
            source="search",
            observed_at=OBSERVED,
        )
        self.assertEqual(rows.loc[0, "Published UTC"], "2026-12-06T21:05:18+00:00")
        self.assertEqual(rows.loc[0, "Publisher"], "Wire")
        self.assertEqual(rows.loc[0, "Related tickers"], "MSFT")
        with self.assertRaisesRegex(ValueError, "no news"):
            news_input.normalize([], source="search", observed_at=OBSERVED)
        with self.assertRaisesRegex(ValueError, "unknown news source"):
            news_input.normalize([{}], source="typo", observed_at=OBSERVED)
        with self.assertRaisesRegex(ValueError, "UTC observation"):
            news_input.normalize(
                [{}], source="ticker", observed_at=OBSERVED.replace(tzinfo=None)
            )

    def test_actual_fetch_functions_call_the_documented_provider_interfaces(self):
        ticker = load(EXAMPLES / "221_ticker_news.py")
        search = load(EXAMPLES / "222_search_sentiment.py")
        payload = [{"id": "a1", "content": {"title": "Microsoft beats estimates"}}]
        with patch.object(ticker.yf, "Ticker") as client:
            client.return_value.get_news.return_value = payload
            self.assertEqual(
                ticker.fetch().loc[0, "Headline"], "Microsoft beats estimates"
            )
            client.assert_called_once_with("MSFT")
            client.return_value.get_news.assert_called_once_with(count=12, tab="news")
        with patch.object(search.yf, "Search") as client:
            client.return_value.news = [{"uuid": "s1", "title": "Microsoft misses"}]
            self.assertEqual(search.fetch().loc[0, "Article ID"], "s1")
            self.assertEqual(client.call_args.args, ("Microsoft earnings",))
            self.assertEqual(client.call_args.kwargs["news_count"], 12)
            self.assertEqual(client.call_args.kwargs["max_results"], 0)

    def test_headline_tone_abstains_on_ambiguity_and_keeps_ticker_scope(self):
        news = load(EXAMPLES / "222_search_sentiment.py")
        frame = pd.DataFrame(
            {
                "Article ID": ["a", "b", "c", "d", "e", "f"],
                "Headline": [
                    "Microsoft beats estimates",
                    "Microsoft misses estimates",
                    "Microsoft beats but cuts forecast",
                    "Microsoft does not beat estimates",
                    "Microsoft updates product",
                    None,
                ],
                "Related tickers": ["MSFT", "MSFT", "MSFT", "MSFT", "AAPL", None],
            }
        )
        rows = news.explore(frame)
        self.assertEqual(
            rows["Tone"].tolist(),
            [
                "positive",
                "negative",
                "mixed",
                "ambiguous",
                "other ticker",
                "unverified ticker",
            ],
        )
        self.assertEqual(rows.loc[:1, "Score"].tolist(), [1.0, -1.0])
        self.assertTrue(rows.loc[2:, "Score"].isna().all())
        self.assertEqual(
            news_input.score("The company reports earnings"), ("unscored", None)
        )

    def test_snapshot_summary_counts_unique_recent_eligible_items_not_articles(self):
        summary = load(EXAMPLES / "223_news_snapshot.py")
        frame = pd.DataFrame(
            {
                "Article ID": ["a", "b", "c", "d", "e", "f", "g", "h"],
                "Headline": [
                    "Microsoft beats estimates",
                    "  MICROSOFT  beats estimates ",
                    "Microsoft misses estimates",
                    "Microsoft beats estimates",
                    "Microsoft beats estimates",
                    "Microsoft beats estimates",
                    "Microsoft updates product",
                    "Unrelated company surges",
                ],
                "Publisher": [
                    "Wire",
                    "Other",
                    "Wire",
                    "Wire",
                    "Wire",
                    "Wire",
                    "Wire",
                    "Wire",
                ],
                "Published UTC": [
                    "2026-12-06T21:00:00Z",
                    "2026-12-06T21:01:00Z",
                    "2026-12-06T20:00:00Z",
                    "2026-12-05T20:00:00Z",
                    "2026-12-06T22:01:00Z",
                    None,
                    "2026-12-06T21:30:00Z",
                    "2026-12-06T21:30:00Z",
                ],
                "Related tickers": ["MSFT"] * 7 + ["AAPL"],
                "Observed UTC": [OBSERVED.isoformat()] * 8,
            }
        )
        rows = summary.explore(frame).iloc[0]
        self.assertEqual(rows["Items"], 8)
        self.assertEqual(rows["Recent tagged"], 4)
        self.assertEqual(rows["Unique headlines"], 3)
        self.assertEqual(rows["Positive"], 1)
        self.assertEqual(rows["Negative"], 1)
        self.assertEqual(rows["Unscored"], 1)
        self.assertEqual(rows["Scored coverage %"], 200 / 3)
        self.assertEqual(rows["Mean tone"], 0)
        self.assertEqual(rows["Observed UTC"], OBSERVED.isoformat())
        self.assertTrue(
            pd.isna(
                summary.explore(frame.assign(**{"Related tickers": "AAPL"})).iloc[0][
                    "Mean tone"
                ]
            )
        )
        with self.assertRaisesRegex(ValueError, "UTC observation"):
            summary.explore(frame.assign(**{"Observed UTC": "2026-12-06T22:00:00"}))

    def test_classroom_inputs_and_saved_replays_stay_independent(self):
        from lab import evaluate

        from examples.practice_data import practice_frame

        for number in (221, 222, 223):
            (path,) = EXAMPLES.glob(f"{number}_*.py")
            module = load(path)
            with self.subTest(number=number):
                with patch.object(
                    module, "fetch", side_effect=AssertionError("network")
                ):
                    classroom, _, mode = evaluate(
                        path, module.fetch, module.explore, practice=True
                    )
                    historical, _, source = evaluate(path, module.fetch, module.explore)
                self.assertGreater(len(classroom), 0)
                self.assertGreater(len(historical), 0)
                self.assertEqual(mode, "Original synthetic teaching data")
                self.assertEqual(source, "Saved Yahoo sample")
                self.assertFalse(practice_frame(number).equals(historical))
