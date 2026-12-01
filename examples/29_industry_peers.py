"""Read industry peer weights

How do the largest disclosed semiconductor peers compare in a US-region query?

Query Industry with the semiconductors key and an explicit US region.
Keep symbol and provider market weight. Sort the returned peers by weight, not rating.
Compare each weight to the largest returned peer on a relative scale of one, only when the response identifies that leader.

Change the industry. Does the second company have nearly the same weight as the first?

The region parameter scopes the request; it does not verify each firm’s domicile. This is a current industry classification, not index membership. Relative-to-leader ratios are not portfolio weights. An unknown weight anywhere in the returned set can invalidate its ranking.

Theory
------
The leader-relative measure divides two weights with the same industry denominator, so that
denominator cancels. If one name has a 6% industry weight and the leader has 12%, the smaller
is half the weight of the leader, not half the industry. Its ratio could fall simply because
the leader grew. Keep the original industry percentages when the question is about
concentration rather than the ranking of peers.

Check every returned peer before cutting the display to eight rows. An unreported
weight may belong to a larger peer even if its row sorts off the screen. We still
show available individual percentages, but withhold the leader-relative values
unless all weights in the returned set are known and at least one is positive.
An explicit zero is a known weight; a Boolean flag is not a weight.
This rule says nothing about unreturned peers.
"""

import numpy as np
import pandas as pd
import yfinance as yf
import lab

CAPABILITY = ("yf.Industry", "Peer size relative to leader", 4)


def fetch():
    peers = yf.Industry("semiconductors", region="US").top_companies
    return (
        lab.check(peers)[["name", "market weight"]].rename_axis("Symbol").reset_index()
    )


def explore(frame):
    rows = frame.copy()
    raw = rows.pop("market weight")
    is_flag = raw.map(lambda value: isinstance(value, (bool, np.bool_)))
    weight = pd.to_numeric(raw.mask(is_flag), errors="coerce")
    weight = weight.where(weight.between(0, 1))
    missing = int(weight.isna().sum())
    leader = weight.max()
    rows["Industry weight %"] = 100 * weight
    rows["Leader = 1"] = weight / leader if not missing and pd.notna(leader) and leader > 0 else float("nan")
    rows["Unknown peer weights"] = missing
    return rows.sort_values("Industry weight %", ascending=False, kind="stable").head(8)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
