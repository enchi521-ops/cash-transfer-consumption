"""Functions used by 05_Counterfactual (and reused by 06-08).

Policy windows : add_model_features -> run_windows -> to_period -> window_excess -> gap_of
Placebo windows: add_model_features -> run_placebo -> roll_excess -> roll_gap
"""
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from xgboost import XGBRegressor

from src.common import COMMON, H1, holiday_bundle

X_COLS = ['t'] + [f'm_{m}' for m in range(2, 13)]
MODELS = ['Baseline12', 'Baseline3', 'LinearRegression', 'RandomForest', 'XGBoost']
BLEND = ['Baseline3', 'LinearRegression', 'RandomForest', 'XGBoost']   # models in the blend (Baseline12 is left out: 05, Section 4)
ALL = MODELS + ['Blend']
BASELINES = {'Baseline12': 12, 'Baseline3': 3}   # model name: number of preceding months averaged for the growth rate
ID_COLS = ['country', 'common_ids', 'group', 'date', 'period', 'value']

# Policy windows: train up to train_end and forecast the next H months (05, 06)
WINDOWS = pd.DataFrame([
    ['KR', 'policy', '2025-06-01', 5],   # coupon window 2025.7-11 (trained up to 2025.6)
    ['TW', 'policy', '2025-10-01', 4],   # cash payout window 2025.11-2026.2 (trained up to 2025.10)
], columns=['country', 'kind', 'train_end', 'H'])

# Placebo windows: {country: (candidate training end months, forecast months)}.
# Every placebo window must end before the actual policy (05, 06)
ORIGINS = {
    'KR': (pd.date_range('2023-12-01', '2025-01-01', freq='MS'), 5),
    'TW': (pd.date_range('2023-12-01', '2025-06-01', freq='MS'), 4),
}


# ---------------------------------------------------------------- 1. Model features
def add_model_features(panel):
    """Return a new table with the model features added.

    Input: the table read from panel_common.csv
    Output: the table sorted by country, industry and date, with these columns added:
            t = trend (2022-01 = 0, +1 per month), m_2 ... m_12 = month dummies,
            period = holiday bundle (e.g. September-October 2025 in Korea -> 202509)
    """
    panel = panel.sort_values(['country', 'common_ids', 'date']).reset_index(drop=True)
    month = panel['date'].dt.month
    panel['t'] = (panel['date'].dt.year - 2022) * 12 + (month - 1)
    dummies = pd.get_dummies(month, prefix='m', drop_first=True, dtype=int)
    panel = pd.concat([panel, dummies], axis=1)
    panel['period'] = panel['date'].dt.year * 100 + holiday_bundle(panel)
    return panel


# ---------------------------------------------------------------- 2. Forecasts
def make_model(name):
    """Create a new regression model with the given name."""
    if name == 'LinearRegression':
        return LinearRegression()
    if name == 'RandomForest':
        return RandomForestRegressor(n_estimators=200, random_state=0)
    if name == 'XGBoost':
        return XGBRegressor(n_estimators=300, max_depth=3, learning_rate=0.05, random_state=0)
    raise ValueError(f'Unknown model: {name}')


def forecast(s, train_end, H, name):
    """Train one series up to train_end and forecast the next H months.

    Input: s = rows of 1 country + 1 industry (sorted by date, after add_model_features)
           train_end = last training month, H = number of months to forecast, name = one of MODELS
    Output: array of length H (forecast value)

    Baseline12 / Baseline3: value in the same month last year x (1 + mean holiday-adjusted
                            year-on-year change of the last 12 / 3 training months)
    Three regression models: log(value) on the trend t and month dummies (errors become percentages)
    """
    train = s[s['date'] <= train_end]
    test = s[s['date'] > train_end].head(H)

    if name in BASELINES:
        growth = train['yoy_holiday'].tail(BASELINES[name]).mean() / 100
        value_by_t = s.set_index('t')['value']
        return value_by_t.loc[test['t'] - 12].values * (1 + growth)

    model = make_model(name)
    model.fit(train[X_COLS], np.log(train['value']))
    return np.exp(model.predict(test[X_COLS]))


def run(panel, country, train_end, H, industries=COMMON):
    """Forecast the industries of one country with the five models.

    Output: rows = industry x forecast month (11 x H rows), columns = ID_COLS + forecasts of the 5 models
    """
    out = []
    for ci in industries:
        s = panel[(panel['country'] == country) & (panel['common_ids'] == ci)]
        test = s[s['date'] > train_end].head(H)[ID_COLS].copy()
        for name in MODELS:
            test[name] = forecast(s, train_end, H, name)
        out.append(test)
    return pd.concat(out)


def run_windows(panel, windows, industries=COMMON):
    """Run run() for every row of a window table and stack the results.

    Input: windows = table with columns country, kind, train_end, H (one row = one window)
    Output: the run() results stacked, with a kind column added
    """
    out = []
    for w in windows.itertuples():
        r = run(panel, w.country, w.train_end, w.H, industries)
        r['kind'] = w.kind
        out.append(r)
    return pd.concat(out, ignore_index=True)


def cuts_bundle(country, train_end):
    """Whether the training end month splits a holiday bundle (January, or September in Korea)."""
    return train_end.month == 1 or (country == 'KR' and train_end.month == 9)


def run_placebo(panel, origins, industries=COMMON):
    """Forecast fake policy windows (placebo) by moving the training end month one month at a time.

    Input: origins = {country: (candidate training end months, forecast months)}
           Months that split a holiday bundle (cuts_bundle) are skipped.
    Output: all run() results stacked, with kind = 'placebo' and a train_end column
    """
    out = []
    for country, (train_ends, H) in origins.items():
        for train_end in train_ends:
            if cuts_bundle(country, train_end):
                continue
            r = run(panel, country, train_end, H, industries)
            r['kind'] = 'placebo'
            r['train_end'] = train_end
            out.append(r)
    return pd.concat(out, ignore_index=True)


def add_blend(df):
    """Return a new table with a Blend column (mean forecast of the four BLEND models)."""
    return df.assign(Blend=df[BLEND].mean(axis=1))


# ---------------------------------------------------------------- 3. Excess rates and gaps
def is_pair_period(per):
    """Whether a period is a two-month bundle (January-February, or September-October in Korea)."""
    period_month = per['period'] % 100
    return (period_month == 1) | ((per['country'] == 'KR') & (period_month == 9))


def to_period(res, models):
    """Sum the monthly forecasts by holiday bundle (period) and compute the excess rate (%).

    Input: result of run_windows or run_placebo, models = names of the models to keep
    Output: rows = industry x model x period, columns = actual, pred, n (months in the bundle), excess
            Two-month bundles with only one month in the window (half bundles) are dropped.
    """
    long = res.melt(id_vars=['kind'] + ID_COLS, value_vars=models, var_name='model', value_name='pred')
    per = (long.groupby(['kind', 'country', 'common_ids', 'group', 'model', 'period'], sort=False)
               .agg(actual=('value', 'sum'), pred=('pred', 'sum'), n=('value', 'size'))
               .reset_index())
    expected_n = np.where(is_pair_period(per), 2, 1)
    per = per[per['n'] == expected_n].copy()
    per['excess'] = (per['actual'] / per['pred'] - 1) * 100
    return per


def window_excess(per):
    """Excess rate of the whole window (%) = window actual total / window forecast total - 1.

    Input: result of to_period
    Output: rows = country x industry x model, column = excess
    """
    w = per.groupby(['kind', 'country', 'common_ids', 'group', 'model'], sort=False)[['actual', 'pred']].sum()
    return ((w['actual'] / w['pred'] - 1) * 100).rename('excess').reset_index()


def gap_of(we, industries=H1):
    """Mean excess rate of the 3 eligible minus the 3 ineligible industries (percentage points).

    Input: result of window_excess
    Output: Series, index = (kind, country, model), value = gap
    """
    h = we[we['common_ids'].isin(industries)]
    g = h.groupby(['kind', 'country', 'model', 'group'], sort=False)['excess'].mean().unstack('group')
    return (g['eligible'] - g['ineligible']).rename('gap')


# ---------------------------------------------------------------- 4. Placebo performance
def roll_excess(roll, models):
    """Compute the excess rate of every industry for each placebo window (train_end).

    Input: result of run_placebo (after add_blend to include the blend)
    Output: result of window_excess + a train_end column (rows = placebo window x country x industry x model)
    """
    out = []
    for train_end, r in roll.groupby('train_end'):
        e = window_excess(to_period(r, models))
        e['train_end'] = train_end
        out.append(e)
    return pd.concat(out, ignore_index=True)


def roll_gap(rw, industries=H1):
    """Compute the gap for each placebo window.

    Input: result of roll_excess
    Output: columns = train_end, kind, country, model, gap (rows = placebo window x country x model)
    """
    out = []
    for train_end, r in rw.groupby('train_end'):
        g = gap_of(r, industries).reset_index()
        g['train_end'] = train_end
        out.append(g)
    return pd.concat(out, ignore_index=True)


def rmse(errors):
    """Root mean squared error = sqrt(mean(error^2)): typical size of an error regardless of sign."""
    return np.sqrt((errors ** 2).mean())
