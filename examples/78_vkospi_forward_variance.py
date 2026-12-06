r"""Did the KOSPI 200 realize the variance priced by VKOSPI?

Keep the VKOSPI quote at its original date. How does the variance priced by Korean index options compare with the squared KOSPI 200 returns observed over the following 30 calendar days?

Pair KRED’s published VKOSPI observations with Naver’s KOSPI 200 cash-index closes, retaining the union of observed dates. Do not substitute the KOSPI Composite, an ETF or US VIX.
Use only origins with an exact closing observation 30 calendar days later and an intact price path. The student tape checks that path against separate session records. Report unscored origins as well as completed comparisons.

Delete the June 4 observation row in the student tape but keep its session row. Which part of the June 3 result remains known? Why does the scheduled closure on June 6 not break the complete case? Compare an exact expiry on a closed day with one whose scheduled close is missing. Then run --overlap-audit to see how often one market move appears in the saved scores.

An ex-post implied-minus-realized variance gap is neither a directly tradable profit nor proof of a variance risk premium. Daily closes miss intraday variation; adjacent origins usually share most of their future returns. When no calendar records are supplied, session coverage is unverified even for scored origins.

Theory
------
What did Korean option prices imply about the size of future swings, and how much did the KOSPI 200
actually move afterward? Start at the date of the VKOSPI quote. The quote expresses volatility as an
annual percentage. Squaring the quoted number gives annual variance in squared percentage points.
Compare it with subsequent realized variance for the same underlying and horizon, not with the level
of the KOSPI Composite or with volatility in different units.

For the 30 calendar days after the quote, square and add each close-to-close log return expressed in
percent, then put the sum on a yearly scale:
\[\frac{365}{30}\sum_i\left[100\log\!\left(\frac{P_i}{P_{i-1}}\right)\right]^2\]. Don't subtract the
mean return or count the return leading into the quote date. This is what happened after that
forecast, not something known when the options were priced.

For a hypothetical quote of 20 and just one nonzero 2% log return, implied variance is 400 squared points, realized variance is 48.667 and the gap is +351.333. The entire future path is needed to know that gap; at the origin, only 400 is observable. A positive gap on a single path is not the difference between two conditional expectations. Requiring a close on the exact expiry also changes the set of origins studied.

The student tape contains separate `session` and `observation` rows. A
scheduled session still exists if both price sources omit it. The fictional
calendar excludes June 6; the intact 30-day path has 21 returns, including
a jump from 100 to 110 and a reversal to 100. Deleting the June 4 close
can hide both moves if you difference only observed rows. Reindexing to
the supplied calendar preserves the gap and withholds realized variance
rather than treating it as zero. An exact expiry that falls on a scheduled closure
is a design exclusion, not a missing quote. If the date is a session but no close
arrived, label that as an expected expiry close missing. Neither gets a realized
variance estimate, and neither is shifted to a different horizon. The tape is not
an official KRX calendar.

**Worked case: one return appears in eleven scored windows.** The November 27, 2026 capture has 26 scored 30-day windows. Neighboring scored windows share 18 to 21 daily returns.
The August 5, 2024 return appears in 11 windows. For the July 10 origin alone,
it contributes 1,113.114 of 1,722.802 annualized squared volatility points, or
64.61% of realized variance. Count a return by its ending date: a return on
expiry is included, but a return into the origin is not.

An earliest-expiring selection leaves only two windows with no returns in
common. That is not an estimate of independent sample size: even disjoint
windows can share a market regime. This audit neither changes the variance
scores nor tests whether a falling VKOSPI is a reason to hold stocks.
"""

import sys

import lab
import numpy as np
import pandas as pd
import volatility_input as vol

DATA_PROVIDER = lab.KRED_NAVER
CAPABILITY = (
    "KRVKOSPI + KPI200 daily closes",
    "30-calendar-day implied versus subsequent realized variance",
    25,
)


def fetch():
    return (
        pd.concat([vol.vkospi(), vol.kospi200()], axis=1)
        .sort_index()
        .rename_axis("Date")
        .reset_index()
    )


def path_panel(frame):
    if "Record" not in frame:
        panel = vol.levels(frame, "VKOSPI", "KOSPI 200")
        panel.index = pd.DatetimeIndex(panel.index)
        return panel, False
    if not frame["Record"].isin(["session", "observation"]).all():
        raise ValueError("Record must be session or observation")
    sessions = frame.loc[frame["Record"].eq("session")]
    if sessions[["VKOSPI", "KOSPI 200"]].notna().any().any():
        raise ValueError("session records must not contain quotes")
    expected = pd.DatetimeIndex(lab.daily_panel(sessions).index)
    panel = vol.levels(
        frame.loc[frame["Record"].eq("observation")], "VKOSPI", "KOSPI 200"
    )
    panel.index = pd.DatetimeIndex(panel.index)
    if not panel.index.isin(expected).all():
        raise ValueError("observation outside supplied session calendar")
    return panel.reindex(expected), True


def squared_returns(panel):
    return (100 * np.log(panel["KOSPI 200"]).diff()).pow(2)


def window_returns(squared, origin, expiry):
    return squared.loc[(squared.index > origin) & (squared.index <= expiry)]


def explore(frame):
    p, scheduled = path_panel(frame)
    squared = squared_returns(p)
    rows = []
    for start, quote in p["VKOSPI"].items():
        end = start + pd.Timedelta(days=30)
        path = window_returns(squared, start, end)
        realized = np.nan
        if pd.isna(quote):
            status = "no origin quote"
        elif end > p.index[-1]:
            status = "beyond sample"
        elif end not in p.index:
            status = (
                "expiry not a scheduled session" if scheduled else "no expiry close"
            )
        elif pd.isna(p.at[end, "KOSPI 200"]):
            status = "missing expected expiry close" if scheduled else "no expiry close"
        elif pd.isna(p.at[start, "KOSPI 200"]) or path.isna().any():
            status = "missing expected close" if scheduled else "incomplete price path"
        else:
            status = "scored"
            realized = (365 / 30) * path.sum()
        rows.append(
            {
                "Origin": start.date().isoformat(),
                "Expiry": end.date().isoformat(),
                "VKOSPI pts": quote,
                "Status": status,
                "Calendar basis": (
                    "Supplied sessions" if scheduled else "Unverified observed rows"
                ),
                "Returns": len(path) if status == "scored" else None,
                "Implied var pt²": quote**2,
                "Realized var pt²": realized,
                "Realized vol %": np.sqrt(realized),
                "Variance gap pt²": quote**2 - realized,
            }
        )
    return pd.DataFrame(rows).astype({"Returns": "Int64"})


def overlap_audit(frame, *, origin, return_date):
    """Count reuse of return dates across scored windows only."""
    scored = explore(frame).query("Status == 'scored'").sort_values("Expiry")
    panel, scheduled = path_panel(frame)
    squared = squared_returns(panel)
    windows = {
        start: window_returns(squared, pd.Timestamp(start), pd.Timestamp(end))
        for start, end in zip(scored["Origin"], scored["Expiry"])
    }
    dates = [set(path.index) for path in windows.values()]
    adjacent = [len(a & b) for a, b in zip(dates, dates[1:])]

    used, disjoint = set(), 0
    for window in dates:  # same 30-day length; take the earliest expiry still available
        if used.isdisjoint(window):
            disjoint += 1
            used.update(window)

    focus = pd.Timestamp(return_date)
    contribution, share = np.nan, np.nan
    if origin in windows and focus in windows[origin].index:
        path = windows[origin]
        contribution = (365 / 30) * path.loc[focus]
        if path.sum() > 0:
            share = 100 * path.loc[focus] / path.sum()
    return pd.DataFrame(
        [
            {
                "Calendar basis": (
                    "Supplied sessions" if scheduled else "Unverified observed rows"
                ),
                "Scored windows": len(windows),
                "Min adjacent shared returns": min(adjacent, default=np.nan),
                "Max adjacent shared returns": max(adjacent, default=np.nan),
                "Return-disjoint windows": disjoint,
                "Return date": return_date,
                "Windows using return": sum(focus in window for window in dates),
                "Focus origin": origin,
                "Return contribution pt²": contribution,
                "Share of focus variance %": share,
            }
        ]
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--overlap-audit"]:
        audit, stamp, mode = lab.evaluate(
            __file__,
            fetch,
            lambda frame: overlap_audit(
                frame, origin="2024-07-10", return_date="2024-08-05"
            ),
            provider=DATA_PROVIDER,
        )
        print(f"{mode} | {stamp} | return reuse is not independent evidence")
        print(
            audit.T.to_string(header=False, na_rep="n/a", float_format="{:.3f}".format)
        )
    else:
        lab.run(__file__, fetch, explore, provider=DATA_PROVIDER)
