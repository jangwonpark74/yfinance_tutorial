r"""How long does a cash reserve prevent forced sales?

Can segregating $10 at the start fund ten checks without selling SPY?

Hold $90 in SPY and $10 in non-interest-bearing cash. Mark equity, pay $1 from cash first and sell equity only for any remainder.

Raise the reserve, holding initial wealth at $100. What exposure pays for the extra runway?

There are no replenishments, fees or settlement delays. The cash balance is not the entire portfolio’s liquidity in an actual market.

Theory
------
**Separate cash payments from share sales.** Every dollar reserved in cash reduces the initial
equity investment by a dollar. Use cash first for each check. Record only the unpaid remainder
as the amount that requires selling shares.

A $10 reserve facing $1 per interval funds ten full checks. On the eleventh interval the reserve is zero; paying the next dollar requires a sale or an outside contribution.
"""

import institutional_desk as d
import lab
import pandas as pd

CAPABILITY = ("yf.download + cash runway", "Cash reserve USD", 3)


def fetch():
    return d.capture(("SPY",))


def explore(frame):
    r = d.spending_returns(frame)
    cash, equity = 10.0, 90.0
    log = []
    for date, change in r.items():
        equity *= 1 + change
        from_cash = min(cash, 1.0)
        sale = min(equity, 1 - from_cash)
        cash -= from_cash
        equity -= sale
        log.append((date, cash, sale, 1 - from_cash - sale, equity + cash))
    return pd.DataFrame(
        log,
        columns=[
            "Date",
            "Cash reserve USD",
            "Equity sold USD",
            "Unpaid USD",
            "Closing assets USD",
        ],
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore, event_report=d.runway_report)
