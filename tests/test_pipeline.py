"""Sanity checks for the cleaning and analysis pipeline.

Run with: pytest tests/
"""
import pandas as pd
import pytest
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data" / "processed"

COMBINED_AREAS = {
    "Greater Christchurch", "Greater Christchurch UDS", "Greater Hamilton",
    "Greater Tauranga", "Greater Wellington", "Napier-Hastings", "Nelson-Tasman",
}


@pytest.fixture(scope="module")
def property_df():
    path = DATA / "property_market_clean.csv"
    if not path.exists():
        pytest.skip("Run src/clean_data.py first to generate processed data.")
    return pd.read_csv(path, parse_dates=["date"])


def test_no_fully_empty_quarters(property_df):
    coverage = property_df.groupby("date")["median_sale_price"].apply(lambda x: x.notna().sum())
    assert (coverage >= 1).all()


def test_area_type_correctly_classifies_combined_areas(property_df):
    combined_rows = property_df[property_df["district"].isin(COMBINED_AREAS)]
    assert (combined_rows["area_type"] == "Combined Area").all()


def test_area_type_correctly_classifies_territorial_authorities(property_df):
    ta_rows = property_df[~property_df["district"].isin(COMBINED_AREAS)]
    assert (ta_rows["area_type"] == "Territorial Authority").all()


def test_no_double_counted_district_in_ta_only_subset(property_df):
    ta_only = property_df[property_df["area_type"] == "Territorial Authority"]
    assert ta_only["district"].nunique() == 67


def test_auckland_present(property_df):
    assert "Auckland" in property_df["district"].unique()


def test_median_sale_price_positive_where_present(property_df):
    non_null = property_df["median_sale_price"].dropna()
    assert (non_null > 0).all()
