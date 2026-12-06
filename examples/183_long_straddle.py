r"""How far must SPY move to pay for a long straddle?

You expect a large move but have no view on its direction. What must one call and one put earn at expiry just to recover their combined purchase price?

Choose the listed strike nearest spot before inspecting premiums. Model buying a call and a put at that same strike and expiry, paying both displayed asks.
Charge $0.65 to open each standard 100-share contract. Plot expiration P/L at the strike, at each attainable break-even and at example prices on either side of spot.

Raise only the call ask by $1, leaving the strike, spot and both IV fields unchanged. How far do the break-evens move, and what happens to the worst dollar loss? Then try --hedge-path-case: can two paths ending at the same price give a different result if you trade stock before expiry?

These are hypothetical expiry settlements, not realized SPY returns. The two asks need not have been available together. The lab ignores early exercise, financing, taxes and exit or exercise fees; it does not mark the options before expiry.

Theory
------
A long straddle pairs a call with a put at the same strike and expiry. Either a rise or a fall can
pay off, but you must cover the price of both options. If SPY finishes at the strike, neither option
pays anything: you lose both premiums and the entry fees. Above the strike the call pays the
distance above it; below, the put pays the distance below. It is the distance from the strike at
expiry, not the direction or the distance traveled along the way, that determines the payout.

With S the expiry price and K the strike, the per-share payoffs are \(\max(S-K,0)\) and
\(\max(K-S,0)\). They sum to \(\lvert S-K\rvert\). Subtract both asks and both fees converted to
dollars per share to get net profit. Upside has no fixed ceiling, but on the downside the share
price cannot fall below zero.

**Fictional example: a $100 strike.** Check the chart’s input source before comparing exact numbers. Suppose the call costs $2.10 and the put $2.00. Premiums cost $410 for the pair; two entry fees bring the total to $411.30. A $4 move from the strike still loses money. Expiration break-even is a premium hurdle, not a one-standard-deviation IV forecast. A volatile path can end back at the strike and lose the entire debit if the position is held unhedged to expiry.

**Worked case: same expiry price, different stock trades.** Both synthetic paths
start and end at $100, so both unhedged straddles lose $411.30. In a separate
hedged version, check the option delta once, before expiry. On the flat path,
assume the combined delta is zero and do nothing. On the path that reaches $110,
assume the combined delta then is +0.50 per share. Short 50 shares against the
one-pair position, then buy them back at the $100 expiry price. At one cent per
share per stock fill, the hedge makes $499 net. The options still lose $411.30,
but the combined result is +$87.70.

The example stipulates delta and fills; it does not estimate Greeks from the
saved chain or assume the trader knows the expiry price at the hedge check.
The hedge neutralizes the assumed delta only at that check. Short-sale proceeds
are not profit or freely spendable cash. The ledger ignores margin, stock
borrow, dividends, interest and slippage; it is not a backtest of a hedge rule.

Let \(D\) be the all-in debit per share. The two algebraic roots are \(K-D\) and \(K+D\),
but only nonnegative settlement prices are possible. If \(D=K\), the lower break-even
is exactly zero. If \(D>K\), there is no attainable lower break-even: even at zero,
the put returns only the strike. In this case the replay shows zero as a boundary
scenario, not as a break-even. For a hypothetical 100 strike and 110 debit, the pair
still loses $1,000 at zero, loses $11,000 at the strike, and only breaks even at 210.
This extreme debit illustrates the payoff domain, not a normal SPY quote.
"""

import sys

import lab
import numpy as np
import option_desk as desk
import pandas as pd

CAPABILITY = (
    "option_chain + paired asks",
    "Straddle debit, break-evens and expiration P/L",
    2,
)


def fetch():
    return desk.capture(targets=(1.0,))


def explore(frame):
    chain = desk.book(frame)
    k = chain.strike(1.0)
    call, put = chain.leg("call", k), chain.leg("put", k)
    fees = 2 * desk.FEE
    debit = call.ask + put.ask + fees / desk.SHARES
    lower = k - debit if k >= debit else np.nan
    upper = k + debit
    # When the algebraic lower root is negative, show the attainable downside boundary.
    downside = lower if np.isfinite(lower) else 0.0
    end = desk.settlements(chain.spot, k, downside, upper)
    return pd.DataFrame(
        {
            "Scenario spot USD": end,
            "Straddle P/L USD": desk.SHARES * (abs(end - k) - debit),
            "Lower break-even USD": lower,
            "Upper break-even USD": upper,
            "Max loss USD": debit * desk.SHARES,
            "Strike USD": k,
            "Call ask/share": call.ask,
            "Put ask/share": put.ask,
            "Entry fees USD": fees,
            "Spot USD": chain.spot,
            "Chain date": chain.date,
            "Expiry": chain.expiry,
        }
    )


def hedge_path_case():
    """Reconcile hypothetical stock fills separately from the option settlement."""
    strike, call_ask, put_ask = 100.0, 2.10, 2.00
    entry_cash = -desk.SHARES * (call_ask + put_ask) - 2 * desk.FEE
    fee_per_stock_share = 0.01
    rows = []
    for path, check_spot, check_delta in (
        ("Flat", 100.0, 0.0),
        ("Rise then return", 110.0, 0.50),
    ):
        end_spot = 100.0
        hedge = -int(
            desk.SHARES * check_delta
        )  # exact whole shares for these two assumptions
        events = [
            ("Open options", strike, None, 0, entry_cash),
            ("Check hedge", check_spot, check_delta, hedge, 0.0),
            (
                "Expire and flatten",
                end_spot,
                None,
                -hedge,
                desk.SHARES * abs(end_spot - strike),
            ),
        ]
        shares = 0
        cumulative = 0.0
        for event, spot, delta, traded, option_cash in events:
            shares += traded
            stock_fee = abs(traded) * fee_per_stock_share
            stock_cash = -traded * spot - stock_fee
            cumulative += option_cash + stock_cash
            rows.append(
                (
                    path,
                    event,
                    spot,
                    delta,
                    traded,
                    shares,
                    option_cash,
                    stock_fee,
                    stock_cash,
                    cumulative,
                )
            )
    return pd.DataFrame(
        rows,
        columns=[
            "Path",
            "Event",
            "Spot USD",
            "Assumed option delta/share",
            "Shares traded",
            "Shares held",
            "Option cash flow USD",
            "Stock fee USD",
            "Net stock cash flow USD",
            "Cumulative flow USD",
        ],
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--hedge-path-case"]:
        print(
            "Original synthetic paths | cumulative cash flow is final P/L only after flattening"
        )
        print(
            hedge_path_case().to_string(
                index=False, na_rep="n/a", float_format="{:.2f}".format
            )
        )
    else:
        lab.run(__file__, fetch, explore)
