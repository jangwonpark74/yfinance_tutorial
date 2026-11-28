"""Read the revision trail for one EPS horizon

Did the current GAAP EPS estimate move up or down from its 30-day snapshot?

Select GAAP EPS trend so all snapshots use one methodology.
Read the 7-day, 30-day and current columns within the same fiscal horizon.
Compute the change in EPS units, not a percentage that becomes unstable near zero.

Compare the current-quarter and next-year rows. Are both estimates moving in the same direction?

An estimate labelled “30 days ago” describes what the source reports at collection time. It does not prove which estimate a researcher could see on that earlier date.

Theory
------
Keep the forecast period fixed and move only the observation date. If EPS for the same year
was $2.00 thirty days ago, $2.20 seven days ago and $2.10 now, the 30-day change is +$0.10
while the 7-day change is −$0.10. The recent cut partly reversed an earlier rise. These
changes overlap; adding them would count the last week twice. Neither figure is growth in the
company’s realized earnings.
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
