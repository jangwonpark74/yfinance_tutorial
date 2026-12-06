"""Read the revision trail for one EPS horizon

Did the current GAAP EPS estimate move up or down from its 30-day snapshot?

Select GAAP EPS trend so all snapshots use one methodology.
Read the 7-day, 30-day and current columns within the same fiscal horizon.
Compute the change in EPS units, not a percentage that becomes unstable near zero.

Compare the current-quarter and next-year rows. Are both estimates moving in the same direction?

An estimate labelled “30 days ago” describes what the source reports at collection time. It does not prove which estimate a researcher could see on that earlier date.

Theory
------
Follow one forecast through time, not different years' earnings. Suppose the estimate for the same
fiscal year was $2.00 per share thirty days ago, $2.20 a week ago and $2.10 today. Compared with
last month, analysts raised the estimate by $0.10. Compared with last week, they cut it by $0.10.
Both statements are true. Don't add those changes: the longer comparison already includes the last
week. Neither number is a change in reported profit.

Run python examples/31_eps_vintages.py --contributor-case for a separate synthetic
audit. The two full panels each contain three contributors for the same issuer, fiscal
quarter, EPS basis and currency. The mean rises from 4.00 to 5.00 USD per share while
both continuing contributors cut by 0.20. Removing the earlier contributor first
lowers the mean by 1.00, updating the matched contributors lowers it by another 0.20,
and adding the later entrant raises it by 2.20. The components depend on that order;
they reconcile exactly before rounding. Summary EPS trends and counts cannot recover
this bridge. The case supplies an eligible roster for each cutoff, ignores releases
that are not yet available, and withholds the bridge when no IDs match.
Each panel contains only IDs declared eligible at its cutoff. If any eligible
contributor has no estimate available yet, stop rather than calculating a
consensus for fewer contributors or mistaking a late estimate for a roster change.
"""

import sys

import lab
import numpy as np
import pandas as pd
import yfinance as yf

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


EPS_KEY = ["Issuer", "Fiscal end", "EPS basis", "Currency"]


def aware(value):
    stamp = pd.Timestamp(value)
    if pd.isna(stamp) or stamp.tzinfo is None:
        raise ValueError("availability and cutoffs need explicit time offsets")
    return stamp.tz_convert("UTC")


def eligible_eps(panel, cutoff):
    """Select the latest visible quote per ID in the supplied eligible roster."""
    roster = pd.Index(panel["ID"].unique())
    if roster.empty or roster.isna().any():
        raise ValueError("need a nonempty roster of identified contributors")
    ready = panel.assign(Available=panel["Available"].map(aware))
    ready = ready.loc[ready["Available"].le(cutoff)]
    if ready.duplicated(["ID", "Available"]).any():
        raise ValueError("need unique releases for each contributor")
    quote = (
        ready.sort_values("Available")
        .drop_duplicates("ID", keep="last")
        .set_index("ID")["EPS"]
    )
    missing = roster.difference(quote.index, sort=False)
    if len(missing):
        raise ValueError(
            f"no estimate by the cutoff for: {', '.join(map(str, missing))}"
        )
    finite = np.isfinite(quote).fillna(False)
    if not finite.all():
        raise ValueError("each roster needs visible finite EPS")
    return quote


def contributor_bridge(earlier, later, first_cutoff, second_cutoff):
    first, second = aware(first_cutoff), aware(second_cutoff)
    key = pd.concat([earlier[EPS_KEY], later[EPS_KEY]]).drop_duplicates()
    if second <= first or len(key) != 1 or key.isna().any().any():
        raise ValueError(
            "need ordered cutoffs and one common issuer, fiscal period, EPS basis and currency"
        )
    old, new = eligible_eps(earlier, first), eligible_eps(later, second)
    matched = old.index.intersection(new.index)
    old_mean, new_mean = old.mean(), new.mean()
    bridge = {
        "Earlier N": len(old),
        "Later N": len(new),
        "Matched N": len(matched),
        "Earlier mean": old_mean,
        "Later mean": new_mean,
        "Headline change": new_mean - old_mean,
    }
    if matched.empty:
        return dict(
            bridge,
            Exit=None,
            Revision=None,
            Entry=None,
            **{"Earlier matched mean": None, "Later matched mean": None},
        )
    old_matched, new_matched = old.loc[matched].mean(), new.loc[matched].mean()
    return dict(
        bridge,
        Exit=old_matched - old_mean,
        Revision=new_matched - old_matched,
        Entry=new_mean - new_matched,
        **{"Earlier matched mean": old_matched, "Later matched mean": new_matched},
    )


def contributor_fixture():
    def roster(ids, estimates, times):
        return pd.DataFrame(
            {
                "ID": ids,
                "EPS": estimates,
                "Available": times,
                "Issuer": "Fictional A",
                "Fiscal end": "2026-06-30",
                "EPS basis": "GAAP diluted per share",
                "Currency": "USD",
            }
        )

    first, second = "2026-04-15T12:00:00Z", "2026-05-15T12:00:00Z"
    return (
        roster(["A", "B", "C"], [2.0, 4.0, 6.0], first),
        roster(
            ["A", "B", "D", "A"],
            [1.8, 3.8, 9.4, 50.0],
            [second, second, second, "2026-05-15T12:00:01Z"],
        ),
        first,
        second,
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--contributor-case"]:
        print(
            "Original synthetic teaching data | fixed fiscal quarter, GAAP diluted EPS in USD"
        )
        print(
            pd.DataFrame([contributor_bridge(*contributor_fixture())]).to_string(
                index=False, float_format=lambda v: f"{v:+.2f}"
            )
        )
    else:
        lab.run(__file__, fetch, explore)
