from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import altair as alt
import streamlit as st
from chat_ui import render_chat
from dashboard_data import load_sales, prepare_demo_dates, summarize

st.set_page_config(page_title="Store KPI Dashboard + AI", page_icon="📊", layout="wide")
st.title("Store KPI Dashboard + AI")
st.write("A quick overview of yesterday's store performance.")

# Load the demo data and determine yesterday's date.
yesterday = datetime.now(ZoneInfo("Europe/Berlin")).date() - timedelta(days=1)
data = prepare_demo_dates(load_sales(), yesterday)

# Both dropdowns apply to the entire dashboard.
st.sidebar.header("Filters")
region = st.sidebar.selectbox(
    "Select region", ["All regions"] + sorted(data["region"].unique().tolist())
)
category = st.sidebar.selectbox(
    "Select category", ["All categories"] + sorted(data["category"].unique().tolist())
)
st.sidebar.caption("Both filters apply to all KPIs and charts.")

# Filter by category first; summarize applies the region filter.
filtered_data = data if category == "All categories" else data[data["category"] == category]
revenue, orders, aov, daily, categories = summarize(filtered_data, yesterday, region)

dashboard_tab, chat_tab = st.tabs(["KPI Dashboard", "AI Sales Assistant"])

with dashboard_tab:
    st.caption(f"Reporting date: {yesterday:%d %B %Y} | {region} | {category}")
    # Yesterday's KPIs.
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Revenue", f"€{revenue:,.2f}")
    col2.metric("Number of Orders", f"{orders:,}")
    col3.metric("Average Order Value", f"€{aov:,.2f}")

    st.divider()
    st.subheader("Daily Revenue – Last 30 Days")
    st.caption(f"{yesterday - timedelta(days=29):%d %b %Y} – {yesterday:%d %b %Y}")
    st.line_chart(daily, color="#2563EB")

    # Each category keeps its own color, even when filters change.
    st.subheader("Revenue by Product Category – Yesterday")
    category_colors = {
        "Beauty": "#EC4899",
        "Clothing": "#3B82F6",
        "Electronics": "#F59E0B",
        "Home & Living": "#10B981",
        "Sports": "#8B5CF6",
    }
    chart_data = categories.reset_index()
    bar_chart = alt.Chart(chart_data).mark_bar().encode(
        x=alt.X("Category:N", title=None, axis=alt.Axis(labelAngle=0, labelLimit=0)),
        y=alt.Y("Revenue (€):Q", title="Revenue (€)", axis=alt.Axis(format=",.0f")),
        color=alt.Color(
            "Category:N",
            scale=alt.Scale(domain=list(category_colors), range=list(category_colors.values())),
            legend=None,
        ),
        tooltip=[alt.Tooltip("Category:N"), alt.Tooltip("Revenue (€):Q", format=",.2f")],
    ).properties(height=320)
    st.altair_chart(bar_chart)

    st.divider()
    st.caption(f"Demo only: {len(data):,} synthetic orders generated with ChatGPT assistance. "
               "The sample dates are shifted to keep the 30-day demo current; these are not live sales.")

with chat_tab:
    render_chat(data, yesterday)
