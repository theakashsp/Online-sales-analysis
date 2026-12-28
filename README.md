# Online Sales Analysis — End-to-End Analytics & Dashboard

An end-to-end **Online Sales Performance Analytics** project combining **Power BI**, **Python (Pandas & Matplotlib)**, **DuckDB SQL**, and an interactive **Flask + Chart.js** web dashboard to analyze e-commerce revenue, product category performance, regional demand, payment preferences, and monthly sales trends.

---

## Project Structure

```text
Online-sales-analysis/
├── app.py                         # Interactive Flask + DuckDB web dashboard server
├── requirements.txt               # Python dependencies
├── LICENSE                        # MIT License
├── README.md                      # Project documentation & setup guide
├── data/
│   └── Online Sales Data.csv      # Transaction-level dataset (240 orders, Jan–Aug 2024)
├── powerbi/
│   ├── gadood.pbix                # Power BI Desktop workbook
│   └── Gadood-dashboard.png       # Power BI executive dashboard preview
├── sql/
│   └── sales_queries.sql          # Analytical SQL queries (KPIs, categories, regions, trends)
├── src/
│   └── analyze_sales.py           # Automated data validation, DuckDB SQL & Matplotlib charts
├── templates/
│   └── index.html                 # Interactive web dashboard UI (Chart.js)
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

| Layer | Technology | Purpose in This Project |
| :--- | :--- | :--- |
| **BI & Executive Reporting** | **Power BI (`gadood.pbix`) & DAX** | Interactive executive dashboard (`Gadood Sale Analyze Dashboard`) for business stakeholders |
| **Data Processing** | **Python 3.11, Pandas, NumPy** | CSV ingestion, date parsing, schema/null validation, and revenue integrity checks |
| **In-Process SQL Engine** | **DuckDB** | Executes analytical SQL queries (`sql/sales_queries.sql`) directly on the sales DataFrame with zero database setup |
| **Static Visualizations** | **Matplotlib** | Generates publication-ready PNG reports in `outputs/` for documentation and offline sharing |
| **Interactive Web App** | **Flask, Flask-Cors, Chart.js** | Serves a live local web dashboard (`app.py`) with dynamic filtering by Region, Product Category, and Payment Method |

---

## Dataset & Data Dictionary

Source: [`data/Online Sales Data.csv`](data/Online%20Sales%20Data.csv) — **240 transactions** spanning **2024-01-01 to 2024-08-27** with **0 missing values** and **0 duplicate orders**.

| Column | Type | Description |
| :--- | :--- | :--- |
| `Transaction ID` | Integer | Unique identifier for each order (`10001`–`10240`) |
| `Date` | Date | Transaction date (`YYYY-MM-DD`) |
| `Product Category` | String | One of 6 categories (`Electronics`, `Home Appliances`, `Sports`, `Clothing`, `Beauty Products`, `Books`) |
| `Product Name` | String | Specific item purchased |
| `Units Sold` | Integer | Quantity of units in the transaction |
| `Unit Price` | Float | Price per unit (USD) |
| `Total Revenue` | Float | Line total (`Units Sold * Unit Price`, USD) |
| `Region` | String | Sales region (`North America`, `Asia`, `Europe`) |
| `Payment Method` | String | Payment channel (`Credit Card`, `PayPal`, `Debit Card`) |

---

## Key Verified Insights

- **Overall Performance:** **$80,567.85** total revenue across **240 orders** and **518 units sold** (**$335.70** average order value).
- **Top Revenue Category:** **Electronics** drives **43.42%** of total revenue (**$34,982.41**), followed by **Home Appliances** (**$18,646.16**, 23.14%) and **Sports** (**$14,326.52**, 17.78%).
- **High-Volume Categories:** **Clothing** leads in units sold (**145 units**) and **Books** ranks second (**114 units**), despite lower unit prices.
- **Regional Breakdown:** **North America** generates the highest revenue (**$36,844.34**, 45.73%), **Asia** leads in unit volume (**233 units**, **$22,455.45**), and **Europe** contributes **$21,268.06** (26.40%).
- **Payment Preferences:** **Credit Card** accounts for **50.0%** of all orders (120 orders, **$51,170.86**), **PayPal** **33.33%** (80 orders), and **Debit Card** **16.67%** (40 orders).
- **Monthly Trend:** Revenue peaked in **January 2024 ($14,548.32)** and **March 2024 ($12,849.24)**, moderating through July before a slight uptick in **August 2024 ($7,278.11)**.

---

## Dashboard & Visual Previews

### Power BI Dashboard (`powerbi/gadood.pbix`)
![Power BI Dashboard Preview](powerbi/Gadood-dashboard.png)

### Python Analytics Outputs (`outputs/`)
| Monthly Revenue & Orders | Category Performance |
| :---: | :---: |
| ![Monthly Revenue Trend](outputs/01_monthly_revenue_trend.png) | ![Category Performance](outputs/02_category_performance.png) |

| Region & Payment Breakdown | Top 10 Products |
| :---: | :---: |
| ![Region and Payment](outputs/03_region_and_payment.png) | ![Top 10 Products](outputs/04_top_products.png) |

---

## Quick Start (Ready to Run)

### 1. Clone & Install Dependencies
```bash
git clone https://github.com/theakashsp/Online-sales-analysis.git
cd Online-sales-analysis
pip install -r requirements.txt
```

### 2. Run the Python & DuckDB Analysis Pipeline
Validates the dataset, runs SQL aggregations, prints the KPI summary, and regenerates all charts and JSON/CSV reports in `outputs/`:
```bash
python src/analyze_sales.py
```

### 3. Launch the Interactive Web Dashboard
Starts the Flask + DuckDB API and Chart.js dashboard:
```bash
python app.py
```
Then open **http://127.0.0.1:5000** in your browser to filter KPIs and charts by Region, Product Category, and Payment Method.

### 4. Open in Power BI Desktop (Optional)
Open [`powerbi/gadood.pbix`](powerbi/gadood.pbix) in **Power BI Desktop** to inspect the data model, DAX measures, and visual layout.

---

## License
Distributed under the [MIT License](LICENSE).
