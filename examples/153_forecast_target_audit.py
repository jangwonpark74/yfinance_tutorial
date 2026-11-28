"""Change the forecast target, not the trading rules

Does a ridge model trained on the return an opening buyer can earn beat the same model trained on the whole day? Does either improve on the five-day rule?

Keep the features, scaler, ridge penalty and training dates identical. Fit once, using only outcomes that ended strictly before the first test signal. Change only the label: adjusted close-to-close or ordinary open-to-close.
Score every forecast against the actual open-to-close move on every held-out date, including days with no trade. Submit orders only above the two-sided fee hurdle. Compare the costed accounts with the fixed rule and with a forecast equal to the training mean session return.

Read the error and net-return columns separately. Would you reach the same conclusion from each? Use the fill count and fees to explain a discrepancy, and specify an unseen period before doing another comparison.

Reusing a familiar evaluation year is a teaching comparison, not a new market trial. A smaller forecast error can coexist with a worse account. An unfilled opening order earns nothing, regardless of the label.

Theory
------
Changing the training label changes what the regression is trying to learn, even when
features, penalty and dates are identical. Suppose a feature reliably forecasts an overnight
gap but tells you nothing about the move from open to close. It can help a close-to-close fit
without helping the daytime order. Both ridge predictions are therefore scored against
realized session returns on every test date. Net cash answers a separate question: only
orders crossing the hurdle and filling can affect it, and each fill pays both fees.
"""
import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

import holding_period as hp
import lab
import trade_replay as tr

CAPABILITY = ('yf.download + paired ridge targets', 'Holdout session errors and net accounts vs a fixed rule', 3)


def fetch():
    return tr.bars('SPY')[['Date', *hp.PRICES]]


def forecasts(train, features):
    scores = pd.DataFrame({'Training mean': train['Session bp'].mean()}, index=features.index)
    for name, label in [('Ridge: close to close', 'Next adjusted bp'), ('Ridge: open to close', 'Session bp')]:
        model = make_pipeline(StandardScaler(), Ridge(alpha=50))
        model.fit(train[hp.FEATURES], train[label])
        scores[name] = model.predict(features)
    return scores


def explore(frame):
    rows = hp.panel(frame)
    test = hp.test_year(rows)
    train = rows.loc[rows['Trade date'] < test.index[0]].dropna(subset=hp.FEATURES)
    if len(train) < 252:
        raise ValueError('need at least 252 earlier labeled training sessions')
    scores = forecasts(train, test[hp.FEATURES])  # no future prices passed to predict
    orders = {'Five-day rule': hp.trend(test), **{name: scores[name] > tr.HURDLE for name in scores}}
    records = []
    for policy, enter in orders.items():
        book = tr.account(test, enter)
        end = book['Equity USD'].iloc[-1]
        pred = scores.get(policy)  # a fixed rule makes no numeric return forecast
        records.append({
            'Policy': policy,
            'Session RMSE bp': np.sqrt(((pred - test['Session bp']) ** 2).mean()) if pred is not None else np.nan,
            'Net return %': 100 * (end / tr.START_USD - 1), 'Fills': int(book.Shares.gt(0).sum()),
            'Fees USD': book['Costs USD'].sum(), 'Ending USD': end, 'Sessions': len(test),
            'Train N': len(train) if pred is not None else 0,
            'Last fit outcome': train['Trade date'].iloc[-1] if pred is not None else None,
            'First signal': test.index[0], 'First forecast bp': pred.iloc[0] if pred is not None else np.nan,
            'First test session': test['Trade date'].iloc[0], 'Last test session': test['Trade date'].iloc[-1],
        })
    result = pd.DataFrame(records)
    rule_return = result.loc[result.Policy == 'Five-day rule', 'Net return %'].item()
    result['Excess vs rule pp'] = result['Net return %'] - rule_return
    return result


if __name__ == '__main__':
    lab.run(__file__, fetch, explore)
