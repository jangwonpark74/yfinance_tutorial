r"""Trade only when a ridge forecast clears costs

Does a forecast of a positive SPY session still warrant a trade after entry and exit costs?

Standardize the six trailing features and shrink the regression coefficients. Compare predicted next-session basis points with the exact two-sided fee hurdle, not zero.
Translate the score into a cash allocation after the signal close. Replay the next session using the published USD open and close.

Run the offline fee case. Compare higher fees after the decision with higher fees
known before the decision. Which scenario still sends an order?

Small return forecasts are sensitive to even modest execution costs. A simulated fill is not a broker transaction.

Theory
------
A correct forecast of a small rise can still lose money: you pay once to buy and again to sell. If
the open is O, the close is C and the one-way fee rate is f, one share costs \(O(1+f)\) and brings
back \(C(1-f)\). Set those amounts equal and the break-even price ratio is \(\frac
CO=\frac{1+f}{1-f}\).

At 5 basis points per side (0.05%), the daytime price gain must exceed about 10.005 basis points for
a profit. Ridge estimates the move from open to close, not last night's gap. A forecast above the
hurdle permits a simulated order; the opening price may prevent a fill, and even a filled trade can
lose.

Run python examples/138_ridge_cost_hurdle.py --fee-case. Keep the forecast at 20 bp
and the synthetic session at 100 to 100.20. At 5 bp per side the order passes and earns
about 9.69 USD after fees. Replaying that same order at 15 bp per side instead loses about
9.73 USD. If 15 bp per side is known before ordering, the hurdle is about 30.045 bp and
there is no order. The first stress holds the decision fixed and changes the settlement
cost; the second changes the decision rule before the session. Neither needs the realized
close to decide.
"""

import sys

import lab
import pandas as pd
import trade_replay as tr
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

CAPABILITY = ("yf.download + Ridge regression", "SPY dated trade ledger", 3)
TERMS = {
    "Ridge regression": "A linear return model that penalizes large squared coefficients to reduce sensitivity to noisy data.",
    "Opening limit": "A maximum entry price fixed before the next open. In this replay an opening price above it means no trade that day.",
}
SCORE = "Forecast bp"


def fetch():
    return tr.bars("SPY")


def decide(train, features):
    model = make_pipeline(StandardScaler(), Ridge(alpha=50))
    model.fit(train[tr.X], train[tr.Y])
    bp = model.predict(features)
    return bp, bp > tr.HURDLE


def explore(frame):
    return tr.replay(frame, decide, SCORE)


def fee_case():
    """Hold the forecast fixed; vary the quoted fee and the scenario settlement fee."""
    forecast = 20.0
    day = pd.DataFrame(
        {"Signal close USD": [100.0], "Open USD": [100.0], "Close USD": [100.2]}
    )
    rows = []
    for scenario, quoted, charged in (
        ("Base fees", tr.FEE_BP, tr.FEE_BP),
        ("Higher fees; same order", tr.FEE_BP, 15.0),
        ("Higher fees known", 15.0, 15.0),
    ):
        hurdle = tr.fee_hurdle(quoted)
        order = forecast > hurdle
        ticket = tr.account(day, [order], fee_bp=charged).iloc[0]
        rows.append(
            {
                "Scenario": scenario,
                "Quoted bp/side": quoted,
                "Charged bp/side": charged,
                SCORE: forecast,
                "Hurdle bp": hurdle,
                "Order": "Yes" if order else "No",
                "Shares": int(ticket["Shares"]),
                **{key: ticket[key] for key in ("Gross USD", "Costs USD", "Net USD")},
            }
        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    if sys.argv[1:] == ["--fee-case"]:
        print(
            "Original synthetic teaching data | same forecast and same open-to-close path"
        )
        print(fee_case().to_string(index=False, float_format=lambda v: f"{v:.3f}"))
    else:
        lab.run(__file__, fetch, explore)
