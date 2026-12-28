# Online Sales Analysis — Power BI, Python, DuckDB & Interactive Dashboard

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![Power BI](https://img.shields.io/badge/Power%20BI-Desktop-F2C811?logo=powerbi&logoColor=black)
![DuckDB](https://img.shields.io/badge/SQL-DuckDB-FFF000?logo=duckdb&logoColor=black)
![Flask](https://img.shields.io/badge/Web%20App-Flask-000000?logo=flask&logoColor=white)
![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)

An end-to-end **Online Sales Performance Analytics** project built around **Gadood Shop's online transaction dataset**. It combines an executive **Power BI** report (`gadood.pbix`) with a ready-to-run **Python, DuckDB SQL, Matplotlib, and Flask + Chart.js** analytics application to uncover revenue drivers, regional performance, payment preferences, and monthly sales trends.

---

## Table of Contents
- [Project Overview & Business Questions](#project-overview--business-questions)
- [Project Structure](#project-structure)
- [Tech Stack & Why Each Tool Is Used](#tech-stack--why-each-tool-is-used)
- [Dataset & Data Dictionary](#dataset--data-dictionary)
- [Key Findings & Verified Metrics](#key-findings--verified-metrics)
- [Dashboard & Visual Previews](#dashboard--visual-previews)
- [How to Run Locally](#how-to-run-locally)
- [API Endpoints](#api-endpoints)
- [Business Impact & Recommendations](#business-impact--recommendations)
- [License](#license)

---

## Project Overview & Business Questions

E-commerce teams need visibility into more than just total revenue—they need to know **which categories drive revenue vs. unit volume**, **how regions differ in purchasing power**, **which payment methods customers prefer**, and **how demand shifts month over month**.

This repository solves that with two complementary workflows:
1. **Executive BI Layer (Power BI):** A polished, stakeholder-ready `.pbix` dashboard (`Gadood Sale Analyze Dashboard`) tracking KPIs, top products, regional revenue, category share, payment methods, and monthly order counts.
2. **Reproducible Code & Web App Layer (Python + SQL + Flask):** An automated validation, SQL aggregation, chart generation, and interactive local web dashboard so anyone can inspect, filter, and reproduce every metric from raw CSV data.

---

## Project Structure

```text
Online-sales-analysis/
├── app.py                         # Flask + DuckDB interactive dashboard server & REST API
├── requirements.txt               # Python package dependencies
├── .gitignore                     # Git ignore rules
├── LICENSE                        # MIT License
├── README.md                      # Project documentation
├── data/
│   └── Online Sales Data.csv      # Raw transaction dataset (240 orders, Jan–Aug 2024)
├── powerbi/
│   ├── gadood.pbix                # Power BI Desktop report & data model
│   └── Gadood-dashboard.png       # Exported Power BI dashboard screenshot
├── sql/
│   └── sales_queries.sql          # Analytical SQL queries (KPIs, categories, regions, trends)
├── src/
│   └── analyze_sales.py           # Data validation, DuckDB SQL runner & Matplotlib chart generator
├── templates/
│   └── index.html                 # Responsive Chart.js web dashboard UI
└── outputs/
    ├── 01_monthly_revenue_trend.png
    ├── 02_category_performance.png
    ├── 03_region_and_payment.png
    ├── 04_top_products.png
    ├── monthly_summary.csv
    └── sales_summary.json
```

---

## Tech Stack & Why Each Tool Is Used

| Layer | Technology | Role in This Project |
| :--- | :--- | :--- |
| **BI & Executive Dashboard** | **Power BI (`gadood.pbix`) & DAX** | Interactive executive reporting for KPI cards, regional comparisons, and visual storytelling |
| **Data Processing & Validation** | **Python 3.11, Pandas, NumPy** | Loads CSV data, parses dates, checks for missing/duplicate values, and validates `Units Sold * Unit Price == Total Revenue` |
| **Analytical SQL Engine** | **DuckDB** | Executes the SQL queries in [`sql/sales_queries.sql`](sql/sales_queries.sql) directly in-memory against the sales DataFrame without external DB setup |
| **Static Reporting Charts** | **Matplotlib** | Generates high-resolution PNG charts and exports structured CSV/JSON summaries to `outputs/` |
| **Interactive Web Dashboard** | **Flask, Flask-Cors, Chart.js** | Serves a live local web app (`app.py`) with interactive Region, Category, and Payment Method filters |

---

## Dataset & Data Dictionary

- **Source:** [`data/Online Sales Data.csv`](data/Online%20Sales%20Data.csv)
- **Records:** `240` unique orders (`Transaction ID` `10001`–`10240`)
- **Date Range:** `2024-01-01` to `2024-08-27`
- **Data Quality:** `0` missing values, `0` duplicate transactions, `0` revenue calculation mismatches

| Column | Type | Description |
| :--- | :--- | :--- |
| `Transaction ID` | Integer | Unique order identifier |
| `Date` | Date | Order date (`YYYY-MM-DD`) |
| `Product Category` | String | `Electronics`, `Home Appliances`, `Sports`, `Clothing`, `Beauty Products`, `Books` |
| `Product Name` | String | Purchased product name |
| `Units Sold` | Integer | Quantity purchased in the order |
| `Unit Price` | Float | Price per unit (USD) |
| `Total Revenue` | Float | Total order revenue (`Units Sold * Unit Price`, USD) |
| `Region` | String | Customer region (`North America`, `Asia`, `Europe`) |
| `Payment Method` | String | Payment channel (`Credit Card`, `PayPal`, `Debit Card`) |

---

## Key Findings & Verified Metrics

### Executive KPIs
| Total Revenue | Total Orders | Total Units Sold | Avg Order Value | Avg Unit Price |
| :---: | :---: | :---: | :---: | :---: |
| **$80,567.85** | **240** | **518** | **$335.70** | **$236.40** |

### Revenue & Volume by Product Category
| Category | Orders | Units Sold | Total Revenue | Revenue Share |
| :--- | :---: | :---: | :---: | :---: |
| **Electronics** | 40 | 66 | $34,982.41 | 43.42% |
| **Home Appliances** | 40 | 59 | $18,646.16 | 23.14% |
| **Sports** | 40 | 88 | $14,326.52 | 17.78% |
| **Clothing** | 40 | 145 | $8,128.93 | 10.09% |
| **Beauty Products** | 40 | 46 | $2,621.90 | 3.25% |
| **Books** | 40 | 114 | $1,861.93 | 2.31% |

### Regional & Payment Breakdown
- **North America** leads total revenue with **$36,844.34** (`45.73%`, `180` units across `80` orders).
- **Asia** leads unit volume with **`233` units** generating **$22,455.45** (`27.87%`, `80` orders).
- **Europe** accounts for **$21,268.06** (`26.40%`, `105` units across `80` orders).
- **Payment Methods:** **Credit Card** dominates (`120` orders / `50.0%` / `$51,170.86`), followed by **PayPal** (`80` orders / `33.33%` / `$21,268.06`) and **Debit Card** (`40` orders / `16.67%` / `$8,128.93`).
- **Monthly Revenue Trend:** Peaked in **January 2024 ($14,548.32)** and **March 2024 ($12,849.24)**, softened through **July ($6,797.08)**, and rebounded slightly in **August ($7,278.11)**.

---

## Dashboard & Visual Previews

### Power BI Executive Dashboard
![Gadood Power BI Dashboard](powerbi/Gadood-dashboard.png)

### Python Analytics Charts (`outputs/`)
| Monthly Revenue & Order Volume | Category Revenue Share |
| :---: | :---: |
| ![Monthly Revenue Trend](outputs/01_monthly_revenue_trend.png) | ![Category Performance](outputs/02_category_performance.png) |

| Regional Revenue & Payment Split | Top 10 Products by Revenue |
| :---: | :---: |
| ![Region and Payment](outputs/03_region_and_payment.png) | ![Top 10 Products](outputs/04_top_products.png) |

---

## How to Run Locally

### 1. Clone the Repository
```bash
git clone https://github.com/theakashsp/Online-sales-analysis.git
cd Online-sales-analysis
```

### 2. Install Python Dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the Python & DuckDB Analysis Pipeline
Validates the CSV dataset, executes DuckDB SQL aggregations, prints the summary report, and saves charts + CSV/JSON summaries into `outputs/`:
```bash
python src/analyze_sales.py
```

### 4. Launch the Interactive Web Dashboard
Start the Flask server:
```bash
python app.py
```
Open **http://127.0.0.1:5000** in your browser to interactively filter KPIs, charts, and top products by Region, Product Category, and Payment Method.

### 5. Open the Power BI Workbook (Optional)
Open [`powerbi/gadood.pbix`](powerbi/gadood.pbix) in **Power BI Desktop** (Windows) to explore the interactive Power BI report and DAX measures.

---

## API Endpoints

When `python app.py` is running, the backend exposes:
- `GET /` — Interactive HTML + Chart.js dashboard
- `GET /api/health` — Service health and dataset row count (`{"status": "ok", "rows": 240}`)
- `GET /api/dashboard` — Filtered analytics JSON; supports optional query parameters:
  - `?region=North America`
  - `&category=Electronics`
  - `&payment_method=Credit Card`

---

## Business Impact & Recommendations

1. **Prioritize High-Revenue Categories & Bundles:** Electronics and Home Appliances together contribute **66.56%** of total revenue; pairing accessories or extended warranties can further boost Average Order Value (`$335.70`).
2. **Volume-Driven Retention in Clothing & Books:** Clothing (`145` units) and Books (`114` units) generate strong repeat unit volume, especially in Asia—ideal for multi-buy discounts and cross-selling.
3. **Streamline Checkout Around Regional Preferences:** Credit Card drives half of all transactions (`$51,170.86`), while PayPal is heavily used in Europe (`80` orders)—maintaining frictionless one-click checkout for both protects conversion.
4. **Address Mid-Year Revenue Dip:** Q1–April averaged `$12,663/month`, whereas May–August averaged `$7,479/month`, highlighting an opportunity for mid-year promotional campaigns.

---

## License

This project is licensed under the [MIT License](LICENSE).
