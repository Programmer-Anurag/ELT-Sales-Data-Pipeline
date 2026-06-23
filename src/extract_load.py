import os
import duckdb

def run_extract_load(db_path="data/sales_pipeline.db"):
    print("Starting Extract & Load (EL) phase...")
    
    # Ensure data directory exists
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    
    # Connect to DuckDB database (creates file if not exists)
    con = duckdb.connect(db_path)
    
    try:
        # Define sources to load
        sources = {
            "raw_source_a": "data/raw/source_a_sales.csv",
            "raw_source_b": "data/raw/source_b_sales.csv",
            "raw_source_c": "data/raw/source_c_sales.csv"
        }
        
        for table_name, csv_path in sources.items():
            if not os.path.exists(csv_path):
                raise FileNotFoundError(f"Source file not found: {csv_path}")
            
            print(f"Loading {csv_path} into table {table_name}...")
            
            # Load raw data into staging tables, treating all columns as VARCHAR.
            # This follows ELT best practices: load data in its rawest form,
            # deferring type-casting and cleaning to the SQL transform step.
            con.execute(f"""
                CREATE OR REPLACE TABLE {table_name} AS 
                SELECT * FROM read_csv_auto('{csv_path}', all_varchar=True);
            """)
            
            # Print ingestion summary
            row_count = con.execute(f"SELECT COUNT(*) FROM {table_name}").fetchone()[0]
            print(f"Successfully loaded {table_name} ({row_count} rows).")
            
            # Sample check
            columns = [col[0] for col in con.execute(f"DESCRIBE {table_name}").fetchall()]
            print(f"  Columns: {', '.join(columns)}")
            
        print("Extract & Load phase completed successfully!\n")
        
    except Exception as e:
        print(f"Error during Extract & Load phase: {e}")
        raise e
    finally:
        con.close()

if __name__ == "__main__":
    run_extract_load()
