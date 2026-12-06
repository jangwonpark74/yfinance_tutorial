"""Audit a cross-market date join

Which US and Korean prices actually coexist on the same date label?

Request SPY and the KODEX 200 ETF across a fixed window spanning US Thanksgiving.
Keep the union of provider date labels and validate one row per calendar date. Record whether each market supplied a usable price.
Separate paired, US-only and Korea-only observations; never forward-fill to manufacture a match.

Compare with an inner join. Which dates disappear and what information about coverage disappears with them? Run --asof-case to compare same-date, close-time and data-availability joins. Run --revision-case to replay delayed corrections.

An absent quote may mean a holiday or a provider gap. Equal local date labels do not imply simultaneous closing times. A past close is not yet usable if the input record has not arrived.

Theory
------
Imagine making a decision just as the Korean market closes. The US closing price printed beside the
same date hasn't happened yet. A row shared by the two markets isn't necessarily information you
could have used together. If only one market has a price, the other might have been closed or its
price might be missing. Copying its previous close into the blank invents a flat return and can
distort both measured risk and which market appears to move first.

Require unique, real dates in YYYY-MM-DD format before counting coverage.
Duplicate rows can otherwise count the same date twice, and invalid dates
cannot identify a market session. Sort valid rows chronologically, but do
not infer whether either exchange was open from the date label alone.

Coverage counts only positive, finite price levels. A zero, negative or nonnumeric
provider value does not make a pair. Keep the original cells visible for audit;
the coverage label describes usable prices, not simply populated fields.

The optional synthetic replay has two dates that pair cleanly. At the February 4
Korean decision, a same-date join would expose the later US close of 112 instead
of the available prior close of 101. At the February 5 decision, yesterday's
112 has already closed, but this fictional feed delivers it one minute after
the decision. Joining on the close timestamp leaks 112 anyway; joining on the
record's first usable timestamp still returns 101 and shows its age since close.
Next day the decision can use 112. UTC timestamps, availability and prices are
fictional, and no correction or replacement of an earlier observation occurs
in this tape. The lab's downloaded daily bars cannot supply these arrival times.
For a point-in-time study, save availability separately and set a maximum usable
age suited to the strategy; the displayed age is diagnostic, not approval to trade.

The separate synthetic revision case distinguishes when a close occurred from
when each version of it became usable. Choose the most recent close among rows
visible by the cutoff, then the latest visible version of that close. At the
February 5 Korean decision, a late correction makes 99 the last arrival, but it
revises an older close. The newer February 4 close remains 112 at that decision;
its own correction to 110 is available only after the cutoff. Replaying February 4
from the fully corrected archive would also replace the 101 actually known then
with 99. The toy feed has no later closes or retractions. In a production tape,
keep original versions and availability timestamps rather than overwriting them.
A malformed correction that first becomes usable after every requested
decision must not block the earlier replay. Check arrival times first, then
validate only the versions that could have been seen by the final cutoff.
A replay reaching a malformed visible version fails the input audit; it does
not silently fall back to the superseded quote.
"""

import sys

import lab
import numpy as np
import pandas as pd
import yfinance as yf

CAPABILITY = ("yf.download + outer alignment", "Cross-market date coverage", 3)


def fetch():
    symbols = ["SPY", "069500.KS"]
    raw = yf.download(
        symbols,
        start="2025-11-24",
        end="2025-12-03",
        auto_adjust=False,
        group_by="column",
        threads=2,
        progress=False,
        ignore_tz=True,
    )
    return lab.dated(lab.check(raw)["Close"].reindex(columns=symbols))


def explore(frame):
    frame = lab.daily_panel(frame).reset_index()
    prices = frame[["SPY", "069500.KS"]].apply(pd.to_numeric, errors="coerce")
    usable = lab.usable_prices(prices).notna()
    us, kr = usable["SPY"], usable["069500.KS"]
    status = pd.Series("neither", index=frame.index)
    status.loc[us & kr] = "paired date"
    status.loc[us & ~kr] = "US only"
    status.loc[kr & ~us] = "Korea only"
    return frame.assign(Coverage=status)


def asof_case():
    """Use a declared fictional tape to contrast the timelines, not the prices."""
    us = pd.DataFrame(
        {
            "US date": ["2025-02-03", "2025-02-04", "2025-02-05"],
            "US close at": pd.to_datetime(
                [
                    "2025-02-03 21:00",
                    "2025-02-04 21:00",
                    "2025-02-05 21:00",
                ],
                utc=True,
            ),
            "US usable at": pd.to_datetime(
                [
                    "2025-02-03 21:02",
                    "2025-02-05 06:31",
                    "2025-02-06 06:31",
                ],
                utc=True,
            ),
            "US price": [101, 112, 120],
        }
    )
    decisions = pd.DataFrame(
        {
            "Korea decision": pd.to_datetime(
                [
                    "2025-02-04 06:30",
                    "2025-02-05 06:30",
                    "2025-02-06 06:30",
                ],
                utc=True,
            ),
            "Korea date": ["2025-02-04", "2025-02-05", "2025-02-06"],
        }
    )
    result = decisions.merge(
        us[["US date", "US price"]],
        how="left",
        left_on="Korea date",
        right_on="US date",
    )
    result = result.rename(columns={"US price": "Same-date price"}).drop(
        columns="US date"
    )

    def last_known(key):
        return pd.merge_asof(
            decisions,
            us.sort_values(key),
            left_on="Korea decision",
            right_on=key,
            direction="backward",
            allow_exact_matches=True,
        )

    closes, available = last_known("US close at"), last_known("US usable at")
    return result.assign(
        **{
            "Close-time price": closes["US price"],
            "Usable price": available["US price"],
            "Usable close date": available["US date"],
            "Age since close h": (
                available["Korea decision"] - available["US close at"]
            ).dt.total_seconds()
            / 3600,
        }
    ).drop(columns="Korea date")


def replay_versions(tape, decisions):
    """One instrument: latest close, then latest visible version of that close."""

    def utc(value):
        stamp = pd.Timestamp(value)
        if pd.isna(stamp) or stamp.tzinfo is None:
            raise ValueError(
                "close, availability and decision require explicit time offsets"
            )
        return stamp.tz_convert("UTC")

    fields = [
        "Korea decision",
        "Selected close at",
        "Version usable at",
        "As-of price",
        "Last arrival price",
    ]
    cutoffs = list(map(utc, decisions))
    if not cutoffs:
        return pd.DataFrame(columns=fields)
    arrivals = tape["US usable at"].map(utc)
    versions = (
        tape.assign(**{"US usable at": arrivals}).loc[arrivals.le(max(cutoffs))].copy()
    )
    versions["US close at"] = versions["US close at"].map(utc)
    if versions["US usable at"].lt(versions["US close at"]).any():
        raise ValueError("a close cannot be usable before it occurs")
    if versions.duplicated(["US close at", "US usable at"]).any():
        raise ValueError("need one version per close and availability timestamp")
    price = pd.to_numeric(versions["US price"], errors="coerce").astype(float)
    if not (np.isfinite(price) & price.gt(0)).all():
        raise ValueError("need positive finite close prices")
    versions = versions.assign(**{"US price": price}).sort_values(
        ["US close at", "US usable at"]
    )
    rows = []
    for decision in cutoffs:
        visible = versions.loc[versions["US usable at"].le(decision)]
        if visible.empty:
            rows.append((decision, pd.NaT, pd.NaT, np.nan, np.nan))
            continue
        chosen = visible.iloc[-1]
        # Only a diagnostic comparator; the last arrival may revise an older close.
        last = visible.loc[visible["US usable at"].eq(visible["US usable at"].max())]
        rows.append(
            (
                decision,
                chosen["US close at"],
                chosen["US usable at"],
                chosen["US price"],
                last["US price"].item() if len(last) == 1 else np.nan,
            )
        )
    return pd.DataFrame(rows, columns=fields)


def revision_fixture():
    return pd.DataFrame(
        [
            ("2025-02-03T21:00Z", "2025-02-03T21:02Z", 101),
            ("2025-02-04T21:00Z", "2025-02-04T21:02Z", 112),
            ("2025-02-03T21:00Z", "2025-02-05T05:00Z", 99),
            ("2025-02-04T21:00Z", "2025-02-05T07:00Z", 110),
        ],
        columns=["US close at", "US usable at", "US price"],
    ), ["2025-02-04T06:30Z", "2025-02-05T06:30Z", "2025-02-06T06:30Z"]


if __name__ == "__main__":
    if sys.argv[1:] == ["--asof-case"]:
        print(asof_case().to_string(index=False, float_format="{:.2f}".format))
    elif sys.argv[1:] == ["--revision-case"]:
        print("Original synthetic teaching data | all timestamps UTC")
        print(
            replay_versions(*revision_fixture()).to_string(
                index=False, float_format="{:.2f}".format
            )
        )
    else:
        lab.run(__file__, fetch, explore)
