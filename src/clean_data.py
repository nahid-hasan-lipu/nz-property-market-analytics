"""Clean the raw NZ residential property market datasets.

Source: Ministry of Housing and Urban Development (HUD), via data.govt.nz -
National Policy Statement on Urban Development (NPS-UD) monitoring dashboard
data, quarter ending 2026 Q1 release.

Two files:
- TA.csv: quarterly house price / rent / stock indicators by district,
  1993-2026.
- Pop_consents.csv: monthly new households and building consents by
  district, 1996-2026.

Three data-quality issues found during research and handled explicitly here
(see data/README.md for full rationale):
1. TA.csv contains ~66 fully-empty placeholder rows for future quarters that
   haven't happened yet (and a handful of stray non-quarter-end dates with
   zero data) - dropped.
2. TA.csv's 74 "districts" are actually a mix of 67 true, non-overlapping
   Territorial Authorities and 7 combined/aggregate regions (e.g. "Greater
   Wellington", "Napier-Hastings") that double-count their constituent TAs.
   Flagged with an area_type column rather than silently summed.
3. Pop_consents.csv's New_Households column is only populated in June each
   year (Stats NZ's annual subnational population estimate reference date),
   not missing data in the usual sense - documented, not "fixed".
"""
import pandas as pd
from pathlib import Path

RAW_DIR = Path(__file__).resolve().parents[1] / "data" / "raw"
OUT_DIR = Path(__file__).resolve().parents[1] / "data" / "processed"

COMBINED_AREAS = {
    "Greater Christchurch", "Greater Christchurch UDS", "Greater Hamilton",
    "Greater Tauranga", "Greater Wellington", "Napier-Hastings", "Nelson-Tasman",
}

COLUMN_RENAME = {
    "Date": "date", "Median_SP": "median_sale_price", "Median_SP_Real": "median_sale_price_real",
    "Fisher_PI": "price_index", "Quantity": "sales_count", "Stock": "housing_stock",
    "Quantity_Stock": "turnover_rate", "spar_chained": "spar_chained",
    "spar_chained_land": "spar_chained_land", "LV_CV_mean": "land_value_capital_value_ratio",
    "LV_mean": "land_value_mean", "Geomean_Rent": "mean_rent", "Geomean_Rent_Real": "mean_rent_real",
    "Rent_Fisher_PI": "rent_index", "Rent_ratio": "price_to_rent_ratio", "NAME": "district",
}


def clean_ta(min_districts_reporting: int = 30) -> pd.DataFrame:
    df = pd.read_csv(RAW_DIR / "TA.csv", parse_dates=["Date"])
    n_start = len(df)

    # Issue 1: drop quarters where fewer than min_districts_reporting have
    # any real median-sale-price data - these are unpopulated future/partial
    # placeholder rows, not real observations.
    coverage = df.groupby("Date")["Median_SP"].apply(lambda x: x.notna().sum())
    valid_dates = coverage[coverage >= min_districts_reporting].index
    df = df[df["Date"].isin(valid_dates)]
    n_after_trim = len(df)

    df = df.rename(columns=COLUMN_RENAME)

    # Issue 2: tag combined/aggregate areas so they can be excluded from any
    # national or "sum across districts" computation without deleting them -
    # they're still useful for their own regional story.
    df["area_type"] = df["district"].apply(
        lambda d: "Combined Area" if d in COMBINED_AREAS else "Territorial Authority")

    print(f"TA.csv: {n_start:,} raw rows -> {n_after_trim:,} after dropping "
          f"{n_start - n_after_trim} unpopulated future/placeholder-quarter rows")
    print(f"Districts: {df.loc[df.area_type=='Territorial Authority','district'].nunique()} "
          f"true Territorial Authorities + "
          f"{df.loc[df.area_type=='Combined Area','district'].nunique()} combined areas")
    return df


def clean_pop_consents() -> pd.DataFrame:
    df = pd.read_csv(RAW_DIR / "Pop_consents.csv", parse_dates=["Date"])
    df = df.rename(columns={
        "Date": "date", "New_Households": "new_households",
        "Consents_lag_RA": "building_consents", "TA2013_label": "district",
    })
    print(f"Pop_consents.csv: {len(df):,} rows (monthly consents, annual June-only household counts)")
    return df


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    ta = clean_ta()
    ta.to_csv(OUT_DIR / "property_market_clean.csv", index=False)
    print(f"Saved: {OUT_DIR / 'property_market_clean.csv'} ({len(ta):,} rows)")

    pc = clean_pop_consents()
    pc.to_csv(OUT_DIR / "population_consents_clean.csv", index=False)
    print(f"Saved: {OUT_DIR / 'population_consents_clean.csv'} ({len(pc):,} rows)")

    latest_q = ta["date"].max()
    print(f"\nMost recent complete quarter: {latest_q.date()}")
    auck = ta[(ta.district == "Auckland") & (ta.date == latest_q)]
    if not auck.empty:
        print(f"Auckland median sale price at latest quarter: "
              f"${auck['median_sale_price'].iloc[0]:,.0f}")


if __name__ == "__main__":
    main()
