# Data

**Source**: Ministry of Housing and Urban Development (HUD), National Policy Statement on Urban Development (NPS-UD) monitoring dashboard data, via [data.govt.nz](https://catalogue.data.govt.nz/dataset/national-policy-statement-on-urban-development-nps-ud-related-data). Quarter-ending-2026-Q1 release.

Direct download (the "all_dashboard_data" zip contains both files used here):
`https://catalogue.data.govt.nz/dataset/282744c5-1b2f-4b63-9490-2a36601e535e/resource/3bf60abe-ee4c-4b61-bc81-c38852817a1c/download/all_dashboard_data_2026q1.zip`

Not committed to this repo (see `.gitignore`) — download the zip, extract `TA.csv` and `Pop_consents.csv` into `data/raw/`, then run `python src/clean_data.py`.

**Privacy note**: this is aggregate district-level statistical data — no individual property or personal records. No privacy concerns, checked deliberately.

## Three data-quality issues found during research, and how they're handled

**1. ~753 fully-empty placeholder rows for quarters that haven't happened yet.**
The raw `TA.csv` includes rows dated as far out as 2026-12-31, none of which have any real data — they're unpopulated template rows for future reporting periods. `clean_data.py` drops any quarter where fewer than 30 of the 74 districts have a real `median_sale_price`, which reliably identifies genuine data quarters vs. placeholders without hardcoding a specific cutoff date.

**2. The 74 "districts" are actually 67 true Territorial Authorities plus 7 overlapping combined/aggregate regions.**
`Greater Christchurch`, `Greater Christchurch UDS`, `Greater Hamilton`, `Greater Tauranga`, `Greater Wellington`, `Napier-Hastings`, and `Nelson-Tasman` are combined areas that double-count their constituent individual districts (e.g. "Greater Wellington" overlaps with Wellington City, Lower Hutt, Upper Hutt, and Porirua City, which also appear as their own rows). Summing across all 74 rows for a "national total" would multiply-count these areas. Every row is tagged with an `area_type` column (`Territorial Authority` vs `Combined Area`), and every national/aggregate calculation in this analysis explicitly filters to `Territorial Authority` only.

**3. `Pop_consents.csv`'s `New_Households` column is only populated in June each year.**
This isn't missing data in the usual sense — it's Stats NZ's annual subnational population estimate, referenced to 30 June each year. `Consents_lag_RA` (building consents), by contrast, is a genuine monthly series with consistent coverage. Documented here rather than treated as a data-quality problem to fix.

## Column notes

- `price_to_rent_ratio`: years of rent required to equal the sale price — a standard real-estate investment yield metric. **Lower = higher rental yield** (cheaper to buy relative to rent).
- `price_index` / `rent_index`: Fisher price indices — a proper hedonic-style index methodology, not just a raw average of sale prices (which can be skewed by which properties happened to sell in a given quarter).
- Rent and price-to-rent data generally lag sale-price data by 1-2 quarters in this dataset — the dashboard shows each metric as of its own most recent available quarter rather than forcing all three to the same (and sometimes unpopulated) latest date.
