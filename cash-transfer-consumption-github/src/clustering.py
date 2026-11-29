"""07_clustering에서 쓰는 함수."""


def placebo_z(target, placebo, model='블렌드'):
    """초과율을 위약 기준으로 표준화한다: z = (초과율 − 위약 평균) ÷ 위약 표준편차.

    입력: target = 열이 country, common_ids, model, 초과율인 표 (정책 구간 we, 또는 가짜 구간 하나)
          placebo = 기준으로 쓸 가짜 구간 초과율 (roll_excess 결과)
          model = 볼 모델 (기본 = 블렌드)
    출력: 행 = 업종, 열 = 나라(KR, TW), 값 = z
          z = 2 → 정책이 없을 때의 평균보다 위약 표준편차의 2배만큼 높다.
    """
    t = target[target['model'] == model].set_index(['country', 'common_ids'])['초과율']
    p = placebo[placebo['model'] == model].groupby(['country', 'common_ids'])['초과율'].agg(['mean', 'std'])
    z = (t - p['mean']) / p['std']
    return z.unstack('country')