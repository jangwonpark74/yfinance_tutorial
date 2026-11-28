"""Follow a five-day trend signal into a cash account

If SPY rose over the last five sessions, what would a next-open order actually have earned after both fees?

At each signal close, measure the five-session adjusted return. When it is positive, size whole shares from available cash against a limit set 2% above the ordinary close, rounded down to cents.
If the next open exceeds the limit, cancel the order. Otherwise buy at the open and sell at that session’s close, paying 5 bp on each notional. Replay daily entry under identical rules and keep zero-interest cash as a second benchmark.

Export the ledger. Reconcile one fill as shares times (close minus open), less both fees. Then compare all three final balances. Does beating daily entry necessarily mean the rule made money?

Daily bars do not establish that an auction would have filled the requested size. Both trading accounts are flat overnight; daily entry is not buy-and-hold.

Theory
------
A decision to enter is not yet an exposure. Shares must be affordable at the highest
permitted entry price before tomorrow’s open is known. With $10,000, a $100 signal close, a
$102 opening limit and a 5 bp entry fee, at most 97 whole shares are requested. A $103 open
then leaves the account in cash, even on a day that later rallies. Compare with daily entry
to isolate timing under the same rules, and with cash to see whether the trades earned
anything in absolute dollars.
"""
import numpy as np

import holding_period as hp
import lab
import trade_replay as tr

CAPABILITY = ('yf.download + lagged trend + cash ledger', 'Costed rule, daily entry and cash by trade date', 3)


def fetch():
    return tr.bars('SPY')[['Date', *hp.PRICES]]


def explore(frame):
    days = hp.test_year(hp.panel(frame))
    enter = hp.trend(days)
    tickets = tr.account(days, enter)
    daily = tr.account(days, np.ones(len(days)))
    evidence = days[['Trade date', 'Trailing 5d bp', 'Signal close USD', 'Open USD', 'Close USD']]
    return evidence.assign(Enter=enter).join(tickets).assign(**{
        'Daily entry USD': daily['Equity USD'], 'Cash USD': tr.START_USD,
    }).reset_index()


if __name__ == '__main__':
    lab.run(__file__, fetch, explore)
