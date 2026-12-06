r"""Build a quarterly distribution ledger

How many cash distributions did SPY record in each calendar quarter?

Load daily dividend events across a fixed calendar year.
Group by calendar quarter and distinguish observed daily bars from rows with a positive cash dividend.
Sum cash per share only when every supplied row has a usable dividend value; count missing and invalid values separately.

Run the optional --case. Which quarter earns each distribution, and which receives it as cash? Reconcile the change in dividend receivables.

Yahoo’s historical dividend event date is generally the ex-date, not the cash payment date. Missing trading bars can hide events.

Theory
------
For a share you held through every qualifying date, add the cash payments. Quarterly distributions
of $0, $0.50 and $0.25 total $0.75 per share, or $7.50 on ten shares before tax. A reported zero
says nothing was paid on that row. A blank means you don't know; you can count the payments you did
see without pretending their sum is the full total. Negative amounts, nonfinite values, invalid text
and true/false flags aren't valid cash distributions in this feed.

These field checks cannot count absent trading sessions without a separate exchange calendar. A
yield would also need a price denominator, and a reinvested return would need a reinvestment
convention.

Do not use the provider's ex-date as a substitute for the payment date in a cash budget.
The optional case uses a separate fictional ledger with both dates and a continuously
eligible share. A $0.60 distribution goes ex in March and pays in April. The first quarter
ends with a $0.60 receivable and has no cash receipt. In the second quarter the holder
earns $0.40 more but receives $0.80 in cash, leaving $0.20 for July. The quarterly identity
is \(R_{\mathrm{open}}+D_{\mathrm{accrued}}-C_{\mathrm{received}}=R_{\mathrm{close}}\).
This case uses complete toy payment dates, not dates inferred from Yahoo.

**Worked case: a missing session can hide a distribution.** Run `--coverage-case`.
In a fictional three-session reporting quarter, two supplied bars have usable
dividend fields: $0 and $0.50. The default calculation totals the supplied rows
to $0.50. The independently declared schedule expects a third bar, so it keeps
the one known event but withholds the quarter total. A missing row is different
from a supplied row with a blank field. If the third bar arrives and reports
zero, the complete total is $0.50. Supply a schedule for the entire reporting
window from an independent source; the exercise does not infer one from prices.
"""

import sys

import lab
import pandas as pd
import yfinance as yf

CAPABILITY = ("history(actions=True)", "Quarterly distributions per share", 2)


def fetch():
    bars = yf.Ticker("SPY").history(
        start="2025-01-01", end="2026-01-01", actions=True, auto_adjust=False
    )
    return lab.dated(lab.check(bars)[["Dividends"]])


def explore(frame):
    daily = lab.daily_panel(frame)
    quarter = pd.DatetimeIndex(daily.index).to_period("Q").astype(str).rename("Quarter")
    raw = daily["Dividends"]
    numeric = pd.to_numeric(raw.mask(raw.map(pd.api.types.is_bool)), errors="coerce")
    usable = numeric.ge(0) & numeric.lt(float("inf"))
    values = numeric.where(usable).groupby(quarter)
    missing = raw.isna().groupby(quarter).sum()
    invalid = values.size() - values.count() - missing
    return pd.DataFrame(
        {
            "Bars with data": values.count(),
            "Missing dividend fields": missing,
            "Invalid dividend fields": invalid,
            "Positive events": values.apply(lambda x: x.gt(0).sum()),
            "Cash / share USD": values.sum(min_count=1).where(
                (missing + invalid).eq(0)
            ),
        }
    ).reset_index()


def audit_sessions(frame, sessions):
    """Audit dividend totals against a supplied schedule, not the observed rows."""
    schedule = lab.daily_panel(pd.DataFrame({"Date": sessions})).index
    if not frame["Date"].isin(schedule).all():
        raise ValueError("observed bar lies outside the supplied schedule")

    quarter = pd.DatetimeIndex(schedule).to_period("Q").astype(str)
    expected = pd.Series(1, index=quarter).groupby(level=0).sum()
    absent = (
        pd.Series(~schedule.isin(frame["Date"]), index=quarter).groupby(level=0).sum()
    )
    if frame.empty:
        totals = pd.DataFrame(
            index=expected.index,
            columns=[
                "Bars with data",
                "Missing dividend fields",
                "Invalid dividend fields",
                "Positive events",
                "Cash / share USD",
            ],
            dtype=float,
        )
    else:
        totals = explore(frame).set_index("Quarter").reindex(expected.index)
    counts = [
        "Bars with data",
        "Missing dividend fields",
        "Invalid dividend fields",
        "Positive events",
    ]
    totals[counts] = totals[counts].fillna(0).astype(int)
    totals["Expected sessions"] = expected
    totals["Missing session bars"] = absent
    totals["Cash / share USD"] = totals["Cash / share USD"].where(absent.eq(0))
    return totals.rename_axis("Quarter").reset_index()


def coverage_case():
    """Remove one bar without changing the independent fictional schedule."""
    dates = ["2025-03-26", "2025-03-27", "2025-03-28"]
    bars = pd.DataFrame({"Date": dates, "Dividends": [0, 0.50, 0]})
    missing = bars.iloc[:2]
    return pd.concat(
        [
            explore(missing).assign(View="Supplied bars only"),
            audit_sessions(missing, dates).assign(View="Schedule: missing bar"),
            audit_sessions(bars, dates).assign(View="Schedule: zero reported"),
        ],
        ignore_index=True,
    )[
        [
            "View",
            "Positive events",
            "Missing dividend fields",
            "Missing session bars",
            "Cash / share USD",
        ]
    ]


def timing_case():
    """Reconcile one eligible share in exact cents across a synthetic ex/payment timeline."""
    events = pd.DataFrame(
        [
            ("2025-03-28", "2025-04-03", 60),
            ("2025-04-14", "2025-05-09", 20),
            ("2025-06-27", "2025-07-03", 20),
        ],
        columns=["Ex date", "Paid date", "Amount cents"],
    )
    ex = pd.PeriodIndex(events["Ex date"], freq="Q")
    pay = pd.PeriodIndex(events["Paid date"], freq="Q")
    quarters = pd.period_range(ex.min(), pay.max(), freq="Q")
    earned = events["Amount cents"].groupby(ex).sum().reindex(quarters, fill_value=0)
    paid = events["Amount cents"].groupby(pay).sum().reindex(quarters, fill_value=0)
    ending = (earned - paid).cumsum()
    return pd.DataFrame(
        {
            "Quarter": quarters.astype(str),
            "Opening receivable cents": ending.shift(fill_value=0).to_numpy(),
            "Ex-date accrual cents": earned.to_numpy(),
            "Cash received cents": paid.to_numpy(),
            "Closing receivable cents": ending.to_numpy(),
        }
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--case"]:
        print(timing_case().to_string(index=False))
    elif sys.argv[1:] == ["--coverage-case"]:
        print("Original synthetic bars and an independently declared toy schedule.")
        print(
            coverage_case().to_string(
                index=False, na_rep="—", float_format="{:.2f}".format
            )
        )
    else:
        lab.run(__file__, fetch, explore)
