# Power BI Dashboard

A second, parallel dashboard built in Power BI Desktop alongside the Python/Streamlit app, to demonstrate BI-tool proficiency on the same dataset.

![Executive Overview](screenshots/executive_overview.png)

## Data model

One table imported from `data/processed/property_market_clean.csv`. A report-level filter is applied so every visual defaults to `area_type = "Territorial Authority"` — the 7 combined/aggregate regions (Greater Wellington, Napier-Hastings, etc.) are excluded from national and cross-district comparisons by default to avoid double-counting (see `data/README.md`).

## DAX measures

```dax
Latest Median Price = LASTNONBLANKVALUE(Property[date], AVERAGE(Property[median_sale_price]))

Latest Avg Rent = LASTNONBLANKVALUE(Property[date], AVERAGE(Property[mean_rent]))

Latest Price to Rent Ratio = LASTNONBLANKVALUE(Property[date], AVERAGE(Property[price_to_rent_ratio]))

Auckland Price = CALCULATE(AVERAGE(Property[median_sale_price]), Property[district] = "Auckland")

Rest of NZ Price = 
CALCULATE(
    AVERAGE(Property[median_sale_price]),
    Property[district] <> "Auckland",
    Property[area_type] = "Territorial Authority"
)
```

`LASTNONBLANKVALUE` is used for the 3 KPI cards specifically because rent and price-to-rent data lag sale-price data by 1-2 quarters in this dataset — a plain "latest date" filter would show blank for rent even though a real, slightly older value exists. This mirrors the same fix applied in the Streamlit dashboard.

## Report page

**Executive Overview** — 3 KPI cards (latest median price, latest avg. rent, latest price-to-rent ratio), a national price trend line chart, an Auckland-vs-Rest-of-NZ comparison line chart (two measures, one visual), and a price-to-rent ratio bar chart by district (averaged across all available quarters, rather than a single-quarter snapshot, to avoid quarter-to-quarter noise).

## Reproducing this report

1. Run `python src/clean_data.py` from the project root to generate `data/processed/property_market_clean.csv`.
2. In Power BI Desktop: Get Data → Text/CSV → import that file.
3. Add a report-level filter: `area_type = "Territorial Authority"`.
4. Add the 5 measures above.
5. Build the visuals per the Report page description.

The `.pbix` file itself isn't committed (binary format, doesn't diff or preview on GitHub) — the screenshot above is the source of truth for what the finished report looks like.
