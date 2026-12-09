"""Data processing kept separate from the Streamlit interface for easy testing."""
from pathlib import Path
import pandas as pd

DATA_FILE = Path(__file__).with_name("sales_data.csv")


def load_sales():
    return pd.read_csv(DATA_FILE, parse_dates=["date"])


def prepare_demo_dates(data, yesterday):
    # The CSV is fictional. Move its 30-day window to end yesterday so the
    # classroom demo stays usable even months after deployment.
    data = data.copy()
    shift = pd.Timestamp(yesterday) - data["date"].max()
    data["date"] = data["date"] + shift
    return data


def summarize(data, yesterday, region="All regions"):
    yesterday = pd.Timestamp(yesterday)
    start = yesterday - pd.Timedelta(days=29)
    filtered = data[data["date"].between(start, yesterday)]
    if region != "All regions":
        filtered = filtered[filtered["region"] == region]

    daily_orders = filtered[filtered["date"] == yesterday]
    total_revenue = round(float(daily_orders["revenue"].sum()), 2)
    number_of_orders = daily_orders["order_id"].nunique()
    average_order_value = total_revenue / number_of_orders if number_of_orders else 0

    # Include every calendar day, even when no orders match the filter.
    daily_revenue = (filtered.groupby("date")["revenue"].sum()
                     .reindex(pd.date_range(start, yesterday), fill_value=0)
                     .rename_axis("Date").rename("Revenue (€)"))
    category_revenue = (daily_orders.groupby("category")["revenue"].sum()
                        .reindex(sorted(data["category"].unique()), fill_value=0)
                        .rename_axis("Category").rename("Revenue (€)"))
    return total_revenue, number_of_orders, average_order_value, daily_revenue, category_revenue
