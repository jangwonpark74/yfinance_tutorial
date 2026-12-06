"""What upside pays for a protective collar on 100 SPY shares?

You already own 100 shares. If you buy a downside put and write a covered call to help fund it, how does your outcome compare with buying the put alone or keeping the shares unhedged?

Mark the shares at the chain’s reference spot. Choose the out-of-the-money put nearest 98% of spot and call nearest 102%, both at the same expiry. Buy the put at its ask and sell the call at its bid.
Price all three alternatives at identical hypothetical settlements. Report the signed hedge cost, downside floor and forgone upside; compare wing IV separately from cash premium.

Find the settlement where the collar and put-only hedge earn the same P/L.
Raise the call bid, then change only its IV. Which change moves that crossing? Run --assignment-case to see why identical expiry prices need not produce the same P/L.

The starting share mark is not a purchase fill or the investor’s tax basis. P/L excludes dividends, financing, taxes, early assignment and exit or exercise fees. None of the settlements is a forecast; an American-style covered call can be assigned before expiry.

Theory
------
Picture an investor who owns the shares and wants a floor under their expiry value. Buying a put
gives the investor the right to sell at the lower strike even if the market falls farther. To help
pay for it, the investor sells a call and gives up gains above the higher strike. Between those two
strikes, the shares still rise or fall dollar for dollar.

That floor and ceiling describe the ending value, not profit. For profit per share, subtract the
starting share price and the net cost of the options: put ask paid minus call bid received plus
opening fees per share. If that cost is negative, you received a credit. Compare the collar, the
put-only hedge and unhedged shares from the same starting price.

A put can show a higher implied volatility than the call yet have a smaller dollar premium. Wing IV depends on strike, maturity and pricing assumptions; it is not cash that can be spent on protection. A lower entry cost for the collar comes with a continuing obligation: above the call strike the shares alone keep gaining but the collar stops. Between the strikes, its difference from unhedged shares is just the overlay cost.

Against the put-only hedge, the collar differs by the short call's bid less its
opening fee, minus call intrinsic value at expiry. If that net credit is positive,
both alternatives have the same P/L when settlement equals the call strike plus
the net credit per share. Below that settlement the collar leads; above it the
put-only hedge leads. This crossing is not either strategy's zero-P/L break-even.
If the call bid exactly covers its fee, the strategies tie at or below the call
strike; if the fee exceeds the bid, the collar never leads or ties.

In a separate fictional case, start with 100 shares marked at $100, buy
a $95 put and write a $105 call. The two $2 premiums offset, but opening
fees still cost $1.30. The shares finish at $106 in both paths. If assigned
before the ex-dividend date, you deliver the shares at $105 and do not
earn the $1.20-per-share dividend. If assigned at expiry after holding
through the ex-date, you deliver at the same $105 and keep the $120
dividend entitlement. The remaining put expires worthless in both paths.

With no interest or other costs, the two paths earn $498.70 and $618.70
from the initial mark. This is an entitlement comparison, not a prediction
of when a call holder will exercise. The dividend is included in economic
P/L once earned, not assumed available as cash before payment. The main
chart still excludes assignment before expiry and all dividends.
"""

import sys

import lab
import numpy as np
import option_desk as desk
import pandas as pd

CAPABILITY = (
    "option_chain + covered call and protective put",
    "Collar vs shares and put-only hedge, with wing IV",
    2,
)


def fetch():
    return desk.capture(targets=(0.98, 1.02))


def explore(frame):
    chain = desk.book(frame)
    floor, cap = chain.strike(0.98), chain.strike(1.02)
    put, call = chain.leg("put", floor), chain.leg("call", cap)
    debit = put.ask - call.bid + 2 * desk.FEE / desk.SHARES
    call_net = call.bid - desk.FEE / desk.SHARES
    if abs(call_net) < 1e-12:  # treat floating-point fee equality as zero
        call_net = 0.0
    crossing = cap + call_net if call_net > 0 else np.nan
    relation = (
        "One crossing"
        if call_net > 0
        else "Tie through call strike" if call_net == 0 else "Put-only always leads"
    )
    end = desk.settlements(chain.spot, floor, cap, crossing)
    advantage = desk.SHARES * (call_net - np.maximum(end - cap, 0))
    shares = desk.SHARES * (end - chain.spot)
    return pd.DataFrame(
        {
            "Scenario spot USD": end,
            "Shares P/L USD": shares,
            "Put-only P/L USD": shares
            + desk.SHARES * (np.maximum(floor - end, 0) - put.ask)
            - desk.FEE,
            "Collar P/L USD": desk.SHARES
            * (np.clip(end, floor, cap) - chain.spot - debit),
            "Collar less put-only USD": advantage,
            "Equal P/L spot USD": crossing,
            "Put-only comparison": relation,
            "Net call credit/share": call_net,
            "Net hedge debit/share": debit,
            "Floor P/L USD": desk.SHARES * (floor - chain.spot - debit),
            "Cap P/L USD": desk.SHARES * (cap - chain.spot - debit),
            "Put strike USD": floor,
            "Call strike USD": cap,
            "Put ask/share": put.ask,
            "Call bid/share": call.bid,
            "Put IV %": put["IV %"],
            "Call IV %": call["IV %"],
            "Put minus call IV pp": put["IV %"] - call["IV %"],
            "Spot USD": chain.spot,
            "Chain date": chain.date,
            "Expiry": chain.expiry,
        }
    )


def assignment_case():
    """Trace two assumed call assignment dates on original fictional inputs."""
    start, floor, cap, terminal = 100.0, 95.0, 105.0, 106.0
    fees, dividend_per_share = 2 * desk.FEE, 1.20
    delivery_gain = desk.SHARES * (cap - start)
    put_payoff = desk.SHARES * max(floor - terminal, 0.0)
    rows = []
    for path, entitled in (
        ("Assigned before ex-date", False),
        ("Assigned at expiry", True),
    ):
        dividend = desk.SHARES * dividend_per_share if entitled else 0.0
        rows.append(
            {
                "Path": path,
                "Expiry spot USD": terminal,
                "Delivery strike USD": cap,
                "Share gain USD": delivery_gain,
                "Put payoff USD": put_payoff,
                "Dividend earned USD": dividend,
                "Entry fees USD": fees,
                "Economic P/L USD": delivery_gain + put_payoff + dividend - fees,
            }
        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    if sys.argv[1:] == ["--assignment-case"]:
        print(
            "Original synthetic case | offsetting premiums | conditional assignment paths"
        )
        print(assignment_case().to_string(index=False, float_format="{:.2f}".format))
    else:
        lab.run(__file__, fetch, explore)
