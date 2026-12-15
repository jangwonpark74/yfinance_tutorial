r"""Does the spending check clear before or after the market move?

Two accounts owe $1 per interval. How much does payment timing alone change the ending balance?

Start both SPY accounts with $100 and use the same adjusted returns. Pay $1 either before or after the move, limited by available cash value.

Try one +10% interval and one −10% interval separately. Does early payment always hurt?

Fractional liquidation at the mark is assumed instantaneous and free. This is a spending stress, not a sustainable daily withdrawal rate.

Theory
------
**Calculate the return on the withdrawn amount.** When both accounts can fund a withdrawal W,
paying at the end leaves W times the period return more than paying at the start. A negative
return reverses the advantage. If money runs out, compare the actual payments instead.

For funded spending W, opening wealth A and return r, compare \((A-W)(1+r)\) with \(A(1+r)-W\). The second minus the first is \(Wr\). A depleted account cannot pay more than it owns.

On $100 with a $1 draw and a +10% return, early payment leaves $108.90; late payment leaves $109. The extra ten cents is the return earned on the dollar before it left.
"""

import institutional_desk as d
import lab

CAPABILITY = ("yf.download + withdrawal timing", "Start draw balance USD", 3)


def fetch():
    return d.capture(("SPY",))


def explore(frame):
    r = d.spending_returns(frame)
    a = d.spending_path(r, lambda _: 1, at_start=True)
    b = d.spending_path(r, lambda _: 1)
    return d.rows(
        {
            "Start draw balance USD": a.Closing,
            "End draw balance USD": b.Closing,
            "Start unpaid USD": a.Unpaid,
            "End unpaid USD": b.Unpaid,
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
