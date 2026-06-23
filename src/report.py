import os
import duckdb
import pandas as pd
import matplotlib.pyplot as plt
from jinja2 import Template

# Define output reports directory
REPORTS_DIR = "reports"
os.makedirs(REPORTS_DIR, exist_ok=True)

def generate_charts(con):
    print("Generating report charts...")
    
    # 1. Channel Performance Data & Chart
    df_channel = con.execute("SELECT * FROM v_channel_performance").df()
    
    plt.figure(figsize=(8, 5))
    # Modern color palette
    colors = ['#3b82f6', '#10b981', '#8b5cf6'] # Blue, Emerald, Violet
    bars = plt.bar(df_channel['channel'], df_channel['total_revenue'], color=colors[:len(df_channel)], width=0.6)
    
    # Customise chart styling
    plt.title('Revenue by Sales Channel', fontsize=14, fontweight='bold', pad=15, color='#1e293b')
    plt.ylabel('Revenue ($)', fontsize=11, color='#475569')
    plt.grid(axis='y', linestyle='--', alpha=0.5)
    plt.gca().set_axisbelow(True)
    
    # Add values on top of bars
    for bar in bars:
        height = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2., height + (height*0.01),
                 f"${height:,.2f}",
                 ha='center', va='bottom', fontsize=9, fontweight='bold', color='#334155')
                 
    plt.tight_layout()
    chart1_path = os.path.join(REPORTS_DIR, "channel_revenue.png")
    plt.savefig(chart1_path, dpi=150)
    plt.close()
    print(f"  Saved {chart1_path}")

    # 2. Product Performance Chart (Top Products)
    df_product = con.execute("SELECT * FROM v_product_performance LIMIT 5").df()
    
    plt.figure(figsize=(9, 5))
    df_product_sorted = df_product.sort_values(by='total_revenue', ascending=True)
    bars_h = plt.barh(df_product_sorted['product_name'], df_product_sorted['total_revenue'], color='#6366f1', height=0.5)
    
    plt.title('Top 5 Products by Revenue', fontsize=14, fontweight='bold', pad=15, color='#1e293b')
    plt.xlabel('Revenue ($)', fontsize=11, color='#475569')
    plt.grid(axis='x', linestyle='--', alpha=0.5)
    plt.gca().set_axisbelow(True)
    
    # Add values at the end of horizontal bars
    for bar in bars_h:
        width = bar.get_width()
        plt.text(width + (width*0.01), bar.get_y() + bar.get_height()/2.,
                 f"${width:,.2f}",
                 ha='left', va='center', fontsize=9, fontweight='bold', color='#334155')
                 
    plt.tight_layout()
    chart2_path = os.path.join(REPORTS_DIR, "product_revenue.png")
    plt.savefig(chart2_path, dpi=150)
    plt.close()
    print(f"  Saved {chart2_path}")

    # 3. Daily Sales Trend Chart
    df_daily = con.execute("""
        SELECT sale_date, SUM(total_amount) AS revenue
        FROM fact_sales
        GROUP BY 1
        ORDER BY 1
    """).df()
    
    plt.figure(figsize=(11, 4))
    plt.plot(df_daily['sale_date'], df_daily['revenue'], marker='o', linestyle='-', color='#06b6d4', linewidth=2)
    plt.fill_between(df_daily['sale_date'], df_daily['revenue'], color='#06b6d4', alpha=0.1)
    
    plt.title('Daily Revenue Trend (June 2026)', fontsize=14, fontweight='bold', pad=15, color='#1e293b')
    plt.xlabel('Date', fontsize=11, color='#475569')
    plt.ylabel('Revenue ($)', fontsize=11, color='#475569')
    plt.grid(True, linestyle='--', alpha=0.4)
    plt.xticks(rotation=45)
    plt.tight_layout()
    
    chart3_path = os.path.join(REPORTS_DIR, "daily_sales_trend.png")
    plt.savefig(chart3_path, dpi=150)
    plt.close()
    print(f"  Saved {chart3_path}")

def generate_markdown_report(con, kpis, channels, products):
    print("Generating Markdown report...")
    
    # Format tables
    channel_table = "| Channel | Total Transactions | Units Sold | Total Revenue | Avg Order Value |\n"
    channel_table += "|---|---|---|---|---|\n"
    for c in channels:
        channel_table += f"| {c['channel']} | {c['total_transactions']} | {c['total_units_sold']} | ${c['total_revenue']:,.2f} | ${c['avg_order_value']:,.2f} |\n"
        
    product_table = "| Product ID | Product Name | Units Sold | Total Revenue |\n"
    product_table += "|---|---|---|---|\n"
    for p in products:
        product_table += f"| {p['product_id']} | {p['product_name']} | {p['total_units_sold']} | ${p['total_revenue']:,.2f} |\n"

    md_content = f"""# Executive Sales Performance Report
**Generated On:** {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')}

## 📊 High-Level KPI Summary
- **Total Revenue:** ${kpis['total_revenue']:,.2f}
- **Total Transactions:** {kpis['total_transactions']:,}
- **Total Units Sold:** {kpis['total_quantity']:,}
- **Average Order Value:** ${kpis['avg_order_value']:,.2f}

---

## 📈 Channel Performance Breakdown
{channel_table}

---

## 🏆 Top Performing Products
{product_table}

---

## 📉 Visual Trend Analysis
Refer to visual reports in the same directory:
- [Channel Revenue Distribution Chart](channel_revenue.png)
- [Top Products Sales Chart](product_revenue.png)
- [Daily Revenue Trend Chart](daily_sales_trend.png)
"""

    md_path = os.path.join(REPORTS_DIR, "sales_summary.md")
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(md_content)
    print(f"  Saved {md_path}")

def generate_html_dashboard(con, kpis, channels, products):
    print("Generating HTML dashboard...")
    
    # Beautiful responsive HTML report template
    html_template = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ELT Sales Pipeline Dashboard</title>
    <!-- Google Fonts -->
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">
    
    <style>
        :root {
            --bg-color: #0b0f19;
            --card-bg: #151c2c;
            --text-main: #f8fafc;
            --text-muted: #94a3b8;
            --border-color: #1e293b;
            --accent-blue: #3b82f6;
            --accent-emerald: #10b981;
            --accent-violet: #8b5cf6;
            --accent-cyan: #06b6d4;
        }
        
        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
        }
        
        body {
            font-family: 'Inter', sans-serif;
            background-color: var(--bg-color);
            color: var(--text-main);
            line-height: 1.5;
            padding: 2rem;
        }
        
        .container {
            max-width: 1200px;
            margin: 0 auto;
        }
        
        header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 2.5rem;
            border-bottom: 1px solid var(--border-color);
            padding-bottom: 1.5rem;
        }
        
        h1 {
            font-size: 2.25rem;
            font-weight: 800;
            background: linear-gradient(135deg, var(--accent-blue), var(--accent-cyan));
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        
        .timestamp {
            font-size: 0.875rem;
            color: var(--text-muted);
        }
        
        /* KPI Grid */
        .kpi-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
            gap: 1.5rem;
            margin-bottom: 2.5rem;
        }
        
        .kpi-card {
            background-color: var(--card-bg);
            border: 1px solid var(--border-color);
            border-radius: 12px;
            padding: 1.5rem;
            position: relative;
            overflow: hidden;
            transition: transform 0.2s ease, border-color 0.2s ease;
        }
        
        .kpi-card:hover {
            transform: translateY(-2px);
            border-color: var(--accent-blue);
        }
        
        .kpi-card::after {
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            width: 4px;
            height: 100%;
        }
        
        .kpi-revenue::after { background-color: var(--accent-emerald); }
        .kpi-transactions::after { background-color: var(--accent-blue); }
        .kpi-units::after { background-color: var(--accent-violet); }
        .kpi-avg::after { background-color: var(--accent-cyan); }
        
        .kpi-label {
            font-size: 0.875rem;
            color: var(--text-muted);
            text-transform: uppercase;
            letter-spacing: 0.05em;
            margin-bottom: 0.5rem;
        }
        
        .kpi-value {
            font-size: 1.75rem;
            font-weight: 700;
        }
        
        /* Layout Grids */
        .dashboard-row {
            display: grid;
            grid-template-columns: 2fr 1fr;
            gap: 1.5rem;
            margin-bottom: 2.5rem;
        }
        
        @media (max-width: 900px) {
            .dashboard-row {
                grid-template-columns: 1fr;
            }
        }
        
        .card {
            background-color: var(--card-bg);
            border: 1px solid var(--border-color);
            border-radius: 12px;
            padding: 1.5rem;
        }
        
        .card-title {
            font-size: 1.25rem;
            font-weight: 700;
            margin-bottom: 1.25rem;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        
        /* Tables */
        table {
            width: 100%;
            border-collapse: collapse;
            text-align: left;
        }
        
        th {
            color: var(--text-muted);
            font-weight: 600;
            font-size: 0.875rem;
            padding: 0.75rem 1rem;
            border-bottom: 1px solid var(--border-color);
        }
        
        td {
            padding: 1rem;
            font-size: 0.9375rem;
            border-bottom: 1px solid var(--border-color);
        }
        
        tr:last-child td {
            border-bottom: none;
        }
        
        tr:hover td {
            background-color: rgba(255, 255, 255, 0.02);
        }
        
        .badge {
            display: inline-block;
            padding: 0.25rem 0.5rem;
            border-radius: 6px;
            font-size: 0.75rem;
            font-weight: 600;
        }
        
        .badge-web { background-color: rgba(59, 130, 246, 0.15); color: #60a5fa; }
        .badge-retail { background-color: rgba(16, 185, 129, 0.15); color: #34d399; }
        .badge-mobile { background-color: rgba(139, 92, 246, 0.15); color: #a78bfa; }
        
        /* Charts Grid */
        .charts-row {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 1.5rem;
            margin-bottom: 2.5rem;
        }
        
        @media (max-width: 900px) {
            .charts-row {
                grid-template-columns: 1fr;
            }
        }
        
        .chart-container {
            background-color: white;
            border-radius: 12px;
            padding: 1rem;
            display: flex;
            justify-content: center;
            align-items: center;
            overflow: hidden;
            box-shadow: 0 4px 6px -1px rgba(0,0,0,0.1);
        }
        
        .chart-container img {
            max-width: 100%;
            height: auto;
            border-radius: 8px;
        }
        
        .trend-card {
            grid-column: span 2;
        }
        @media (max-width: 900px) {
            .trend-card {
                grid-column: span 1;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <div>
                <h1>Sales Analytics Dashboard</h1>
                <p style="color: var(--text-muted)">Automated ELT Pipeline Insights</p>
            </div>
            <div class="timestamp">
                Last updated: <strong>{{ run_time }}</strong>
            </div>
        </header>
        
        <!-- KPIs -->
        <div class="kpi-grid">
            <div class="kpi-card kpi-revenue">
                <div class="kpi-label">Total Revenue</div>
                <div class="kpi-value">${{ "{:,.2f}".format(kpis.total_revenue) }}</div>
            </div>
            <div class="kpi-card kpi-transactions">
                <div class="kpi-label">Total Transactions</div>
                <div class="kpi-value">{{ "{:,}".format(kpis.total_transactions) }}</div>
            </div>
            <div class="kpi-card kpi-units">
                <div class="kpi-label">Total Units Sold</div>
                <div class="kpi-value">{{ "{:,}".format(kpis.total_quantity) }}</div>
            </div>
            <div class="kpi-card kpi-avg">
                <div class="kpi-label">Average Order Value</div>
                <div class="kpi-value">${{ "{:,.2f}".format(kpis.avg_order_value) }}</div>
            </div>
        </div>
        
        <!-- Channels & Top Products -->
        <div class="dashboard-row">
            <div class="card">
                <div class="card-title">Sales Channel Performance</div>
                <table>
                    <thead>
                        <tr>
                            <th>Channel</th>
                            <th>Transactions</th>
                            <th>Units Sold</th>
                            <th>Revenue</th>
                            <th>Avg Order Value</th>
                        </tr>
                    </thead>
                    <tbody>
                        {% for c in channels %}
                        <tr>
                            <td><span class="badge badge-{{ c.channel|lower }}">{{ c.channel }}</span></td>
                            <td>{{ "{:,}".format(c.total_transactions) }}</td>
                            <td>{{ "{:,}".format(c.total_units_sold) }}</td>
                            <td><strong>${{ "{:,.2f}".format(c.total_revenue) }}</strong></td>
                            <td>${{ "{:,.2f}".format(c.avg_order_value) }}</td>
                        </tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>
            
            <div class="card">
                <div class="card-title">Top Products</div>
                <table>
                    <thead>
                        <tr>
                            <th>Product</th>
                            <th>Units</th>
                            <th>Revenue</th>
                        </tr>
                    </thead>
                    <tbody>
                        {% for p in products %}
                        <tr>
                            <td><strong>{{ p.product_name }}</strong></td>
                            <td>{{ "{:,}".format(p.total_units_sold) }}</td>
                            <td>${{ "{:,.2f}".format(p.total_revenue) }}</td>
                        </tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>
        </div>
        
        <!-- Visualization Row -->
        <h2 style="margin-bottom: 1.5rem; font-weight: 700;">Charts & Visual Trend Reports</h2>
        <div class="charts-row">
            <div class="chart-container">
                <img src="channel_revenue.png" alt="Revenue by Channel">
            </div>
            <div class="chart-container">
                <img src="product_revenue.png" alt="Top Products by Revenue">
            </div>
            <div class="chart-container trend-card">
                <img src="daily_sales_trend.png" alt="Daily Sales Trend">
            </div>
        </div>
    </div>
</body>
</html>
    """
    
    html_rendered = Template(html_template).render(
        run_time=pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S'),
        kpis=kpis,
        channels=channels,
        products=products
    )
    
    html_path = os.path.join(REPORTS_DIR, "sales_dashboard.html")
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html_rendered)
    print(f"  Saved {html_path}")

def run_reporting(db_path="data/sales_pipeline.db"):
    print("Starting Reporting phase...")
    
    con = duckdb.connect(db_path)
    
    try:
        # Load visual charts
        generate_charts(con)
        
        # Load database records for summaries
        kpi_row = con.execute("""
            SELECT 
                CAST(COUNT(DISTINCT transaction_id) AS INTEGER) AS total_transactions,
                CAST(SUM(quantity) AS INTEGER) AS total_quantity,
                CAST(SUM(total_amount) AS DOUBLE) AS total_revenue,
                CAST(SUM(total_amount) / COUNT(DISTINCT transaction_id) AS DOUBLE) AS avg_order_value
            FROM fact_sales
        """).fetchone()
        
        kpis = {
            "total_transactions": kpi_row[0],
            "total_quantity": kpi_row[1],
            "total_revenue": kpi_row[2],
            "avg_order_value": kpi_row[3]
        }
        
        channels_df = con.execute("SELECT * FROM v_channel_performance").df()
        channels_list = channels_df.to_dict(orient='records')
        
        products_df = con.execute("SELECT * FROM v_product_performance LIMIT 5").df()
        products_list = products_df.to_dict(orient='records')
        
        # Create reports
        generate_markdown_report(con, kpis, channels_list, products_list)
        generate_html_dashboard(con, kpis, channels_list, products_list)
        
        print("Reporting phase completed successfully!\n")
        
    except Exception as e:
        print(f"Error during Reporting phase: {e}")
        raise e
    finally:
        con.close()

if __name__ == "__main__":
    run_reporting()
