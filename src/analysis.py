"""Core analysis: NZ residential property price trends, regional gaps,
and investment yield.

Writes result tables to data/processed/ and chart PNGs to figures/, so both
the Streamlit dashboard and the README can reuse the same numbers.
"""
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"
FIGS = ROOT / "figures"
FIGS.mkdir(exist_ok=True)

plt.rcParams.update({"figure.dpi": 120, "font.size": 10, "axes.spines.top": False,
                      "axes.spines.right": False})


def load_property() -> pd.DataFrame:
    df = pd.read_csv(DATA / "property_market_clean.csv", parse_dates=["date"])
    return df[df.area_type == "Territorial Authority"].copy()


def national_price_trend(df: pd.DataFrame):
    trend = df.groupby("date")["median_sale_price"].mean().reset_index()
    trend.to_csv(DATA / "national_price_trend.csv", index=False)

    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.plot(trend["date"], trend["median_sale_price"], color="#2563eb", linewidth=1.8)
    ax.axvspan(pd.Timestamp("2021-01-01"), pd.Timestamp("2022-06-30"), color="#fca5a5", alpha=0.3,
               label="COVID-era boom")
    ax.set_ylabel("Avg. median sale price across districts (NZD)")
    ax.set_title("National Residential Price Trend (avg. across all Territorial Authorities)")
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x/1e3:.0f}K"))
    ax.legend()
    plt.tight_layout()
    plt.savefig(FIGS / "national_price_trend.png")
    plt.close()
    return trend


def auckland_vs_rest(df: pd.DataFrame):
    pivot = df.pivot_table(index="date", columns="district", values="median_sale_price")
    auckland = pivot["Auckland"]
    rest = pivot.drop(columns=["Auckland"]).mean(axis=1)
    comp = pd.DataFrame({"date": pivot.index, "Auckland": auckland.values,
                          "Rest_of_NZ_avg": rest.values})
    comp["premium_pct"] = (comp["Auckland"] / comp["Rest_of_NZ_avg"] - 1) * 100
    comp.to_csv(DATA / "auckland_vs_rest.csv", index=False)

    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.plot(comp["date"], comp["Auckland"], label="Auckland", color="#dc2626", linewidth=1.8)
    ax.plot(comp["date"], comp["Rest_of_NZ_avg"], label="Rest of NZ (avg.)", color="#2563eb", linewidth=1.8)
    ax.set_ylabel("Median sale price (NZD)")
    ax.set_title("Auckland vs. Rest of New Zealand: Median Sale Price")
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x/1e3:.0f}K"))
    ax.legend()
    plt.tight_layout()
    plt.savefig(FIGS / "auckland_vs_rest.png")
    plt.close()
    return comp


def price_to_rent_yield(df: pd.DataFrame):
    latest_with_rent = df[df["price_to_rent_ratio"].notna()]
    latest_date = latest_with_rent["date"].max()
    latest = latest_with_rent[latest_with_rent["date"] == latest_date]
    ranked = latest[["district", "price_to_rent_ratio"]].sort_values("price_to_rent_ratio")
    ranked.to_csv(DATA / "price_to_rent_ratio.csv", index=False)

    top_bottom = pd.concat([ranked.head(8), ranked.tail(8)])
    fig, ax = plt.subplots(figsize=(8, 6))
    colors = ["#059669"] * 8 + ["#dc2626"] * 8
    ax.barh(top_bottom["district"], top_bottom["price_to_rent_ratio"], color=colors)
    ax.set_xlabel("Price-to-rent ratio (years of rent to equal sale price - lower = higher rental yield)")
    ax.set_title(f"Price-to-Rent Ratio: 8 Highest-Yield vs. 8 Lowest-Yield Districts\n"
                 f"(quarter ending {latest_date.date()})")
    plt.tight_layout()
    plt.savefig(FIGS / "price_to_rent_ratio.png")
    plt.close()
    return ranked, latest_date


def supply_vs_consents(df: pd.DataFrame):
    pc = pd.read_csv(DATA / "population_consents_clean.csv", parse_dates=["date"])
    monthly = pc.groupby("date")["building_consents"].sum().reset_index()
    monthly = monthly[monthly["date"] >= "2010-01-01"]
    monthly.to_csv(DATA / "national_consents_trend.csv", index=False)

    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.plot(monthly["date"], monthly["building_consents"], color="#059669", linewidth=1.5)
    ax.set_ylabel("Building consents issued (national, monthly)")
    ax.set_title("National Building Consents Trend")
    plt.tight_layout()
    plt.savefig(FIGS / "national_consents_trend.png")
    plt.close()
    return monthly


def main():
    df = load_property()

    trend = national_price_trend(df)
    comp = auckland_vs_rest(df)
    ranked, latest_rent_date = price_to_rent_yield(df)
    consents = supply_vs_consents(df)

    print("=== National price trend (key years) ===")
    yearly = trend.set_index("date")["median_sale_price"].groupby(pd.Grouper(freq="YE")).mean()
    print(yearly.tail(8))
    print(f"\n=== Auckland vs rest of NZ, latest quarter ({comp['date'].max()}) ===")
    print(comp.tail(1))
    print(f"\n=== Price-to-rent ratio, lowest 5 (highest yield) ===")
    print(ranked.head(5))
    print(f"\n=== Price-to-rent ratio, highest 5 (lowest yield) ===")
    print(ranked.tail(5))
    print("\nAll outputs written to data/processed/ and figures/")


if __name__ == "__main__":
    main()
