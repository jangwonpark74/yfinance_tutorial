r"""How far must SPY move to pay for a long straddle?

You expect a large move but have no view on its direction. What must one call and one put earn at expiry just to recover their combined purchase price?

Choose the listed strike nearest spot before inspecting premiums. Model buying a call and a put at that same strike and expiry, paying both displayed asks.
Charge $0.65 to open each standard 100-share contract. Plot expiration P/L at the strike, at each attainable break-even and at example prices on either side of spot.

Raise only the call ask by $1, leaving the strike, spot and both IV fields unchanged. How far do the break-evens move, and what happens to the worst dollar loss? Then construct a hypothetical debit larger than the strike and check the zero-price scenario.

These are hypothetical expiry settlements, not realized SPY returns. The two asks need not have been available together. The lab ignores early exercise, financing, taxes and exit or exercise fees; it does not mark the options before expiry.

Theory
------
At expiry a call pays \(\max(S-K,0)\) per share and a put pays \(\max(K-S,0)\). At a common strike K, one or both expire worthless and their sum is the absolute terminal distance \(\lvert S-K\rvert\). Subtract both asks and the per-share equivalent of the two entry fees. The worst settlement is exactly K. Upside profit has no fixed ceiling; on the downside SPY cannot fall below zero.

Suppose the call costs $2.10 and the put $2.00 at strike $100. Premiums cost $410 for the pair; two entry fees bring the total to $411.30. A $4 move from the strike still loses money. Expiration break-even is a premium hurdle, not a one-standard-deviation IV forecast. A volatile path can end back at the strike and lose the entire debit if the position is held unhedged to expiry.

Let \(D\) be the all-in debit per share. The two algebraic roots are \(K-D\) and \(K+D\),
but only nonnegative settlement prices are possible. If \(D=K\), the lower break-even
is exactly zero. If \(D>K\), there is no attainable lower break-even: even at zero,
the put returns only the strike. In this case the replay shows zero as a boundary
scenario, not as a break-even. For a hypothetical 100 strike and 110 debit, the pair
still loses $1,000 at zero, loses $11,000 at the strike, and only breaks even at 210.
This extreme debit illustrates the payoff domain, not a normal SPY quote.
"""
import numpy as np
import pandas as pd

import lab
import option_desk as desk

CAPABILITY = ('option_chain + paired asks', 'Straddle debit, break-evens and expiration P/L', 2)


def fetch():
    return desk.capture(targets=(1.,))


def explore(frame):
    chain = desk.book(frame)
    k = chain.strike(1.)
    call, put = chain.leg('call', k), chain.leg('put', k)
    fees = 2 * desk.FEE
    debit = call.ask + put.ask + fees / desk.SHARES
    lower = k - debit if k >= debit else np.nan
    upper = k + debit
    # When the algebraic lower root is negative, show the attainable downside boundary.
    downside = lower if np.isfinite(lower) else 0.
    end = desk.settlements(chain.spot, k, downside, upper)
    return pd.DataFrame({'Scenario spot USD': end, 'Straddle P/L USD': desk.SHARES * (abs(end - k) - debit),
                         'Lower break-even USD': lower, 'Upper break-even USD': upper, 'Max loss USD': debit * desk.SHARES,
                         'Strike USD': k, 'Call ask/share': call.ask, 'Put ask/share': put.ask, 'Entry fees USD': fees,
                         'Spot USD': chain.spot, 'Chain date': chain.date, 'Expiry': chain.expiry})


if __name__ == '__main__':
    lab.run(__file__, fetch, explore)
