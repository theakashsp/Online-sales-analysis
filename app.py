#!/usr/bin/env python3
"""
Online Sales Analysis - Interactive Flask + DuckDB Web Dashboard
Serves real-time filtered KPIs, SQL aggregations, and interactive charts.
"""

from __future__ import annotations

import os
from pathlib import Path

import duckdb
import pandas as pd
from flask import Flask, jsonify, render_template, request
from flask_cors import CORS

ROOT_DIR = Path(__file__).resolve().parent
DATA_PATH = ROOT_DIR / "data" / "Online Sales Data.csv"

app = Flask(__name__, template_folder=str(ROOT_DIR / "templates"))
CORS(app)


def load_dataset() -> pd.DataFrame:
    """Load and normalize the online sales dataset."""
    df = pd.read_csv(DATA_PATH)
    df["Date"] = pd.to_datetime(df["Date"])
    df["YearMonth"] = df["Date"].dt.strftime("%Y-%m")
    return df


BASE_DF = load_dataset()


def query_dashboard(region: str = "All", category: str = "All", payment: str = "All") -> dict:
    """Run filtered analytical SQL queries via DuckDB."""
    df = BASE_DF
    if region and region != "All":
        df = df[df["Region"] == region]
    if category and category != "All":
        df = df[df["Product Category"] == category]
    if payment and payment != "All":
        df = df[df["Payment Method"] == payment]

    con = duckdb.connect(database=":memory:")
    con.register("sales", df)

    kpis = con.execute("""
        SELECT
            COUNT(DISTINCT "Transaction ID") AS total_orders,
            COALESCE(CAST(SUM("Units Sold") AS INTEGER), 0) AS total_units_sold,
            COALESCE(ROUND(SUM("Total Revenue"), 2), 0.0) AS total_revenue,
            COALESCE(ROUND(AVG("Total Revenue"), 2), 0.0) AS avg_order_value
        FROM sales
    """).fetchdf().to_dict(orient="records")[0]

    by_category = con.execute("""
        SELECT
            "Product Category" AS category,
            COUNT(*) AS orders,
            CAST(SUM("Units Sold") AS INTEGER) AS units_sold,
            ROUND(SUM("Total Revenue"), 2) AS total_revenue
        FROM sales
        GROUP BY "Product Category"
        ORDER BY total_revenue DESC
    """).fetchdf().to_dict(orient="records")

    by_region = con.execute("""
        SELECT
            "Region" AS region,
            COUNT(*) AS orders,
            CAST(SUM("Units Sold") AS INTEGER) AS units_sold,
            ROUND(SUM("Total Revenue"), 2) AS total_revenue
        FROM sales
        GROUP BY "Region"
        ORDER BY total_revenue DESC
    """).fetchdf().to_dict(orient="records")

    by_payment = con.execute("""
        SELECT
            "Payment Method" AS payment_method,
            COUNT(*) AS orders,
            ROUND(SUM("Total Revenue"), 2) AS total_revenue
        FROM sales
        GROUP BY "Payment Method"
        ORDER BY orders DESC
    """).fetchdf().to_dict(orient="records")

    monthly = con.execute("""
        SELECT
            "YearMonth" AS year_month,
            COUNT(*) AS orders,
            CAST(SUM("Units Sold") AS INTEGER) AS units_sold,
            ROUND(SUM("Total Revenue"), 2) AS total_revenue
        FROM sales
        GROUP BY "YearMonth"
        ORDER BY "YearMonth" ASC
    """).fetchdf().to_dict(orient="records")

    top_products = con.execute("""
        SELECT
            "Product Name" AS product_name,
            "Product Category" AS category,
            CAST(SUM("Units Sold") AS INTEGER) AS units_sold,
            ROUND(SUM("Total Revenue"), 2) AS total_revenue
        FROM sales
        GROUP BY "Product Name", "Product Category"
        ORDER BY total_revenue DESC
        LIMIT 10
    """).fetchdf().to_dict(orient="records")

    con.close()

    return {
        "kpis": kpis,
        "by_category": by_category,
        "by_region": by_region,
        "by_payment": by_payment,
        "monthly": monthly,
        "top_products": top_products,
        "filters": {
            "regions": sorted(BASE_DF["Region"].unique().tolist()),
            "categories": sorted(BASE_DF["Product Category"].unique().tolist()),
            "payment_methods": sorted(BASE_DF["Payment Method"].unique().tolist()),
        },
    }


@app.route("/")
def index():
    """Render the interactive dashboard page."""
    return render_template("index.html")


@app.route("/api/health")
def health():
    """Health check endpoint."""
    return jsonify({"status": "ok", "rows": len(BASE_DF)})


@app.route("/api/dashboard")
def api_dashboard():
    """Return filtered dashboard KPIs and chart datasets."""
    region = request.args.get("region", "All")
    category = request.args.get("category", "All")
    payment = request.args.get("payment_method", "All")
    return jsonify(query_dashboard(region=region, category=category, payment=payment))


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="127.0.0.1", port=port, debug=False)
