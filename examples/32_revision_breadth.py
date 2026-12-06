r"""Count upward versus downward EPS revisions

Are upward or downward revisions more numerous?

Select GAAP revisions over one 30-day window.
Add upward and downward counts to measure observed revision activity.
Divide net revisions by total revisions: positive means more upward moves, zero activity means undefined.

Try three up revisions and one down revision. How does breadth differ from the percentage change in EPS? Run --roll-case to compare two identical snapshot histories. Can you tell which one had a new revision?

Counts capture direction, not revision size. Do not add the overlapping 7-day and 30-day windows or treat differences between successive snapshots as new revisions.

Theory
------
A revision count gives each change one vote, regardless of size. Three increases and one cut give a
net two upward votes out of four changes: \(\frac{3-1}{3+1}=50\%\). Thirty increases and ten cuts
give the same breadth with much more activity. One large cut can still pull average expected
earnings down despite a majority of increases. With no revisions there are no votes to divide by;
leave breadth unknown rather than calling it zero.

In the fictional replay, both histories show three up and one down on January 30
and again on January 31. One has no new revisions; the other loses a January 1
upward revision at the window boundary and adds an upward revision on January 31.
Net 30-day breadth is 50% throughout, but breadth of the new revisions is undefined
in the first history and +100% in the second. The replay defines a window of 30
calendar dates ending on and including the observation date. It does not assume
the provider uses those exact boundary rules. Use separately dated revision events
to measure arrivals; snapshot counts identify only what is in the rolling window.

**Worked case: positive revision breadth, falling consensus.** Run `--magnitude-case`.
Four equally weighted fictional analysts start at EPS of $2.00 and each
revises once. Three changes of +$0.02 and one of −$0.20 produce +50% breadth
but cut consensus to $1.965. Three changes of +$0.10 and one of −$0.02 also
produce +50% breadth, yet raise consensus to $2.070.

\[
B=\frac{N_{\uparrow}-N_{\downarrow}}{N_{\uparrow}+N_{\downarrow}},
\qquad
\Delta\overline{E}=\frac{1}{N}\sum_{i=1}^{N}(E_{i,\mathrm{after}}-E_{i,\mathrm{before}}).
\]

The mean bridge assumes a fixed roster, a common fiscal horizon, and equal
weights, so it isolates revision size rather than contributor entry or exit.
A count of revisions need not count unique analysts, and provider aggregates
do not supply the matched revisions used in this classroom calculation.
"""

import sys

import lab
import pandas as pd
import yfinance as yf

CAPABILITY = ("get_eps_revisions", "Net revision breadth", 2)


def fetch():
    data = yf.Ticker("MSFT").get_eps_revisions(methodology="gaap")
    selected = lab.check(data).reindex(columns=["upLast30days", "downLast30days"])
    return lab.check(selected).rename_axis("Horizon").reset_index()


def explore(frame):
    up, down = (
        lab.whole_counts(frame[name]) for name in ("upLast30days", "downLast30days")
    )
    activity = up + down
    return frame.assign(
        Activity=activity,
        **{"Net breadth %": 100 * (up - down) / activity.where(activity > 0)},
    )


def roll_case():
    """Calculate snapshots and arrivals from two fictional event histories."""
    shared = [("2025-01-15", "up"), ("2025-01-20", "up"), ("2025-01-20", "down")]
    dates = pd.to_datetime(["2025-01-30", "2025-01-31"])
    rows = []
    for history, entries in (
        ("No arrivals", shared + [("2025-01-02", "up")]),
        ("Expired + replaced", shared + [("2025-01-01", "up"), ("2025-01-31", "up")]),
    ):
        tape = pd.DataFrame(entries, columns=["Date", "Direction"])
        tape["Date"] = pd.to_datetime(tape["Date"])

        def counts(mask):
            return (
                tape.loc[mask, "Direction"]
                .value_counts()
                .reindex(["up", "down"], fill_value=0)
            )

        before, after = dates
        first, last = [
            counts(tape["Date"].between(day - pd.Timedelta(days=29), day))
            for day in dates
        ]
        arrivals = counts((tape["Date"] > before) & (tape["Date"] <= after))
        expired = first - last + arrivals
        rows.append(
            {
                "History": history,
                "Prior up": first["up"],
                "Prior down": first["down"],
                "upLast30days": last["up"],
                "downLast30days": last["down"],
                "Up expired": expired["up"],
                "New up": arrivals["up"],
                "New down": arrivals["down"],
            }
        )
    snapshots = explore(pd.DataFrame(rows))
    new_counts = snapshots[["New up", "New down"]].rename(
        columns={"New up": "upLast30days", "New down": "downLast30days"},
    )
    return (
        snapshots.rename(
            columns={
                "upLast30days": "Current up",
                "downLast30days": "Current down",
            }
        )
        .drop(columns="Activity")
        .assign(
            **{"New breadth %": explore(new_counts)["Net breadth %"]},
        )
    )


def magnitude_case():
    """Hold roster and revision counts fixed; change only revision sizes in cents."""
    rows = []
    for label, moves in (
        ("Large cut", [2, 2, 2, -20]),
        ("Small cut", [10, 10, 10, -2]),
    ):
        changes = pd.Series(moves)
        start = 200
        end = (start + changes).mean()
        rows.append(
            {
                "Case": label,
                "upLast30days": int(changes.gt(0).sum()),
                "downLast30days": int(changes.lt(0).sum()),
                "Before EPS USD": start / 100,
                "After EPS USD": end / 100,
                "Consensus change %": 100 * changes.mean() / start,
            }
        )
    return explore(pd.DataFrame(rows)).rename(
        columns={"upLast30days": "Up revisions", "downLast30days": "Down revisions"},
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--roll-case"]:
        print(roll_case().to_string(index=False, float_format="{:.2f}".format))
    elif sys.argv[1:] == ["--magnitude-case"]:
        print(
            "Original synthetic data: same revision breadth, opposite changes in consensus."
        )
        print(
            magnitude_case().to_string(index=False, float_format=lambda x: f"{x:.3f}")
        )
    else:
        lab.run(__file__, fetch, explore)
