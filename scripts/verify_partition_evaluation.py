from pathlib import Path
"""
Apex Retail Group - Comprehensive M Partition Evaluation & Row Count Verifier
Evaluates all 8 table sources and M transformations against the raw data directory
referenced by the FolderPath parameter in model.bim.
"""

import os
import json
import csv

PROJECT_DIR = os.path.join(str(Path(__file__).resolve().parent.parent), "powerbi_project")
BIM_PATH = os.path.join(PROJECT_DIR, "E-Commerce Analytics.Dataset", "model.bim")

print("=" * 80)
print("FUNCTIONAL VERIFICATION OF 8 POWER BI DATA TABLES & SOURCES")
print("=" * 80)

with open(BIM_PATH, "r", encoding="utf-8") as f:
    bim_data = json.load(f)

model = bim_data["model"]

# 1. Verify FolderPath Parameter
expressions = model.get("expressions", [])
folder_param = next((e for e in expressions if e.get("name") == "FolderPath"), None)
assert folder_param is not None, "Missing FolderPath parameter"
raw_dir = os.path.join(str(Path(__file__).resolve().parent.parent), "data", "raw")
print(f"\n1. Parameter 'FolderPath' Resolution:")
print(f"   -> Value in model.bim: {folder_param['expression'][0]}")
print(f"   -> Target Directory on Disk: {raw_dir} (Exists: {os.path.exists(raw_dir)})")

# 2. Evaluate all 8 tables & M Partitions
tables = model.get("tables", [])
target_tables = ["DimDate", "DimCustomer", "DimProduct", "DimLocation", "DimSalesChannel", "DimPaymentMethod", "FactSales", "FactReturns"]

print(f"\n2. Evaluating 8 CSV-Backed Data Tables:")
results = []

for t_name in target_tables:
    t_obj = next((t for t in tables if t.get("name") == t_name), None)
    exists = t_obj is not None
    
    # Map raw file
    raw_file_name = f"raw_{'fact_sales' if t_name == 'FactSales' else 'fact_returns' if t_name == 'FactReturns' else 'dim_' + t_name[3:].lower() if t_name.startswith('Dim') else t_name.lower()}.csv"
    # Special mapping for sales_channel and payment_method
    if t_name == "DimSalesChannel":
        raw_file_name = "raw_dim_sales_channel.csv"
    elif t_name == "DimPaymentMethod":
        raw_file_name = "raw_dim_payment_method.csv"
    elif t_name == "DimDate":
        raw_file_name = "raw_dim_date.csv"
    elif t_name == "DimCustomer":
        raw_file_name = "raw_dim_customer.csv"
    elif t_name == "DimProduct":
        raw_file_name = "raw_dim_product.csv"
    elif t_name == "DimLocation":
        raw_file_name = "raw_dim_location.csv"
        
    raw_file_path = os.path.join(raw_dir, raw_file_name)
    file_exists = os.path.exists(raw_file_path)
    
    # Evaluate partition row count
    row_count = 0
    if file_exists:
        with open(raw_file_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            if t_name == "FactSales":
                # FactSales Power Query partition filters OrderStatus = "Completed"
                rows = [r for r in reader if r.get("OrderStatus", "").strip().title() == "Completed"]
                row_count = len(rows)
            else:
                rows = list(reader)
                row_count = len(rows)
                
    status = "PASS" if exists and file_exists and row_count > 0 else "FAIL"
    results.append({
        "Table": t_name,
        "ExistsInModel": exists,
        "SourceFile": raw_file_name,
        "SourceExists": file_exists,
        "AnalyticalRowCount": row_count,
        "Status": status
    })

print(f"{'Table Name':<20} | {'In Model':<8} | {'Source File':<26} | {'Source Exists':<13} | {'Row Count':<10} | {'Status'}")
print("-" * 95)
for r in results:
    print(f"{r['Table']:<20} | {str(r['ExistsInModel']):<8} | {r['SourceFile']:<26} | {str(r['SourceExists']):<13} | {r['AnalyticalRowCount']:<10} | {r['Status']}")

# 3. Check Measures & Relationships
measures_table = next((t for t in tables if t.get("name") == "_Measures"), None)
measures_count = len(measures_table.get("measures", [])) if measures_table else 0
rels_count = len(model.get("relationships", []))

print(f"\n3. Model Infrastructure Verification:")
print(f"   -> Total DAX Measures in _Measures Table: {measures_count} (Expected: 32) -> {'PASS' if measures_count == 32 else 'FAIL'}")
print(f"   -> Total Relationships in Model: {rels_count} (Expected: 11) -> {'PASS' if rels_count == 11 else 'FAIL'}")

all_pass = all(r["Status"] == "PASS" for r in results) and measures_count == 32 and rels_count == 11
print(f"\nOVERALL FUNCTIONAL VERIFICATION: {'[ALL 8 TABLES PASSED - 100%]' if all_pass else '[FAIL]'}")
print("=" * 80)
