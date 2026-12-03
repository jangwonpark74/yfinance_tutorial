r"""How much can a short iron condor lose on each wing?

If you expect SPY to finish in a range, selling two options brings in premium. How much of that premium survives the purchase of protection, and which side has the larger loss?

At one listed expiry, sell the out-of-the-money put and call nearest 98% and 102% of spot. Buy the more distant put and call nearest 96% and 104%. Require four distinct, ordered strikes.
Use bids for sales and asks for purchases, then subtract four opening fees. Compare the credit with each actual wing width before inspecting hypothetical expiry prices.

Widen only the lower wing in a copy of the chain while holding premiums fixed. Which tail loss changes? Which break-even, if any, moves? Run --wing-case to compare cases where the smaller wing loses money, breaks even, or remains profitable at expiry.

Run --pin-case to trace the separate stock position that can remain after assignment. The plotted credit and maximum loss apply to one intact package at expiry, not guaranteed fills or margin requirements. Early assignment, pin risk and legging can leave a stock position; dividends, financing, exercise and exit fees are excluded.

Theory
------
Think of an iron condor as getting paid upfront for accepting losses outside a middle price range,
with another option on each side to limit the damage. If the share finishes between the two strikes
you sold, none of the options pays at expiry and you keep the opening credit after fees. Far below
that range the put pair loses the distance between its strikes; far above it the call pair loses the
distance between its strikes.

There is only one price at expiry. It can't finish both below the left wing and above the right
wing. For the largest modeled loss per share, use the wider wing and subtract the net credit, not
the sum of both widths. This is an expiration payoff, not a guarantee about what happens if an
option is assigned early.

For a $3 put wing, a $2 call wing and a net credit of $1.10 per share, one standard package can gain $110 but lose $190 on the put side or $90 on the call side. This exercise requires a positive credit smaller than both wings, so two distinct break-evens exist. A large IV-minus-RV reading does not tell you whether an adverse move will reach either wing.

For one contract with net credit per share \(c\), terminal price \(S\), short strikes \(K_P,K_C\),
and wing widths \(W_P,W_C\), expiry P/L in dollars is
\[
100\left[c-\min\{\max(K_P-S,0),W_P\}-\min\{\max(S-K_C,0),W_C\}\right].
\]
A wing narrower than the credit can never create a loss at expiry. In the fictional wing case,
keep the $3 put wing and $2 call wing fixed. At a $2.00 net credit all settlements at or above
the long call break even; there is no unique upper crossing. At a $2.40 credit the call side is
always profitable and the far upper tail still gains $40, while the far lower tail loses $60.
Only the lower zero at $95.60 remains. These are hypothetical package credits, not quotes or
executable opportunities. The default chain exercise still requires two distinct break-evens.

In the separate pin-risk case, keep the worksheet strikes at $95/$98
for the puts and $102/$104 for the calls, with a $112.40 net entry credit.
At a $98 regular-session reference close the intact payoff is +$112.40.
An after-hours print of $96.50 does not determine assignment. If the
short $98 put is assigned and the $95 long put and both calls expire,
the account must buy 100 shares at $98 with no remaining put protection.
In the other assumed branch there is no assignment, so no shares remain.

A later sale at an assumed $90 leaves the assigned branch with −$687.60
before further costs. The intact chart at a hypothetical $90 expiry
settlement shows −$187.60 instead; there the $95 long put still offsets
$500 of loss. The sale after expiry and the expiry payoff are different
events. Do not use the later sale price to decide which option was
exercised. The case assigns no probability to either branch.
"""

import sys

import lab
import numpy as np
import option_desk as desk
import pandas as pd

CAPABILITY = (
    "option_chain + four quoted legs",
    "Iron condor credit, unequal wing losses and break-evens",
    2,
)


def fetch():
    return desk.capture(targets=(0.96, 0.98, 1.02, 1.04))


def expiry_pnl(end, lp, sp, sc, lc, credit):
    put_liability = np.clip(sp - end, 0, sp - lp)
    call_liability = np.clip(end - sc, 0, lc - sc)
    return desk.SHARES * (credit - put_liability - call_liability)


def wing_case():
    """Hold fictional strike widths fixed and vary only the net package credit."""
    lp, sp, sc, lc = 95.0, 98.0, 102.0, 104.0
    end = np.array([90.0, 100.0, 110.0])
    rows = []
    for credit in (1.10, 2.0, 2.40):
        put_tail, center, call_tail = expiry_pnl(end, lp, sp, sc, lc, credit)
        call_width = lc - sc
        if credit < call_width:
            upper = f"{sc + credit:.2f}"
        elif credit == call_width:
            upper = f"At or above {lc:.2f}"
        else:
            upper = "None"
        rows.append(
            {
                "Net credit/share": credit,
                "Put tail P/L USD": put_tail,
                "Center P/L USD": center,
                "Call tail P/L USD": call_tail,
                "Lower break-even USD": sp - credit,
                "Upper zero P/L": upper,
            }
        )
    return pd.DataFrame(rows)


def pin_case():
    """Compare assumed expiry branches, then account for a later stock sale."""
    lp, sp, sc, lc = 95.0, 98.0, 102.0, 104.0
    credit_usd, reference, later_sale = 112.40, 98.0, 90.0
    assigned_shares = desk.SHARES
    ledger = pd.DataFrame(
        [
            ("No assignment", "Net entry credit", 0, credit_usd),
            ("No assignment", "All legs expire", 0, 0.0),
            ("Short put assigned", "Net entry credit", 0, credit_usd),
            (
                "Short put assigned",
                "Buy shares at short strike",
                assigned_shares,
                -sp * assigned_shares,
            ),
            (
                "Short put assigned",
                "Later sale; no put remains",
                -assigned_shares,
                later_sale * assigned_shares,
            ),
        ],
        columns=["Path", "Event", "Share change", "Economic cash flow USD"],
    )
    groups = ledger.groupby("Path", sort=False)
    ledger["Shares after event"] = groups["Share change"].cumsum()
    ledger["Cumulative flow USD"] = groups["Economic cash flow USD"].cumsum()
    intact = pd.DataFrame(
        {
            "Hypothetical expiry spot USD": [reference, later_sale],
            "Intact package P/L USD": expiry_pnl(
                np.array([reference, later_sale]),
                lp,
                sp,
                sc,
                lc,
                credit_usd / desk.SHARES,
            ),
        }
    )
    return ledger, intact


def explore(frame):
    chain = desk.book(frame)
    lp, sp, sc, lc = [chain.strike(r) for r in (0.96, 0.98, 1.02, 1.04)]
    if not lp < sp < chain.spot < sc < lc:
        raise ValueError(
            "need four distinct, ordered OTM strikes; do not substitute a different structure"
        )
    long_put, short_put = chain.leg("put", lp), chain.leg("put", sp)
    short_call, long_call = chain.leg("call", sc), chain.leg("call", lc)
    fees = 4 * desk.FEE
    credit = (
        short_put.bid
        + short_call.bid
        - long_put.ask
        - long_call.ask
        - fees / desk.SHARES
    )
    if not 0 < credit < min(sp - lp, lc - sc):
        raise ValueError(
            "no two-break-even condor: net credit must be positive and smaller than each wing"
        )
    end = desk.settlements(chain.spot, lp, sp - credit, sp, sc, sc + credit, lc)
    return pd.DataFrame(
        {
            "Scenario spot USD": end,
            "Condor P/L USD": expiry_pnl(end, lp, sp, sc, lc, credit),
            "Net credit/share": credit,
            "Max gain USD": desk.SHARES * credit,
            "Max loss USD": desk.SHARES * (max(sp - lp, lc - sc) - credit),
            "Lower break-even USD": sp - credit,
            "Upper break-even USD": sc + credit,
            "Long put K": lp,
            "Short put K": sp,
            "Short call K": sc,
            "Long call K": lc,
            "Entry fees USD": fees,
            "Spot USD": chain.spot,
            "Chain date": chain.date,
            "Expiry": chain.expiry,
        }
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--wing-case"]:
        print(
            "Original synthetic teaching data | same strikes, hypothetical net credits"
        )
        print(wing_case().to_string(index=False, float_format="{:.2f}".format))
    elif sys.argv[1:] == ["--pin-case"]:
        ledger, intact = pin_case()
        print(
            "Original synthetic prices | reference close $98 | after-hours mark $96.50"
        )
        print(ledger.to_string(index=False, float_format="{:.2f}".format))
        print()
        print(intact.to_string(index=False, float_format="{:.2f}".format))
    else:
        lab.run(__file__, fetch, explore)
