"""Reconcile free cash flow

Does operating cash flow plus signed capital expenditure reproduce Yahoo’s FCF line?

Read operating cash flow, capital expenditure and reported free cash flow.
Inspect the sign: expenditure is typically a negative cash flow in this table. Add the signed line, do not subtract it twice.
Compute reconstructed minus reported cash flow in USD billions. Missing inputs should leave the reconciliation blank.

Flip the capex sign in a copy of one row and inspect the reconciliation difference.

FCF definitions vary. A mismatch is a reason to inspect the statement; do not silently force the difference to zero.

Theory
------
Capex is already signed in this input. With $12 billion of operating cash and a −$5 billion
capex line, the reconstruction leaves $7 billion, not $17 billion. The difference from
reported free cash flow is a reconciliation in dollars, not a growth rate. Agreement checks
the arithmetic and field convention; it does not mean all $7 billion is available for
distribution after debt repayments or acquisitions.
"""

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
    rebuilt = frame["OperatingCashFlow"] + frame["CapitalExpenditure"]
    return frame[["Fiscal end"]].assign(
        **{
            "Signed capex USD bn": frame["CapitalExpenditure"] / 1e9,
            "Rebuilt FCF USD bn": rebuilt / 1e9,
            "Reported FCF USD bn": frame["FreeCashFlow"] / 1e9,
            "Difference USD bn": (rebuilt - frame["FreeCashFlow"]) / 1e9,
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
