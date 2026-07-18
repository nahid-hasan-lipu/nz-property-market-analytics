"""Interactive Streamlit dashboard for the NZ Property Market Analytics project.

Run with: streamlit run dashboard/app.py
"""
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"

st.set_page_config(page_title="NZ Property Market Analytics", layout="wide", page_icon="🏡")


@st.cache_data
def load_data():
    df = pd.read_csv(DATA / "property_market_clean.csv", parse_dates=["date"])
    return df[df.area_type == "Territorial Authority"].copy()


df = load_data()

st.title("🏡 NZ Property Market Analytics")
st.caption("Official HUD/data.govt.nz data — 67 Territorial Authorities, quarterly, 1993-2026")

# ------------------------------------------------------------- Sidebar ----
st.sidebar.header("Filters")
districts = ["All (national avg.)"] + sorted(df["district"].unique().tolist())
district_sel = st.sidebar.selectbox("District", districts)

if district_sel == "All (national avg.)":
    view = df.groupby("date").agg(
        median_sale_price=("median_sale_price", "mean"),
        mean_rent=("mean_rent", "mean"),
        price_to_rent_ratio=("price_to_rent_ratio", "mean"),
    ).reset_index()
else:
    view = df[df["district"] == district_sel].copy()

# Rent and price-to-rent data lag sale-price data by 1-2 quarters in this
# dataset, so pulling a single "latest row" for all three KPIs would show
# "n/a" for rent even when a real, more recent-than-nothing value exists a
# quarter or two back. Each metric uses its own most recent non-null value.
def latest_value(col):
    s = view[["date", col]].dropna()
    if s.empty:
        return None, None
    row = s.iloc[-1]
    return row[col], row["date"]

price_val, price_date = latest_value("median_sale_price")
rent_val, rent_date = latest_value("mean_rent")
ratio_val, ratio_date = latest_value("price_to_rent_ratio")

c1, c2, c3 = st.columns(3)
c1.metric(f"Median sale price ({price_date.strftime('%b %Y') if price_date is not None else 'n/a'})",
          f"${price_val:,.0f}" if price_val is not None else "n/a")
c2.metric(f"Avg. weekly rent ({rent_date.strftime('%b %Y') if rent_date is not None else 'n/a'})",
          f"${rent_val:,.0f}" if rent_val is not None else "n/a")
c3.metric(f"Price-to-rent ratio ({ratio_date.strftime('%b %Y') if ratio_date is not None else 'n/a'})",
          f"{ratio_val:.1f}" if ratio_val is not None else "n/a")

st.divider()

# ---------------------------------------------------------- Price trend --
st.subheader(f"Median Sale Price Trend — {district_sel}")
fig = go.Figure()
fig.add_trace(go.Scatter(x=view["date"], y=view["median_sale_price"], mode="lines",
                          line=dict(color="#2563eb", width=2)))
fig.update_layout(height=400, yaxis_title="Median sale price (NZD)", xaxis_title=None,
                   margin=dict(l=10, r=10, t=10, b=10))
st.plotly_chart(fig, use_container_width=True)

st.divider()

# --------------------------------------------------- Auckland vs rest ----
left, right = st.columns(2)
with left:
    st.subheader("Auckland vs. Rest of NZ")
    pivot = df.pivot_table(index="date", columns="district", values="median_sale_price")
    auck = pivot["Auckland"]
    rest = pivot.drop(columns=["Auckland"]).mean(axis=1)
    fig2 = go.Figure()
    fig2.add_trace(go.Scatter(x=pivot.index, y=auck, name="Auckland", line=dict(color="#dc2626")))
    fig2.add_trace(go.Scatter(x=pivot.index, y=rest, name="Rest of NZ (avg.)", line=dict(color="#2563eb")))
    fig2.update_layout(height=380, yaxis_title="Median sale price (NZD)",
                        margin=dict(l=10, r=10, t=10, b=10))
    st.plotly_chart(fig2, use_container_width=True)

with right:
    st.subheader("Price-to-Rent Ratio: Highest & Lowest Yield Districts")
    latest_rent = df[df["price_to_rent_ratio"].notna()]
    latest_rent_date = latest_rent["date"].max()
    latest_rent = latest_rent[latest_rent["date"] == latest_rent_date]
    ranked = latest_rent[["district", "price_to_rent_ratio"]].sort_values("price_to_rent_ratio")
    top_bottom = pd.concat([ranked.head(6), ranked.tail(6)])
    fig3 = px.bar(top_bottom, x="price_to_rent_ratio", y="district", orientation="h",
                  color=top_bottom["price_to_rent_ratio"] > ranked["price_to_rent_ratio"].median(),
                  color_discrete_map={True: "#dc2626", False: "#059669"})
    fig3.update_layout(height=380, showlegend=False, xaxis_title="Price-to-rent ratio",
                        yaxis_title=None, margin=dict(l=10, r=10, t=10, b=10))
    st.plotly_chart(fig3, use_container_width=True)

st.caption("Data: Ministry of Housing and Urban Development (HUD), via data.govt.nz. "
           "Built by Nahid Hasan Lipu — "
           "[GitHub](https://github.com/nahid-hasan-lipu) · "
           "[LinkedIn](https://www.linkedin.com/in/nahid-hasan-lipu-922447355/)")
