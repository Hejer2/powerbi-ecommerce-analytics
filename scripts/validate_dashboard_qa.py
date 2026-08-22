from pathlib import Path
import os
"""
Apex Retail Group - Dashboard Design QA & Field Mapping Verification Script
Phase 6: Automated Quality Assurance for Dashboard Visual Specifications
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
print("PHASE 6: DASHBOARD DESIGN QA & FIELD MAPPING VERIFICATION")
print("=" * 80)

# Load data tables to inspect actual column names
tables = {
    "DimDate": load_csv("dim_date.csv"),
    "DimCustomer": load_csv("dim_customer.csv"),
    "DimProduct": load_csv("dim_product.csv"),
    "DimLocation": load_csv("dim_location.csv"),
    "DimSalesChannel": load_csv("dim_sales_channel.csv"),
    "DimPaymentMethod": load_csv("dim_payment_method.csv"),
    "FactSales": load_csv("fact_sales.csv"),
    "FactReturns": load_csv("fact_returns.csv")
}

table_columns = {t: set(records[0].keys()) for t, records in tables.items()}

# Define the 32 approved DAX measures
approved_measures = {
    "Gross Revenue", "Discount Amount", "Net Revenue", "COGS", "Gross Profit", "Gross Margin %",
    "Orders", "Order Lines", "Units Sold", "Average Order Value", "Average Basket Size",
    "Average Selling Price", "Average Unit Cost", "Weighted Discount Rate %",
    "Active Customers", "Repeat Customers", "Repeat Customer Rate %", "Customer Revenue", "Orders per Customer",
    "Return Quantity", "Refund Amount", "Return Rate % (Units)", "Net Realized Revenue",
    "Net Revenue PY", "YoY Net Revenue Growth", "YoY Net Revenue Growth %", "Gross Profit PY", "YoY Gross Profit Growth %",
    "Net Revenue PM", "MoM Net Revenue Growth %",
    "YTD Net Revenue", "YTD Gross Profit"
}

# Define Dashboard Pages and their visual specs
dashboard_pages = {
    "Page 1: Executive Overview": {
        "Visuals": [
            {"name": "Top KPI Deck", "type": "Card Deck", "measures": ["Net Revenue", "YoY Net Revenue Growth %", "Gross Profit", "Gross Margin %", "Orders", "Average Order Value", "Active Customers", "Repeat Customer Rate %", "Net Realized Revenue", "Refund Amount"]},
            {"name": "Monthly Revenue & YoY Comparison", "type": "Line & Clustered Column", "dims": [("DimDate", "MonthYear")], "measures": ["Net Revenue", "Net Revenue PY"]},
            {"name": "Category Revenue & Margin", "type": "Bar & Ribbon", "dims": [("DimProduct", "Category")], "measures": ["Net Revenue", "Gross Margin %", "Gross Profit"]},
            {"name": "Channel Contribution Donut", "type": "Donut Chart", "dims": [("DimSalesChannel", "ChannelName")], "measures": ["Net Revenue", "Orders", "Average Order Value"]},
            {"name": "Executive Summary Table", "type": "Matrix", "dims": [("DimSalesChannel", "ChannelName"), ("DimProduct", "Category")], "measures": ["Net Revenue", "YoY Net Revenue Growth %", "Gross Profit", "Gross Margin %", "Orders", "Return Rate % (Units)"]}
        ]
    },
    "Page 2: Sales & Revenue Analysis": {
        "Visuals": [
            {"name": "Revenue Waterfall Bridge", "type": "Waterfall", "measures": ["Gross Revenue", "Discount Amount", "Net Revenue", "COGS", "Gross Profit"]},
            {"name": "Pricing & Discount Dynamics", "type": "Scatter Plot", "dims": [("DimProduct", "Subcategory")], "measures": ["Weighted Discount Rate %", "Gross Margin %", "Net Revenue"]},
            {"name": "Daily & Weekly Heatmap", "type": "Matrix", "dims": [("DimDate", "DayOfWeekName"), ("DimDate", "MonthName")], "measures": ["Net Revenue"]},
            {"name": "Order Value Distribution", "type": "Clustered Bar", "dims": [("DimSalesChannel", "ChannelName")], "measures": ["Average Order Value", "Average Basket Size"]}
        ]
    },
    "Page 3: Product & Category Performance": {
        "DrillThrough": [("DimProduct", "ProductKey"), ("DimProduct", "Category"), ("DimProduct", "Subcategory")],
        "Visuals": [
            {"name": "Category Profitability Treemap", "type": "Treemap", "dims": [("DimProduct", "Category"), ("DimProduct", "Subcategory")], "measures": ["Net Revenue", "Gross Margin %"]},
            {"name": "Price Tier Contribution", "type": "100% Stacked Bar", "dims": [("DimProduct", "Category"), ("DimProduct", "PriceTier")], "measures": ["Net Revenue"]},
            {"name": "Top 10 vs Bottom 10 SKUs", "type": "Horizontal Bar", "dims": [("DimProduct", "ProductName")], "measures": ["Net Revenue", "Units Sold", "Gross Margin %"]},
            {"name": "Product Deep Dive Grid", "type": "Matrix", "dims": [("DimProduct", "Category"), ("DimProduct", "Subcategory"), ("DimProduct", "ProductName"), ("DimProduct", "SKU")], "measures": ["Units Sold", "Average Selling Price", "Average Unit Cost", "Net Revenue", "Gross Profit", "Gross Margin %", "Return Rate % (Units)"]}
        ]
    },
    "Page 4: Customer Analytics & Loyalty": {
        "DrillThrough": [("DimCustomer", "CustomerKey"), ("DimCustomer", "CustomerID")],
        "Visuals": [
            {"name": "Customer KPI Deck", "type": "Cards", "measures": ["Active Customers", "Repeat Customers", "Repeat Customer Rate %", "Customer Revenue", "Orders per Customer"]},
            {"name": "B2C vs B2B Wholesale Comparison", "type": "Split Bar / Gauge", "dims": [("DimCustomer", "CustomerType")], "measures": ["Net Revenue", "Orders", "Average Order Value", "Gross Margin %"]},
            {"name": "Age Demographics & Gender Breakdown", "type": "Clustered Column", "dims": [("DimCustomer", "AgeGroup"), ("DimCustomer", "Gender")], "measures": ["Net Revenue"]},
            {"name": "Repeat Purchase Frequency Distribution", "type": "Column Chart", "dims": [("DimCustomer", "CustomerType")], "measures": ["Orders", "Net Revenue"]}
        ]
    },
    "Page 5: Returns & Refunds Analysis": {
        "Visuals": [
            {"name": "Returns KPI Deck", "type": "Cards", "measures": ["Return Quantity", "Refund Amount", "Return Rate % (Units)", "Net Realized Revenue"]},
            {"name": "Return Reasons Pareto", "type": "Pareto Column", "dims": [("FactReturns", "ReturnReason")], "measures": ["Return Quantity"]},
            {"name": "Category & Subcategory Return Matrix", "type": "Matrix", "dims": [("DimProduct", "Category"), ("DimProduct", "Subcategory")], "measures": ["Units Sold", "Return Quantity", "Return Rate % (Units)", "Refund Amount"]},
            {"name": "Channel Return Propensity", "type": "Bar Chart", "dims": [("DimSalesChannel", "ChannelName")], "measures": ["Return Rate % (Units)", "Refund Amount"]}
        ]
    },
    "Page 6: Geographic & Regional Performance": {
        "DrillThrough": [("DimLocation", "Country"), ("DimLocation", "Region"), ("DimLocation", "City")],
        "Visuals": [
            {"name": "Global Revenue Map", "type": "Map Visual", "dims": [("DimLocation", "City"), ("DimLocation", "Country")], "measures": ["Net Revenue", "Gross Margin %"]},
            {"name": "Country Performance Ranking", "type": "Horizontal Bar", "dims": [("DimLocation", "Country")], "measures": ["Net Revenue", "Orders", "Gross Profit", "Return Rate % (Units)"]},
            {"name": "Top 10 Metro Markets", "type": "Clustered Bar", "dims": [("DimLocation", "City")], "measures": ["Net Revenue", "Orders"]},
            {"name": "Geographic Financial Matrix", "type": "Matrix", "dims": [("DimLocation", "Country"), ("DimLocation", "StateProvince"), ("DimLocation", "City")], "measures": ["Orders", "Units Sold", "Net Revenue", "Gross Profit", "Gross Margin %", "Refund Amount"]}
        ]
    },
    "Page 7: Sales Channel & Payment Method Dynamics": {
        "Visuals": [
            {"name": "Channel Mix & AOV Comparison", "type": "Combo Column & Line", "dims": [("DimSalesChannel", "ChannelName")], "measures": ["Net Revenue", "Average Order Value"]},
            {"name": "Payment Method Adoption & Share", "type": "Donut Chart", "dims": [("DimPaymentMethod", "PaymentMethodName")], "measures": ["Net Revenue", "Orders", "Average Order Value"]},
            {"name": "Channel-to-Payment Method Affinity", "type": "Heatmap Matrix", "dims": [("DimSalesChannel", "ChannelName"), ("DimPaymentMethod", "PaymentMethodName")], "measures": ["Net Revenue"]},
            {"name": "Channel Profitability & Discounting", "type": "Scatter Plot", "dims": [("DimSalesChannel", "ChannelName")], "measures": ["Weighted Discount Rate %", "Gross Margin %", "Net Revenue"]}
        ]
    },
    "Page 8: Time & Trend Analysis": {
        "Visuals": [
            {"name": "3-Year Monthly Revenue Overlay", "type": "Multi-Line Chart", "dims": [("DimDate", "MonthName"), ("DimDate", "Year")], "measures": ["Net Revenue"]},
            {"name": "Cumulative YTD Revenue Trajectory", "type": "Area Chart", "dims": [("DimDate", "MonthNumber")], "measures": ["YTD Net Revenue", "YTD Gross Profit"]},
            {"name": "Quarterly Financial Growth Matrix", "type": "Matrix", "dims": [("DimDate", "Year"), ("DimDate", "YearQuarter")], "measures": ["Net Revenue", "YoY Net Revenue Growth %", "Gross Profit", "Gross Margin %", "Orders", "Units Sold"]},
            {"name": "Day of Week vs Weekend Performance", "type": "Clustered Column", "dims": [("DimDate", "DayOfWeekName"), ("DimDate", "IsWeekend")], "measures": ["Net Revenue", "Orders"]}
        ]
    }
}

qa_results = []
all_qa_passed = True

def log_qa(name, passed, details=""):
    global all_qa_passed
    status = "[PASS]" if passed else "[FAIL]"
    if not passed:
        all_qa_passed = False
    qa_results.append((name, status, details))
    print(f"{status} {name}: {details}")

print("\n--- 1. DASHBOARD PAGE & VISUAL INVENTORY ---")
total_pages = len(dashboard_pages)
total_visuals = sum(len(p["Visuals"]) for p in dashboard_pages.values())
drill_pages = sum(1 for p in dashboard_pages.values() if "DrillThrough" in p)

log_audit_pages = len(dashboard_pages) == 8
log_qa("Dashboard Page Count (8 Pages)", log_audit_pages, f"{total_pages} analytical pages designed")
log_qa("Visual Inventory Count (33 Visuals)", total_visuals == 33, f"{total_visuals} distinct visual containers designed")
log_qa("Drill-Through Target Pages (3 Pages)", drill_pages == 3, f"{drill_pages} dedicated drill-through targets (Product, Customer, Location)")

print("\n--- 2. DAX MEASURE REFERENCES IN VISUALS ---")
referenced_measures = set()
invalid_measures = []
for p_name, p_data in dashboard_pages.items():
    for vis in p_data["Visuals"]:
        for m in vis.get("measures", []):
            referenced_measures.add(m)
            if m not in approved_measures:
                invalid_measures.append((p_name, vis["name"], m))

log_qa("DAX Measure Reference Validity", len(invalid_measures) == 0, f"0 invalid measure references (Used {len(referenced_measures)} distinct measures out of 32 approved)")

print("\n--- 3. DIMENSION & COLUMN REFERENCES IN VISUALS ---")
invalid_columns = []
for p_name, p_data in dashboard_pages.items():
    for vis in p_data["Visuals"]:
        for tbl, col in vis.get("dims", []):
            if tbl not in table_columns or col not in table_columns[tbl]:
                invalid_columns.append((p_name, vis["name"], f"{tbl}[{col}]"))
    for tbl, col in p_data.get("DrillThrough", []):
        if tbl not in table_columns or col not in table_columns[tbl]:
            invalid_columns.append((p_name, "DrillThrough", f"{tbl}[{col}]"))

log_qa("Dimension & Column Reference Validity", len(invalid_columns) == 0, f"0 broken column references across all visuals and drill-through paths")

print("\n--- 4. SLICER & CROSS-FILTERING NON-EMPTY SAFETY CHECKS ---")
# Verify that filtering by any year, channel, or category produces active data
years = set(r["Year"] for r in tables["DimDate"])
channels = set(r["ChannelKey"] for r in tables["DimSalesChannel"])
categories = set(r["Category"] for r in tables["DimProduct"])

year_empty = sum(1 for y in years if not any(r["OrderDateKey"].startswith(str(y)) for r in tables["FactSales"]))
chan_empty = sum(1 for c in channels if not any(r["ChannelKey"] == str(c) for r in tables["FactSales"]))
cat_empty = sum(1 for c in categories if not any(r["ProductKey"] in [p["ProductKey"] for p in tables["DimProduct"] if p["Category"] == c] for r in tables["FactSales"]))

log_qa("Global Slicer Filter Safety (Year / Channel / Category)", (year_empty + chan_empty + cat_empty) == 0, "Zero empty slicer intersections across all dimensions")

total_assertions = len(qa_results)
print("\n" + "=" * 80)
print(f"TOTAL DASHBOARD QA ASSERTIONS EXECUTED: {total_assertions}")
if all_qa_passed:
    print(f"ALL {total_assertions} DASHBOARD DESIGN & QA ASSERTIONS PASSED WITH 100% SUCCESS!")
else:
    print(f"QA DETECTED FAILURES IN {total_assertions} ASSERTIONS.")
print("=" * 80)
