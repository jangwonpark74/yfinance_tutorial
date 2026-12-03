r"""Reconcile free cash flow

Does operating cash flow plus signed capital expenditure reproduce Yahoo’s FCF line?

Read operating cash flow, capital expenditure and reported free cash flow.
Inspect the sign: expenditure is typically a negative cash flow in this table. Add the signed line, do not subtract it twice.
Report the reconciled difference and separately flag suspicious capex signs and unavailable inputs.

Flip the capex sign in one row, first keeping reported FCF fixed, then editing it to agree. Which flags change?

FCF definitions vary. A mismatch is a reason to inspect the statement; do not silently force the difference to zero.

Theory
------
How much operating cash remains after spending on long-lived assets? Suppose operations bring in $12
billion and the capital spending line already shows a $5 billion outflow as −$5 billion. Add the
signed amounts: $7 billion remains. Subtracting the negative number would turn spending into income.
Compare the $7 billion with reported free cash flow (FCF). Matching totals confirm this arithmetic,
not that the whole amount is free to pay shareholders after debt repayments or acquisitions.

The sign audit is separate from the residual: a positive capex line merits a convention review even
if reported FCF matches the arithmetic. Do not flip the sign silently. Capex burden, the outflow
divided by positive operating cash, uses only the stated nonpositive capex convention. If operating
cash is zero or negative, the dollar reconstruction still works but the burden is unavailable.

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

**Worked case: positive cumulative cash flow, negative standalone quarter.**
Run `--quarter-case` for two synthetic year-to-date cash-flow statements. At June 30,
operating cash of $24 billion and signed capex of −$8 billion give $16 billion
of cumulative FCF. At September 30, $30 billion and −$16 billion give
$14 billion of cumulative FCF. Subtract the two cumulative values line by line:
Q3 alone has $6 billion of operating cash, −$8 billion of signed capex and
−$2 billion of FCF.

\[
C_{\mathrm{Q3}}=C_{\mathrm{9M}}-C_{\mathrm{H1}},\qquad
K_{\mathrm{Q3}}=K_{\mathrm{9M}}-K_{\mathrm{H1}},\qquad
\mathrm{FCF}_{\mathrm{Q3}}=C_{\mathrm{Q3}}+K_{\mathrm{Q3}}.
\]

Check the period basis, fiscal-year start, consolidation scope, currency,
line definitions and any revisions before differencing. Interim cash-flow
statements under AASB 134 paragraph 20(d) use a cumulative basis, but a
provider's quarterly field may already be standalone. Do not difference it
again. In the second synthetic view, H1 capex is unavailable: Q3 operating
cash and nine-month FCF still survive, but Q3 capex and FCF are withheld.
The default annual yfinance calculation is unchanged. Period guidance:
https://standards.aasb.gov.au/node/3205
"""

import sys

import lab
import numpy as np
import pandas as pd
import yfinance as yf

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
    return (
        data.index.to_frame(name="Fiscal end")
        .assign(
            **{
                "Signed capex USD bn": capex / 1e9,
                "Rebuilt FCF USD bn": rebuilt / 1e9,
                "Reported FCF USD bn": reported / 1e9,
                "Difference USD bn": delta / 1e9,
                "Capex burden %": 100
                * (-capex).where(capex.le(0))
                / cash.where(cash.gt(0)),
                "Residual status": residual_status,
                "Capex sign status": capex_status,
            }
        )
        .reset_index(drop=True)
    )


def collection_case():
    """Use the same headline statement and vary only the disclosed timing evidence."""
    statement = pd.DataFrame(
        {
            "Fiscal end": ["2026-12-31"],
            "OperatingCashFlow": [12_000_000_000],
            "CapitalExpenditure": [-5_000_000_000],
            "FreeCashFlow": [7_000_000_000],
        }
    )
    amounts = explore(statement).iloc[0]
    rows = pd.DataFrame(
        {
            "Case": ["On schedule", "Early collection", "Timing not supplied"],
            "Rebuilt FCF USD bn": amounts["Rebuilt FCF USD bn"],
            "Difference USD bn": amounts["Difference USD bn"],
            "Accelerated receipts USD bn": [0, 4, None],
        }
    )
    rows["Original schedule FCF USD bn"] = (
        rows["Rebuilt FCF USD bn"] - rows["Accelerated receipts USD bn"]
    )
    return rows


def standalone_q3(ytd):
    """Bridge comparable six- and nine-month cumulative rows in the classroom ledger."""
    data = ytd.sort_values("Through").reset_index(drop=True)
    if len(data) != 2 or not data["Basis"].eq("YTD").fillna(False).all():
        raise ValueError("need two explicitly cumulative YTD rows")
    for key in ("Fiscal start", "Scope", "Currency"):
        if data[key].isna().any() or data[key].nunique() != 1:
            raise ValueError(f"need same {key} for both YTD rows")
    if data.at[0, "Currency"] != "USD":
        raise ValueError("this ledger uses USD")
    start = pd.Timestamp(data.at[0, "Fiscal start"])
    through = pd.to_datetime(data["Through"])
    expected = [
        start + pd.DateOffset(months=months) - pd.Timedelta(days=1) for months in (6, 9)
    ]
    if through.tolist() != expected:
        raise ValueError("need six- and nine-month ends from the same fiscal start")

    fields = ["Operating cash USD bn", "Signed capex USD bn"]
    flows = data[fields].astype(float)
    flows = flows.where(np.isfinite(flows))
    quarter = flows.iloc[1] - flows.iloc[0]
    rows = pd.concat([flows, quarter.to_frame().T], ignore_index=True)
    rows["FCF USD bn"] = rows[fields[0]] + rows[fields[1]]
    rows.insert(0, "Period", ["H1 YTD", "Nine months YTD", "Q3 standalone"])
    return rows


def quarter_fixture():
    return pd.DataFrame(
        {
            "Basis": "YTD",
            "Fiscal start": "2026-01-01",
            "Scope": "Synthetic consolidated",
            "Currency": "USD",
            "Through": ["2026-06-30", "2026-09-30"],
            "Operating cash USD bn": [24.0, 30.0],
            "Signed capex USD bn": [-8.0, -16.0],
        }
    )


def quarter_case():
    full = quarter_fixture()
    missing = full.copy()
    missing.loc[0, "Signed capex USD bn"] = np.nan
    return pd.concat(
        [
            standalone_q3(full).assign(Input="Complete"),
            standalone_q3(missing).assign(Input="H1 capex missing"),
        ],
        ignore_index=True,
    )[["Input", "Period", "Operating cash USD bn", "Signed capex USD bn", "FCF USD bn"]]


if __name__ == "__main__":
    if sys.argv[1:] == ["--collection-case"]:
        print(
            "Original synthetic data: identical FCF statements, different collection timing."
        )
        print(
            collection_case().to_string(
                index=False, float_format=lambda x: f"{x:.2f}", na_rep="Withheld"
            )
        )
    elif sys.argv[1:] == ["--quarter-case"]:
        print(
            "Original synthetic data: separate cumulative cash-flow totals from standalone Q3."
        )
        print(
            quarter_case().to_string(
                index=False, float_format=lambda x: f"{x:.2f}", na_rep="Withheld"
            )
        )
    else:
        lab.run(__file__, fetch, explore)
