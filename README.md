# Automated ELT Sales Data Pipeline

A robust, local ELT (Extract, Load, Transform) data pipeline written in Python and SQL using **DuckDB**. This pipeline processes daily sales records from multiple transactional sources, handles common data anomalies (missing values, inconsistent formats, duplicates, invalid records), cleans and aggregates the data, and generates executive-ready analytical reports.

## 🚀 Architecture Overview

```mermaid
graph TD
    A[Data Generator] -->|Generates raw CSVs with anomalies| B[(data/raw/)]
    B -->|Extract & Load| C[extract_load.py]
    C -->|Loads raw tables| D[(sales_pipeline.db DuckDB)]
    D -->|Transform SQL| E[transform.py]
    E -->|Cleans & Merges| F[(fact_sales & analytic views)]
    F -->|Report Generation| G[report.py]
    G -->|Generates reports & charts| H[reports/]
    I[pipeline.py Orchestrator] -->|Runs| C
    I -->|Runs| E
    I -->|Runs| G
```

1. **Extract & Load (EL)**: Ingests raw CSV source data as staging tables into a local DuckDB file (`data/sales_pipeline.db`). All columns are initially loaded as strings (`VARCHAR`) following modern ELT practices to prevent load failures.
2. **Transform (T)**: Executes in-database SQL logic to standardize dates, resolve schema differences, remove duplicates, filter out corrupt records, handle missing values, and combine the data into a unified, clean table (`fact_sales`) and key analytical views.
3. **Reporting (R)**: Queries analytical views to produce KPI summaries, high-quality Matplotlib visualizations, a markdown summary report, and a beautifully designed HTML dashboard.

---

## 🛠️ Tech Stack

* **Database Engine**: [DuckDB](https://duckdb.org/) (high-performance analytical database ideal for local ELT workflows)
* **Scripting / Orchestration**: Python 3
* **Data Visualization**: Matplotlib
* **Reporting**: Jinja2 (HTML Templating), Pandas

---

## 📁 Project Structure

```text
├── data/
│   ├── raw/                  # Raw CSV files from multi-channel sources
│   └── sales_pipeline.db     # Local DuckDB database file
├── reports/                  # Generated analytical reports and assets
│   ├── channel_revenue.png   # Revenue by channel bar chart
│   ├── product_revenue.png   # Top 5 products horizontal bar chart
│   ├── daily_sales_trend.png # Daily revenue trend line chart
│   ├── sales_summary.md      # Executive summary in markdown
│   └── sales_dashboard.html  # Modern, responsive HTML sales dashboard
├── src/
│   ├── generator.py          # Generates mock data with deliberate quality issues
│   ├── extract_load.py       # Reads CSV files and loads them into database
│   ├── transform.py          # Cleans and transforms staging tables using SQL
│   ├── report.py             # Queries DB, renders charts, and outputs reports
│   └── pipeline.py           # Main orchestration entrypoint script
├── requirements.txt          # Python packages list
└── README.md                 # Project documentation
```

---

## ⚡ Quick Start

### 1. Set Up Environment

Install the required Python dependencies:

```bash
pip install -r requirements.txt
```

### 2. Generate Sample Raw Data (Optional)

If the pipeline detects that input files in `data/raw/` are missing, it will automatically generate them. If you wish to manually re-generate new raw records:

```bash
python3 src/generator.py
```

This generates three files with deliberate data quality issues:
* **Source A (Web Channel)**: Contains duplicate rows, missing customer IDs, dates in `YYYY-MM-DD`.
* **Source B (Retail Channel)**: Has different headers, dates in `DD/MM/YYYY`, negative quantities (returns), and missing unit prices.
* **Source C (Mobile App Channel)**: Uses a completely different schema (reports `amount` instead of price/quantity and `product_name` instead of ID), date timestamps, missing transaction IDs, and duplicates.

### 3. Run the End-to-End Pipeline

Execute the main orchestrator script:

```bash
python3 src/pipeline.py
```

You should see output similar to this:
```text
==================================================
      ELT SALES DATA PIPELINE ORCHESTRATOR        
==================================================

--- PHASE 1: EXTRACT & LOAD ---
Starting Extract & Load (EL) phase...
Loading data/raw/source_a_sales.csv into table raw_source_a...
Successfully loaded raw_source_a (126 rows).
...
Extract & Load phase finished in 0.05s

--- PHASE 2: TRANSFORM ---
Starting Transform (T) phase...
Creating dim_products dimension table...
Standardizing, cleaning, and consolidating staging tables into fact_sales...
Transformation complete! Consolidated 313 clean sales records.
Created views: v_monthly_sales, v_product_performance, v_channel_performance.
Transform phase finished in 0.03s

--- PHASE 3: REPORTING & ANALYTICS ---
Starting Reporting phase...
Generating report charts...
  Saved reports/channel_revenue.png
  Saved reports/product_revenue.png
  Saved reports/daily_sales_trend.png
Generating Markdown report...
  Saved reports/sales_summary.md
Generating HTML dashboard...
  Saved reports/sales_dashboard.html
Reporting phase completed successfully!
Reporting phase finished in 0.50s
==================================================
  ELT PIPELINE RUN SUCCESSFUL! (Total Time: 0.57s)
==================================================
```

---

## 🧼 Data Quality & Transformations Handled

Here is how the pipeline transforms raw data using DuckDB SQL:

| Inconsistency / Issue | Source Affected | Transformation Strategy |
| :--- | :--- | :--- |
| **Varying Schemas & Headers** | All Sources | Standardized using explicit SQL column alias mappings (e.g. mapping `SaleDate`, `timestamp`, and `date` to `sale_date`). |
| **Inconsistent Date Formats** | Web, Retail, Mobile | Parsed dynamically using custom SQL rules (e.g., standard casting for `YYYY-MM-DD`, `strptime(SaleDate, '%d/%m/%Y')` for `DD/MM/YYYY`, and timestamp casting for Mobile). |
| **Duplicate Transactions** | Web, Retail, Mobile | Deduplicated using window functions: `ROW_NUMBER() OVER(PARTITION BY transaction_id ORDER BY [date] DESC)` and selecting only the top row (`rn = 1`). |
| **Negative / Invalid Quantities** | Retail | Filtered out rows with `quantity <= 0` to preserve only active purchases. |
| **Missing Prices** | Retail | Imputed missing item prices by joining with a standardized product dimension table (`dim_products`) on `product_id`. |
| **Missing Quantities** | Mobile | Calculated quantities using total transactional `amount` divided by the standard product price (`ROUND(amount / standard_price)`), defaulting to 1 if unavailable. |
| **Missing Product IDs** | Mobile | Resolved product IDs by joining Mobile's text-based `product_name` to the `dim_products` lookup table. |
| **Missing Transaction IDs** | Mobile | Dropped rows where the transaction ID was null or empty to maintain data integrity. |
| **Missing Customer IDs** | Web, Retail | Substituted null/empty customer IDs with the string `'UNKNOWN'` so aggregates remain complete. |
