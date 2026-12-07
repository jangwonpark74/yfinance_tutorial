# Supplemental lab: LLM news review → conditional paper ticket

**Question.** Can a structured LLM reading of a *current* MSFT headline snapshot produce an auditable paper idea without treating a headline as a trade or a return forecast?

Start with [Lab 221](../lessons/221_ticker_news.html) for the nested ticker-news payload, [Lab 222](../lessons/222_search_sentiment.html) for a tiny keyword baseline, and [Lab 223](../lessons/223_news_snapshot.html) for the 24-hour coverage audit. This optional extension is **not** in the numbered offline replay: a real LLM request needs an API credential and incurs provider usage. Its default classroom run uses **invented labels**, never a fabricated API result. See the [runnable source](../examples/llm_news_trading.py) and [offline regressions](../tests/test_llm_news_trading.py).

## Run the two examples

From the checkout (or the extracted student ZIP), after installing the locked dependencies:

```sh
make llm-news-practice
.venv/bin/python examples/llm_news_trading.py --practice-veto
```

The first run writes `output/llm_news_practice.csv` (all input rows, statuses, labels and evidence) and `output/llm_paper_ticket_practice.csv` (one non-executing decision row). The second changes a fictional MSFT headline from **raises outlook** to **cuts outlook**. It should change the conditional paper buy into **no paper order** without changing the hypothetical price. Both use a $100 **fictional** reference close and explicitly identify their labels as synthetic classroom annotations. No Yahoo or OpenAI call occurs.

For a **real** request, configure `OPENAI_API_KEY` securely in the process environment, then run:

```sh
make llm-news-live
# Or, if you deliberately want local artifacts:
.venv/bin/python examples/llm_news_trading.py --live \
  --csv output/llm_news_live.csv --ticket-csv output/llm_paper_ticket_live.csv
```

Do not pass a key as a command-line argument or store it in a lesson sample. If the key is absent, the command fails *before* contacting Yahoo; there is no synthetic fallback. A successful run still produces **no broker order**. It asks `Ticker.get_news(count=12, tab="news")` for MSFT, then asks the OpenAI [Responses API](https://developers.openai.com/api/docs/guides/structured-outputs?api-mode=responses) to return a strict JSON schema: exactly one article ID, relevance (`direct`, `indirect`, `unrelated`, `uncertain`), tone (`positive`, `negative`, `mixed`, `unclear`) and an exact headline evidence span per selected title. The default [GPT-5.4 mini model](https://developers.openai.com/api/docs/models/gpt-5.4-mini) is overridable with `--model`. Only article IDs and headlines, not article bodies or links, are sent to the model; `store: false` is requested. Read the provider's privacy, data-use and pricing terms before sending headlines.

The code checks the response for completeness, refusal, duplicate or unknown IDs, unsupported labels and directional evidence absent from the title. A failed model call cannot become “neutral” sentiment. It scores at most six unique, MSFT-tagged headlines claimed published within the 24 hours *before the Yahoo retrieval*. Publication, retrieval, **model completion**, quote observation, quote's exchange session and paper decision are separate clocks. A ticker tag alone does not prove direct MSFT relevance; the model's `relevance` is an auditable, fallible judgment rather than an order instruction.

## Trace the paper-only decision

The *fixed Python rule*, not the LLM, requires at least two **direct-positive** headlines, no direct-negative headline, a news retrieval within 24 hours of the decision, and an MSFT Close whose reported session is no more than four calendar days old. Unknown, indirect and mixed labels do not vote. A stale quote or late model score blocks the worksheet. The rule specifies a conditional **next eligible open** idea, **not** a dated next-session fill, backtest, broker order or automatic portfolio reallocation; an independent exchange calendar and auction/quote checks would be needed for execution.

In the fictional positive case, a $100 close gives a $102.00 limit (2% above the reference). At 5 basis points per side, buying at that limit costs $102.051 per share. A modeled exit 5% below the limit is $96.90; after the exit fee, the modeled loss is $5.19945 per share. The paper rule limits entry notional to $1,000 and loss at this assumed exit to $50, so the whole-share request is **nine shares**: modeled entry cash $918.459 and modeled loss $46.79505. This exit is **not a guaranteed stop fill**, a maximal loss, or a price forecast. In the veto case the direct-negative headline forces zero shares despite the same quote.

## Exercise and caveats

1. Run `--practice` and `--practice-veto`. Explain which `LLM sentiment` changes and why the fixed gate changes; verify that the indirect rival item remains excluded.
2. In an **edited copy** of the script's fictional `practice_news()` input, move one publication after observation, or duplicate a title under another ID. The `Status` column should show `future publication` or `duplicate`; neither should be sent to the model. Keep the original classroom answer key unchanged.
3. Change one direct-positive label to `unclear` with empty evidence. Does the policy withhold a paper idea when only one direct-positive remains?

This is **not a historical sentiment backtest**. The current Yahoo feed is partial, may syndicate rewritten stories, and does not supply reliable first-availability history. The model may misread sarcasm, negation, competitors, or article context; a quoted span validates *where* a label came from, not *whether it is correct*. The fixed threshold and cost/risk assumptions have not been trained or independently validated. Preserve future prospective snapshots and measure a same-calendar, fee-aware benchmark before making any claim of predictive skill. No part of this lab is investment advice.
