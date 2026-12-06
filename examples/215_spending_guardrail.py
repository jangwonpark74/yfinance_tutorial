r"""When can the committee cut the check?

Will a spending trigger use yesterday’s known balance or today’s yet-unknown loss?

Authorize $1 at opening wealth of $90 or more, otherwise $0.50. Pay at the close, without borrowing, and expose any unpaid amount.

Shock today’s close while holding its opening wealth fixed. Does today’s authorization change, or only the next one?

The $90 threshold is an assumed policy on nominal remaining capital. Withdrawals themselves can trigger it without a market loss.

Theory
------
A rule is implementable only if its input exists when the decision is made. Freeze authorization from the opening balance, then apply the return and pay from available assets. Do not retroactively cut the promised check just because the close was poor.

An account opening at $92 authorizes $1. A fall to $80 before payment does not change that authorization. If it closes at $79, the following interval starts below the threshold and authorizes $0.50.
"""

import institutional_desk as d
import lab

CAPABILITY = ("yf.download + guardrail", "Authorized draw USD", 3)


def fetch():
    return d.capture(("SPY",))


def explore(frame):
    r = d.spending_returns(frame)
    book = d.spending_path(r, lambda opening: 1 if opening >= 90 - d.USD_EPS else 0.5)
    return d.rows(
        {
            "Opening USD": book.Opening,
            "Authorized draw USD": book.Requested,
            "Paid USD": book.Paid,
            "Unpaid USD": book.Unpaid,
            "Closing USD": book.Closing,
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
