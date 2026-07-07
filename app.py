"""
Business KPI Dashboard
A Streamlit app showing Revenue, Profit, Customer Growth and Monthly Trends
with interactive filters and Plotly charts.
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

# ----------------------------------------------------------------------------
# Page config
# ----------------------------------------------------------------------------
st.set_page_config(
    page_title="Business KPI Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ----------------------------------------------------------------------------
# Data loading
# ----------------------------------------------------------------------------
DATA_PATH = Path(__file__).parent / "data" / "business_data.csv"


@st.cache_data
def load_data(path: Path) -> pd.DataFrame:
    if not path.exists():
        # Fall back to generating data on the fly if the CSV is missing
        from generate_data import generate_business_data
        df = generate_business_data()
        path.parent.mkdir(exist_ok=True)
        df.to_csv(path, index=False)
    else:
        df = pd.read_csv(path, parse_dates=["date"])
    return df


df = load_data(DATA_PATH)

# ----------------------------------------------------------------------------
# Sidebar filters
# ----------------------------------------------------------------------------
st.sidebar.header("🔎 Filters")

min_date, max_date = df["date"].min(), df["date"].max()
date_range = st.sidebar.date_input(
    "Date range",
    value=(min_date.date(), max_date.date()),
    min_value=min_date.date(),
    max_value=max_date.date(),
)

regions = st.sidebar.multiselect(
    "Region", options=sorted(df["region"].unique()), default=sorted(df["region"].unique())
)

products = st.sidebar.multiselect(
    "Product", options=sorted(df["product"].unique()), default=sorted(df["product"].unique())
)

segments = st.sidebar.multiselect(
    "Customer segment", options=sorted(df["segment"].unique()), default=sorted(df["segment"].unique())
)

st.sidebar.markdown("---")
st.sidebar.caption("Adjust filters to update all KPIs and charts in real time.")

# Handle single-date selection edge case
if isinstance(date_range, tuple) and len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date, end_date = min_date.date(), max_date.date()

# ----------------------------------------------------------------------------
# Apply filters
# ----------------------------------------------------------------------------
mask = (
    (df["date"] >= pd.Timestamp(start_date))
    & (df["date"] <= pd.Timestamp(end_date))
    & (df["region"].isin(regions))
    & (df["product"].isin(products))
    & (df["segment"].isin(segments))
)
fdf = df.loc[mask].copy()

if fdf.empty:
    st.warning("No data matches the selected filters. Please broaden your selection.")
    st.stop()

# ----------------------------------------------------------------------------
# Header
# ----------------------------------------------------------------------------
st.title("📊 Business KPI Dashboard")
st.caption(f"Showing data from **{start_date}** to **{end_date}** across "
           f"{len(regions)} region(s), {len(products)} product(s), {len(segments)} segment(s).")

# ----------------------------------------------------------------------------
# KPI calculations
# ----------------------------------------------------------------------------
total_revenue = fdf["revenue"].sum()
total_cost = fdf["cost"].sum()
total_profit = fdf["profit"].sum()
profit_margin = (total_profit / total_revenue * 100) if total_revenue else 0

total_customers = fdf["customer_id"].nunique()
new_customers = fdf.loc[fdf["new_customer"] == 1, "customer_id"].nunique()

# Compare current period vs previous period of equal length for deltas
period_days = (pd.Timestamp(end_date) - pd.Timestamp(start_date)).days + 1
prev_start = pd.Timestamp(start_date) - pd.Timedelta(days=period_days)
prev_end = pd.Timestamp(start_date) - pd.Timedelta(days=1)

prev_mask = (
    (df["date"] >= prev_start)
    & (df["date"] <= prev_end)
    & (df["region"].isin(regions))
    & (df["product"].isin(products))
    & (df["segment"].isin(segments))
)
pdf_prev = df.loc[prev_mask]

def pct_change(curr, prev):
    if prev in (0, None) or pd.isna(prev):
        return None
    return (curr - prev) / prev * 100

prev_revenue = pdf_prev["revenue"].sum()
prev_profit = pdf_prev["profit"].sum()
prev_customers = pdf_prev["customer_id"].nunique()

rev_delta = pct_change(total_revenue, prev_revenue)
profit_delta = pct_change(total_profit, prev_profit)
cust_delta = pct_change(total_customers, prev_customers)

def fmt_delta(x):
    if x is None:
        return None
    return f"{x:+.1f}%"

# ----------------------------------------------------------------------------
# KPI cards
# ----------------------------------------------------------------------------
col1, col2, col3, col4 = st.columns(4)

col1.metric("💰 Total Revenue", f"${total_revenue:,.0f}", fmt_delta(rev_delta))
col2.metric("📈 Total Profit", f"${total_profit:,.0f}", fmt_delta(profit_delta))
col3.metric("🧮 Profit Margin", f"{profit_margin:.1f}%")
col4.metric("👥 Unique Customers", f"{total_customers:,}", fmt_delta(cust_delta))

col5, col6 = st.columns(2)
col5.metric("🆕 New Customers", f"{new_customers:,}")
col6.metric("📦 Units Sold", f"{fdf['units_sold'].sum():,}")

st.markdown("---")

# ----------------------------------------------------------------------------
# Monthly trends
# ----------------------------------------------------------------------------
st.subheader("📅 Monthly Trends")

monthly = (
    fdf.set_index("date")
    .resample("ME")
    .agg(
        revenue=("revenue", "sum"),
        profit=("profit", "sum"),
        customers=("customer_id", "nunique"),
        new_customers=("new_customer", "sum"),
    )
    .reset_index()
)
monthly["month"] = monthly["date"].dt.strftime("%b %Y")

trend_col1, trend_col2 = st.columns(2)

with trend_col1:
    fig_rev_profit = go.Figure()
    fig_rev_profit.add_trace(go.Scatter(
        x=monthly["month"], y=monthly["revenue"], mode="lines+markers",
        name="Revenue", line=dict(width=3, color="#2E86AB")
    ))
    fig_rev_profit.add_trace(go.Scatter(
        x=monthly["month"], y=monthly["profit"], mode="lines+markers",
        name="Profit", line=dict(width=3, color="#06A77D")
    ))
    fig_rev_profit.update_layout(
        title="Revenue vs Profit by Month",
        xaxis_title="Month", yaxis_title="Amount ($)",
        hovermode="x unified", legend=dict(orientation="h", y=1.1),
    )
    st.plotly_chart(fig_rev_profit, use_container_width=True)

with trend_col2:
    fig_cust = go.Figure()
    fig_cust.add_trace(go.Bar(
        x=monthly["month"], y=monthly["customers"], name="Active Customers",
        marker_color="#5C6BC0"
    ))
    fig_cust.add_trace(go.Bar(
        x=monthly["month"], y=monthly["new_customers"], name="New Customers",
        marker_color="#FFA630"
    ))
    fig_cust.update_layout(
        title="Customer Growth by Month",
        xaxis_title="Month", yaxis_title="Customers",
        barmode="group", hovermode="x unified",
        legend=dict(orientation="h", y=1.1),
    )
    st.plotly_chart(fig_cust, use_container_width=True)

# ----------------------------------------------------------------------------
# Breakdown charts
# ----------------------------------------------------------------------------
st.subheader("🔍 Breakdown Analysis")

bcol1, bcol2 = st.columns(2)

with bcol1:
    by_region = fdf.groupby("region", as_index=False)[["revenue", "profit"]].sum()
    fig_region = px.bar(
        by_region.sort_values("revenue", ascending=True),
        x="revenue", y="region", orientation="h",
        color="profit", color_continuous_scale="Teal",
        title="Revenue by Region (colored by Profit)",
        labels={"revenue": "Revenue ($)", "region": "Region", "profit": "Profit ($)"},
    )
    st.plotly_chart(fig_region, use_container_width=True)

with bcol2:
    by_product = fdf.groupby("product", as_index=False)["revenue"].sum()
    fig_product = px.pie(
        by_product, names="product", values="revenue",
        title="Revenue Share by Product", hole=0.45,
    )
    fig_product.update_traces(textinfo="percent+label")
    st.plotly_chart(fig_product, use_container_width=True)

bcol3, bcol4 = st.columns(2)

with bcol3:
    by_segment = fdf.groupby("segment", as_index=False)[["revenue", "profit"]].sum()
    fig_segment = px.bar(
        by_segment, x="segment", y=["revenue", "profit"], barmode="group",
        title="Revenue & Profit by Customer Segment",
        labels={"value": "Amount ($)", "segment": "Segment", "variable": "Metric"},
    )
    st.plotly_chart(fig_segment, use_container_width=True)

with bcol4:
    daily = fdf.groupby("date", as_index=False)["profit"].sum()
    daily["margin_7d"] = daily["profit"].rolling(7, min_periods=1).mean()
    fig_daily = px.line(
        daily, x="date", y="margin_7d",
        title="Daily Profit (7-day rolling average)",
        labels={"margin_7d": "Profit ($, 7d avg)", "date": "Date"},
    )
    fig_daily.update_traces(line_color="#D7263D", line_width=2)
    st.plotly_chart(fig_daily, use_container_width=True)

# ----------------------------------------------------------------------------
# Raw data
# ----------------------------------------------------------------------------
with st.expander("📄 View filtered raw data"):
    st.dataframe(fdf.sort_values("date", ascending=False), use_container_width=True)
    csv = fdf.to_csv(index=False).encode("utf-8")
    st.download_button("Download filtered data as CSV", data=csv, file_name="filtered_business_data.csv", mime="text/csv")

st.markdown("---")
st.caption("Business KPI Dashboard · Built with Streamlit & Plotly")
