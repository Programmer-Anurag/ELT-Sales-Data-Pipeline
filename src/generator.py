import os
import csv
import random
from datetime import datetime, timedelta

# Create data directories
os.makedirs("data/raw", exist_ok=True)

# Product catalog details
PRODUCTS = {
    "P001": {"name": "Wireless Mouse", "price": 25.00},
    "P002": {"name": "Mechanical Keyboard", "price": 80.00},
    "P003": {"name": "USB-C Hub", "price": 35.00},
    "P004": {"name": "Noise Cancelling Headphones", "price": 150.00},
    "P005": {"name": "Ergonomic Office Chair", "price": 250.00}
}

# Date generation parameters
START_DATE = datetime(2026, 6, 1)

def generate_source_a(num_records=120):
    """
    Web Sales Channel
    Columns: transaction_id, date, product_id, quantity, price, customer_id
    Format: date is YYYY-MM-DD
    Anomalies: missing customer_id, exact duplicates
    """
    file_path = "data/raw/source_a_sales.csv"
    records = []
    
    for i in range(1, num_records + 1):
        tx_id = f"TXN-A-{1000 + i}"
        date_str = (START_DATE + timedelta(days=random.randint(0, 19))).strftime("%Y-%m-%d")
        prod_id = random.choice(list(PRODUCTS.keys()))
        qty = random.randint(1, 4)
        price = PRODUCTS[prod_id]["price"]
        
        # 10% chance of missing customer ID
        cust_id = f"CUST-{random.randint(100, 200)}" if random.random() > 0.1 else ""
        
        records.append([tx_id, date_str, prod_id, qty, price, cust_id])
    
    # Introduce exact duplicate rows (about 5% duplicates)
    for _ in range(int(num_records * 0.05)):
        dup = random.choice(records)
        records.append(dup.copy())
        
    random.shuffle(records)
    
    with open(file_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["transaction_id", "date", "product_id", "quantity", "price", "customer_id"])
        writer.writerows(records)
    
    print(f"Generated Source A with {len(records)} records at {file_path}")

def generate_source_b(num_records=100):
    """
    Retail Sales Channel
    Columns: TxnID, SaleDate, ProdID, Qty, UnitPrice, CustID
    Format: date is DD/MM/YYYY
    Anomalies: negative quantities, missing UnitPrice, duplicate transaction IDs
    """
    file_path = "data/raw/source_b_sales.csv"
    records = []
    
    for i in range(1, num_records + 1):
        tx_id = f"TXN-B-{2000 + i}"
        date_str = (START_DATE + timedelta(days=random.randint(0, 19))).strftime("%d/%m/%Y")
        prod_id = random.choice(list(PRODUCTS.keys()))
        
        # 5% chance of negative quantity (returns)
        qty = random.randint(1, 3)
        if random.random() < 0.05:
            qty = -qty
            
        # 8% chance of missing unit price
        price = PRODUCTS[prod_id]["price"] if random.random() > 0.08 else ""
        
        cust_id = f"CUST-{random.randint(201, 300)}"
        
        records.append([tx_id, date_str, prod_id, qty, price, cust_id])
        
    # Introduce duplicate records (about 8% duplicates)
    for _ in range(int(num_records * 0.08)):
        dup = random.choice(records)
        records.append(dup.copy())
        
    random.shuffle(records)
    
    with open(file_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["TxnID", "SaleDate", "ProdID", "Qty", "UnitPrice", "CustID"])
        writer.writerows(records)
        
    print(f"Generated Source B with {len(records)} records at {file_path}")

def generate_source_c(num_records=110):
    """
    Mobile App Sales Channel
    Columns: transaction_id, timestamp, product_name, amount, customer_email
    Format: date is YYYY-MM-DD HH:MM:SS
    Anomalies: missing transaction_id (corrupt logs), duplicate transaction IDs
    """
    file_path = "data/raw/source_c_sales.csv"
    records = []
    
    for i in range(1, num_records + 1):
        # 10% chance of missing transaction ID
        tx_id = f"TXN-C-{3000 + i}" if random.random() > 0.1 else ""
        
        delta_seconds = random.randint(0, 86400)
        dt = START_DATE + timedelta(days=random.randint(0, 19)) + timedelta(seconds=delta_seconds)
        timestamp_str = dt.strftime("%Y-%m-%d %H:%M:%S")
        
        prod_id = random.choice(list(PRODUCTS.keys()))
        prod_name = PRODUCTS[prod_id]["name"]
        
        qty = random.randint(1, 2)
        amount = PRODUCTS[prod_id]["price"] * qty
        
        cust_email = f"user_{random.randint(500, 600)}@example.com"
        
        records.append([tx_id, timestamp_str, prod_name, amount, cust_email])
        
    # Introduce duplicate rows (about 5% duplicates)
    for _ in range(int(num_records * 0.05)):
        dup = random.choice(records)
        records.append(dup.copy())
        
    random.shuffle(records)
    
    with open(file_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["transaction_id", "timestamp", "product_name", "amount", "customer_email"])
        writer.writerows(records)
        
    print(f"Generated Source C with {len(records)} records at {file_path}")

if __name__ == "__main__":
    print("Generating raw sales data...")
    generate_source_a()
    generate_source_b()
    generate_source_c()
    print("Data generation complete!")
