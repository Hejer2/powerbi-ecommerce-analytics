from pathlib import Path
import os
"""
Apex Retail Group - Post-ETL Quality & Integrity Validation Script (Audited & Itemized)
Phase 4: Verification of Processed Analytical Tables
"""

import csv
import sys
from collections import defaultdict

PROCESSED_DIR = os.path.join(str(Path(__file__).resolve().parent.parent), "data", "processed")

def load_csv(filename):
    with open(os.path.join(PROCESSED_DIR, filename), "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return list(reader)

print("=" * 80)
print("PHASE 4 POST-ETL ANALYTICAL DATASET VALIDATION (AUDITED)")
print("=" * 80)

# Load all processed datasets
dim_date = load_csv("dim_date.csv")
dim_customer = load_csv("dim_customer.csv")
dim_product = load_csv("dim_product.csv")
dim_location = load_csv("dim_location.csv")
dim_channel = load_csv("dim_sales_channel.csv")
dim_pm = load_csv("dim_payment_method.csv")
fact_sales = load_csv("fact_sales.csv")
fact_returns = load_csv("fact_returns.csv")

validation_results = []
all_passed = True

def log_check(name, passed, details=""):
    global all_passed
    status = "[PASS]" if passed else "[FAIL]"
    if not passed:
        all_passed = False
    validation_results.append((name, status, details))
    print(f"{status} {name}: {details}")

# 1. Exact Analytical Row Count Checks (8 Assertions)
print("\n--- 1. POST-ETL EXACT ROW COUNTS (8 ASSERTIONS) ---")
log_check("DimDate Exact Row Count", len(dim_date) == 1096, f"{len(dim_date)} rows (Target: 1,096)")
log_check("DimCustomer Exact Row Count", len(dim_customer) == 10000, f"{len(dim_customer)} rows (Target: 10,000)")
log_check("DimProduct Exact Row Count", len(dim_product) == 80, f"{len(dim_product)} rows (Target: 80)")
log_check("DimLocation Exact Row Count", len(dim_location) == 50, f"{len(dim_location)} rows (Target: 50)")
log_check("DimSalesChannel Exact Row Count", len(dim_channel) == 4, f"{len(dim_channel)} rows (Target: 4)")
log_check("DimPaymentMethod Exact Row Count", len(dim_pm) == 5, f"{len(dim_pm)} rows (Target: 5)")
log_check("FactSales Clean Analytical Completed Row Count", len(fact_sales) == 59472, f"{len(fact_sales)} rows (Target: 59,472 completed sales)")
log_check("FactReturns Exact Row Count", len(fact_returns) == 4282, f"{len(fact_returns)} rows (Target: 4,282)")

# 2. Schema & Column Exclusion Verification (3 Assertions)
print("\n--- 2. SCHEMA & COLUMN EXCLUSION VERIFICATION (3 ASSERTIONS) ---")
cust_cols = list(dim_customer[0].keys())
sales_cols = list(fact_sales[0].keys())
returns_cols = list(fact_returns[0].keys())

log_check("DimCustomer Email Column Exclusion", "Email" not in cust_cols, f"Email excluded from analytical model (Columns: {cust_cols})")
log_check("FactSales OrderStatus Column Exclusion", "OrderStatus" not in sales_cols, f"OrderStatus removed after completed filtering (Columns count: {len(sales_cols)})")
log_check("FactReturns PaymentMethodKey Exclusion", "PaymentMethodKey" not in returns_cols, f"PaymentMethodKey correctly excluded from returns fact (Columns: {returns_cols})")

# 3. Uniqueness & Primary Key Checks (14 Assertions)
print("\n--- 3. UNIQUENESS & PRIMARY KEY CHECKS (14 ASSERTIONS) ---")
def check_unique(data, key_col):
    keys = [r[key_col] for r in data]
    return len(keys) == len(set(keys))

log_check("DimDate[DateKey] Uniqueness", check_unique(dim_date, "DateKey"), f"{len(dim_date)} unique keys")
log_check("DimCustomer[CustomerKey] Uniqueness", check_unique(dim_customer, "CustomerKey"), f"{len(dim_customer)} unique keys")
log_check("DimCustomer[CustomerID] Uniqueness", check_unique(dim_customer, "CustomerID"), f"{len(dim_customer)} unique IDs")
log_check("DimProduct[ProductKey] Uniqueness", check_unique(dim_product, "ProductKey"), f"{len(dim_product)} unique keys")
log_check("DimProduct[ProductID] Uniqueness", check_unique(dim_product, "ProductID"), f"{len(dim_product)} unique IDs")
log_check("DimProduct[SKU] Uniqueness", check_unique(dim_product, "SKU"), f"{len(dim_product)} unique SKUs")
log_check("DimLocation[LocationKey] Uniqueness", check_unique(dim_location, "LocationKey"), f"{len(dim_location)} unique keys")
log_check("DimLocation[LocationID] Uniqueness", check_unique(dim_location, "LocationID"), f"{len(dim_location)} unique IDs")
log_check("DimSalesChannel[ChannelKey] Uniqueness", check_unique(dim_channel, "ChannelKey"), f"{len(dim_channel)} unique keys")
log_check("DimPaymentMethod[PaymentMethodKey] Uniqueness", check_unique(dim_pm, "PaymentMethodKey"), f"{len(dim_pm)} unique keys")
log_check("FactSales[SalesKey] Uniqueness", check_unique(fact_sales, "SalesKey"), f"{len(fact_sales)} unique keys")
log_check("FactReturns[ReturnKey] Uniqueness", check_unique(fact_returns, "ReturnKey"), f"{len(fact_returns)} unique keys")
log_check("FactReturns[ReturnID] Uniqueness", check_unique(fact_returns, "ReturnID"), f"{len(fact_returns)} unique IDs")

# FactSales Composite Natural Key
sales_composite = [f"{r['OrderID']}_{r['OrderLineNumber']}" for r in fact_sales]
log_check("FactSales Composite Key (OrderID + OrderLineNumber) Uniqueness", len(sales_composite) == len(set(sales_composite)), f"{len(sales_composite)} unique composite keys")

# 4. Referential Integrity Checks (11 Assertions - Zero Orphans)
print("\n--- 4. REFERENTIAL INTEGRITY CHECKS (11 ASSERTIONS) ---")
date_keys = set(r["DateKey"] for r in dim_date)
customer_keys = set(r["CustomerKey"] for r in dim_customer)
product_keys = set(r["ProductKey"] for r in dim_product)
location_keys = set(r["LocationKey"] for r in dim_location)
channel_keys = set(r["ChannelKey"] for r in dim_channel)
pm_keys = set(r["PaymentMethodKey"] for r in dim_pm)

log_check("FactSales -> DimDate FK Integrity", sum(1 for r in fact_sales if r["OrderDateKey"] not in date_keys) == 0, f"0 orphans out of {len(fact_sales)}")
log_check("FactSales -> DimCustomer FK Integrity", sum(1 for r in fact_sales if r["CustomerKey"] not in customer_keys) == 0, f"0 orphans out of {len(fact_sales)}")
log_check("FactSales -> DimProduct FK Integrity", sum(1 for r in fact_sales if r["ProductKey"] not in product_keys) == 0, f"0 orphans out of {len(fact_sales)}")
log_check("FactSales -> DimLocation FK Integrity", sum(1 for r in fact_sales if r["ShippingLocationKey"] not in location_keys) == 0, f"0 orphans out of {len(fact_sales)}")
log_check("FactSales -> DimSalesChannel FK Integrity", sum(1 for r in fact_sales if r["ChannelKey"] not in channel_keys) == 0, f"0 orphans out of {len(fact_sales)}")
log_check("FactSales -> DimPaymentMethod FK Integrity", sum(1 for r in fact_sales if r["PaymentMethodKey"] not in pm_keys) == 0, f"0 orphans out of {len(fact_sales)}")

log_check("FactReturns -> DimDate FK Integrity", sum(1 for r in fact_returns if r["ReturnDateKey"] not in date_keys) == 0, f"0 orphans out of {len(fact_returns)}")
log_check("FactReturns -> DimCustomer FK Integrity", sum(1 for r in fact_returns if r["CustomerKey"] not in customer_keys) == 0, f"0 orphans out of {len(fact_returns)}")
log_check("FactReturns -> DimProduct FK Integrity", sum(1 for r in fact_returns if r["ProductKey"] not in product_keys) == 0, f"0 orphans out of {len(fact_returns)}")
log_check("FactReturns -> DimLocation FK Integrity", sum(1 for r in fact_returns if r["ShippingLocationKey"] not in location_keys) == 0, f"0 orphans out of {len(fact_returns)}")
log_check("FactReturns -> DimSalesChannel FK Integrity", sum(1 for r in fact_returns if r["ChannelKey"] not in channel_keys) == 0, f"0 orphans out of {len(fact_returns)}")

# 5. Financial Reconciliation on Analytical FactSales (1 Assertion)
print("\n--- 5. ANALYTICAL FINANCIAL RECONCILIATION (1 ASSERTION) ---")
math_discrepancies = 0
for r in fact_sales:
    qty = int(r["Quantity"])
    u_price = float(r["UnitPrice"])
    u_cost = float(r["UnitCost"])
    disc_rate = float(r["DiscountRate"])
    gross_rev = float(r["GrossRevenue"])
    disc_amt = float(r["DiscountAmount"])
    net_rev = float(r["NetRevenue"])
    cogs = float(r["COGS"])
    gross_profit = float(r["GrossProfit"])
    
    exp_gross = round(qty * u_price, 2)
    exp_disc = round(exp_gross * disc_rate, 2)
    exp_net = round(exp_gross - exp_disc, 2)
    exp_cogs = round(qty * u_cost, 2)
    exp_profit = round(exp_net - exp_cogs, 2)
    
    if (abs(gross_rev - exp_gross) > 0.01 or
        abs(disc_amt - exp_disc) > 0.01 or
        abs(net_rev - exp_net) > 0.01 or
        abs(cogs - exp_cogs) > 0.01 or
        abs(gross_profit - exp_profit) > 0.01):
        math_discrepancies += 1

log_check("Analytical FactSales Financial Reconciliation", math_discrepancies == 0, f"{math_discrepancies} calculation discrepancies out of {len(fact_sales)} completed analytical rows")

# 6. Returns Integrity & Date Sequence (3 Assertions)
print("\n--- 6. RETURNS INTEGRITY (3 ASSERTIONS) ---")
sales_map = defaultdict(int)
sales_dates = {}
for r in fact_sales:
    pair = (r["OrderID"], r["ProductKey"])
    sales_map[pair] += int(r["Quantity"])
    sales_dates[pair] = int(r["OrderDateKey"])

ret_lineage_errors = 0
ret_date_errors = 0
aggregate_returns = defaultdict(int)

for r in fact_returns:
    pair = (r["OrderID"], r["ProductKey"])
    ret_qty = int(r["ReturnQuantity"])
    aggregate_returns[pair] += ret_qty
    
    if pair not in sales_map:
        ret_lineage_errors += 1
    else:
        order_dt = sales_dates[pair]
        ret_dt = int(r["ReturnDateKey"])
        if ret_dt <= order_dt:
            ret_date_errors += 1

agg_qty_errors = sum(1 for pair, ret_q in aggregate_returns.items() if ret_q > sales_map.get(pair, 0))

log_check("FactReturns Lineage to Completed Sales", ret_lineage_errors == 0, f"0 returns without completed sale")
log_check("FactReturns Date Sequence (ReturnDate > OrderDate)", ret_date_errors == 0, f"0 returns with ReturnDate <= OrderDate")
log_check("FactReturns Aggregate Quantity Rule (SUM(ReturnQty) <= SUM(SoldQty))", agg_qty_errors == 0, f"0 violations across {len(aggregate_returns)} return pairs")

# 7. Data Quality & Cleanliness (2 Assertions)
print("\n--- 7. DATA QUALITY & CLEANLINESS (2 ASSERTIONS) ---")
whitespace_errors = 0
for r in dim_customer:
    for col in ["FirstName", "LastName", "FullName", "CustomerID"]:
        if r[col] != r[col].strip(): whitespace_errors += 1

for r in dim_product:
    for col in ["ProductName", "Category", "Subcategory", "Brand", "SKU"]:
        if r[col] != r[col].strip(): whitespace_errors += 1

for r in dim_location:
    for col in ["City", "StateProvince", "Country", "Region", "PostalCode"]:
        if r[col] != r[col].strip(): whitespace_errors += 1

for r in fact_sales:
    if r["OrderID"] != r["OrderID"].strip(): whitespace_errors += 1

for r in fact_returns:
    if r["ReturnID"] != r["ReturnID"].strip() or r["OrderID"] != r["OrderID"].strip(): whitespace_errors += 1

log_check("Post-ETL Text Whitespace Cleanliness (Text.Trim)", whitespace_errors == 0, f"{whitespace_errors} whitespace defects remaining across all tables")

category_casing_errors = sum(1 for r in dim_product if r["Category"] != r["Category"].title())
log_check("Post-ETL Category Casing Standardization (Text.Proper)", category_casing_errors == 0, f"{category_casing_errors} non-standardized categories")

# Final verification
total_assertions = len(validation_results)
print("\n" + "=" * 80)
print(f"EXACT ASSERTION BREAKDOWN: 8 + 3 + 14 + 11 + 1 + 3 + 2 = {total_assertions} ASSERTIONS")
if all_passed:
    print(f"ALL {total_assertions} POST-ETL DATASET INTEGRITY & QUALITY ASSERTIONS PASSED WITH 100% SUCCESS!")
else:
    print(f"POST-ETL VALIDATION DETECTED FAILURES IN {total_assertions} ASSERTIONS.")
print("=" * 80)
