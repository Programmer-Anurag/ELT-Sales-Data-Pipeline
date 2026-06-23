import duckdb

def run_transformations(db_path="data/sales_pipeline.db"):
    print("Starting Transform (T) phase...")
    
    con = duckdb.connect(db_path)
    
    try:
        # Step 1: Create reference dimension table for products
        print("Creating dim_products dimension table...")
        con.execute("""
            CREATE OR REPLACE TABLE dim_products (
                product_id VARCHAR PRIMARY KEY,
                product_name VARCHAR UNIQUE,
                standard_price DOUBLE
            );
        """)
        
        # Populate product list
        con.execute("""
            INSERT INTO dim_products (product_id, product_name, standard_price) VALUES
            ('P001', 'Wireless Mouse', 25.00),
            ('P002', 'Mechanical Keyboard', 80.00),
            ('P003', 'USB-C Hub', 35.00),
            ('P004', 'Noise Cancelling Headphones', 150.00),
            ('P005', 'Ergonomic Office Chair', 250.00);
        """)
        
        # Step 2: Clean, standardize, de-duplicate, and consolidate data into fact_sales
        print("Standardizing, cleaning, and consolidating staging tables into fact_sales...")
        con.execute("""
            CREATE OR REPLACE TABLE fact_sales AS
            WITH cleaned_source_a AS (
                -- Source A (Web Sales)
                SELECT 
                    transaction_id,
                    CAST(date AS DATE) AS sale_date,
                    'Web' AS source,
                    product_id,
                    CAST(quantity AS INTEGER) AS quantity,
                    CAST(price AS DOUBLE) AS unit_price,
                    CAST(quantity AS INTEGER) * CAST(price AS DOUBLE) AS total_amount,
                    COALESCE(NULLIF(customer_id, ''), 'UNKNOWN') AS customer_id,
                    ROW_NUMBER() OVER(PARTITION BY transaction_id ORDER BY date DESC) as rn
                FROM raw_source_a
                WHERE transaction_id IS NOT NULL AND transaction_id != ''
            ),
            cleaned_source_b AS (
                -- Source B (Retail Sales)
                SELECT 
                    s.TxnID AS transaction_id,
                    strptime(s.SaleDate, '%d/%m/%Y')::DATE AS sale_date,
                    'Retail' AS source,
                    s.ProdID AS product_id,
                    CAST(s.Qty AS INTEGER) AS quantity,
                    COALESCE(TRY_CAST(NULLIF(s.UnitPrice, '') AS DOUBLE), p.standard_price) AS unit_price,
                    CAST(s.Qty AS INTEGER) * COALESCE(TRY_CAST(NULLIF(s.UnitPrice, '') AS DOUBLE), p.standard_price) AS total_amount,
                    COALESCE(NULLIF(s.CustID, ''), 'UNKNOWN') AS customer_id,
                    ROW_NUMBER() OVER(PARTITION BY s.TxnID ORDER BY s.SaleDate DESC) as rn
                FROM raw_source_b s
                LEFT JOIN dim_products p ON s.ProdID = p.product_id
                WHERE s.TxnID IS NOT NULL AND s.TxnID != ''
                  -- Filter out returns or invalid data (negative quantity)
                  AND CAST(s.Qty AS INTEGER) > 0
            ),
            cleaned_source_c AS (
                -- Source C (Mobile App Sales)
                SELECT 
                    s.transaction_id,
                    CAST(s.timestamp AS TIMESTAMP)::DATE AS sale_date,
                    'Mobile' AS source,
                    p.product_id,
                    -- Derive quantity from total amount / standard price
                    COALESCE(CAST(ROUND(CAST(s.amount AS DOUBLE) / p.standard_price) AS INTEGER), 1) AS quantity,
                    p.standard_price AS unit_price,
                    CAST(s.amount AS DOUBLE) AS total_amount,
                    COALESCE(NULLIF(s.customer_email, ''), 'UNKNOWN') AS customer_id,
                    ROW_NUMBER() OVER(PARTITION BY s.transaction_id ORDER BY s.timestamp DESC) as rn
                FROM raw_source_c s
                LEFT JOIN dim_products p ON s.product_name = p.product_name
                -- Drop rows with missing transaction IDs (corrupt logs)
                WHERE s.transaction_id IS NOT NULL AND s.transaction_id != ''
            )
            
            -- Combine all sources selecting only the deduplicated records (rn = 1)
            SELECT 
                transaction_id,
                sale_date,
                source,
                product_id,
                quantity,
                unit_price,
                total_amount,
                customer_id
            FROM cleaned_source_a WHERE rn = 1
            
            UNION ALL
            
            SELECT 
                transaction_id,
                sale_date,
                source,
                product_id,
                quantity,
                unit_price,
                total_amount,
                customer_id
            FROM cleaned_source_b WHERE rn = 1
            
            UNION ALL
            
            SELECT 
                transaction_id,
                sale_date,
                source,
                product_id,
                quantity,
                unit_price,
                total_amount,
                customer_id
            FROM cleaned_source_c WHERE rn = 1;
        """)
        
        # Step 3: Create aggregate views for reporting
        print("Creating analytics views...")
        
        # 1. Monthly sales summary
        con.execute("""
            CREATE OR REPLACE VIEW v_monthly_sales AS
            SELECT 
                date_trunc('month', sale_date)::DATE AS month,
                COUNT(DISTINCT transaction_id) AS total_transactions,
                SUM(quantity) AS total_quantity,
                ROUND(SUM(total_amount), 2) AS total_revenue
            FROM fact_sales
            GROUP BY 1
            ORDER BY 1;
        """)
        
        # 2. Product performance summary
        con.execute("""
            CREATE OR REPLACE VIEW v_product_performance AS
            SELECT 
                p.product_id,
                p.product_name,
                SUM(f.quantity) AS total_units_sold,
                ROUND(SUM(f.total_amount), 2) AS total_revenue
            FROM fact_sales f
            JOIN dim_products p ON f.product_id = p.product_id
            GROUP BY 1, 2
            ORDER BY total_revenue DESC;
        """)
        
        # 3. Channel performance summary
        con.execute("""
            CREATE OR REPLACE VIEW v_channel_performance AS
            SELECT 
                source AS channel,
                COUNT(DISTINCT transaction_id) AS total_transactions,
                SUM(quantity) AS total_units_sold,
                ROUND(SUM(total_amount), 2) AS total_revenue,
                ROUND(SUM(total_amount) / COUNT(DISTINCT transaction_id), 2) AS avg_order_value
            FROM fact_sales
            GROUP BY 1
            ORDER BY total_revenue DESC;
        """)

        # Report metrics
        sales_count = con.execute("SELECT COUNT(*) FROM fact_sales").fetchone()[0]
        revenue = con.execute("SELECT SUM(total_amount) FROM fact_sales").fetchone()[0]
        print(f"Transformation complete! Consolidated {sales_count} clean sales records.")
        print(f"Total processed revenue: ${revenue:,.2f}")
        print("Created views: v_monthly_sales, v_product_performance, v_channel_performance.\n")
        
    except Exception as e:
        print(f"Error during Transform phase: {e}")
        raise e
    finally:
        con.close()

if __name__ == "__main__":
    run_transformations()
