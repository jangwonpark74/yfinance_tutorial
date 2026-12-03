"""Read industry peer weights

How do the largest disclosed semiconductor peers compare in a US-region query?

Query Industry with the semiconductors key and an explicit US region.
Keep symbol and provider market weight. Sort the returned peers by weight, not rating.
Compare each weight to the largest returned peer on a relative scale of one, only when the response identifies that leader.

Change the industry. Does the second company have nearly the same weight as the first?

The region parameter scopes the request; it does not verify each firm’s domicile. This is a current industry classification, not index membership. Relative-to-leader ratios are not portfolio weights. An unknown weight anywhere in the returned set can invalidate its ranking.

Theory
------
Suppose one company accounts for 6 cents of every dollar in its industry and the leader accounts for
12 cents. Compared with the leader, the first weighs half as much. Compared with the industry, it
still weighs only 6%. The ratio divides two percentages of the same whole, so the whole cancels. Use
the original weights to discuss industry concentration; use the ratio to discuss relative size. It
can fall because the leader grew, even if the smaller company didn't shrink.

Check every returned peer before cutting the display to eight rows. An unreported
weight may belong to a larger peer even if its row sorts off the screen. We still
show available individual percentages, but withhold the leader-relative values
unless all weights in the returned set are known and at least one is positive.
An explicit zero is a known weight; a Boolean flag is not a weight.
This rule says nothing about unreturned peers.
"""

import lab
import numpy as np
import pandas as pd
import yfinance as yf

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
    rows["Leader = 1"] = (
        weight / leader
        if not missing and pd.notna(leader) and leader > 0
        else float("nan")
    )
    rows["Unknown peer weights"] = missing
    return rows.sort_values("Industry weight %", ascending=False, kind="stable").head(8)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
