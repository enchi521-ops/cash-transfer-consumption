"""08_scenario_model에서 쓰는 함수."""
import pandas as pd
from sklearn.linear_model import LinearRegression

# 한국 쿠폰 사용 가능 정도 (계획서 5.1 표): 1 = 대부분 가능, 0.5 = 일부 가능, 0 = 불가
USABLE = pd.Series({
    '음식점': 1, '슈퍼·잡화': 1, '편의점': 1,
    '백화점': 0, '대형마트': 0, '무점포': 0, '온라인 합계': 0,
    '연료': 0.5, '의류': 0.5, '가전·통신': 0.5, '의약·화장품': 0.5,
}, name='u')


def placebo_shift(target, placebo, model='블렌드'):
    """초과율에서 위약 평균을 뺀다: 보정 초과율 = 초과율 − 위약 평균.

    입력: target = 열이 country, common_ids, model, 초과율인 표 (정책 구간 we, 또는 가짜 구간 하나)
          placebo = 기준으로 쓸 가짜 구간 초과율 (roll_excess 결과)
          model = 볼 모델 (기본 = 블렌드)
    출력: 행 = 업종, 열 = 나라(KR, TW), 값 = 보정 초과율(%p)
          07의 placebo_z에서 표준편차로 나누는 부분만 뺀 것이다.
    """
    t = target[target['model'] == model].set_index(['country', 'common_ids'])['초과율']
    p = placebo[placebo['model'] == model].groupby(['country', 'common_ids'])['초과율'].mean()
    return (t - p).unstack('country')


def restriction_slope(R, u=USABLE):
    """나라 차이(한국 − 대만)를 사용 가능 정도 u에 회귀한 기울기 δ를 잰다.

    입력: R = placebo_shift 결과 (행 = 업종, 열 = KR, TW)
          u = 업종별 사용 가능 정도 (기본 = USABLE)
    출력: dict  δ = 기울기 (u가 0 → 1일 때 한국 − 대만 차이가 몇 %p 커지나)
                절편 = u = 0인 업종의 한국 − 대만 차이
                R2 = 나라 차이 중 u로 설명되는 비율
    """
    X = u.loc[R.index].to_frame()
    y = R['KR'] - R['TW']
    model = LinearRegression().fit(X, y)
    return {'δ': model.coef_[0], '절편': model.intercept_, 'R2': model.score(X, y)}


def shift_by_rule(base, delta, sign, u=USABLE):
    """업종 패턴에 제한 성분을 더하거나 뺀다: base + sign × δ × (u − u 평균).

    입력: base = 업종별 보정 초과율 (Series), delta = restriction_slope의 δ
          sign = +1 (제한을 더한다, 시나리오 B) 또는 −1 (제한을 뺀다, 시나리오 C)
    출력: base와 같은 인덱스의 Series
          u에서 평균을 빼므로 11업종 평균은 바뀌지 않는다 = 구성만 바뀌고 총량은 따로 정한다.
    """
    uu = u.loc[base.index]
    return base + sign * delta * (uu - uu.mean())