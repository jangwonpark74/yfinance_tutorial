"""Count upward versus downward EPS revisions

Are more analysts revising estimates up or down?

Select GAAP revisions over one 30-day window.
Add upward and downward counts to measure observed revision activity.
Divide net revisions by total revisions: positive means more upward moves, zero activity means undefined.

Try three up revisions and one down revision. How does breadth differ from the percentage change in EPS?

Counts capture direction, not revision size. Do not add the overlapping 7-day and 30-day windows.
"""

import yfinance as yf
import lab

CAPABILITY = ("get_eps_revisions", "Net revision breadth", 2)


def fetch():
    data = yf.Ticker("MSFT").get_eps_revisions(methodology="gaap")
    selected = lab.check(data).reindex(columns=["upLast30days", "downLast30days"])
    return lab.check(selected).rename_axis("Horizon").reset_index()


def explore(frame):
    up, down = frame["upLast30days"], frame["downLast30days"]
    activity = up + down
    return frame.assign(
        Activity=activity,
        **{"Net breadth %": 100 * (up - down) / activity.where(activity > 0)},
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
