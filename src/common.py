"""여러 노트북이 같이 쓰는 경로 · 업종 목록 · 색 · 파일 읽기 · 명절 묶음."""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent   # 프로젝트 루트 (src/의 한 단계 위)
PROCESSED = ROOT / 'data/processed'

# 두 나라 공통 11업종 (그림의 행 순서: 사용처형 3, 비사용처형 3, 기타, 상품군 3, 온라인)
COMMON = ['음식점', '슈퍼·잡화', '편의점', '백화점', '대형마트', '무점포', '연료', '의류', '가전·통신', '의약·화장품', '온라인 합계']
H1 = ['음식점', '슈퍼·잡화', '편의점', '백화점', '대형마트', '무점포']   # 갭 계산용: 사용처형 3 대 비사용처형 3
PAYOUT = ['1st', '2nd', 'payout']    # 지급 구간 (한국 1·2차, 대만 지급)
AFTER = ['payout_late', 'after']     # 지급 이후
COUNTRY = {'KR': '#6250d6', 'TW': '#008300'}   # 그림의 나라 색


def read_processed(file_name):
    """data/processed/의 월별 CSV(kr_monthly, tw_monthly, panel_common)를 읽는다.

    code는 앞자리 0이 사라지지 않게 문자열로, date는 날짜로 읽는다.
    """
    return pd.read_csv(PROCESSED / file_name, encoding='utf-8-sig', dtype={'code': str}, parse_dates=['date'])


def holiday_bundle(df):
    """명절 묶음 번호(월)를 돌려준다.

    설·春節(1·2월)과 한국 추석(9·10월)은 해마다 달이 바뀌므로 두 달을 한 묶음으로 본다.
    보통 달은 그 달 번호, 2월 → 1, 한국 10월 → 9.

    입력: date, country 열이 있는 표
    출력: df와 같은 길이의 Series (값 1 ~ 12, int64)
    """
    month = df['date'].dt.month
    bundle = month.copy()
    bundle[month == 2] = 1
    bundle[(df['country'] == 'KR') & (month == 10)] = 9
    return bundle.astype('int64')   # dt.month는 int32라서 저장 파일(int64)과 맞춘다

def add_yoy_holiday(panel):
    """명절 보정 전년동월비 yoy_holiday(%)를 붙인 새 표를 돌려준다. (04 D2와 같은 계산)

    명절 두 달(1·2월, 한국 9·10월)은 두 달 합계로 작년 같은 묶음과 비교하고, 두 달이 같은 값을 갖는다.
    두 달 묶음인데 한 달만 있으면(자료 끝 등) 비워 둔다.

    입력: country, common_ids, date, value 열이 있는 표 (한 계열 = 나라 1개 + 업종 1개)
    출력: 나라 · 업종 · 날짜순으로 정렬하고 yoy_holiday 열을 더한 표
    """
    panel = panel.sort_values(['country', 'common_ids', 'date']).reset_index(drop=True)
    month = panel['date'].dt.month
    keys = [panel['country'], panel['common_ids'], panel['date'].dt.year, holiday_bundle(panel)]
    bundle_value = panel.groupby(keys)['value'].transform('sum')
    bundle_n = panel.groupby(keys)['value'].transform('size')

    in_pair = month.isin([1, 2]) | ((panel['country'] == 'KR') & month.isin([9, 10]))
    bundle_value[in_pair & (bundle_n < 2)] = None

    series = [panel['country'], panel['common_ids']]
    panel['yoy_holiday'] = bundle_value.groupby(series).pct_change(12, fill_method=None) * 100
    return panel