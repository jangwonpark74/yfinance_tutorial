"""How much can a short iron condor lose on each wing?

If you expect SPY to finish in a range, selling two options brings in premium. How much of that premium survives the purchase of protection, and which side has the larger loss?

At one listed expiry, sell the out-of-the-money put and call nearest 98% and 102% of spot. Buy the more distant put and call nearest 96% and 104%. Require four distinct, ordered strikes.
Use bids for sales and asks for purchases, then subtract four opening fees. Compare the credit with each actual wing width before inspecting hypothetical expiry prices.

Widen only the lower wing in a copy of the chain while holding premiums fixed. Which tail loss changes? Which break-even, if any, moves?

The credit and maximum loss are for one intact package held to expiry, not guaranteed fills or margin requirements. Early assignment, pin risk and legging can leave a stock position; dividends, financing, exercise and exit fees are excluded.

Theory
------
Between the short strikes, all four options expire worthless and the opening credit after fees is the gain. Below the long put, the put spread costs its entire width. Above the long call, the call spread costs its width instead. The two spreads cannot both finish in the money: subtract the credit from the wider wing, not the sum of the widths, to get the worst modeled loss per share.

For a $3 put wing, a $2 call wing and a net credit of $1.10 per share, one standard package can gain $110 but lose $190 on the put side or $90 on the call side. This exercise requires a positive credit smaller than both wings, so two distinct break-evens exist. A large IV-minus-RV reading does not tell you whether an adverse move will reach either wing.
"""
import numpy as np
import pandas as pd

import lab
import option_desk as desk

CAPABILITY = ('option_chain + four quoted legs', 'Iron condor credit, unequal wing losses and break-evens', 2)


def fetch():
    return desk.capture(targets=(.96, .98, 1.02, 1.04))


def explore(frame):
    chain = desk.book(frame)
    lp, sp, sc, lc = [chain.strike(r) for r in (.96, .98, 1.02, 1.04)]
    if not lp < sp < chain.spot < sc < lc:
        raise ValueError('need four distinct, ordered OTM strikes; do not substitute a different structure')
    long_put, short_put = chain.leg('put', lp), chain.leg('put', sp)
    short_call, long_call = chain.leg('call', sc), chain.leg('call', lc)
    fees = 4 * desk.FEE
    credit = short_put.bid + short_call.bid - long_put.ask - long_call.ask - fees / desk.SHARES
    if not 0 < credit < min(sp - lp, lc - sc):
        raise ValueError('no two-break-even condor: net credit must be positive and smaller than each wing')
    end = desk.settlements(chain.spot, lp, sp - credit, sp, sc, sc + credit, lc)
    put_loss = np.clip(sp - end, 0, sp - lp)
    call_loss = np.clip(end - sc, 0, lc - sc)
    return pd.DataFrame({'Scenario spot USD': end, 'Condor P/L USD': desk.SHARES * (credit - put_loss - call_loss),
                         'Net credit/share': credit, 'Max gain USD': desk.SHARES * credit,
                         'Max loss USD': desk.SHARES * (max(sp - lp, lc - sc) - credit),
                         'Lower break-even USD': sp - credit, 'Upper break-even USD': sc + credit,
                         'Long put K': lp, 'Short put K': sp, 'Short call K': sc, 'Long call K': lc,
                         'Entry fees USD': fees, 'Spot USD': chain.spot, 'Chain date': chain.date, 'Expiry': chain.expiry})


if __name__ == '__main__':
    lab.run(__file__, fetch, explore)
