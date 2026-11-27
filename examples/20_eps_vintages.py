"""Read the revision trail for one EPS horizon

Did the current GAAP EPS estimate move up or down from its 30-day snapshot?

Select GAAP EPS trend so all snapshots use one methodology.
Read the 7-day, 30-day and current columns within the same fiscal horizon.
Compute the change in EPS units, not a percentage that becomes unstable near zero.

Compare the current-quarter and next-year rows. Are both estimates moving in the same direction?

These are retrospective snapshot fields retrieved today, not a point-in-time archive you personally held at each prior date.
"""

import yfinance as yf
import lab

CAPABILITY = ("get_eps_trend", "GAAP EPS vintage changes", 2)


def fetch():
    data = yf.Ticker("MSFT").get_eps_trend(methodology="gaap")
    selected = lab.check(data).reindex(columns=["30daysAgo", "7daysAgo", "current"])
    return lab.check(selected).rename_axis("Horizon").reset_index()


def explore(frame):
    return frame.assign(
        **{
            "30-day EPS change": frame["current"] - frame["30daysAgo"],
            "7-day EPS change": frame["current"] - frame["7daysAgo"],
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
