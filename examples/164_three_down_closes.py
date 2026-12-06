r"""Fade three consecutive down closes

Does a sequence of small losses tell a different story from one large loss?

Count negative adjusted-close changes within the last three sessions. Require all three to be negative; a flat close breaks the sequence. A fourth consecutive down close qualifies again.
If the rule qualifies at the close, request whole shares for the next opening auction; otherwise stay in cash. Exit any fill at that session’s close.

Run --streak-case on a four-decline streak. Compare the default overlapping-window rule with a first-confirmed-window policy using the same observed prices.

The count ignores the size of each loss. A persistent decline can produce a string of fresh entries.

Theory
------
Count directions rather than dollars. Four adjusted closes in descending order give three
consecutive declines and qualify, even if each decline was tiny. One huge fall followed by a flat
day breaks the streak. With four declines in a row, the first three and the last three both qualify.
That's two signals from one selloff, not independent evidence of two selloffs. The account may
request a separate trade for each next session; it does not keep holding until the old price
returns.

Both policies count the same close changes \(d_t=C_t-C_{t-1}\). The first-only
version adds a reset condition before the three declines:
\[
d_{t-3}\ge 0,\qquad d_{t-2}<0,\qquad d_{t-1}<0,\qquad d_t<0.
\]
A flat or up close resets the streak; if the preceding change is unobserved
on an otherwise qualifying row, the first-only status is unavailable, not
a confirmed entry. The default policy does not need to observe that reset.

On the fictional tape, a flat close is followed by four declines. The third
decline prompts both books to request a next-open entry. The fourth prompts
only the default book. The books use the same opening limit and fee rules,
but the extra entry has its own fill and close. This compares two prespecified
policies, not two independent signals or proof that either policy is better.
"""

import sys

import lab
import pandas as pd
import strategy_replay as sr
import trade_replay as tr

CAPABILITY = (
    "yf.download + three down closes",
    "SPY rule readings and trade ledger",
    3,
)
SCORE = "Down closes of 3"


def fetch():
    return tr.bars("SPY")


def decide(b, *, first_only=False):
    d = b["Adj Close"].diff()
    count = d.lt(0).where(d.notna()).astype(float).rolling(3).sum()
    if not first_only:
        return sr.signal(count == 3, **{SCORE: count})
    preceding = d.shift(3)
    enter = (count == 3) & preceding.ge(0)
    known = count.ne(3) | preceding.notna()
    return sr.signal(enter.astype("boolean").where(known), **{SCORE: count})


def explore(frame, *, first_only=False, expected_sessions=None):
    return sr.replay(
        frame,
        lambda bars: decide(bars, first_only=first_only),
        expected_sessions=expected_sessions,
    )


def streak_case():
    """Compare both funded replays on the same fictional daily bars."""
    dates = pd.bdate_range("2025-01-06", periods=7).strftime("%Y-%m-%d")
    close = pd.Series([100, 100, 99, 98, 97, 96, 99])
    opening = close.shift(fill_value=100)
    frame = pd.DataFrame(
        {
            "Date": dates,
            "Ticker": "DEMO",
            "Open": opening,
            "Close": close,
            "High": pd.concat([opening, close], axis=1).max(axis=1),
            "Low": pd.concat([opening, close], axis=1).min(axis=1),
            "Adj Close": close,
            "Volume": 1000,
        }
    )
    every = explore(frame)
    first = explore(frame, first_only=True)
    audit = every[
        ["Signal date", "Trade date", SCORE, "Rule state", "Shares", "Net USD"]
    ].rename(
        columns={
            "Rule state": "Every window",
            "Shares": "Every shares",
            "Net USD": "Every net USD",
        }
    )
    return audit.assign(
        **{
            "First window": first["Rule state"],
            "First shares": first.Shares,
            "First net USD": first["Net USD"],
        }
    ).loc[audit[SCORE].eq(3)]


if __name__ == "__main__":
    if sys.argv[1:] == ["--streak-case"]:
        print(
            "Original synthetic teaching data | same bars, separate flat-overnight books"
        )
        print(streak_case().to_string(index=False, float_format="{:.3f}".format))
    else:
        lab.run(__file__, fetch, explore)
