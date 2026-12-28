#!/usr/bin/env python3
"""
Online Sales Analysis - Data Pipeline, DuckDB SQL Analytics & Visualization
Generates cleaned summaries and publication-ready charts from Online Sales Data.csv.
"""

from __future__ import annotations

import json
from pathlib import Path

import duckdb
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd


ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT_DIR / "data" / "Online Sales Data.csv"
OUTPUT_DIR = ROOT_DIR / "outputs"

PALETTE = {
    "navy": "#0F3D6E",
    "blue": "#1D70B8",
    "teal": "#0E9AA7",
    "green": "#2E8B57",
    "amber": "#E69F00",
    "slate": "#5C6B73",
}


def load_and_validate_data(csv_path: Path = DATA_PATH) -> pd.DataFrame:
    """Load online sales CSV, parse dates, and validate data quality."""
    if not csv_path.exists():
        raise FileNotFoundError(f"Dataset not found at {csv_path}")

    df = pd.read_csv(csv_path)
    df["Date"] = pd.to_datetime(df["Date"])
    df["YearMonth"] = df["Date"].dt.strftime("%Y-%m")
    df["MonthName"] = df["Date"].dt.strftime("%b %Y")

    # Verify revenue consistency
    expected_rev = (df["Units Sold"] * df["Unit Price"]).round(2)
    mismatch_count = int((np.abs(df["Total Revenue"] - expected_rev) > 0.02).sum())

    print("=" * 72)
    print("ONLINE SALES ANALYSIS - DATA VALIDATION")
    print("=" * 72)
    print(f"Dataset Path       : {csv_path.relative_to(ROOT_DIR)}")
    print(f"Rows x Columns     : {df.shape[0]} x {df.shape[1]}")
    print(f"Missing Values     : {int(df.isnull().sum().sum())}")
    print(f"Duplicate Orders   : {int(df['Transaction ID'].duplicated().sum())}")
    print(f"Revenue Mismatches : {mismatch_count}")
    print(f"Date Range         : {df['Date'].min().date()} to {df['Date'].max().date()}")
    return df


def run_sql_analytics(df: pd.DataFrame) -> dict:
    """Execute analytical SQL queries over the sales DataFrame using DuckDB."""
    con = duckdb.connect(database=":memory:")
    con.register("sales", df)

    kpis = con.execute("""
        SELECT
            COUNT(DISTINCT "Transaction ID") AS total_orders,
            CAST(SUM("Units Sold") AS INTEGER) AS total_units_sold,
            ROUND(SUM("Total Revenue"), 2) AS total_revenue,
            ROUND(AVG("Total Revenue"), 2) AS avg_order_value,
            ROUND(AVG("Unit Price"), 2) AS avg_unit_price,
            CAST(MIN("Date") AS VARCHAR) AS start_date,
            CAST(MAX("Date") AS VARCHAR) AS end_date
        FROM sales
    """).fetchdf().to_dict(orient="records")[0]

    by_category = con.execute("""
        SELECT
            "Product Category" AS category,
            COUNT(*) AS orders,
            CAST(SUM("Units Sold") AS INTEGER) AS units_sold,
            ROUND(SUM("Total Revenue"), 2) AS total_revenue,
            ROUND(100.0 * SUM("Total Revenue") / SUM(SUM("Total Revenue")) OVER (), 2) AS revenue_share_pct
        FROM sales
        GROUP BY "Product Category"
        ORDER BY total_revenue DESC
    """).fetchdf()

    by_region = con.execute("""
        SELECT
            "Region" AS region,
            COUNT(*) AS orders,
            CAST(SUM("Units Sold") AS INTEGER) AS units_sold,
            ROUND(SUM("Total Revenue"), 2) AS total_revenue,
            ROUND(100.0 * SUM("Total Revenue") / SUM(SUM("Total Revenue")) OVER (), 2) AS revenue_share_pct
        FROM sales
        GROUP BY "Region"
        ORDER BY total_revenue DESC
    """).fetchdf()

    by_payment = con.execute("""
        SELECT
            "Payment Method" AS payment_method,
            COUNT(*) AS orders,
            ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS order_share_pct,
            CAST(SUM("Units Sold") AS INTEGER) AS units_sold,
            ROUND(SUM("Total Revenue"), 2) AS total_revenue
        FROM sales
        GROUP BY "Payment Method"
        ORDER BY orders DESC
    """).fetchdf()

    monthly = con.execute("""
        SELECT
            "YearMonth" AS year_month,
            COUNT(*) AS orders,
            CAST(SUM("Units Sold") AS INTEGER) AS units_sold,
            ROUND(SUM("Total Revenue"), 2) AS total_revenue,
            ROUND(AVG("Total Revenue"), 2) AS avg_order_value
        FROM sales
        GROUP BY "YearMonth"
        ORDER BY "YearMonth" ASC
    """).fetchdf()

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
    """).fetchdf()

    con.close()

    return {
        "kpis": kpis,
        "by_category": by_category,
        "by_region": by_region,
        "by_payment": by_payment,
        "monthly": monthly,
        "top_products": top_products,
    }


def _configure_style() -> None:
    plt.rcParams.update({
        "figure.facecolor": "white",
        "axes.facecolor": "#FAFBFC",
        "axes.edgecolor": "#D0D7DE",
        "axes.grid": True,
        "grid.alpha": 0.35,
        "grid.linestyle": "--",
        "font.family": "DejaVu Sans",
    })


def generate_charts(results: dict, output_dir: Path = OUTPUT_DIR) -> list[Path]:
    """Generate and save 4 analytical charts to the outputs directory."""
    output_dir.mkdir(parents=True, exist_ok=True)
    _configure_style()
    saved_paths: list[Path] = []

    # 1. Monthly Revenue & Orders Trend
    monthly = results["monthly"]
    fig, ax1 = plt.subplots(figsize=(11, 5.5))
    x = np.arange(len(monthly))
    bars = ax1.bar(x, monthly["total_revenue"], width=0.55, color=PALETTE["blue"], alpha=0.88, label="Revenue ($)")
    ax1.set_ylabel("Total Revenue (USD)", fontweight="bold", color=PALETTE["navy"])
    ax1.yaxis.set_major_formatter(mticker.StrMethodFormatter("${x:,.0f}"))
    ax1.set_xticks(x)
    ax1.set_xticklabels(monthly["year_month"], fontsize=10)
    ax1.set_title("Monthly Revenue & Order Volume Trend (Jan - Aug 2024)", fontsize=14, fontweight="bold", pad=14)

    for bar, val in zip(bars, monthly["total_revenue"]):
        ax1.text(bar.get_x() + bar.get_width() / 2, val + 250, f"${val:,.0f}", ha="center", va="bottom", fontsize=9)

    ax2 = ax1.twinx()
    ax2.plot(x, monthly["orders"], color=PALETTE["amber"], marker="o", linewidth=2.5, markersize=7, label="Orders")
    ax2.set_ylabel("Order Count", fontweight="bold", color="#9A6700")
    ax2.set_ylim(20, 36)
    ax2.grid(False)

    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper right", frameon=True)

    p1 = output_dir / "01_monthly_revenue_trend.png"
    fig.tight_layout()
    fig.savefig(p1, dpi=200, bbox_inches="tight")
    plt.close(fig)
    saved_paths.append(p1)

    # 2. Category Revenue & Units Sold
    cat = results["by_category"].sort_values("total_revenue", ascending=True)
    fig, ax = plt.subplots(figsize=(10.5, 5.5))
    colors = [PALETTE["slate"], PALETTE["slate"], PALETTE["teal"], PALETTE["teal"], PALETTE["blue"], PALETTE["navy"]]
    bars = ax.barh(cat["category"], cat["total_revenue"], color=colors, height=0.6)
    ax.xaxis.set_major_formatter(mticker.StrMethodFormatter("${x:,.0f}"))
    ax.set_xlabel("Total Revenue (USD)", fontweight="bold")
    ax.set_title("Revenue & Share by Product Category", fontsize=14, fontweight="bold", pad=12)
    ax.set_xlim(0, cat["total_revenue"].max() * 1.22)

    for bar, (_, row) in zip(bars, cat.iterrows()):
        ax.text(
            bar.get_width() + 500,
            bar.get_y() + bar.get_height() / 2,
            f"${row['total_revenue']:,.2f} ({row['revenue_share_pct']}%)",
            va="center",
            fontsize=9.5,
        )

    p2 = output_dir / "02_category_performance.png"
    fig.tight_layout()
    fig.savefig(p2, dpi=200, bbox_inches="tight")
    plt.close(fig)
    saved_paths.append(p2)

    # 3. Regional & Payment Method Breakdown
    reg = results["by_region"]
    pay = results["by_payment"]
    fig, (ax_reg, ax_pay) = plt.subplots(1, 2, figsize=(12, 5))

    reg_bars = ax_reg.bar(reg["region"], reg["total_revenue"], color=[PALETTE["navy"], PALETTE["blue"], PALETTE["teal"]], width=0.52)
    ax_reg.yaxis.set_major_formatter(mticker.StrMethodFormatter("${x:,.0f}"))
    ax_reg.set_title("Revenue by Region", fontsize=13, fontweight="bold")
    ax_reg.set_ylabel("Total Revenue (USD)", fontweight="bold")
    ax_reg.set_ylim(0, reg["total_revenue"].max() * 1.18)
    for bar, (_, row) in zip(reg_bars, reg.iterrows()):
        ax_reg.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 700,
            f"${row['total_revenue']:,.0f}\n({int(row['units_sold'])} units)",
            ha="center",
            va="bottom",
            fontsize=9,
        )

    wedges, texts, autotexts = ax_pay.pie(
        pay["orders"],
        labels=pay["payment_method"],
        autopct="%1.1f%%",
        startangle=140,
        colors=[PALETTE["navy"], PALETTE["blue"], PALETTE["teal"]],
        wedgeprops={"width": 0.52, "edgecolor": "white", "linewidth": 2},
    )
    for autotext in autotexts:
        autotext.set_color("white")
        autotext.set_fontweight("bold")
    ax_pay.set_title("Orders by Payment Method", fontsize=13, fontweight="bold")

    p3 = output_dir / "03_region_and_payment.png"
    fig.tight_layout()
    fig.savefig(p3, dpi=200, bbox_inches="tight")
    plt.close(fig)
    saved_paths.append(p3)

    # 4. Top 10 Products by Revenue
    top = results["top_products"].sort_values("total_revenue", ascending=True)
    fig, ax = plt.subplots(figsize=(11, 6))
    bars = ax.barh(top["product_name"], top["total_revenue"], color=PALETTE["blue"], height=0.62)
    ax.xaxis.set_major_formatter(mticker.StrMethodFormatter("${x:,.0f}"))
    ax.set_xlabel("Total Revenue (USD)", fontweight="bold")
    ax.set_title("Top 10 Best-Selling Products by Revenue", fontsize=14, fontweight="bold", pad=12)
    ax.set_xlim(0, top["total_revenue"].max() * 1.18)

    for bar, (_, row) in zip(bars, top.iterrows()):
        ax.text(
            bar.get_width() + 55,
            bar.get_y() + bar.get_height() / 2,
            f"${row['total_revenue']:,.2f}",
            va="center",
            fontsize=9,
        )

    p4 = output_dir / "04_top_products.png"
    fig.tight_layout()
    fig.savefig(p4, dpi=200, bbox_inches="tight")
    plt.close(fig)
    saved_paths.append(p4)

    return saved_paths


def export_summaries(results: dict, output_dir: Path = OUTPUT_DIR) -> None:
    """Save machine-readable JSON & CSV summaries."""
    output_dir.mkdir(parents=True, exist_ok=True)
    results["monthly"].to_csv(output_dir / "monthly_summary.csv", index=False)

    payload = {
        "kpis": results["kpis"],
        "by_category": results["by_category"].to_dict(orient="records"),
        "by_region": results["by_region"].to_dict(orient="records"),
        "by_payment": results["by_payment"].to_dict(orient="records"),
        "monthly": results["monthly"].to_dict(orient="records"),
        "top_products": results["top_products"].to_dict(orient="records"),
    }
    with open(output_dir / "sales_summary.json", "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)


def print_report(results: dict) -> None:
    """Print formatted executive summary to console."""
    k = results["kpis"]
    print("\n" + "=" * 72)
    print("EXECUTIVE KPI SUMMARY")
    print("=" * 72)
    print(f"Total Revenue      : ${k['total_revenue']:,.2f}")
    print(f"Total Orders       : {k['total_orders']}")
    print(f"Total Units Sold   : {k['total_units_sold']}")
    print(f"Avg Order Value    : ${k['avg_order_value']:,.2f}")
    print(f"Avg Unit Price     : ${k['avg_unit_price']:,.2f}")

    print("\n--- Revenue by Category ---")
    print(results["by_category"].to_string(index=False))

    print("\n--- Revenue by Region ---")
    print(results["by_region"].to_string(index=False))

    print("\n--- Orders by Payment Method ---")
    print(results["by_payment"].to_string(index=False))


def main() -> None:
    df = load_and_validate_data()
    results = run_sql_analytics(df)
    print_report(results)
    export_summaries(results)
    charts = generate_charts(results)
    print("\nGenerated Outputs:")
    for path in charts:
        print(f"  - {path.relative_to(ROOT_DIR)}")
    print(f"  - outputs/monthly_summary.csv")
    print(f"  - outputs/sales_summary.json")


if __name__ == "__main__":
    main()
