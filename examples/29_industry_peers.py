"""Read industry peer weights

How much of the US semiconductor peer group is represented by its largest disclosed firms?

Query Industry with the semiconductors key and an explicit US region.
Keep symbol and provider market weight. Sort the returned peers by weight, not rating.
Compare each weight to the largest visible peer on a relative scale of one.

Change the industry. Does the second company have nearly the same weight as the first?

This is a current industry classification, not index membership. Relative-to-leader ratios are not portfolio weights.

Theory
------
The leader-relative measure divides two weights with the same industry denominator, so that
denominator cancels. If one name has a 6% industry weight and the leader has 12%, the smaller
is half the weight of the leader, not half the industry. Its ratio could fall simply because
the leader grew. Keep the original industry percentages when the question is about
concentration rather than the ranking of peers.
"""

import yfinance as yf
import lab

CAPABILITY = ("yf.Industry", "Peer size relative to leader", 4)


def fetch():
    peers = yf.Industry("semiconductors", region="US").top_companies
    return (
        lab.check(peers)[["name", "market weight"]].rename_axis("Symbol").reset_index()
    )


def explore(frame):
    rows = frame.sort_values("market weight", ascending=False).head(8).copy()
    w = rows.pop("market weight")
    rows["Industry weight %"] = 100 * w
    rows["Leader = 1"] = w / w.max() if w.max() > 0 else float("nan")
    return rows


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
