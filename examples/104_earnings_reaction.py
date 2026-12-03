r"""Did an earnings beat survive the next opening bell?

Before holding MSFT through earnings, compare what it reported with how its shares actually opened relative to QQQ.

Align the earnings timestamps to New York dates. Use the supplied session close and next scheduled date when both calendar fields are present.
Otherwise the live and historical inputs use a 16:00 screen and the next observed date. For supplied schedules, retain release/close timestamp ties but withhold their gaps. Subtract QQQ's gap in percentage points, not dollars.

Find a beat that did not outperform QQQ at the open, if one exists. Which missing evidence would you check in the earnings release before blaming guidance?

These are retrospective associations. Without explicit calendar fields, the fixed 16:00 screen misses earlier after-close releases on shortened sessions, and the next observed row can skip an omitted session. Supplied dates are checked for consistency, not verified against an exchange calendar. Verify the release timestamp independently. QQQ contains MSFT, and subtracting its gap does not isolate the effect of earnings.

Theory
------
When earnings arrive after trading closes, compare the last close before the announcement with the
next session's open. Comparing quarter-end prices instead would mix the news with months of
unrelated trading. If the stock opens 2% lower while QQQ opens 3% lower, shareholders lost money
even though the stock did one percentage point better than the benchmark. This simple subtraction
assumes one-for-one benchmark sensitivity. It can't tell you how much of the move came from the EPS
surprise, guidance, or other overnight news.

The optional offline case separates benchmark subtraction from a fitted market
model. On four earlier sessions, pair the fictional stock and benchmark
close-to-next-open returns for the same overnight windows. Let \(x\) be the
benchmark gap and \(y\) the stock gap, both in percent. Fit only those earlier
pairs, never the event itself:
\[
\hat\beta=\frac{\sum_i(x_i-\bar x)(y_i-\bar y)}{\sum_i(x_i-\bar x)^2},
\qquad
\hat\alpha=\bar y-\hat\beta\bar x.
\]
The case gives an intercept of zero and a slope of 1.5. If the event stock
gap is −4% and the benchmark gap is −3%, one-for-one subtraction gives −1
percentage point. The model instead expects −4.5%, giving a residual of
+0.5 percentage points:
\[
y_0-x_0=-1,\qquad
y_0-(\hat\alpha+\hat\beta x_0)=+0.5.
\]
Run `uv run --offline --no-sync python examples/104_earnings_reaction.py --market-model-case`
and reconcile both signs. The stock still fell in absolute terms. Neither
calculation isolates the earnings effect; the residual depends on the model
and benchmark. Four pairs make the arithmetic checkable, not the estimate
reliable. The −3% benchmark move is also outside the four-pair training
range, so the prediction extrapolates. For real research, justify the
pre-event window, benchmark and uncertainty before interpreting the residual.

The synthetic edition supplies `Session close` (an offset-aware timestamp) and
`Next scheduled session` (a New York date). The invented November 28 report at
13:05 follows the 13:00 Thanksgiving-week close. The next scheduled open is on
December 1, not the next row with a usable price. See Nasdaq's November 2025
holiday notice: https://m.nasdaqtrader.com/TraderNews.aspx?id=ETA2025-92
In an input copy, change the report to 12:55 and confirm it drops out. Then
restore 13:05, remove the entire December 1 price row, and confirm the report
remains visible with no gap rather than using the December 2 bar. With
December 1 present, entering December 2 as the next scheduled date is
rejected because it skips an observed session. Try 13:00
exactly with the December 1 prices restored. The EPS surprise stays visible,
but equal reported timestamps do not tell you whether the closing mark saw
the release. The gap is withheld even with both price legs. A finer timestamp
or an independent sequence of events would be needed to resolve the order.
This exact-timestamp rule uses the supplied schedule; the legacy 16:00 screen
remains an approximation.
"""

import sys

import lab
import pandas as pd
import yfinance as yf

CAPABILITY = (
    "get_earnings_dates + yf.download",
    "Reported EPS versus benchmark-relative opening gap",
    2,
)


def fetch():
    events = lab.check(yf.Ticker("MSFT").get_earnings_dates(limit=12)).copy()
    times = events.index.tz_convert("America/New_York")
    events["Event time"] = [t.isoformat() for t in times]
    events.index = times.strftime("%Y-%m-%d")
    end = pd.Timestamp.now(tz="America/New_York").normalize()
    bars = lab.check(
        yf.download(
            ["MSFT", "QQQ"],
            start=(end - pd.DateOffset(years=1)).date(),
            end=end.date(),
            auto_adjust=True,
            group_by="column",
            threads=False,
            progress=False,
        )
    )
    prices = pd.DataFrame(
        {
            f"{ticker} {field}": bars[field][ticker]
            for ticker in ("MSFT", "QQQ")
            for field in ("Open", "Close")
        }
    )
    return lab.dated(prices).join(
        events[["Event time", "EPS Estimate", "Reported EPS"]],
        on="Date",
        validate="one_to_one",
    )


def explore(frame):
    days = lab.daily_panel(frame)
    release = lab.exchange_times(
        days["Event time"], "America/New_York", match_session=True
    )
    reports = release.notna() & days["Reported EPS"].notna()
    fields = {"Session close", "Next scheduled session"}
    supplied = fields.intersection(days.columns)
    if supplied and supplied != fields:
        raise ValueError("provide both Session close and Next scheduled session")
    close_tie = pd.Series(False, index=days.index)
    next_observed = days.index.to_series().shift(-1)
    if supplied:
        close_at = lab.exchange_times(
            days["Session close"], "America/New_York", match_session=True
        )
        next_session = days["Next scheduled session"]
        specified = next_session.notna() | close_at.notna()
        valid_date = lab.valid_session_dates(next_session)
        valid_next = valid_date & next_session.where(valid_date).gt(
            days.index.to_series()
        )
        if ((specified | reports) & (close_at.isna() | ~valid_next)).any():
            raise ValueError(
                "a scheduled report needs a session close and a valid later next session"
            )
        skipped = valid_next & next_session.gt(next_observed)
        if skipped.any():
            date = days.index[skipped][0]
            raise ValueError(
                f"next scheduled session for {date} skips observed session {next_observed.at[date]}"
            )
        close_tie = reports & release.eq(close_at)
        keep = reports & release.ge(close_at)
    else:
        # Legacy approximation: shift the observed panel, never the selected reports.
        next_session = next_observed
        keep = reports & (release.dt.hour >= 16) & next_session.notna()
    estimate = days["EPS Estimate"]
    result = pd.DataFrame(
        {
            "Next session": next_session,
            "EPS surprise %": 100
            * (days["Reported EPS"] - estimate)
            / estimate.abs().where(estimate != 0),
        }
    )
    for ticker in ("MSFT", "QQQ"):
        close = lab.usable_prices(days[f"{ticker} Close"])
        observed_opens = lab.usable_prices(days[f"{ticker} Open"])
        opening = next_session.map(observed_opens)
        result[f"{ticker} gap %"] = (100 * (opening / close - 1)).mask(close_tie)
    result["Relative gap pp"] = result["MSFT gap %"] - result["QQQ gap %"]
    if supplied:
        result["Calendar basis"] = "Supplied schedule"
        result["Gap status"] = "Calculated"
        result.loc[result["Relative gap pp"].isna(), "Gap status"] = (
            "Missing or unusable price"
        )
        result.loc[~next_session.isin(days.index), "Gap status"] = (
            "Missing scheduled opening row"
        )
        result.loc[close_tie, "Gap status"] = "Release/close order unresolved"
    return lab.check(result.loc[keep]).sort_index(ascending=False).reset_index()


def market_model_case():
    """Fit a one-factor model to historical pairs, then score an unseen synthetic event."""
    pre_event = pd.DataFrame(
        {
            "Benchmark overnight %": [-2.0, -1.0, 1.0, 2.0],
            "Stock overnight %": [-2.9, -1.7, 1.7, 2.9],
        },
        index=pd.Index([-4, -3, -2, -1], name="Session relative to event"),
    )
    x = pre_event["Benchmark overnight %"]
    y = pre_event["Stock overnight %"]
    centered = x - x.mean()
    beta = (centered * (y - y.mean())).sum() / centered.pow(2).sum()
    alpha = y.mean() - beta * x.mean()

    benchmark_gap, stock_gap = -3.0, -4.0
    expected_gap = alpha + beta * benchmark_gap
    event = pd.Series(
        {
            "Stock overnight %": stock_gap,
            "Benchmark overnight %": benchmark_gap,
            "One-for-one relative gap pp": stock_gap - benchmark_gap,
            "Fitted intercept %": alpha,
            "Fitted beta": beta,
            "Model-implied stock gap %": expected_gap,
            "Event residual pp": stock_gap - expected_gap,
        }
    )
    return pre_event, event


if __name__ == "__main__":
    if sys.argv[1:] == ["--market-model-case"]:
        pre_event, event = market_model_case()
        print("Original synthetic data: matched close-to-next-open returns.")
        print("\nPre-event fit only:")
        print(pre_event.to_string(float_format="{:.2f}".format))
        print("\nEvent (not used in the fit):")
        print(event.to_string(float_format="{:+.2f}".format))
    else:
        lab.run(__file__, fetch, explore)
