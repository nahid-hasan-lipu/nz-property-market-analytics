# NZ Property Market Analytics

**Real estate analytics case study, New Zealand market** — residential price trends, regional gaps, and investment yield, built on official Ministry of Housing and Urban Development data covering 67 districts over 33 years.

## TL;DR

- **The COVID-era housing boom and correction, precisely quantified**: the national average median sale price rose from $427,711 (2019) to a peak of $644,740 (2022) — a 51% increase in three years — before correcting to ~$613,000 by early 2026.
- **Auckland's correction was far sharper than the national picture suggests**: Auckland peaked at **$1,207,000** in December 2021 and has fallen **22.1%** to $940,000 since — more than triple the mildness implied by the national-average figures, because Auckland ran hotter on the way up.
- **Building consents (new housing supply) peaked over a year after prices did, then fell even harder**: consents peaked at 102,027/month in February 2023 and have dropped **34.3%** to 67,058 by February 2026 — supply pulled back sharply once the price boom ended, which matters for future undersupply risk.
- **Rental yield varies enormously by district** — from Kawerau District (13.8, cheapest relative to rent, highest yield) to Porirua City (35.4, most expensive relative to rent, lowest yield) — provincial/regional towns cluster at the high-yield end, while Queenstown-Lakes, Thames-Coromandel, and Mackenzie (lifestyle/tourism destinations) cluster at the low-yield end, consistent with capital-gains-driven rather than rental-income-driven demand.

![National Residential Price Trend](figures/national_price_trend.png)

## Business Problem

New Zealand's housing market is one of the country's largest asset classes and a constant policy and investment topic. This project answers three questions a real-estate or property-sector analytics role is actually asked:

1. **How has the market actually moved through the recent boom and correction, in real numbers?** (national and regional trend analysis)
2. **Is the correction uniform across the country, or concentrated somewhere?** (Auckland vs. rest of NZ)
3. **Where does property offer the best rental income relative to purchase price, and where is the market purely capital-gains-driven?** (investment yield by district)

## Data

Ministry of Housing and Urban Development (HUD) National Policy Statement on Urban Development monitoring data, via [data.govt.nz](https://catalogue.data.govt.nz/dataset/national-policy-statement-on-urban-development-nps-ud-related-data) — quarterly district-level price/rent/stock indicators, 1993–2026, and monthly building consents/population data, 1996–2026.

Three real data-quality issues were found and handled deliberately — not glossed over — including one that would have caused every "national total" figure to double-count 8 major cities (Wellington, Christchurch, Hamilton, Tauranga, Napier, Hastings, Nelson, Tasman) if left unaddressed. Full details in [`data/README.md`](data/README.md).

## Methodology

**National trend**: simple average of median sale price across the 67 true Territorial Authorities (the 7 overlapping combined/aggregate regions in the source data are excluded from this calculation specifically to avoid double-counting — see `data/README.md`).

**Auckland vs. Rest of NZ**: Auckland tracked individually against the average of the other 66 Territorial Authorities.

**Investment yield**: price-to-rent ratio (years of rent required to equal the sale price) by district, at the most recent quarter with rent data — lower ratio means higher rental yield.

**Supply**: national monthly building consents issued, aggregated from district-level data.

## Key Findings

### 1. The national price trend tells a 33-year story in one chart — but the recent boom-bust is the real headline

The market grew steadily from ~$85,000 (1993) to ~$280,000 (2015), then accelerated sharply: $427,711 (2019) → $608,624 (2021) → a peak of $644,740 (2022), before correcting to $603,762 (2023) and settling around $610-618K through 2024-2025.

### 2. Auckland's boom and correction were both far more extreme than the national average shows

![Auckland vs. Rest of New Zealand](figures/auckland_vs_rest.png)

| | Peak | Peak Date | Latest (Mar 2026) | Decline from Peak |
|---|---|---|---|---|
| Auckland | $1,207,000 | Dec 2021 | $940,000 | **-22.1%** |
| Rest of NZ (avg.) | $667,132 | Mar 2022 | $608,062 | -8.9% |

Auckland is currently **54.6% more expensive** than the rest-of-NZ average — but that gap has actually narrowed substantially since the 2021-2022 peak, because Auckland's correction has been more than double the severity of the rest of the country's. A national-average-only view would completely miss this — the "national market" isn't one market, it's Auckland and everywhere else moving at different speeds.

### 3. New housing supply peaked over a year after prices, then fell even harder

![National Building Consents Trend](figures/national_consents_trend.png)

Building consents kept climbing through 2022 even as prices began correcting, peaking at 102,027/month in February 2023, before falling 34.3% to 67,058 by February 2026. This lag makes sense — construction projects consented during the boom took time to work through the pipeline — but the sharp drop-off means fewer new homes are being started right now, which is a forward-looking undersupply signal independent of where prices sit today.

### 4. Rental yield is a district-level story, not a national one

![Price-to-Rent Ratio by District](figures/price_to_rent_ratio.png)

| Highest Yield (cheapest relative to rent) | Ratio | Lowest Yield (most expensive relative to rent) | Ratio |
|---|---|---|---|
| Kawerau District | 13.8 | Porirua City | 35.4 |
| Ruapehu District | 14.5 | Mackenzie District | 32.9 |
| South Taranaki District | 14.9 | Queenstown-Lakes District | 32.9 |
| South Waikato District | 15.2 | Westland District | 31.3 |
| Waimate District | 15.4 | Thames-Coromandel District | 30.3 |

The low-yield districts are dominated by lifestyle and tourism markets (Queenstown-Lakes, Thames-Coromandel, Mackenzie/Mackenzie Country, Westland) where buyers are plausibly paying for scenery and capital-gains potential rather than rental income — while high-yield districts are smaller provincial towns where property is cheap relative to what it rents for. Porirua City is a notable outlier in the low-yield group — a Wellington commuter city, not a lifestyle destination, worth a closer look in any follow-up analysis rather than assumed to fit the same pattern.

## Interactive Dashboard (Python / Streamlit)

![Streamlit Dashboard](figures/streamlit_dashboard.png)

Filter by district to see any of the 67 Territorial Authorities individually against the national picture.

```bash
pip install -r requirements.txt
streamlit run dashboard/app.py
```

## Power BI Dashboard

A second, parallel dashboard was also built in Power BI Desktop to demonstrate BI-tool proficiency alongside the Python stack.

![Power BI Executive Overview](powerbi/screenshots/executive_overview.png)

See [`powerbi/`](powerbi/) for the data model, DAX measures, and how to reproduce it.

## Tech Stack

Python (pandas, NumPy) · Matplotlib · Plotly · Streamlit · Power BI

## Repository Structure

```
nz-property-market-analytics/
├── README.md
├── LICENSE                MIT
├── requirements.txt
├── data/
│   ├── README.md           column documentation, data-quality issues and fixes
│   ├── raw/                 (gitignored — see data/README.md for download link)
│   └── processed/          cleaned data + all result tables (CSV)
├── src/
│   ├── clean_data.py       raw -> clean (drops placeholder rows, tags combined areas)
│   └── analysis.py         national trend, Auckland vs rest, yield, supply
├── dashboard/
│   └── app.py               Streamlit interactive dashboard
├── powerbi/                 data model, DAX measures, screenshots
├── figures/                  chart PNGs used in this README
└── tests/                    sanity-check tests for the cleaning/analysis pipeline
```

## How to Reproduce

```bash
git clone https://github.com/nahid-hasan-lipu/nz-property-market-analytics.git
cd nz-property-market-analytics
pip install -r requirements.txt

# Download and extract TA.csv + Pop_consents.csv from the data.govt.nz link
# in data/README.md into data/raw/, then:
python src/clean_data.py
python src/analysis.py
streamlit run dashboard/app.py
```

## Author

**Nahid Hasan Lipu** — [GitHub](https://github.com/nahid-hasan-lipu) · [LinkedIn](https://www.linkedin.com/in/nahid-hasan-lipu-922447355/)
