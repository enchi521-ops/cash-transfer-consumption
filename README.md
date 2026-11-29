# 쿠폰과 현금은 소비를 어디로 보냈나

한국 민생회복 소비쿠폰(2025, 사용처·기한 제한)과 대만 보편 현금지급(2025, 제한 없음) 이후 업종별 매출 변화를 공개 통계로 비교하는 파이썬 데이터 분석 프로젝트.

## 연구 질문

1. 지원금 지급 후 업종별 매출 변화는 나라별로 어떻게 달랐나?
2. 이 변화를 바탕으로, 사용처·기간 제한이 소비 방향을 어떻게 바꾸는지 예측할 수 있나?

## 분석 범위

- 정책: 2025 한국 민생회복 소비쿠폰 1·2차, 2025 대만 普發現金 1만 NT$
- 자료 기간: 2023-01 ~ 2026-09 (수집 시점의 최신 공표월). 정책 이전 자료는 비교 기준선으로만 사용
- 두 나라에 공통으로 대응되는 11개 업종을 만들어 비교

## 방법

1. 정책 시행 전 자료로 학습한 반사실 예측모델(기준선, LinearRegression, RandomForest, XGBoost와 블렌드)로 "정책이 없었다면"의 매출을 추정하고 업종별 **초과율**을 계산
2. 정책이 없던 시점에 같은 계산을 반복한 **위약 검정**으로 초과율이 우연 범위를 넘는지 판정
3. 한국은행 이슈노트, 대만 중앙연구원의 공식 추정치와 방향·범위 대조
4. 업종 반응 군집화(KMeans)와 사용처 제한 성분 회귀, 가정 기반 정책 시나리오

## 주요 결과

- **대만 현금**: 백화점, 대형마트, 의류, 가전·통신 등 (한국 기준) 비사용처형 업종의 초과율이 위약 범위를 넘었고, 사용처형 − 비사용처형 갭은 −4.88%p로 위약 범위 밖이었다. 초과 매출은 지급액의 0.13배로 중앙연구원의 한계소비성향 추정과 같은 범위였다.
- **한국 쿠폰**: 구간 전체의 갭은 −0.35%p로 위약 범위 안이었다. 다만 지급 직후 7·8월(+2.4, +3.0%p)과 같은 음식료품을 파는 가게끼리의 비교(+1.17%p)에서는 쿠폰이 의도한 방향의 차이가 나타났다.
- 두 정책 기간에 반응한 업종 조합은 달랐지만, 그 차이가 쿠폰 사용 가능 여부를 따라 생겼다는 근거는 확인되지 않아 시나리오는 명시적 가정에 기반한 예시로만 제시했다.
- 공개 집계 통계만 쓴 탐색적 분석이며, 결과를 지급 방식의 인과효과로 해석하지 않는다.

자세한 내용은 [최종 보고서](reports/final_report_ko.md)와 [연구계획서](reports/research_proposal_ko.md) 참고. 같은 내용의 Word 파일(.docx)도 `reports/`에 있다.

## 폴더

```
data/
  raw/kr, raw/tw        원자료 (수정하지 않음)
  processed/            전처리 · 분석 결과 CSV
  reference/            출처 기록(sources.md), 정책 일정, 기준 연구 수치
notebooks/              01 ~ 08 분석 노트북
src/                    노트북이 같이 쓰는 함수 (경로·업종 목록은 common.py)
figures/                최종 보고서 그림
reports/
  research_proposal_ko.md       연구계획서 (Word: .docx)
  final_report_ko.md            최종 보고서 (Word: .docx)
```

## 분석 흐름

| 노트북 | 하는 일 | 결과 (`data/processed/`) |
|---|---|---|
| `01_collect` | KOSIS · ECOS Open API, 대만 전자영수증 통계 수집 | `data/raw/` |
| `03_processed_kr` | 한국 KOSIS 표와 소비자심리지수를 월별 자료로 정리 | `kr_monthly.csv` |
| `03_processed_tw` | 대만 經濟部 營業額指數와 전자영수증 금액을 월별 자료로 정리 | `tw_monthly.csv` |
| `04_eda` | 공통 11업종 패널, 명절 보정 전년동월비, 정책 전 · 지급 · 이후 비교 | `panel_common.csv` |
| `05_counterfactual` | 반사실 예측모델, 업종별 초과율, 위약 구간 | `excess_sales.csv`, `placebo_roll.csv` |
| `06_benchmark_check` | 05 결과를 한국은행 · 중앙연구원 기준 수치와 대조 | - |
| `07_clustering` | 업종 반응 군집화와 위약 대조 | `industry_clusters.csv` |
| `08_scenario` | 사용처 제한 성분 추정, 시나리오 A ~ D | `scenario_pattern.csv`, `scenario_total.csv` |

## 실행 방법

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

- 원자료는 `data/raw/`에 들어 있으므로 `03`부터 순서대로 실행하면 된다.
- 다시 수집하려면 `api_keys.example.json`을 `api_keys.json`으로 복사해 KOSIS · ECOS 인증키를 넣고 `01_collect`를 실행한다.
- 대만 經濟部 營業額指數 CSV는 코드로 받을 수 없어 직접 내려받아 `data/raw/tw/`에 둔다 (수집 당시 해외 IP 차단, `data/reference/sources.md` 참고).

## 데이터 출처

- 한국: 통계청 KOSIS (소매판매액지수, 서비스업생산지수, 온라인쇼핑몰 거래액 등), 한국은행 ECOS (소비자심리지수)
- 대만: data.gov.tw 經濟部統計處 批發、零售及餐飲業營業額指數(16365), 消費通路發票統計(24826)
- 통계표 ID, 분류 코드, 수집 기록은 [`data/reference/sources.md`](data/reference/sources.md)에 정리
