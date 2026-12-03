"""Read a valuation table

How does today’s trailing P/E compare with the values shown for earlier quarters?

Request two quarter-end columns from the MSFT valuation-measures time-series API. Current is an additional column.
Select trailing and forward P/E by their row labels, then transpose so the observation labels run down the page.
Keep trailing and forward multiples separate. One is based on earnings already reported; the other uses estimates.

Run the offline multiple bridge. How can the share price rise while forward P/E
falls? Check which rows still have a meaningful ratio when the new EPS is nonpositive.

Quarter-end labels are not publication timestamps. A table retrieved today is not a point-in-time backtest input.

Theory
------
What would you pay for one dollar of annual earnings? At a share price of $120 and earnings per
share (EPS) of $6 over the past year, the answer is $20: a trailing price-to-earnings ratio of 20.
Use analysts' expected $8 instead and the forward ratio is 15. The share hasn't become cheaper to
buy; the earnings in the comparison have changed.

Small positive earnings can make the ratio enormous. A loss makes the usual cheaper-versus-dearer
ranking meaningless. Compare positive earnings measured on the same basis and check when the
estimate was made.

Run python examples/05_valuations.py --multiple-case. Keep the earnings horizon and
basis fixed in this invented comparison. A price change from 120 to 132 USD alone
would lift P/E from 20× to 22×. Increasing EPS from 6 to 8 USD alone would lower
P/E to 15×. Together the new multiple is 16.5×: the price rose 10% but P/E fell
17.5%. The exact change factor is the price growth factor divided by the EPS
growth factor. The two one-input revaluations do not generally add up to the combined
change. If new EPS is zero or negative, keep the observed price move but withhold
the new multiple and its change; do not rank the firm on that basis.

In the separate --fiscal-roll-case, a fictional label selects the earliest fiscal
year whose annual report has not yet arrived. The label moves from December 2030
to December 2031. Its P/E drops from 20× to 12.5× even though the multiple for
December 2031 was 12.5× at both observations. Update price first, then substitute
the new fiscal end using only its earlier known forecast, then apply the later
forecast revision. The three changes are +2.00×, −8.25× and −1.25×. This ordered
bridge is withheld if the overlapping earlier forecast was not available. This
is a fictional label rule, not a definition of Yahoo's Forward P/E or of an NTM multiple.
"""

import sys

import lab
import numpy as np
import pandas as pd
import yfinance as yf


def fetch():
    table = yf.Ticker("MSFT").get_valuation_measures(freq="quarterly", periods=2)
    return lab.check(table).rename_axis("Measure").reset_index()


def explore(frame):
    table = frame.set_index("Measure").reindex(["Trailing P/E", "Forward P/E"])
    if table.isna().all().all():
        raise ValueError("neither P/E measure was available")
    return table.T.rename_axis("Observation").reset_index()


def multiple_bridge(frame):
    """Decompose a consistently defined multiple, keeping invalid ratios blank."""
    p0, p1, e0, e1 = (
        frame[name].where(np.isfinite(frame[name]) & frame[name].gt(0))
        for name in ("Old price", "New price", "Old EPS", "New EPS")
    )
    return frame[["Case"]].assign(
        **{
            "Start P/E": p0 / e0,
            "Price-only P/E": p1 / e0,
            "EPS-only P/E": p0 / e1,
            "End P/E": p1 / e1,
            "Price move %": 100 * (p1 / p0 - 1),
            "P/E move %": 100 * ((p1 / p0) / (e1 / e0) - 1),
        }
    )


def multiple_case():
    return multiple_bridge(
        pd.DataFrame(
            {
                "Case": ["Higher EPS", "Zero EPS", "Negative EPS"],
                "Old price": [120, 120, 120],
                "New price": [132, 132, 132],
                "Old EPS": [6, 6, 6],
                "New EPS": [8, 0, -2],
            }
        )
    )


def instant(value):
    ts = pd.Timestamp(value)
    if pd.isna(ts) or ts.tzinfo is None:
        raise ValueError("use explicit offsets for report, quote and cutoff times")
    return ts.tz_convert("UTC")


def fiscal_roll(prices, cutoffs, reports, forecasts):
    """One fictional issuer and one fixed EPS basis; reports define the rolling label."""
    old, new = map(instant, cutoffs)
    if old >= new or not all(np.isfinite(p) and p > 0 for p in prices):
        raise ValueError("need ordered cutoffs and positive prices")
    released = {
        fy: instant(ts) if ts is not None else None for fy, ts in reports.items()
    }
    tape = forecasts.assign(Available=forecasts.Available.map(instant))
    if tape.duplicated(["Fiscal end", "Available"]).any():
        raise ValueError("need unique releases within each fiscal period")

    def period(ts):
        return min(
            (fy for fy, stamp in released.items() if stamp is None or stamp > ts),
            default=None,
        )

    def known(fy, ts):
        rows = tape.loc[tape["Fiscal end"].eq(fy) & tape.Available.le(ts)]
        if rows.empty:
            return np.nan
        eps = rows.sort_values("Available").EPS.iloc[-1]
        return eps if np.isfinite(eps) and eps > 0 else np.nan

    old_fy, new_fy = period(old), period(new)
    p0, p1 = prices
    old_eps, new_eps, overlap = (
        known(old_fy, old),
        known(new_fy, new),
        known(new_fy, old),
    )
    rolling_old, rolling_new = p0 / old_eps, p1 / new_eps
    out = {
        "Earlier fiscal end": old_fy,
        "Later fiscal end": new_fy,
        "Earlier rolling P/E": rolling_old,
        "Later rolling P/E": rolling_new,
    }
    bridge = (
        "Earlier fixed P/E",
        "Later fixed P/E",
        "Price effect",
        "Fiscal roll",
        "Revision",
    )
    if any(pd.isna(value) for value in (old_eps, new_eps, overlap)):
        out.update(dict.fromkeys(bridge, np.nan))
        return out

    at_old_period, at_new_period = p1 / old_eps, p1 / overlap
    out.update(
        {
            "Earlier fixed P/E": p0 / overlap,
            "Later fixed P/E": rolling_new,
            "Price effect": at_old_period - rolling_old,
            "Fiscal roll": at_new_period - at_old_period,
            "Revision": rolling_new - at_new_period,
        }
    )
    return out


def fiscal_fixture():
    past = "2031-01-10T12:00:00Z"
    return (
        (100.0, 110.0),
        ("2031-02-01T12:00:00Z", "2031-03-01T12:00:00Z"),
        {"2030-12-31": "2031-02-15T12:00:00Z", "2031-12-31": None},
        pd.DataFrame(
            {
                "Fiscal end": ["2030-12-31", "2031-12-31", "2031-12-31"],
                "Available": [past, past, "2031-02-20T12:00:00Z"],
                "EPS": [5.0, 8.0, 8.8],
            }
        ),
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--multiple-case"]:
        print("Original synthetic teaching data | same forward EPS basis")
        print(
            multiple_case().to_string(
                index=False, na_rep="Withheld", float_format=lambda v: f"{v:.2f}"
            )
        )
    elif sys.argv[1:] == ["--fiscal-roll-case"]:
        print(
            "Original synthetic teaching data | earliest fiscal year not yet reported"
        )
        for name, value in fiscal_roll(*fiscal_fixture()).items():
            print(
                f"{name}: {value:.2f}"
                if isinstance(value, (float, np.floating))
                else f"{name}: {value}"
            )
    else:
        lab.run(__file__, fetch, explore)
