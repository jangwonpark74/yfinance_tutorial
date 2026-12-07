"""Contracts for optional LLM news classification and non-executing paper tickets."""

import json
import subprocess
import sys
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import pandas as pd

from examples import llm_news_trading as news

ROOT = Path(__file__).resolve().parents[1]
OBSERVED = "2025-03-07T22:00:00+00:00"
SCORED = "2025-03-07T22:05:00+00:00"
DECISION = "2025-03-07T22:15:00+00:00"


def response(items):
    return {
        "results": [
            {
                "article_id": item["article_id"],
                "relevance": "direct" if item["article_id"] != "c" else "indirect",
                "sentiment": "positive" if item["article_id"] != "c" else "negative",
                "evidence_span": (
                    "beats"
                    if item["article_id"] == "a"
                    else "raises" if item["article_id"] == "b" else "misses"
                ),
            }
            for item in items
        ]
    }


class LlmNewsTrading(unittest.TestCase):
    def test_live_path_wires_yahoo_to_model_then_dated_quote_without_orders(self):
        now = datetime.now(timezone.utc)
        headlines = [
            ("a", "Microsoft beats estimates"),
            ("b", "Microsoft raises outlook"),
            ("c", "Rival misses estimates"),
        ]
        payload = [
            {
                "id": identity,
                "content": {
                    "title": title,
                    "pubDate": (now - timedelta(minutes=2)).isoformat(),
                    "finance": {"stockTickers": [{"symbol": "MSFT"}]},
                },
            }
            for identity, title in headlines
        ]
        with (
            patch.object(news.yf, "Ticker") as factory,
            patch.object(
                news, "call_openai", side_effect=lambda items, **_: response(items)
            ) as model,
        ):
            factory.return_value.get_news.return_value = payload
            factory.return_value.history.return_value = pd.DataFrame(
                {"Close": [100.0]}, index=pd.DatetimeIndex([now])
            )
            rows, ticket = news.live_run(api_key="dummy")
        factory.assert_called_once_with("MSFT")
        factory.return_value.get_news.assert_called_once_with(count=12, tab="news")
        factory.return_value.history.assert_called_once_with(
            period="5d", auto_adjust=False
        )
        model.assert_called_once()
        self.assertEqual(
            rows["LLM sentiment"].tolist(), ["positive", "positive", "negative"]
        )
        self.assertEqual(ticket.loc[0, "Action"], "conditional paper buy")
        self.assertEqual(ticket.loc[0, "Quote session"], now.date().isoformat())
        self.assertGreaterEqual(
            news.utc(ticket.loc[0, "LLM scored UTC"]),
            news.utc(rows.loc[0, "Observed UTC"]),
        )

    def test_structured_request_is_bounded_and_rejects_refusal(self):
        requests = []

        class Reply:
            def __enter__(self):
                return self

            def __exit__(self, *_):
                return False

            def read(self):
                return json.dumps(
                    {
                        "status": "completed",
                        "output": [
                            {
                                "type": "message",
                                "content": [
                                    {
                                        "type": "output_text",
                                        "text": json.dumps(
                                            response([{"article_id": "a"}])
                                        ),
                                    }
                                ],
                            }
                        ],
                    }
                ).encode()

        def opener(request, timeout):
            requests.append(request)
            self.assertEqual(timeout, 30)
            return Reply()

        out = news.call_openai(
            [{"article_id": "a", "headline": "Microsoft beats estimates"}],
            api_key="dummy-key",
            model="gpt-5.4-mini",
            opener=opener,
        )
        self.assertEqual(out["results"][0]["sentiment"], "positive")
        (request,) = requests
        body = json.loads(request.data)
        self.assertEqual(request.full_url, "https://api.openai.com/v1/responses")
        self.assertEqual(request.get_header("Authorization"), "Bearer dummy-key")
        self.assertEqual(body["model"], "gpt-5.4-mini")
        self.assertIs(body["store"], False)
        self.assertEqual(body["text"]["format"]["type"], "json_schema")
        self.assertEqual(body["input"][1]["role"], "user")
        self.assertNotIn("dummy-key", request.data.decode())
        with self.assertRaisesRegex(ValueError, "OPENAI_API_KEY"):
            news.call_openai([], api_key="", model="gpt-5.4-mini", opener=opener)
        with (
            patch.object(news, "call_openai") as client,
            patch.object(news.yf, "Ticker") as ticker,
        ):
            with patch.dict("os.environ", {"OPENAI_API_KEY": ""}):
                with self.assertRaisesRegex(ValueError, "OPENAI_API_KEY"):
                    news.live_run()
            client.assert_not_called()
            ticker.assert_not_called()

    def test_response_requires_completed_text_and_exact_article_evidence(self):
        frame = news.practice_news()

        def classify(reply):
            return news.classify_news(
                frame, responder=lambda _: reply, scored_at=SCORED
            )

        valid = response(
            [{"article_id": "a"}, {"article_id": "b"}, {"article_id": "c"}]
        )
        self.assertEqual(classify(valid).loc[0, "LLM sentiment"], "positive")
        state = {"responded": False}

        def observed_reply(items):
            state["responded"] = True
            return response(items)

        rows = news.classify_news(
            frame,
            responder=observed_reply,
            scored_at=lambda: SCORED if state["responded"] else OBSERVED,
        )
        self.assertEqual(rows.loc[0, "Scored UTC"], SCORED)
        for invalid in (
            {"results": valid["results"][:2]},
            {"results": [valid["results"][0]] * 3},
            {
                "results": [
                    {**item, "evidence_span": "invented"} for item in valid["results"]
                ]
            },
            {"results": [{**item, "sentiment": "BUY"} for item in valid["results"]]},
        ):
            with self.subTest(reply=invalid), self.assertRaisesRegex(ValueError, "LLM"):
                classify(invalid)
        with self.assertRaisesRegex(ValueError, "incomplete"):
            news.parse_response({"status": "incomplete", "output": []})
        with self.assertRaisesRegex(ValueError, "refusal"):
            news.parse_response(
                {"status": "completed", "output": [{"content": [{"type": "refusal"}]}]}
            )

    def test_scope_dedup_time_and_budget_reject_future_or_unrelated_news(self):
        frame = news.practice_news()
        extra = frame.iloc[[0]].copy()
        extra.loc[extra.index[0], "Article ID"] = "duplicate"
        extra.loc[extra.index[0], "Headline"] = " MICROSOFT  beats estimates "
        extra = extra.reset_index(drop=True)
        invalid = frame.iloc[[0]].copy()
        invalid.loc[invalid.index[0], "Article ID"] = "future"
        invalid.loc[invalid.index[0], "Published UTC"] = "2025-03-07T22:01:00Z"
        invalid = invalid.reset_index(drop=True)
        scored = news.classify_news(
            pd.concat([frame, extra, invalid], ignore_index=True),
            responder=response,
            scored_at=SCORED,
        )
        self.assertEqual(
            scored["Status"].tolist(),
            ["scored", "scored", "scored", "duplicate", "future publication"],
        )
        ticket = news.paper_ticket(
            scored,
            quote_usd=100,
            quote_at="2025-03-07T22:10:00Z",
            quote_session="2025-03-07",
            decision_at=DECISION,
        )
        self.assertEqual(ticket.loc[0, "Action"], "conditional paper buy")
        self.assertEqual(ticket.loc[0, "Max shares"], 9)
        self.assertEqual(ticket.loc[0, "Positive direct"], 2)
        self.assertEqual(ticket.loc[0, "Negative direct"], 0)
        self.assertEqual(ticket.loc[0, "Limit USD"], 102)
        self.assertLessEqual(ticket.loc[0, "Modeled entry USD"], 1000)
        changed = scored.copy()
        changed.loc[1, "LLM sentiment"] = "negative"
        self.assertEqual(
            news.paper_ticket(
                changed,
                quote_usd=100,
                quote_at=DECISION,
                quote_session="2025-03-07",
                decision_at=DECISION,
            ).loc[0, "Action"],
            "no paper order",
        )
        with self.assertRaisesRegex(ValueError, "before the LLM"):
            news.paper_ticket(
                scored,
                quote_usd=100,
                quote_at=OBSERVED,
                quote_session="2025-03-07",
                decision_at=OBSERVED,
            )
        self.assertEqual(
            news.paper_ticket(
                scored,
                quote_usd=100,
                quote_at=DECISION,
                quote_session="2025-03-07",
                decision_at="2025-03-09T22:00:00Z",
            ).loc[0, "Action"],
            "no paper order",
        )
        self.assertEqual(
            news.paper_ticket(
                scored,
                quote_usd=100,
                quote_at=DECISION,
                quote_session="2025-03-01",
                decision_at=DECISION,
            ).loc[0, "Action"],
            "no paper order",
        )

    def test_practice_cli_is_explicitly_synthetic_and_exports_both_artifacts(self):
        with TemporaryDirectory() as directory:
            articles = Path(directory) / "labels.csv"
            ticket = Path(directory) / "ticket.csv"
            proc = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "examples/llm_news_trading.py"),
                    "--practice",
                    "--csv",
                    str(articles),
                    "--ticket-csv",
                    str(ticket),
                ],
                cwd=ROOT,
                capture_output=True,
                text=True,
                check=True,
                timeout=30,
            )
            self.assertIn(
                "Synthetic classroom labels; no LLM or market request", proc.stdout
            )
            scored = pd.read_csv(articles)
            plan = pd.read_csv(ticket)
            self.assertEqual(scored.loc[0, "Model"], "Synthetic classroom annotation")
            self.assertEqual(plan.loc[0, "Action"], "conditional paper buy")
            self.assertEqual(plan.loc[0, "Max shares"], 9)
            self.assertNotIn("Source mode", plan)
