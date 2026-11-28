"""What upside pays for a protective collar on 100 SPY shares?

You already own 100 shares. If you buy a downside put and write a covered call to help fund it, how does your outcome compare with buying the put alone or keeping the shares unhedged?

Mark the shares at the chain’s reference spot. Choose the out-of-the-money put nearest 98% of spot and call nearest 102%, both at the same expiry. Buy the put at its ask and sell the call at its bid.
Price all three alternatives at identical hypothetical settlements. Report the signed hedge cost, downside floor and forgone upside; compare wing IV separately from cash premium.

Find the settlement where the collar and put-only hedge earn the same P/L.
Raise the call bid, then change only its IV. Which change moves that crossing?

The starting share mark is not a purchase fill or the investor’s tax basis. P/L excludes dividends, financing, taxes, early assignment and exit or exercise fees. None of the settlements is a forecast; an American-style covered call can be assigned before expiry.

Theory
------
The put gives the holder the right to sell at the floor strike. The call buyer can take the shares at the cap strike. At expiry the share-plus-options position is therefore worth the terminal share price clipped between those strikes. Subtract starting spot and the signed overlay cost: put ask minus call bid plus opening fees per share. A negative cost is a credit, not zero. Compare all alternatives from the same starting mark.

A put can show a higher implied volatility than the call yet have a smaller dollar premium. Wing IV depends on strike, maturity and pricing assumptions; it is not cash that can be spent on protection. A lower entry cost for the collar comes with a continuing obligation: above the call strike the shares alone keep gaining but the collar stops. Between the strikes, its difference from unhedged shares is just the overlay cost.

Against the put-only hedge, the collar differs by the short call's bid less its
opening fee, minus call intrinsic value at expiry. If that net credit is positive,
both alternatives have the same P/L when settlement equals the call strike plus
the net credit per share. Below that settlement the collar leads; above it the
put-only hedge leads. This crossing is not either strategy's zero-P/L break-even.
If the call bid exactly covers its fee, the strategies tie at or below the call
strike; if the fee exceeds the bid, the collar never leads or ties.
"""
import numpy as np
import pandas as pd

import lab
import option_desk as desk

CAPABILITY = ('option_chain + covered call and protective put', 'Collar vs shares and put-only hedge, with wing IV', 2)


def fetch():
    return desk.capture(targets=(.98, 1.02))


def explore(frame):
    chain = desk.book(frame)
    floor, cap = chain.strike(.98), chain.strike(1.02)
    put, call = chain.leg('put', floor), chain.leg('call', cap)
    debit = put.ask - call.bid + 2 * desk.FEE / desk.SHARES
    call_net = call.bid - desk.FEE / desk.SHARES
    if abs(call_net) < 1e-12:  # treat floating-point fee equality as zero
        call_net = 0.0
    crossing = cap + call_net if call_net > 0 else np.nan
    relation = ("One crossing" if call_net > 0
                else "Tie through call strike" if call_net == 0 else "Put-only always leads")
    end = desk.settlements(chain.spot, floor, cap, crossing)
    advantage = desk.SHARES * (call_net - np.maximum(end - cap, 0))
    shares = desk.SHARES * (end - chain.spot)
    return pd.DataFrame({'Scenario spot USD': end, 'Shares P/L USD': shares,
                         'Put-only P/L USD': shares + desk.SHARES * (np.maximum(floor - end, 0) - put.ask) - desk.FEE,
                         'Collar P/L USD': desk.SHARES * (np.clip(end, floor, cap) - chain.spot - debit),
                         'Collar less put-only USD': advantage,
                         'Equal P/L spot USD': crossing, 'Put-only comparison': relation,
                         'Net call credit/share': call_net,
                         'Net hedge debit/share': debit, 'Floor P/L USD': desk.SHARES * (floor - chain.spot - debit),
                         'Cap P/L USD': desk.SHARES * (cap - chain.spot - debit), 'Put strike USD': floor, 'Call strike USD': cap,
                         'Put ask/share': put.ask, 'Call bid/share': call.bid, 'Put IV %': put['IV %'], 'Call IV %': call['IV %'],
                         'Put minus call IV pp': put['IV %'] - call['IV %'], 'Spot USD': chain.spot,
                         'Chain date': chain.date, 'Expiry': chain.expiry})


if __name__ == '__main__':
    lab.run(__file__, fetch, explore)
