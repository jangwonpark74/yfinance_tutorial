r"""Who bears the risk of a spending cut?

Does a rule that preserves portfolio value also preserve the beneficiary’s income?

Pay at each close. Compare a fixed $1 request with 1% of that interval’s opening wealth; show payments and assets left.

After a loss, compare the next dollar payment. Which rule cuts the beneficiary’s income automatically?

An interval is an observed return step, not a year. The exaggerated draw rate isolates the spending mechanism.

Theory
------
With a fixed dollar schedule the account absorbs the variability until it cannot pay. With a fixed fraction of opening wealth, a market loss feeds into the next budget. Compare dollars distributed as well as residual assets; a larger ending balance may simply mean less was paid.

On $80 of opening capital a 1% authorization is $0.80, not $1. When compared with the fixed check, twenty cents stays invested at the beneficiary’s expense.
"""

import institutional_desk as d
import lab

CAPABILITY = ("yf.download + spending base", "Fixed draw USD", 3)


def fetch():
    return d.capture(("SPY",))


def explore(frame):
    r = d.spending_returns(frame)
    a = d.spending_path(r, lambda _: 1)
    b = d.spending_path(r, lambda opening: 0.01 * opening)
    return d.rows(
        {
            "Fixed draw USD": a.Paid,
            "Fractional draw USD": b.Paid,
            "Fixed unpaid USD": a.Unpaid,
            "Fractional unpaid USD": b.Unpaid,
            "Fixed balance USD": a.Closing,
            "Fractional balance USD": b.Closing,
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
