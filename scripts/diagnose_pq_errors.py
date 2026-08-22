from pathlib import Path
"""
Apex Retail Group - Deep Power Query M Partition & CSV Source Diagnostic Script
"""

import json
import os
import csv
from collections import defaultdict

PROJECT_DIR = os.path.join(str(Path(__file__).resolve().parent.parent), "powerbi_project")
BIM_PATH = os.path.join(PROJECT_DIR, "E-Commerce Analytics.Dataset", "model.bim")
RAW_DIR = os.path.join(str(Path(__file__).resolve().parent.parent), "data", "raw")

with open(BIM_PATH, "r", encoding="utf-8") as f:
    bim_data = json.load(f)

tables = {t["name"]: t for t in bim_data["model"]["tables"]}

# Helper type checkers
def check_type_conversion(val, expected_type, col_name):
    if val is None or val == "":
        return True, None
    
    val_str = str(val).strip()
    try:
        if expected_type == "Int64.Type" or expected_type == "int64":
            int(val_str)
            return True, None
        elif expected_type == "Currency.Type" or expected_type == "type number" or expected_type == "double":
            float(val_str)
            return True, None
        elif expected_type == "Percentage.Type":
            float(val_str)
            return True, None
        elif expected_type == "type text" or expected_type == "string":
            return True, None
        return True, None
    except Exception as e:
        return False, f"Cannot convert '{val_str}' to {expected_type}: {str(e)}"

# 1. DimProduct M Evaluation
print("=" * 80)
print("1. EVALUATING DIMPRODUCT")
print("=" * 80)
with open(os.path.join(RAW_DIR, "raw_dim_product.csv"), "r", encoding="utf-8") as f:
    dp_reader = csv.DictReader(f)
    dp_rows = list(dp_reader)

print(f"DimProduct raw rows: {len(dp_rows)}")
# M Changed Type:
# {{"ProductKey", Int64.Type}, {"ProductID", type text}, {"SKU", type text}, {"ProductName", type text}, {"Category", type text}, {"Subcategory", type text}, {"Brand", type text}, {"UnitCost", Currency.Type}, {"StandardUnitPrice", Currency.Type}, {"PriceTier", type text}}
dp_schema = [
    ("ProductKey", "Int64.Type"),
    ("ProductID", "type text"),
    ("SKU", "type text"),
    ("ProductName", "type text"),
    ("Category", "type text"),
    ("Subcategory", "type text"),
    ("Brand", "type text"),
    ("UnitCost", "Currency.Type"),
    ("StandardUnitPrice", "Currency.Type"),
    ("PriceTier", "type text")
]

dp_errors = defaultdict(list)
for r_idx, r in enumerate(dp_rows):
    for col, expected in dp_schema:
        val = r.get(col)
        ok, err = check_type_conversion(val, expected, col)
        if not ok:
            dp_errors[col].append((r_idx + 1, val, err))

for col, expected in dp_schema:
    errs = dp_errors.get(col, [])
    print(f" Column '{col}' (Expected: {expected}): {len(errs)} errors")
    if errs:
        print(f"   Sample error values: {errs[:3]}")

# 2. FactSales M Evaluation
print("\n" + "=" * 80)
print("2. EVALUATING FACTSALES")
print("=" * 80)
with open(os.path.join(RAW_DIR, "raw_fact_sales.csv"), "r", encoding="utf-8") as f:
    fs_reader = csv.DictReader(f)
    fs_rows = list(fs_reader)

print(f"FactSales total raw rows: {len(fs_rows)}")

# Simulate M steps:
# 1. Trim OrderID
# 2. Normalize Status: Text.Proper(Text.Trim([OrderStatus]))
# 3. Filter Completed: [OrderStatus] = "Completed"
# 4. Remove OrderStatus
# 5. Changed Type
fs_completed = []
for r in fs_rows:
    status_norm = r.get("OrderStatus", "").strip().title()
    if status_norm == "Completed":
        fs_completed.append(r)

print(f"FactSales after 'Filtered Completed' step: {len(fs_completed)} rows")

fs_schema = [
    ("SalesKey", "Int64.Type"),
    ("OrderID", "type text"),
    ("OrderLineNumber", "Int64.Type"),
    ("OrderDateKey", "Int64.Type"),
    ("CustomerKey", "Int64.Type"),
    ("ProductKey", "Int64.Type"),
    ("ShippingLocationKey", "Int64.Type"),
    ("ChannelKey", "Int64.Type"),
    ("PaymentMethodKey", "Int64.Type"),
    ("Quantity", "Int64.Type"),
    ("UnitPrice", "Currency.Type"),
    ("UnitCost", "Currency.Type"),
    ("DiscountRate", "Percentage.Type"),
    ("GrossRevenue", "Currency.Type"),
    ("DiscountAmount", "Currency.Type"),
    ("NetRevenue", "Currency.Type"),
    ("COGS", "Currency.Type"),
    ("GrossProfit", "Currency.Type")
]

fs_errors = defaultdict(list)
for r_idx, r in enumerate(fs_completed):
    for col, expected in fs_schema:
        val = r.get(col)
        ok, err = check_type_conversion(val, expected, col)
        if not ok:
            fs_errors[col].append((r_idx + 1, val, err))

for col, expected in fs_schema:
    errs = fs_errors.get(col, [])
    print(f" Column '{col}' (Expected: {expected}): {len(errs)} errors")
    if errs:
        print(f"   Sample error values: {errs[:3]}")

# 3. FactReturns M Evaluation
print("\n" + "=" * 80)
print("3. EVALUATING FACTRETURNS")
print("=" * 80)
with open(os.path.join(RAW_DIR, "raw_fact_returns.csv"), "r", encoding="utf-8") as f:
    fr_reader = csv.DictReader(f)
    fr_rows = list(fr_reader)

print(f"FactReturns raw rows: {len(fr_rows)}")

fr_schema = [
    ("ReturnKey", "Int64.Type"),
    ("ReturnID", "type text"),
    ("OrderID", "type text"),
    ("ReturnDateKey", "Int64.Type"),
    ("CustomerKey", "Int64.Type"),
    ("ProductKey", "Int64.Type"),
    ("ShippingLocationKey", "Int64.Type"),
    ("ChannelKey", "Int64.Type"),
    ("ReturnQuantity", "Int64.Type"),
    ("RefundAmount", "Currency.Type"),
    ("ReturnReason", "type text")
]

fr_errors = defaultdict(list)
for r_idx, r in enumerate(fr_rows):
    for col, expected in fr_schema:
        val = r.get(col)
        ok, err = check_type_conversion(val, expected, col)
        if not ok:
            fr_errors[col].append((r_idx + 1, val, err))

for col, expected in fr_schema:
    errs = fr_errors.get(col, [])
    print(f" Column '{col}' (Expected: {expected}): {len(errs)} errors")
    if errs:
        print(f"   Sample error values: {errs[:3]}")

# 4. Check model.bim column names vs Power Query M final transformed column names
print("\n" + "=" * 80)
print("4. MODEL.BIM COLUMN NAMES VS POWER QUERY M OUTPUT COLUMNS")
print("=" * 80)

for t_name in ["DimProduct", "FactSales", "FactReturns"]:
    t = tables.get(t_name, {})
    bim_cols = [c["name"] for c in t.get("columns", [])]
    
    if t_name == "DimProduct":
        m_cols = [c[0] for c in dp_schema]
    elif t_name == "FactSales":
        m_cols = [c[0] for c in fs_schema]
    elif t_name == "FactReturns":
        m_cols = [c[0] for c in fr_schema]
        
    print(f"\nTable: {t_name}")
    print(f" model.bim columns ({len(bim_cols)}): {bim_cols}")
    print(f" M output columns  ({len(m_cols)}): {m_cols}")
    
    missing_in_m = [c for c in bim_cols if c not in m_cols]
    extra_in_m = [c for c in m_cols if c not in bim_cols]
    
    if missing_in_m:
        print(f"  [CRITICAL MISMATCH] Columns defined in model.bim but missing in M query output: {missing_in_m}")
    if extra_in_m:
        print(f"  [CRITICAL MISMATCH] Columns output by M query but missing in model.bim table definition: {extra_in_m}")
    if not missing_in_m and not extra_in_m:
        print("  [PERFECT MATCH] All columns in model.bim match M output 1-to-1.")

# 5. Inspect Csv.Document Columns parameter count
print("\n" + "=" * 80)
print("5. CSV.DOCUMENT COLUMNS PARAMETER IN M EXPRESSIONS VS ACTUAL CSV COLUMN COUNTS")
print("=" * 80)

# DimProduct: Columns=10. Actual CSV header count:
with open(os.path.join(RAW_DIR, "raw_dim_product.csv"), "r", encoding="utf-8") as f:
    dp_h = next(csv.reader(f))
print(f"DimProduct M declared Columns=10, Actual CSV columns: {len(dp_h)} ({dp_h})")

# FactSales: Columns=19. Actual CSV header count:
with open(os.path.join(RAW_DIR, "raw_fact_sales.csv"), "r", encoding="utf-8") as f:
    fs_h = next(csv.reader(f))
print(f"FactSales M declared Columns=19, Actual CSV columns: {len(fs_h)} ({fs_h})")

# FactReturns: Columns=11. Actual CSV header count:
with open(os.path.join(RAW_DIR, "raw_fact_returns.csv"), "r", encoding="utf-8") as f:
    fr_h = next(csv.reader(f))
print(f"FactReturns M declared Columns=11, Actual CSV columns: {len(fr_h)} ({fr_h})")
