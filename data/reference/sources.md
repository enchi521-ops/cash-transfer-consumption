# Data Sources

- Checked on: 2026-11-19 (coverage periods below are as of this date)
- Collection period: **2023-01 to the latest published month**
  - Only two policies are analysed: the 2025 Korean Consumption Coupon for Livelihood Recovery and the 2025 Taiwanese universal cash payment (NT$10,000).
  - Data from 2023-01 up to the month before each policy are used only to compute year-on-year changes and to build the "no policy" baseline.
  - The April 2023 Taiwanese cash payment (普發現金, NT$6,000) falls inside the baseline period, so that month is flagged.

## Korea

| Purpose | Table | Source / ID | Frequency · coverage | Classification codes | Collection method |
|---|---|---|---|---|---|
| Eligible vs ineligible stores (core) | Retail sales index by type of business (2020=100) | KOSIS `orgId=101`, `tblId=DT_1K41013` | Monthly, 1995.01–2026.09 | Business types A1 department stores, A2 hypermarkets, A3 duty-free shops, A4 supermarkets and general stores, A5 convenience stores, A6 car and fuel retailers, A7 specialty stores, A8 non-store retail / items T1 nominal index, T2 constant-price (real) index, T3 seasonally adjusted index. Requesting `objL1=ALL` also returns the sub-types: chain supermarkets, general supermarkets and general stores / electronics, computers and telecom; clothing, shoes and bags; pharmaceuticals, cosmetics and other goods; food, household and cultural goods stores / internet shopping, home shopping, door-to-door and delivery / cars, fuel retailers (confirmed from the API response on 2026-11-19) | KOSIS Open API |
| What was bought | Retail sales index by goods and product group (2020=100) | KOSIS `DT_1K41012` | Monthly, 1995.01–2026.09 | G0 total, G01 total excluding cars / G1 durables: G11 cars, G12 household appliances, G13 telecom devices and computers, G14 furniture / G2 semi-durables: G21 clothing, G22 shoes and bags, G23 recreation and sports goods / G3 non-durables: G31 food and beverages, G32 pharmaceuticals, G33 cosmetics, G34 books and stationery, G35 vehicle fuel (confirmed from the API response on 2026-11-19) / items T1, T2, T3 | KOSIS Open API |
| Business type × product group (optional) | Sales index by product group and type of business (2020=100) | KOSIS `DT_1K41014` | Monthly | 42 one-dimensional codes combining business type and product group (e.g. A2G31 hypermarket food, A4G31 supermarket food, A5G31 convenience-store food, A8G31 non-store food). G99 other goods / items T1, T2 (no seasonal adjustment) | KOSIS Open API |
| Restaurants | Index of services production by industry (2020=100) | KOSIS `DT_1KC2020` | Monthly, 2000.01–2026.09 | I accommodation and food services > I56 restaurants and bars > I561 restaurants (I5611 Korean, I5612 foreign, I5619 other quick-service), I562 bars and non-alcoholic beverage outlets / R arts, sports and recreation / items T1, T2, T3 (confirmed from the API response on 2026-11-19) | KOSIS Open API |
| Retail including restaurants | Retail sales index including restaurants (2020=100) | KOSIS `DT_1K41017` | Monthly, 2010.01–2026.09 | AI00 / T1, T2 | KOSIS Open API |
| Online control group | Online shopping transactions by product range and product group | KOSIS `DT_1KE10041` | Monthly, 2017.01–2026.09 | Product groups 000–023 (e.g. 002 home appliances, electronics and telecom, 005 clothing, 012 food and beverages, 021 food services) / range 00 total / item T20 transaction value | KOSIS Open API |
| Regions (optional) | Retail sales index by province (2020=100) | KOSIS `DT_1K41018` | **Quarterly only** | 17 provinces × business types A0–A6 / T2 constant-price index | KOSIS Open API |
| Price control | Consumer price index (2020=100) | KOSIS `DT_1J22003` | Monthly, 1965.01–2026.10 | T10 nationwide, T11–T96 provinces / a single item T (all items). **Item-level indices are not in this table** (another table would be needed). T19 (Jeonnam–Gwangju integrated special city) starts in 2025.01 | KOSIS Open API |
| Sentiment control | Consumer survey | ECOS `511Y002` | Monthly, 2008.07–2026.10 | Item `FME` composite consumer sentiment index (CCSI) | ECOS Open API |
| Policy and benchmarks | Ministry of the Interior and Safety press release, BOK Issue Note 2026-13 | `policy_timeline.csv`, `benchmarks.csv` | - | - | Entered by hand (done) |

## Taiwan

| Purpose | Data | Source | Frequency · coverage | Main columns | Collection method |
|---|---|---|---|---|---|
| Sales by industry (core) | Department of Statistics, Ministry of Economic Affairs (經濟部統計處): turnover index of wholesale, retail and food services (批發、零售及餐飲業營業額指數), with detailed industries | data.gov.tw dataset `16365` → `https://service.moea.gov.tw/EE520/opendata/經濟部統計處_批發、零售及餐飲業營業額指數.csv` | Monthly, 1999.01–2026.09 (4871 electronic shopping and mail order from 2010.01 only) | 統計項目 (item), 行業代碼 (industry code), 行業別 (industry), 資料期(民國年) (period, ROC year), 統計值(指數) (index value), 計量單位 (unit) | ~~Manual browser download~~ → checked 2026-11-20: **blocked even in a browser from Korean IP addresses** (Cloudflare 403 for all of www.moea.gov.tw, no Wayback copy). Contacted the dataset officer (Department of Statistics, MOEA; contact in the data.gov.tw metadata) → reply by e-mail on 2026-11-20: the MOEA official and statistics sites were **temporarily blocking foreign IP addresses** (Taiwanese IPs only) in response to a cybersecurity alert, and requested data would be sent by e-mail in the meantime. Received an xls file by industry for 2025.01–2026.09 |
| Total amounts · regions | Consumption channel e-invoice statistics (消費通路發票統計) | data.gov.tw dataset `24826` → `https://dataset.einvoice.nat.gov.tw/ods/portal/ODS303W/download/0DBDAF6E-5E44-49A8-8528-E22648B2F32E/17/4A1A0DA1-9C2B-4871-9B49-B742136B052D/0/?fileType=csv` | Monthly, 2023.01–2026.09 | 發票年月 (invoice month), 縣市 (city/county), 縣市代號 (city/county code), 行業別 (two-digit industry: 零售業 retail, 餐飲業 food services, etc.), 載具類別 (carrier type), 電子發票張數 (number of e-invoices), 電子發票金額 (e-invoice amount) | Downloadable by code (confirmed) |
| Price control | Consumer price index (消費者物價指數, basic groups) | DGBAS statistical database `https://nstatdb.dgbas.gov.tw/` | Monthly | - | Query and download on the website |
| Sentiment control (optional) | Consumer confidence index (消費者信心指數, CCI) | National Central University, Research Center for Taiwan Economic Development `https://rcted.ncu.edu.tw/cci/` | Monthly | - | Programmatic access returns 403; enter by hand from monthly press releases if needed |
| Policy schedule | Ministry of Finance press releases (114.10.23, 115.8.20) | `policy_timeline.csv` | - | - | Entered by hand (done) |

## Checked but not used

- ECOS `601Y002` personal credit-card spending by region and consumption type: discontinued in 2023.08.
- ECOS `601Y003` credit cards: no industry breakdown.
- MOEA turnover **amount** tables: only available in monthly press releases (PDF); no downloadable table was found → total amounts are taken from the e-invoice statistics (24826) instead.

## Collection log (add one line per collection)

| Date | File (data/raw/...) | Source | Period | Notes |
|---|---|---|---|---|
| 2026-11-19 | kr/kosis_DT_1K41013.csv | KOSIS API | 2023.01–2026.09 | 2,070 rows. `notebooks/01_DataCollection.ipynb` |
| 2026-11-19 | kr/kosis_DT_1K41012.csv | KOSIS API | 2023.01–2026.09 | 3,240 rows |
| 2026-11-19 | kr/kosis_DT_1K41014.csv | KOSIS API | 2023.01–2026.09 | 3,780 rows |
| 2026-11-19 | kr/kosis_DT_1KC2020.csv | KOSIS API | 2023.01–2026.09 | 30,375 rows (all 268 industries) |
| 2026-11-19 | kr/kosis_DT_1K41017.csv | KOSIS API | 2023.01–2026.09 | 270 rows |
| 2026-11-19 | kr/kosis_DT_1KE10041.csv | KOSIS API | 2023.01–2026.09 | 3,510 rows |
| 2026-11-19 | kr/kosis_DT_1K41018.csv | KOSIS API | 2023.1Q–2026.1Q | 1,535 rows (quarterly) |
| 2026-11-19 | kr/kosis_DT_1J22003.csv | KOSIS API | 2023.01–2026.10 | 850 rows (all-items index by province) |
| 2026-11-19 | kr/ecos_511Y002_FME.csv | ECOS API | 2023.01–2026.10 | 46 rows (national total only) |
| 2026-11-19 | tw/einvoice_24826.csv | data.gov.tw 24826 | 2023.01–2026.09 | 98,885 rows |
| 2026-11-21 | tw/經濟部統計處_批發、零售及餐飲業營業額指數.csv | data.gov.tw 16365 (MOEA open-data CSV) | 1999.01–2026.09 | 12,522 rows, 38 industries. 110 ROC year (2021) = 100, not seasonally adjusted. Download route: to be confirmed |
| 2026-11-21 | tw/InquireAdvance (10).xls | E-mail attachment from the Commerce Statistics Section, Department of Statistics, MOEA (reply of 2026-11-20) | 2025.01–2026.09 | The same turnover index in wide format (21 months × 38 industries). All 798 values match the CSV → kept for cross-checking only; the analysis uses the CSV |
