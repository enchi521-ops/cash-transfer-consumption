"""05_counterfactual에서 쓰는 함수.

정책 구간: add_model_features → run_windows → to_period → window_excess → gap_of
위약 구간: add_model_features → run_placebo → roll_excess → roll_gap
"""
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from xgboost import XGBRegressor

from src.common import COMMON, H1, holiday_bundle

X_COLS = ['t'] + [f'm_{m}' for m in range(2, 13)]
MODELS = ['기준선12', '기준선3', 'LinearRegression', 'RandomForest', 'XGBoost']
BLEND = ['기준선3', 'LinearRegression', 'RandomForest', 'XGBoost']   # 블렌드에 넣는 모델 (기준선12는 뺀다: E4 표)
ALL = MODELS + ['블렌드']
BASELINES = {'기준선12':12, '기준선3':3} # 모델 이름: 전년동월비 평균에 쓰는 직전 개월 수
ID_COLS = ['country', 'common_ids', 'group', 'date', 'period', 'value']

# 정책 구간: 학습 끝 달 다음 달부터 H개월을 예측한다 (05 E3, 06)
WINDOWS = pd.DataFrame([
    ['KR', '정책', '2025-06-01', 5],   # 쿠폰 구간 2025.7 ~ 11 (2025.6까지 학습)
    ['TW', '정책', '2025-10-01', 4],   # 현금 지급 구간 2025.11 ~ 2026.2 (2025.10까지 학습)
], columns=['country', 'kind', 'train_end', 'H'])

# 가짜 구간: 나라별 (학습 끝 달 후보, 예측 개월 수). 구간이 실제 정책 전에 끝나야 한다 (05 E4, 06)
ORIGINS = {
    'KR': (pd.date_range('2023-12-01', '2025-01-01', freq='MS'), 5),
    'TW': (pd.date_range('2023-12-01', '2025-06-01', freq='MS'), 4),
}
# ---------------------------------------------------------------- 1. 모델 변수
""" 모델 변수를 붙인 새 표를 돌려준다.
    입력: panel_common.csv를 읽은 표
    출력: 나라 · 업종 · 날짜순으로 정렬하고 열을 더한 표
          t = 추세 (2022-01 = 0, 한 달에 1씩), m_2 ~ m_12 = 월 더미,
          period = 명절 묶음 (예: 2025년 9·10월 → 202509)
"""

def add_model_features(panel):
    panel = panel.sort_values(['country', 'common_ids', 'date']).reset_index(drop=True)
    month = panel['date'].dt.month
    panel['t'] = (panel['date'].dt.year - 2022)*12 + (month - 1)
    dummies = pd.get_dummies(month, prefix='m', drop_first=True, dtype=int)
    panel = pd.concat([panel, dummies], axis=1)      # ← 이 줄이 빠졌어요
    panel['period'] = panel['date'].dt.year * 100 + holiday_bundle(panel)
    return panel

# ---------------------------------------------------------------- 2. 예측
"""이름에 맞는 회귀 모델을 새로 만든다."""
def make_model(name):
    if name == 'LinearRegression':
        return LinearRegression()
    if name == 'RandomForest':
        return RandomForestRegressor(n_estimators=200, random_state=0)
    if name == 'XGBoost':
        return XGBRegressor(n_estimators=300, max_depth=3, learning_rate=0.05, random_state=0)
    raise ValueError(f'모르는 모델: {name}')


def forecast(s, train_end, H, name):
    """계열 하나를 train_end까지로 학습하고 다음 H개월 값을 예측한다.

    입력: s = 나라 1개 + 업종 1개의 행 (날짜순, add_model_features를 거친 것)
        train_end = 학습 끝 달, H = 예측 개월 수, name = MODELS 중 하나
    출력: 길이 H의 배열 (예측한 value)

    기준선12 · 기준선3: 작년 같은 달 값 × (1 + 학습 끝 직전 12 · 3개월 전년동월비 평균)
    회귀 모델 3개: t + 월 더미로 log(value)를 학습한다 (오차가 % 단위가 된다)
    """
    train = s[s['date'] <= train_end]
    test = s[s['date'] > train_end].head(H)

    if name in BASELINES:
        growth = train['yoy_holiday'].tail(BASELINES[name]).mean()/100
        value_by_t = s.set_index('t')['value']
        return value_by_t.loc[test['t'] - 12].values*(1+growth)

    model = make_model(name)
    model.fit(train[X_COLS], np.log(train['value']))
    return np.exp(model.predict(test[X_COLS]))

def run(panel, country, train_end, H, industries=COMMON):
    """한 나라 11업종을 모델 5개로 예측한다.

    출력: 행 = 업종 × 예측한 달 (11 × H행), 열 = ID_COLS + 모델 5개의 예측값
    """
    out = []
    for ci in industries:
        s = panel[(panel['country'] == country) & (panel['common_ids'] == ci)]
        test = s[s['date'] > train_end].head(H)[ID_COLS].copy()
        for name in MODELS:
            test[name] = forecast(s, train_end, H, name)
        out.append(test)
    return pd.concat(out)                      # ← for 밖으로 (out = []와 같은 높이)


def run_windows(panel, windows, industries=COMMON):
    """구간 표의 줄마다 run()을 돌려 이어 붙인다.

    입력: windows = 열이 country, kind, train_end, H인 표 (한 줄 = 구간 하나)
    출력: run() 결과를 위아래로 붙이고 kind 열을 더한 표
    """
    out = []
    for w in windows.itertuples():             # ← intertuples → itertuples
        r = run(panel, w.country, w.train_end, w.H, industries)   # ← train_ed → train_end
        r['kind'] = w.kind
        out.append(r)
    return pd.concat(out, ignore_index=True)   # ← for 밖으로

def cuts_bundle(country, train_end):
    """학습 끝 달이 명절 묶음을 자르는지 (1월, 한국 9월)."""
    return train_end.month == 1 or (country == 'KR' and train_end.month == 9)

def run_placebo(panel, origins, industries=COMMON):
    """학습 끝 달을 한 달씩 옮기며 가짜 정책 구간(위약)을 예측한다.

    입력: origins = {나라: (학습 끝 달 후보, 예측 개월 수)}
          명절 묶음을 자르는 달(cuts_bundle)은 건너뛴다.
    출력: run() 결과를 모두 붙이고 kind = '위약', train_end 열을 더한 표
    """
    out = []
    for country, (train_end, H) in origins.items():
        for train_end in train_end:
            if cuts_bundle(country, train_end):
                continue
            r = run(panel, country, train_end, H, industries)
            r['kind'] = '위약'
            r['train_end'] = train_end
            out.append(r)
    return pd.concat(out, ignore_index=True)

def add_blend(df):
    """블렌드 열(BLEND 4개 모델 예측값의 평균)을 더한 새 표를 돌려준다."""
    return df.assign(블렌드 = df[BLEND].mean(axis=1))

# ---------------------------------------------------------------- 3. 초과율과 갭
def is_pair_period(per):
    """두 달 묶음 period인지 (1·2월, 한국 9·10월)."""
    period_month = per['period'] % 100
    return (period_month == 1) | ((per['country'] == 'KR') & (period_month == 9))


def to_period(res, models):
    """월별 예측을 명절 묶음(period)으로 합치고 오차(= 초과율, %)를 계산한다.

    입력: run_windows · run_placebo 결과, models = 볼 모델 이름 목록
    출력: 행 = 업종 × 모델 × period, 열 = actual, pred, n(묶음에 든 달 수), 오차
          두 달 묶음인데 한 달만 들어온 경우(반쪽 묶음)는 뺀다.
    """
    long = res.melt(id_vars=['kind'] + ID_COLS, value_vars=models, var_name='model', value_name='pred')
    per = (long.groupby(['kind', 'country', 'common_ids', 'group', 'model', 'period'], sort=False)
               .agg(actual=('value', 'sum'), pred=('pred', 'sum'), n=('value', 'size'))
               .reset_index())
    expected_n = np.where(is_pair_period(per), 2, 1)
    per = per[per['n'] == expected_n].copy()
    per['오차'] = (per['actual'] / per['pred'] - 1) * 100
    return per


def window_excess(per):
    """구간 전체의 초과율(%) = 구간 실제 합 ÷ 구간 예측 합 − 1.

    입력: to_period 결과
    출력: 행 = 나라 × 업종 × 모델, 열 = 초과율
    """
    w = per.groupby(['kind', 'country', 'common_ids', 'group', 'model'], sort=False)[['actual', 'pred']].sum()
    return ((w['actual'] / w['pred'] - 1) * 100).rename('초과율').reset_index()


def gap_of(we, industries=H1):
    """사용처형 3 − 비사용처형 3 평균 초과율 (%p).

    입력: window_excess 결과
    출력: Series, 행 = (kind, 나라, 모델), 값 = 갭
    """
    h = we[we['common_ids'].isin(industries)]
    g = h.groupby(['kind', 'country', 'model', 'group'], sort=False)['초과율'].mean().unstack('group')
    return (g['사용처형'] - g['비사용처형']).rename('갭')


# ---------------------------------------------------------------- 4. 위약 성적

def roll_excess(roll, models):
    """가짜 구간(train_end)마다 업종별 초과율을 계산한다.

    입력: run_placebo 결과 (블렌드를 보려면 add_blend 뒤)
    출력: window_excess 결과 + train_end 열 (행 = 가짜 구간 × 나라 × 업종 × 모델)
    """
    out = []
    for train_end, r in roll.groupby('train_end'):
        e = window_excess(to_period(r, models))
        e['train_end'] = train_end
        out.append(e)
    return pd.concat(out, ignore_index=True)


def roll_gap(rw, industries=H1):
    """가짜 구간마다 갭을 계산한다.

    입력: roll_excess 결과
    출력: 열 = train_end, kind, country, model, 갭 (행 = 가짜 구간 × 나라 × 모델)
    """
    out = []
    for train_end, r in rw.groupby('train_end'):
        g = gap_of(r, industries).reset_index()
        g['train_end'] = train_end
        out.append(g)
    return pd.concat(out, ignore_index=True)


def rmse(errors):
    """오차의 RMSE = √(오차² 평균). 부호와 상관없이 보통 얼마나 틀리는지."""
    return np.sqrt((errors ** 2).mean())