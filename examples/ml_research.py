"""Lab 107 research extension: a pooled cross-sectional sector forecasting experiment.

Models are fitted offline to the course's saved sector bars.
See docs/ml-sector-research.md for the estimand, papers and design choices.
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.linear_model import Ridge

import quant_input as q
from sector_replay import SECTORS, load_panel

FEATURES = ['Prior momentum', 'Recent return', 'Realized risk', 'Relative volume']
ESTIMATORS = ['Ridge', 'Stumps', 'Boosting']
METHODS = ['Equal weight', 'Momentum', *ESTIMATORS]


def dataset(frame):
    """One row per sector and completed week; return labels start one close after the signal."""
    price = frame.pivot(index='Date', columns='Ticker', values='Adj Close').sort_index()
    volume = frame.pivot(index='Date', columns='Ticker', values='Volume').reindex_like(price)
    if (set(price.columns) != set(SECTORS) or not np.isfinite(price).all().all()
            or not np.isfinite(volume).all().all() or (price <= 0).any().any() or (volume <= 0).any().any()):
        raise ValueError('need a complete positive 11-sector price and volume panel')
    idx = price.index.to_series()
    last = idx.groupby(pd.to_datetime(idx).dt.to_period('W-FRI')).last()
    next_close = idx.shift(-1).loc[last].reset_index(drop=True)
    clock = pd.DataFrame({'Signal date': last.to_numpy(), 'Entry': next_close, 'Exit': next_close.shift(-1)}).dropna()
    features = [price.shift(21) / price.shift(126) - 1, price.pct_change(21, fill_method=None),
                price.pct_change(fill_method=None).rolling(21).std(), volume / volume.rolling(21).median()]
    # Scaling is date-local. No test-year time average or future cross-section enters a feature.
    ranks = [(x.rank(axis=1) - 1) / (len(price.columns) - 1) - .5 for x in features]
    blocks = []
    for signal, entry, exit_date in clock.itertuples(index=False, name=None):
        if any(x.loc[signal].isna().any() for x in ranks):
            continue  # known lookback warm-up only; input gaps were rejected above
        ret = price.loc[exit_date] / price.loc[entry] - 1
        block = pd.DataFrame({name: x.loc[signal] for name, x in zip(FEATURES, ranks, strict=True)})
        blocks.append(block.assign(**{'Signal date': signal, 'Entry': entry, 'Exit': exit_date,
                                      'Return': ret, 'Relative bp': 1e4 * (ret - ret.mean())}).reset_index())
    if not blocks:
        raise ValueError('no complete labeled weeks after the 126-session warm-up')
    return pd.concat(blocks, ignore_index=True)


def predict(rows):
    """Train on earlier *completed* labels across sectors; freeze fits for 13 signal weeks."""
    test = rows.loc[(rows.Entry >= '2025-01-01') & (rows.Exit <= '2025-12-31')].copy()
    dates = sorted(test['Signal date'].unique())
    if not dates:
        raise ValueError('no complete 2025 holding periods')
    blocks = []
    for i in range(0, len(dates), 13):
        fit_date = dates[i]
        train = rows.loc[rows.Exit < fit_date]
        if train['Signal date'].nunique() < 52:
            raise ValueError('need at least 52 fully labeled earlier weeks')
        block = test.loc[test['Signal date'].isin(dates[i:i+13])].copy()
        models = {'Ridge': Ridge(alpha=10)}
        for name, depth in [('Stumps', 1), ('Boosting', 2)]:
            models[name] = GradientBoostingRegressor(n_estimators=60, learning_rate=.03,
                                                     max_depth=depth, min_samples_leaf=25, random_state=7)
        for name, model in models.items():
            model.fit(train[FEATURES], train['Relative bp'])
            raw = pd.Series(model.predict(block[FEATURES]), index=block.index)
            block[f'{name} bp'] = raw - raw.groupby(block['Signal date']).transform('mean')
        blocks.append(block.assign(**{'Fit as of': fit_date, 'Last training exit': train.Exit.max(),
                                      'Training weeks': train['Signal date'].nunique()}))
    return pd.concat(blocks, ignore_index=True)


def top_three(scores):
    """Three equal slots; tied sectors share the remaining slot mass without a ticker bias."""
    first = scores.rank(axis=1, ascending=False, method='min')
    last = scores.rank(axis=1, ascending=False, method='max')
    return ((4 - first) / (1 + last - first)).clip(0, 1) / 3


def interval(values):
    """Paired stationary bootstrap of the mean, expected run length 4 weeks, fixed seed."""
    v = np.asarray(values, dtype=float)
    if len(v) < 16 or not np.isfinite(v).all():
        return np.nan, np.nan
    rng = np.random.default_rng(107)
    idx = rng.integers(len(v), size=(2000, len(v)))
    restart = rng.random(idx.shape) < .25
    for j in range(1, len(v)):
        idx[:, j] = np.where(restart[:, j], idx[:, j], (idx[:, j-1] + 1) % len(v))
    return tuple(np.quantile(v[idx].mean(axis=1), [.025, .975]))


def experiment(rows):
    p = predict(rows)
    p['Sector'] = p.Ticker.map(SECTORS)
    def wide(field):
        return p.pivot(index='Exit', columns='Ticker', values=field)

    moves, actual = wide('Return'), wide('Relative bp')
    zero_loss = np.square(actual.to_numpy()).sum()
    periods, summaries = [], []
    for name in METHODS:
        if name in ESTIMATORS:
            score = wide(f'{name} bp')
        elif name == 'Momentum':
            score = wide('Prior momentum')
        else:
            score = pd.DataFrame(0., index=moves.index, columns=moves.columns)
        weights = top_three(score)  # all-tied zero baseline yields equal weights
        keys = pd.MultiIndex.from_frame(p[['Exit', 'Ticker']])
        p[f'{name} weight'] = weights.stack().reindex(keys).to_numpy()
        book = q.account(moves, weights, cost_bps=5)
        book.index.name = 'Exit'
        # Pearson correlation of within-date ranks = Spearman IC. Flat scores give no IC.
        a, b = score.rank(axis=1), actual.rank(axis=1)
        a, b = a.sub(a.mean(axis=1), axis=0), b.sub(b.mean(axis=1), axis=0)
        denominator = np.sqrt(a.pow(2).sum(axis=1) * b.pow(2).sum(axis=1))
        book['Rank IC'] = (a * b).sum(axis=1) / denominator.where(denominator > 0)
        wealth = (1 + book.Net).cumprod()
        r2 = np.nan
        if name != 'Momentum' and zero_loss > 0:
            r2 = 100 * (1 - np.square((actual - score).to_numpy()).sum() / zero_loss)
        summaries.append({'Method': name, 'Weeks': len(book), 'OOS R2 %': r2,
                          'Mean rank IC': book['Rank IC'].mean(), 'IC weeks': book['Rank IC'].count(),
                          'Gross return %': 100 * ((1 + book.Gross).prod() - 1),
                          'Net return %': 100 * (wealth.iloc[-1] - 1),
                          'Worst weekly drawdown %': 100 * (wealth / wealth.cummax().clip(lower=1) - 1).min(),
                          'Mean traded %': 100 * book.Traded.mean()})
        periods.append(book.reset_index().assign(Method=name))
    weekly = pd.concat(periods, ignore_index=True)
    net = weekly.pivot(index='Exit', columns='Method', values='Net')
    contrasts = []
    for name in ['Ridge', 'Stumps']:
        se_gain = (p['Relative bp'] - p[f'{name} bp']).pow(2) - (p['Relative bp'] - p['Boosting bp']).pow(2)
        contrasts.append((f'{name} MSE minus boosting MSE', 'bp squared', se_gain.groupby(p.Exit).mean()))
    contrasts.append(('Boosting net minus ridge net', 'bp per week', 1e4 * (net.Boosting - net.Ridge)))
    intervals = []
    for contrast, unit, differences in contrasts:
        lo, hi = interval(differences)
        intervals.append({'Paired contrast': contrast, 'Units': unit, 'Weeks': len(differences),
                          'Mean difference': differences.mean(), 'Lower 95%': lo, 'Upper 95%': hi})
    sectors = []
    for ticker, group in p.groupby('Ticker', sort=True):
        den = group['Relative bp'].pow(2).sum()
        row = {'Sector': SECTORS[ticker], 'Ticker': ticker, 'Weeks': len(group)}
        for name in ESTIMATORS:
            err = group[f'{name} bp'] - group['Relative bp']
            row[f'{name} R2 %'] = 100 * (1 - err.pow(2).sum() / den) if den > 0 else np.nan
            row[f'{name} mean weight %'] = 100 * group[f'{name} weight'].mean()
        sectors.append(row)
    return {'summary': pd.DataFrame(summaries), 'uncertainty': pd.DataFrame(intervals), 'sectors': pd.DataFrame(sectors),
            'predictions': p, 'weekly': weekly}


def export(results, stamp, dest):
    dest.mkdir(exist_ok=True, parents=True)
    for name, frame in results.items():
        frame.assign(**{'Captured UTC': stamp}).to_csv(dest / f'{name}.csv', index=False)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=Path('output/ml_research'))
    args = parser.parse_args()
    panel, captured = load_panel()
    results = experiment(dataset(panel))
    export(results, captured, args.output)
    for name in ('summary', 'uncertainty'):
        print(results[name].to_string(index=False, na_rep='—', float_format=lambda x: f'{x:.3f}'))
    print(f'Saved sector prices captured {captured}; exports: {args.output.resolve()}')
