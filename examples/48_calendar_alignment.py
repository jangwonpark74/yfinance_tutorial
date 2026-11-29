"""Audit a cross-market date join

Which US and Korean prices actually coexist on the same date label?

Request SPY and the KODEX 200 ETF across a fixed window spanning US Thanksgiving.
Keep the union of provider date labels. Record whether each market supplied a price on that row.
Separate paired, US-only and Korea-only observations; never forward-fill to manufacture a match.

Compare with an inner join. Which dates disappear and what information about coverage disappears with them? Run --asof-case to compare same-date, close-time and data-availability joins.

An absent quote may mean a holiday or a provider gap. Equal local date labels do not imply simultaneous closing times. A past close is not yet usable if the input record has not arrived.

Theory
------
A common date label is weaker than a common information set. On a date with both
observations, the Korean close occurs before the US close, so today’s US close was not
available to someone at today’s Korean close. On a one-sided date, a blank could reflect
either a holiday or unavailable data. Forward-filling would turn that ambiguity into a zero
return and could make the two markets appear less volatile or shift their apparent lead–lag
relation.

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
"""

import sys

import pandas as pd
import yfinance as yf
import lab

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
    us, kr = frame["SPY"].notna(), frame["069500.KS"].notna()
    status = pd.Series("neither", index=frame.index)
    status.loc[us & kr] = "paired date"
    status.loc[us & ~kr] = "US only"
    status.loc[kr & ~us] = "Korea only"
    return frame.assign(Coverage=status)


def asof_case():
    """Use a declared fictional tape to contrast the timelines, not the prices."""
    us = pd.DataFrame({
        "US date": ["2025-02-03", "2025-02-04", "2025-02-05"],
        "US close at": pd.to_datetime([
            "2025-02-03 21:00", "2025-02-04 21:00", "2025-02-05 21:00",
        ], utc=True),
        "US usable at": pd.to_datetime([
            "2025-02-03 21:02", "2025-02-05 06:31", "2025-02-06 06:31",
        ], utc=True),
        "US price": [101, 112, 120],
    })
    decisions = pd.DataFrame({
        "Korea decision": pd.to_datetime([
            "2025-02-04 06:30", "2025-02-05 06:30", "2025-02-06 06:30",
        ], utc=True),
        "Korea date": ["2025-02-04", "2025-02-05", "2025-02-06"],
    })
    result = decisions.merge(
        us[["US date", "US price"]], how="left", left_on="Korea date", right_on="US date",
    )
    result = result.rename(columns={"US price": "Same-date price"}).drop(columns="US date")

    def last_known(key):
        return pd.merge_asof(
            decisions, us.sort_values(key), left_on="Korea decision", right_on=key,
            direction="backward", allow_exact_matches=True,
        )

    closes, available = last_known("US close at"), last_known("US usable at")
    return result.assign(
        **{
            "Close-time price": closes["US price"],
            "Usable price": available["US price"],
            "Usable close date": available["US date"],
            "Age since close h": (
                available["Korea decision"] - available["US close at"]
            ).dt.total_seconds() / 3600,
        }
    ).drop(columns="Korea date")


if __name__ == "__main__":
    if sys.argv[1:] == ["--asof-case"]:
        print(asof_case().to_string(index=False, float_format="{:.2f}".format))
    else:
        lab.run(__file__, fetch, explore)
