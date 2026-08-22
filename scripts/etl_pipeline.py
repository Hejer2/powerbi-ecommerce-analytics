from pathlib import Path
"""
Apex Retail Group - Power Query ETL Pipeline Simulator (Robust & Audited)
Phase 4: Data Transformation, Cleaning, and Analytical Dataset Generation
"""

import csv
import os
import datetime

RAW_DIR = os.path.join(str(Path(__file__).resolve().parent.parent), "data", "raw")
PROCESSED_DIR = os.path.join(str(Path(__file__).resolve().parent.parent), "data", "processed")

print("=" * 80)
print("PHASE 4: PYTHON ETL PIPELINE (SIMULATING POWER QUERY M ENGINE)")
print("=" * 80)

def load_csv(filename):
    with open(os.path.join(RAW_DIR, filename), "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return list(reader)

def save_csv(filename, records, fieldnames):
    with open(os.path.join(PROCESSED_DIR, filename), "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(records)

# ------------------------------------------------------------------------------
# 1. TRANSFORM DimDate
# ------------------------------------------------------------------------------
print("\n1. Transforming DimDate...")
raw_date = load_csv("raw_dim_date.csv")
transformed_date = []
for r in raw_date:
    transformed_date.append({
        "DateKey": int(r["DateKey"]),
        "FullDate": r["FullDate"].strip(),
        "Year": int(r["Year"]),
        "YearQuarter": r["YearQuarter"].strip(),
        "Quarter": int(r["Quarter"]),
        "MonthNumber": int(r["MonthNumber"]),
        "MonthName": r["MonthName"].strip(),
        "MonthYear": r["MonthYear"].strip(),
        "DayOfMonth": int(r["DayOfMonth"]),
        "DayOfWeekNumber": int(r["DayOfWeekNumber"]),
        "DayOfWeekName": r["DayOfWeekName"].strip(),
        "IsWeekend": (r["IsWeekend"].strip().lower() == "true")
    })

save_csv("dim_date.csv", transformed_date, list(transformed_date[0].keys()))
print(f"   -> DimDate: {len(raw_date)} RAW rows -> {len(transformed_date)} Clean Analytical rows.")

# ------------------------------------------------------------------------------
# 2. TRANSFORM DimCustomer
# ------------------------------------------------------------------------------
print("\n2. Transforming DimCustomer...")
raw_customer = load_csv("raw_dim_customer.csv")
transformed_customer = []
for r in raw_customer:
    cust_id = r["CustomerID"].strip()
    first_name = r["FirstName"].strip()
    last_name = r["LastName"].strip()
    full_name = f"{first_name} {last_name}"
    gender = r["Gender"].strip().capitalize()
    age = int(r["Age"])
    age_group = r["AgeGroup"].strip()
    cust_type = r["CustomerType"].strip().upper()
    
    reg_date_raw = r["RegistrationDate"].strip().replace("/", "-")
    reg_date = datetime.datetime.strptime(reg_date_raw, "%Y-%m-%d").strftime("%Y-%m-%d")
    
    transformed_customer.append({
        "CustomerKey": int(r["CustomerKey"]),
        "CustomerID": cust_id,
        "FirstName": first_name,
        "LastName": last_name,
        "FullName": full_name,
        "Gender": gender,
        "Age": age,
        "AgeGroup": age_group,
        "CustomerType": cust_type,
        "RegistrationDate": reg_date
    })

save_csv("dim_customer.csv", transformed_customer, list(transformed_customer[0].keys()))
print(f"   -> DimCustomer: {len(raw_customer)} RAW rows -> {len(transformed_customer)} Clean Analytical rows (Email removed).")

# ------------------------------------------------------------------------------
# 3. TRANSFORM DimProduct
# ------------------------------------------------------------------------------
print("\n3. Transforming DimProduct...")
raw_product = load_csv("raw_dim_product.csv")
transformed_product = []
for r in raw_product:
    prod_id = r["ProductID"].strip()
    sku = r["SKU"].strip()
    prod_name = r["ProductName"].strip()
    category = r["Category"].strip().title() # Text.Proper standardization
    subcategory = r["Subcategory"].strip()
    brand = r["Brand"].strip()
    unit_cost = round(float(r["UnitCost"]), 2)
    std_price = round(float(r["StandardUnitPrice"]), 2)
    tier = r["PriceTier"].strip()
    
    transformed_product.append({
        "ProductKey": int(r["ProductKey"]),
        "ProductID": prod_id,
        "SKU": sku,
        "ProductName": prod_name,
        "Category": category,
        "Subcategory": subcategory,
        "Brand": brand,
        "UnitCost": unit_cost,
        "StandardUnitPrice": std_price,
        "PriceTier": tier
    })

save_csv("dim_product.csv", transformed_product, list(transformed_product[0].keys()))
print(f"   -> DimProduct: {len(raw_product)} RAW rows -> {len(transformed_product)} Clean Analytical rows.")

# ------------------------------------------------------------------------------
# 4. TRANSFORM DimLocation
# ------------------------------------------------------------------------------
print("\n4. Transforming DimLocation...")
raw_location = load_csv("raw_dim_location.csv")
transformed_location = []
for r in raw_location:
    transformed_location.append({
        "LocationKey": int(r["LocationKey"]),
        "LocationID": r["LocationID"].strip(),
        "City": r["City"].strip(),
        "StateProvince": r["StateProvince"].strip(),
        "Country": r["Country"].strip(),
        "Region": r["Region"].strip(),
        "PostalCode": r["PostalCode"].strip()
    })

save_csv("dim_location.csv", transformed_location, list(transformed_location[0].keys()))
print(f"   -> DimLocation: {len(raw_location)} RAW rows -> {len(transformed_location)} Clean Analytical rows.")

# ------------------------------------------------------------------------------
# 5. TRANSFORM DimSalesChannel & DimPaymentMethod
# ------------------------------------------------------------------------------
print("\n5. Transforming DimSalesChannel & DimPaymentMethod...")
raw_channel = load_csv("raw_dim_sales_channel.csv")
transformed_channel = []
for r in raw_channel:
    transformed_channel.append({
        "ChannelKey": int(r["ChannelKey"]),
        "ChannelID": r["ChannelID"].strip(),
        "ChannelName": r["ChannelName"].strip(),
        "ChannelType": r["ChannelType"].strip()
    })
save_csv("dim_sales_channel.csv", transformed_channel, list(transformed_channel[0].keys()))

raw_pm = load_csv("raw_dim_payment_method.csv")
transformed_pm = []
for r in raw_pm:
    transformed_pm.append({
        "PaymentMethodKey": int(r["PaymentMethodKey"]),
        "PaymentMethodID": r["PaymentMethodID"].strip(),
        "PaymentMethodName": r["PaymentMethodName"].strip(),
        "PaymentCategory": r["PaymentCategory"].strip()
    })
save_csv("dim_payment_method.csv", transformed_pm, list(transformed_pm[0].keys()))
print(f"   -> DimSalesChannel: {len(transformed_channel)} rows | DimPaymentMethod: {len(transformed_pm)} rows.")

# ------------------------------------------------------------------------------
# 6. TRANSFORM FactSales (Robust Trim + Normalize OrderStatus before Filtering)
# ------------------------------------------------------------------------------
print("\n6. Transforming FactSales (Applying Robust Normalization & Completed Filtering)...")
raw_sales = load_csv("raw_fact_sales.csv")
transformed_sales = []
filtered_out_count = 0

for r in raw_sales:
    # Robust normalization: Trim and capitalize OrderStatus before checking
    normalized_status = r["OrderStatus"].strip().title()
    if normalized_status != "Completed":
        filtered_out_count += 1
        continue
        
    transformed_sales.append({
        "SalesKey": int(r["SalesKey"]),
        "OrderID": r["OrderID"].strip(),
        "OrderLineNumber": int(r["OrderLineNumber"]),
        "OrderDateKey": int(r["OrderDateKey"]),
        "CustomerKey": int(r["CustomerKey"]),
        "ProductKey": int(r["ProductKey"]),
        "ShippingLocationKey": int(r["ShippingLocationKey"]),
        "ChannelKey": int(r["ChannelKey"]),
        "PaymentMethodKey": int(r["PaymentMethodKey"]),
        "Quantity": int(r["Quantity"]),
        "UnitPrice": round(float(r["UnitPrice"]), 2),
        "UnitCost": round(float(r["UnitCost"]), 2),
        "DiscountRate": round(float(r["DiscountRate"]), 4),
        "GrossRevenue": round(float(r["GrossRevenue"]), 2),
        "DiscountAmount": round(float(r["DiscountAmount"]), 2),
        "NetRevenue": round(float(r["NetRevenue"]), 2),
        "COGS": round(float(r["COGS"]), 2),
        "GrossProfit": round(float(r["GrossProfit"]), 2)
    })

save_csv("fact_sales.csv", transformed_sales, list(transformed_sales[0].keys()))
print(f"   -> FactSales: {len(raw_sales)} RAW rows -> Filtered out {filtered_out_count} non-completed rows -> {len(transformed_sales)} Clean Analytical rows.")

# ------------------------------------------------------------------------------
# 7. TRANSFORM FactReturns
# ------------------------------------------------------------------------------
print("\n7. Transforming FactReturns...")
raw_returns = load_csv("raw_fact_returns.csv")
transformed_returns = []
for r in raw_returns:
    transformed_returns.append({
        "ReturnKey": int(r["ReturnKey"]),
        "ReturnID": r["ReturnID"].strip(),
        "OrderID": r["OrderID"].strip(),
        "ReturnDateKey": int(r["ReturnDateKey"]),
        "CustomerKey": int(r["CustomerKey"]),
        "ProductKey": int(r["ProductKey"]),
        "ShippingLocationKey": int(r["ShippingLocationKey"]),
        "ChannelKey": int(r["ChannelKey"]),
        "ReturnQuantity": int(r["ReturnQuantity"]),
        "RefundAmount": round(float(r["RefundAmount"]), 2),
        "ReturnReason": r["ReturnReason"].strip()
    })

save_csv("fact_returns.csv", transformed_returns, list(transformed_returns[0].keys()))
print(f"   -> FactReturns: {len(raw_returns)} RAW rows -> {len(transformed_returns)} Clean Analytical rows.")

print("\n" + "=" * 80)
print("PHASE 4 PYTHON ETL SIMULATION COMPLETED SUCCESSFULLY!")
print("=" * 80)
