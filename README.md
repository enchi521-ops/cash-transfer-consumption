# Where Did Coupons and Cash Send Consumer Spending?

A Python data-analysis project that uses public statistics to compare sales by industry after Korea's 2025 Consumption Coupon for Livelihood Recovery (restricted in where and until when it could be spent) and Taiwan's 2025 universal cash payment (no restrictions).

## Research questions

1. How did sales by industry change in each country after the payments?
2. Based on these changes, can we predict how restrictions on where and when the money can be spent change the direction of spending?

## Scope

- Policies: the 2025 Korean consumption coupon (rounds 1 and 2) and the 2025 Taiwanese universal cash payment of NT$10,000 (普發現金)
- Data period: 2022-01 to 2026-09 (the latest published month at collection). Pre-policy data are used only as the comparison baseline
- 11 industries that can be matched between the two countries

## Methods

1. Counterfactual forecasts trained on pre-policy data (baselines, LinearRegression, RandomForest, XGBoost and their blend) estimate sales "without the policy", giving an **excess rate** for every industry
2. **Placebo tests** repeat the same calculation in periods without any policy to judge whether an excess rate is beyond chance
3. Direction and range are checked against the official estimates of the Bank of Korea and Academia Sinica (Taiwan)
4. Clustering of industry responses (KMeans), regression on the usability of the coupon, and assumption-based policy scenarios

## Main results

- **Taiwanese cash**: industries that would have been *ineligible* under the Korean coupon (department stores, hypermarkets, clothing, electronics & telecom) exceeded their placebo ranges, and the eligible − ineligible gap of −4.88 pp was outside its placebo range. Excess sales equalled 0.13 of the payout, within the range of Academia Sinica's marginal propensity to consume.
- **Korean coupon**: the gap over the whole window (−0.35 pp) was inside the placebo range. A difference in the direction the coupon intended appeared only right after the payout (July and August: +2.4 and +3.0 pp) and between stores selling the same food products (+1.19 pp).
- Different combinations of industries responded in the two policy windows, but there was no evidence that the difference followed whether the coupon could be used, so the scenarios are presented only as illustrations of explicit assumptions.
- This is an exploratory analysis of public aggregate statistics; the results are not interpreted as causal effects of the payment design.

See the [final report](reports/Final_Report.pdf) and the stage reports in [`reports/pdf/`](reports/pdf/) (Word versions in `reports/docx/`). The original Korean research proposal and final report are in [`reports/KR_report/`](reports/KR_report/).

## Folders

```
data/
  raw/kr, raw/tw        raw data (never edited)
  processed/            processed data and analysis results (CSV)
  reference/            source log (sources.md), policy timeline, benchmark figures
  tables/               tables exported by each notebook (Excel) and used in the reports
notebooks/              stage notebooks 01-08
reports/
  Final_Report          final report (.pdf and .docx)
  pdf/, docx/           one report per notebook (NN_<Stage>_Report)
  figures/              figures saved by the notebooks
  report_format.txt     report and figure format
  KR_report/            Korean versions (research proposal, final report) with their figures
src/                    functions shared by the notebooks (paths, industry lists and figure style in common.py)
```

## Analysis pipeline

| Notebook | What it does | Outputs (`data/processed/`) | Report |
|---|---|---|---|
| `01_DataCollection` | KOSIS · ECOS Open API, Taiwanese e-invoice statistics | `data/raw/` | `01_DataCollection_Report` |
| `03_ProcessingKR` | Korean KOSIS tables and consumer sentiment index as monthly data | `kr_monthly.csv` | `03_ProcessingKR_Report` |
| `03_ProcessingTW` | Taiwanese MOEA turnover index and e-invoice amounts as monthly data | `tw_monthly.csv` | `03_ProcessingTW_Report` |
| `04_EDA` | Panel of the 11 common industries, holiday-adjusted year-on-year change, pre-policy vs payout vs after | `panel_common.csv` | `04_EDA_Report` |
| `05_Counterfactual` | Counterfactual models, excess rates by industry, placebo ranges | `excess_sales.csv`, `placebo_roll.csv` | `05_Counterfactual_Report` |
| `06_Benchmark` | Stage 5 results vs the BOK and Academia Sinica benchmarks | - | `06_Benchmark_Report` |
| `07_Clustering` | Clustering of industry responses and placebo check | `industry_clusters.csv` | `07_Clustering_Report` |
| `08_Scenario` | Restriction component, scenarios A-D | `scenario_pattern.csv`, `scenario_total.csv` | `08_Scenario_Report` |

(The Taiwanese collection notebook planned as 02 was merged into 01.)

## How to run

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

- The raw data are included in `data/raw/`, so the notebooks can be run in order from `03`.
- To collect the data again, copy `api_keys.example.json` to `api_keys.json`, add KOSIS and ECOS keys and run `01_DataCollection`.
- The Taiwanese MOEA turnover-index CSV cannot be downloaded by code; download it manually and put it in `data/raw/tw/` (foreign IP addresses were blocked at the time of collection; see `data/reference/sources.md`).

## Data sources

- Korea: Statistics Korea KOSIS (retail sales indices, index of services production, online shopping transactions, etc.), Bank of Korea ECOS (consumer sentiment index)
- Taiwan: data.gov.tw — MOEA Department of Statistics turnover index of wholesale, retail and food services (16365), consumption channel e-invoice statistics (24826)
- Table IDs, classification codes and the collection log are in [`data/reference/sources.md`](data/reference/sources.md)
