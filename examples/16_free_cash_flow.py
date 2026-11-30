r"""Reconcile free cash flow

Does operating cash flow plus signed capital expenditure reproduce Yahoo’s FCF line?

Read operating cash flow, capital expenditure and reported free cash flow.
Inspect the sign: expenditure is typically a negative cash flow in this table. Add the signed line, do not subtract it twice.
Report the reconciled difference and separately flag suspicious capex signs and unavailable inputs.

Flip the capex sign in one row, first keeping reported FCF fixed, then editing it to agree. Which flags change?

FCF definitions vary. A mismatch is a reason to inspect the statement; do not silently force the difference to zero.

Theory
------
Capex is already signed in this input. With $12 billion of operating cash and a −$5 billion
capex line, the reconstruction leaves $7 billion, not $17 billion. The difference from
reported free cash flow is a reconciliation in dollars, not a growth rate. Agreement checks
the arithmetic and field convention; it does not mean all $7 billion is available for
distribution after debt repayments or acquisitions.
The sign audit is separate from the residual: a positive capex line merits a
convention review even if reported FCF matches the arithmetic. Do not flip the
sign silently. Capex burden, the outflow divided by positive operating cash,
uses only the stated nonpositive capex convention. If operating cash is zero
or negative, the dollar reconstruction still works but the burden is unavailable.

**Worked case: same reconciled FCF, different collection timing.** Run `--collection-case`.
Each fictional firm reports $12 billion of operating cash flow, −$5 billion
of capex and $7 billion of free cash flow. Only a separate cash ledger reveals
that one firm collected $4 billion of next period's scheduled customer
receipts early. The reported FCF is still $7 billion; in the counterfactual
with those receipts on their original schedule, this period would have
$3 billion of FCF, all else equal.

\[
\mathrm{FCF}_{\mathrm{reported\text{-}basis}}=C_{\mathrm{op}}+K_{\mathrm{signed}},
\qquad
\mathrm{FCF}_{\mathrm{original\ schedule}}
=C_{\mathrm{op}}+K_{\mathrm{signed}}-A.
\]

Here \(A\) is the explicitly documented accelerated receipts for this
period. When the timing split is unavailable, withhold the counterfactual;
an exact FCF reconciliation does not tell you that \(A=0\). This is one
timing sensitivity, not a standardized normalized FCF, a revenue adjustment,
or an estimate of cash available for distribution.
"""

import sys

import numpy as np
import pandas as pd
import yfinance as yf
import lab

CAPABILITY = ("get_cash_flow", "FCF reconstruction & residual", 2)


def fetch():
    table = yf.Ticker("MSFT").get_cash_flow(freq="yearly")
    values = (
        lab.check(table)
        .reindex(["OperatingCashFlow", "CapitalExpenditure", "FreeCashFlow"])
        .T.sort_index()
    )
    return lab.dated(lab.check(values)).rename(columns={"Date": "Fiscal end"})


def explore(frame):
    data = lab.daily_panel(frame.rename(columns={"Fiscal end": "Date"}))
    cash, capex, reported = (
        data[col].where(np.isfinite(data[col]))
        for col in ("OperatingCashFlow", "CapitalExpenditure", "FreeCashFlow")
    )
    rebuilt = cash + capex
    delta = rebuilt - reported
    # Classroom tolerance in original dollars, before display scaling.
    residual_status = pd.Series("Difference to review", index=data.index)
    residual_status = residual_status.mask(delta.abs().le(1), "Matches within USD 1")
    residual_status = residual_status.mask(delta.isna(), "Unavailable: missing input")
    capex_status = pd.Series("Outflow or zero", index=data.index)
    capex_status = capex_status.mask(capex.gt(0), "Review positive capex")
    capex_status = capex_status.mask(capex.isna(), "Unavailable")
    return data.index.to_frame(name="Fiscal end").assign(
        **{
            "Signed capex USD bn": capex / 1e9,
            "Rebuilt FCF USD bn": rebuilt / 1e9,
            "Reported FCF USD bn": reported / 1e9,
            "Difference USD bn": delta / 1e9,
            "Capex burden %": 100 * (-capex).where(capex.le(0)) / cash.where(cash.gt(0)),
            "Residual status": residual_status,
            "Capex sign status": capex_status,
        }
    ).reset_index(drop=True)


def collection_case():
    """Use the same headline statement and vary only the disclosed timing evidence."""
    statement = pd.DataFrame({
        "Fiscal end": ["2026-12-31"],
        "OperatingCashFlow": [12_000_000_000],
        "CapitalExpenditure": [-5_000_000_000],
        "FreeCashFlow": [7_000_000_000],
    })
    amounts = explore(statement).iloc[0]
    rows = pd.DataFrame({
        "Case": ["On schedule", "Early collection", "Timing not supplied"],
        "Rebuilt FCF USD bn": amounts["Rebuilt FCF USD bn"],
        "Difference USD bn": amounts["Difference USD bn"],
        "Accelerated receipts USD bn": [0, 4, None],
    })
    rows["Original schedule FCF USD bn"] = (
        rows["Rebuilt FCF USD bn"] - rows["Accelerated receipts USD bn"]
    )
    return rows


if __name__ == "__main__":
    if sys.argv[1:] == ["--collection-case"]:
        print("Original synthetic data: identical FCF statements, different collection timing.")
        print(collection_case().to_string(index=False, float_format=lambda x: f"{x:.2f}",
                                          na_rep="Withheld"))
    else:
        lab.run(__file__, fetch, explore)
