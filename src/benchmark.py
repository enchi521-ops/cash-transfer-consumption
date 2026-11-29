"""06_benchmark_check에서 쓰는 함수. 05의 계산(src.counterfactual)을 묶어서 다시 쓴다."""
import pandas as pd

from src.common import COMMON, H1
from src.counterfactual import (ALL, add_blend, gap_of, rmse, roll_excess, roll_gap, run_placebo, run_windows,
                                to_period, window_excess)

def excess_with_placebo(panel, windows, origins, industries=COMMON):
    """정책 구간과 가짜 구간의 업종별 초과율을 한 번에 계산한다 (05 E3 ~ E4를 묶은 것).

    입력: add_model_features를 거친 표, windows = 정책 구간 표, origins = 가짜 구간 설정,
          industries = 볼 업종 (기본 = 공통 11업종)
    출력: (we, rw)
          we = 정책 구간의 window_excess 결과 (모델 6개, 블렌드 포함)
          rw = 가짜 구간의 roll_excess 결과
    """
    res = add_blend(run_windows(panel, windows, industries))
    roll = add_blend(run_placebo(panel, origins, industries))
    return window_excess(to_period(res, ALL)), roll_excess(roll, ALL)

def gap_band(we, rw, industries=H1):
    """정책 구간 갭 옆에 가짜 구간 갭의 범위와 RMSE를 붙인다 (05 E4 · E6 표를 합친 것).

    입력: excess_with_placebo 결과 (we, rw), industries = 갭에 넣을 업종 (기본 = H1)
    출력: 행 = (나라, 모델), 열 = 정책 갭, 위약 최소, 위약 최대, 위약 RMSE, 밖 (위약 범위 밖이면 True)
          위약 RMSE가 작은 모델일수록 정책이 없을 때 갭을 0 가까이 맞힌다 = 갭 판정에 믿을 만하다.
    """
    policy = gap_of(we, industries).xs('정책')
    band = roll_gap(rw, industries).groupby(['country', 'model'])['갭'].agg(['min', 'max', rmse])
    out = pd.DataFrame({'정책 갭': policy, '위약 최소':band['min'], '위약 최대':band['max'], '위약 RMSE':band['rmse']})
    out['밖'] = (out['정책 갭'] > out['위약 최대']) | (out['정책 갭'] < out['위약 최소'])
    return out

def window_amount(res):
    """구간 전체의 초과 금액 = 실제 합 − 예측 합 (모델별). 반쪽 명절 묶음은 뺀다.

    입력: run_windows · run_placebo 결과 (add_blend 뒤), value가 금액인 계열
    출력: Series, 행 = 모델, 값 = 초과 금액 (value와 같은 단위)
    """
    per = to_period(res, ALL)
    total = per.groupby('model', sort=False)[['actual', 'pred']].sum()
    return total['actual'] - total['pred']