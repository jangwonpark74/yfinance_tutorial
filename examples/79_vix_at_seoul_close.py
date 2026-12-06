"""Which US VIX close was known when Seoul closed?

Two screens show VIX and VKOSPI on the same calendar date. Which US closing mark could a researcher in Seoul actually have compared with the Korean volatility index that afternoon?

Keep US VIX and Korean VKOSPI on their own local session dates. Preserve US-only dates as possible observations for a later Korean close.
For each VKOSPI close, find the most recent strictly earlier US closing date. Show its age; withhold the spread if there is no earlier mark or it is more than four calendar days old.

Raise only the US VIX on a date traded by both markets. Can that change the comparison for the same Seoul close? Now delete a US observation before a long weekend and inspect the age. With an independent expected_us_sessions list, compare a missing US quote with a scheduled US closure.

This compares two option-implied levels on different equity baskets and at different times. The difference is not a hedge ratio, arbitrage spread or proof that one market causes the other to move.

Theory
------
Imagine sitting at your desk at the Seoul close on Monday. You might know Friday's US VIX close, but
you cannot know Monday's US close yet. A shared date on two files is not a shared instant. For each
Seoul date, look back in the US series for the latest close strictly before it. Don't first throw
away dates unless both markets opened: the most recent available US close could have occurred on a
Korean holiday. This compares information available at different local closes, not simultaneous
option prices.

If Friday’s VIX is 18 and Monday’s VKOSPI is 24, the available comparison at Monday’s Seoul close is +6 volatility points and the US mark is three calendar days old. A Monday US close of 30 would give −6 but was unavailable at that decision time. Four days is a stated classroom staleness policy, not an exchange rule. This daily exercise does not model intraday VIX dissemination or historical data-delivery latency.

In the optional schedule audit, first find the last US session scheduled strictly before
the Seoul date. If its close is absent, keep the older observed mark and date for diagnosis
but withhold the spread. A missed US observation and a US market holiday are not interchangeable:
a closure means there was no newer scheduled mark. This audit requires an independent series
of US session dates covering the comparisons and checks coverage, not release times.
When a local replay contains no US closes at all, keep the observed Seoul
rows and leave the spread blank. Without a calendar those rows say “no prior
VIX”; with a calendar an absent expected close says “missing scheduled VIX.”
The live capture still requires its documented US boundary quotes.
"""

import lab
import numpy as np
import pandas as pd
import volatility_input as vol
import yfinance as yf

DATA_PROVIDER = lab.KRED_YAHOO
CAPABILITY = (
    "Ticker.history + backward as-of join",
    "VKOSPI minus the VIX close available in Seoul",
    2,
)


def fetch():
    bars = yf.Ticker("^VIX").history(
        start=vol.START, end=vol.END, auto_adjust=False, timeout=15
    )
    us = (
        vol.captured_window(lab.dated(lab.check(bars)), "Close")
        .set_index("Date")["Close"]
        .rename("^VIX")
    )
    return (
        pd.concat([vol.vkospi(), us], axis=1)
        .sort_index()
        .rename_axis("Date")
        .reset_index()
    )


def explore(frame, *, expected_us_sessions=None):
    p = vol.levels(frame, "VKOSPI", "^VIX", allow_empty=("^VIX",))
    p.index = pd.DatetimeIndex(p.index)
    kr = (
        p["VKOSPI"]
        .dropna()
        .rename("VKOSPI pts")
        .rename_axis("Seoul date")
        .reset_index()
    )
    us = (
        p["^VIX"]
        .dropna()
        .rename("Last VIX pts")
        .rename_axis("US close date")
        .reset_index()
    )
    tape = pd.merge_asof(
        kr,
        us,
        left_on="Seoul date",
        right_on="US close date",
        direction="backward",
        allow_exact_matches=False,
    )
    age = (tape["Seoul date"] - tape["US close date"]).dt.days
    tape["Age days"] = age.astype("Int64")
    tape["Gap pts"] = (tape["VKOSPI pts"] - tape["Last VIX pts"]).where(age <= 4)
    tape["Status"] = np.select(
        [age.isna(), age > 4], ["no prior VIX", "stale VIX"], default="paired"
    )
    if expected_us_sessions is not None:
        dates = lab.daily_panel(pd.DataFrame({"Date": expected_us_sessions})).index
        scheduled = pd.DatetimeIndex(dates, name="Expected US session")
        # Ignore US quotes after the last Seoul comparison; they cannot enter a strict join.
        in_scope = us.loc[
            us["US close date"].ge(scheduled[0])
            & us["US close date"].lt(kr["Seoul date"].iloc[-1]),
            "US close date",
        ]
        if not in_scope.isin(scheduled).all():
            raise ValueError("observed VIX close outside supplied US session calendar")
        tape = pd.merge_asof(
            tape,
            scheduled.to_frame(index=False),
            left_on="Seoul date",
            right_on="Expected US session",
            direction="backward",
            allow_exact_matches=False,
        )
        expected = tape["Expected US session"]
        unmatched = expected.notna() & expected.ne(tape["US close date"])
        tape.loc[unmatched, ["Gap pts", "Status"]] = [np.nan, "missing scheduled VIX"]
        tape.loc[expected.isna(), ["Gap pts", "Status"]] = [
            np.nan,
            "no prior scheduled VIX",
        ]
        tape["Expected US session"] = expected.dt.strftime("%Y-%m-%d")
    for col in ("Seoul date", "US close date"):
        tape[col] = tape[col].dt.strftime("%Y-%m-%d")
    return tape


if __name__ == "__main__":
    lab.run(__file__, fetch, explore, provider=DATA_PROVIDER)
