r"""Reverse the market tape, not the spending plan

Can the same collection of returns leave a different amount for a spender?

Replay a closing $1 draw twice. Reverse the order of SPY returns on the second path while keeping withdrawal dates unchanged.

Set the draw to zero in both replays. Does the final ordering difference survive?

The reversed tape is an invented path on the same interval labels, not a second historical market or an independent trial.

Theory
------
Multiplication commutes; cash flows interleaved with multiplication do not. A dollar withdrawn early reduces what remains for all later returns. A bad early sequence can force more units to be sold before recovery.

A $100 account facing +10% then −10% and a $1 draw after each move finishes at $97.10. Reversing the moves leaves $96.90. Without draws both paths finish at $99.
"""

import institutional_desk as d
import lab
import pandas as pd

CAPABILITY = ("yf.download + sequence risk", "Forward USD", 3)


def fetch():
    return d.capture(("SPY",))


def explore(frame):
    r = d.spending_returns(frame)
    reverse = pd.Series(r.to_numpy()[::-1], index=r.index)
    a = d.spending_path(r, lambda _: 1)
    b = d.spending_path(reverse, lambda _: 1)
    return d.rows(
        {
            "Forward return %": 100 * r,
            "Reversed return %": 100 * reverse,
            "Forward USD": a.Closing,
            "Reversed USD": b.Closing,
            "Forward unpaid USD": a.Unpaid,
            "Reversed unpaid USD": b.Unpaid,
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
