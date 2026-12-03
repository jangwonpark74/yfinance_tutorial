r"""Change the forecast target, not the trading rules

Does a ridge model trained on the return an opening buyer can earn beat the same model trained on the whole day? Does either improve on the five-day rule?

Keep the features, scaler, ridge penalty and training dates identical. Fit once, using only outcomes that ended strictly before the first test signal. Change only the label: adjusted close-to-close or ordinary open-to-close.
Score every forecast against the actual open-to-close move on every held-out date, including days with no trade. Submit orders only above the two-sided fee hurdle. Compare the costed accounts with the fixed rule and with a forecast equal to the training mean session return.

Read the error and net-return columns separately. Would you reach the same conclusion from each? Use the fill count and fees to explain a discrepancy, and specify an unseen period before doing another comparison. Run --decision-case for a five-session example where the two rankings reverse.

Reusing a familiar evaluation year is a teaching comparison, not a new market trial. A smaller forecast error can coexist with a worse account. An unfilled opening order earns nothing, regardless of the label.

Theory
------
Suppose an indicator predicts a jump between last night's close and this morning's open, but says
nothing about the rest of today. A model trained to predict close-to-close returns can learn that
relationship. A trader buying only at the open can't collect the jump. This lab keeps the inputs,
dates and fitting rule the same and changes the return the model is taught to predict.

Grade both forecasts against the same daytime return on every test date. Then read net cash
separately. A forecast error counts on every scored day, but only an order that clears the cost
hurdle and fills affects the trading account, and each fill pays fees on entry and exit.

For actual session returns \(y_t\) and forecasts \(\hat y_t\), both in basis points,
the error score is
\[
\operatorname{RMSE}=\sqrt{\frac{1}{n}\sum_{t=1}^n(\hat y_t-y_t)^2}.
\]
Use one forecast and one realized return for every test date. A missing
forecast must not improve RMSE by removing the session with the largest
error. Reject incomplete or mismatched dates rather than scoring only the
overlap.

A forecast can reduce large errors on dates when neither policy trades but make worse
decisions near the fee hurdle. With five basis points on each side, the hurdle is just
over 10 basis points because the exit fee is assessed on the exit notional.

In the synthetic decision case the same five sessions, size rule, opening limit and fees
apply to both policies. Forecast A has about 8.9 bp RMSE but buys the session that earns
4 bp gross. Forecast B has about 45.0 bp RMSE but buys the session that earns 25 bp gross.
The accounts finish at about $9,994.12 and $10,014.54, respectively, with one fill each.
No retraining, different trade count or missed fill is needed to reverse the ranking.
This is a constructed example, not evidence of a profitable model. On unseen dates, inspect
which orders changed near the hurdle as well as aggregate error, fills and net equity.
"""

import sys

import holding_period as hp
import lab
import numpy as np
import pandas as pd
import trade_replay as tr
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

CAPABILITY = (
    "yf.download + paired ridge targets",
    "Holdout session errors and net accounts vs a fixed rule",
    3,
)


def fetch():
    return tr.bars("SPY")[["Date", *hp.PRICES]]


def forecasts(train, features):
    scores = pd.DataFrame(
        {"Training mean": train["Session bp"].mean()}, index=features.index
    )
    for name, label in [
        ("Ridge: close to close", "Next adjusted bp"),
        ("Ridge: open to close", "Session bp"),
    ]:
        model = make_pipeline(StandardScaler(), Ridge(alpha=50))
        model.fit(train[hp.FEATURES], train[label])
        scores[name] = model.predict(features)
    return scores


def session_rmse(predicted, actual):
    dates = actual.index
    if (
        actual.empty
        or not dates.is_unique
        or dates.hasnans
        or not predicted.index.equals(dates)
    ):
        raise ValueError("RMSE needs the same unique dates for forecasts and outcomes")
    if not all(
        np.isfinite(series.to_numpy(dtype=float, na_value=np.nan)).all()
        for series in (predicted, actual)
    ):
        raise ValueError("RMSE needs a finite forecast and outcome on every test date")
    return np.sqrt(((predicted - actual) ** 2).mean())


def decision_case():
    """Fixed fictional forecasts isolate the decision threshold from fitting."""
    actual_tape = np.array([-100.0, -60.0, 4.0, 25.0, 0.0])
    opening = np.full(len(actual_tape), 100.0)
    closing = opening * (1 + actual_tape / 10_000)
    days = pd.DataFrame(
        {
            "Signal close USD": np.r_[100.0, closing[:-1]],
            "Open USD": opening,
            "Close USD": closing,
        },
        index=["2025-01-06", "2025-01-07", "2025-01-08", "2025-01-09", "2025-01-10"],
    )
    actual = (days["Close USD"] / days["Open USD"] - 1) * 10_000
    forecasts_bp = pd.DataFrame(
        {
            "Forecast A": [-99.0, -58.0, 14.0, 8.0, 1.0],
            "Forecast B": [-170.0, -120.0, 8.0, 26.0, -40.0],
        },
        index=days.index,
    )
    records = []
    for name, scores in forecasts_bp.items():
        enter = scores > tr.HURDLE
        book = tr.account(days, enter)
        end = book["Equity USD"].iloc[-1]
        records.append(
            {
                "Policy": name,
                "Session RMSE bp": session_rmse(scores, actual),
                "Orders": int(enter.sum()),
                "Fills": int(book.Shares.gt(0).sum()),
                "Filled gross bp": actual.loc[book.Shares.gt(0)].sum(),
                "Fees USD": book["Costs USD"].sum(),
                "Ending USD": end,
            }
        )
    return pd.DataFrame(records)


def explore(frame, *, expected_sessions=None):
    rows = hp.panel(frame, expected_sessions=expected_sessions)
    test = hp.test_year(rows)
    train = rows.loc[rows["Trade date"] < test.index[0]].dropna(subset=hp.FEATURES)
    if len(train) < 252:
        raise ValueError("need at least 252 earlier labeled training sessions")
    scores = forecasts(train, test[hp.FEATURES])  # no future prices passed to predict
    orders = {
        "Five-day rule": hp.trend(test),
        **{name: scores[name] > tr.HURDLE for name in scores},
    }
    records = []
    for policy, enter in orders.items():
        book = tr.account(test, enter)
        end = book["Equity USD"].iloc[-1]
        pred = scores.get(policy)  # a fixed rule makes no numeric return forecast
        records.append(
            {
                "Policy": policy,
                "Session RMSE bp": (
                    session_rmse(pred, test["Session bp"])
                    if pred is not None
                    else np.nan
                ),
                "Net return %": 100 * (end / tr.START_USD - 1),
                "Fills": int(book.Shares.gt(0).sum()),
                "Fees USD": book["Costs USD"].sum(),
                "Ending USD": end,
                "Sessions": len(test),
                "Train N": len(train) if pred is not None else 0,
                "Last fit outcome": (
                    train["Trade date"].iloc[-1] if pred is not None else None
                ),
                "First signal": test.index[0],
                "First forecast bp": pred.iloc[0] if pred is not None else np.nan,
                "First test session": test["Trade date"].iloc[0],
                "Last test session": test["Trade date"].iloc[-1],
            }
        )
    result = pd.DataFrame(records)
    rule_return = result.loc[result.Policy == "Five-day rule", "Net return %"].item()
    result["Excess vs rule pp"] = result["Net return %"] - rule_return
    return result


if __name__ == "__main__":
    if sys.argv[1:] == ["--decision-case"]:
        print(f"Original synthetic teaching data | strict hurdle: {tr.HURDLE:.3f} bp")
        print(decision_case().to_string(index=False, float_format="{:.3f}".format))
    else:
        lab.run(__file__, fetch, explore)
