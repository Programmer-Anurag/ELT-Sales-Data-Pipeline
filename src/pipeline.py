import os
import sys
import time

# Add the src folder to Python path to ensure clean imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from extract_load import run_extract_load
from transform import run_transformations
from report import run_reporting

def main():
    print("==================================================")
    print("      ELT SALES DATA PIPELINE ORCHESTRATOR        ")
    print("==================================================")
    
    start_time = time.time()
    
    # 1. Check if raw data exists, generate if missing
    raw_files = [
        "data/raw/source_a_sales.csv",
        "data/raw/source_b_sales.csv",
        "data/raw/source_c_sales.csv"
    ]
    
    missing_data = any(not os.path.exists(f) for f in raw_files)
    if missing_data:
        print("Raw sales files not found. Triggering mock data generation...")
        try:
            from generator import generate_source_a, generate_source_b, generate_source_c
            generate_source_a()
            generate_source_b()
            generate_source_c()
            print("Mock data generation successfully completed.")
        except Exception as e:
            print(f"FAILED to generate mock data: {e}")
            sys.exit(1)
            
    # 2. Run Extract & Load
    try:
        print("\n--- PHASE 1: EXTRACT & LOAD ---")
        el_start = time.time()
        run_extract_load()
        print(f"Extract & Load phase finished in {time.time() - el_start:.2f}s")
    except Exception as e:
        print(f"CRITICAL ERROR in Extract & Load phase: {e}")
        sys.exit(1)
        
    # 3. Run Transform
    try:
        print("\n--- PHASE 2: TRANSFORM ---")
        t_start = time.time()
        run_transformations()
        print(f"Transform phase finished in {time.time() - t_start:.2f}s")
    except Exception as e:
        print(f"CRITICAL ERROR in Transform phase: {e}")
        sys.exit(1)
        
    # 4. Run Reporting
    try:
        print("\n--- PHASE 3: REPORTING & ANALYTICS ---")
        r_start = time.time()
        run_reporting()
        print(f"Reporting phase finished in {time.time() - r_start:.2f}s")
    except Exception as e:
        print(f"CRITICAL ERROR in Reporting phase: {e}")
        sys.exit(1)
        
    duration = time.time() - start_time
    print("==================================================")
    print(f"  ELT PIPELINE RUN SUCCESSFUL! (Total Time: {duration:.2f}s)")
    print("==================================================")
    print("Outputs generated:")
    print("  - SQLite/DuckDB DB: data/sales_pipeline.db")
    print("  - Executive Summary: reports/sales_summary.md")
    print("  - HTML Dashboard: reports/sales_dashboard.html")
    print("  - Visual Charts: reports/*.png")
    print("==================================================")

if __name__ == "__main__":
    main()
