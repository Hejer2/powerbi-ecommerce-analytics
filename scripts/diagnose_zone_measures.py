from pathlib import Path
"""
Apex Retail Group - Comprehensive Diagnostic of Zone/Location Measures and Visuals
Inspects model.bim, report.json, DimLocation fields, relationships, and DAX measure behavior.
"""

import json
import os
import csv
from collections import defaultdict

PROJECT_DIR = os.path.join(str(Path(__file__).resolve().parent.parent), "powerbi_project")
BIM_PATH = os.path.join(PROJECT_DIR, "E-Commerce Analytics.Dataset", "model.bim")
REPORT_JSON_PATH = os.path.join(PROJECT_DIR, "E-Commerce Analytics.Report", "report.json")
RAW_DIR = os.path.join(str(Path(__file__).resolve().parent.parent), "data", "raw")
PROCESSED_DIR = os.path.join(str(Path(__file__).resolve().parent.parent), "data", "processed")

print("=" * 80)
print("DIAGNOSTIC REPORT: ZONE & LOCATION MEASURES, RELATIONSHIPS & VISUALS")
print("=" * 80)

# 1. Inspect model.bim
with open(BIM_PATH, "r", encoding="utf-8") as f:
    bim_data = json.load(f)

model = bim_data["model"]
tables = {t["name"]: t for t in model["tables"]}
relationships = model.get("relationships", [])

# 2. DimLocation Columns
dim_location = tables.get("DimLocation", {})
dim_loc_cols = [c["name"] for c in dim_location.get("columns", [])]
print(f"\n1. DimLocation Columns in model.bim ({len(dim_loc_cols)}):")
for col in dim_location.get("columns", []):
    print(f"   • {col['name']} ({col.get('dataType')}, isKey: {col.get('isKey', False)}, dataCategory: {col.get('dataCategory')})")

# 3. Relationships involving DimLocation
print(f"\n2. Relationships involving DimLocation in model.bim:")
loc_rels = [r for r in relationships if r.get("toTable") == "DimLocation" or r.get("fromTable") == "DimLocation"]
for r in loc_rels:
    print(f"   • {r.get('name')}: {r.get('fromTable')}[{r.get('fromColumn')}] -> {r.get('toTable')}[{r.get('toColumn')}] (Behavior: {r.get('crossFilteringBehavior')})")

# Check FactSales and FactReturns foreign key columns
fact_sales_cols = [c["name"] for c in tables.get("FactSales", {}).get("columns", [])]
fact_returns_cols = [c["name"] for c in tables.get("FactReturns", {}).get("columns", [])]
dim_cust_cols = [c["name"] for c in tables.get("DimCustomer", {}).get("columns", [])]

print(f"\n3. Foreign Key Column Verification in Fact Tables:")
print(f"   -> FactSales has ShippingLocationKey: {'ShippingLocationKey' in fact_sales_cols}")
print(f"   -> FactReturns has ShippingLocationKey: {'ShippingLocationKey' in fact_returns_cols}")
print(f"   -> DimCustomer has LocationKey/ShippingLocationKey: {'LocationKey' in dim_cust_cols or 'ShippingLocationKey' in dim_cust_cols} (Correctly removed in Phase 2 star schema)")

# 4. Check all 32 DAX Measures in _Measures
measures_table = tables.get("_Measures", {})
measures = measures_table.get("measures", [])
print(f"\n4. Inventory of all {len(measures)} DAX Measures in _Measures Table:")
for m in measures:
    print(f"   • [{m['name']}] ({m.get('displayFolder')}): {m['expression']}")

# 5. Inspect report.json visuals using DimLocation
print("\n" + "=" * 80)
print("5. REPORT.JSON VISUALS USING DIMLOCATION / ZONE / LOCATION")
print("=" * 80)

with open(REPORT_JSON_PATH, "r", encoding="utf-8") as f:
    report_data = json.load(f)

sections = report_data.get("sections", [])
loc_visuals = []

for s_idx, section in enumerate(sections):
    sec_name = section.get("displayName", f"Section_{s_idx}")
    visuals = section.get("visualContainers", [])
    
    for v_idx, vc in enumerate(visuals):
        config_str = vc.get("config", "{}")
        try:
            config = json.loads(config_str)
        except Exception:
            config = {}
            
        sv = config.get("singleVisual", {})
        v_name = config.get("name", f"Visual_{v_idx}")
        v_type = sv.get("visualType", "unknown")
        projections = sv.get("projections", {})
        proto_query = sv.get("prototypeQuery", {})
        
        # Check if DimLocation or Location or Country is referenced
        proj_str = json.dumps(projections)
        proto_str = json.dumps(proto_query)
        
        if "DimLocation" in proj_str or "DimLocation" in proto_str or "Location" in v_name or "Country" in v_name:
            loc_visuals.append({
                "page": sec_name,
                "visual_name": v_name,
                "visual_type": v_type,
                "projections": projections,
                "prototypeQuery": proto_query
            })

print(f"Found {len(loc_visuals)} visuals referencing DimLocation / Location across {len(sections)} pages:\n")
for lv in loc_visuals:
    print(f" • Page: '{lv['page']}' | Visual Name: '{lv['visual_name']}' | Type: '{lv['visual_type']}'")
    print(f"   Projections: {lv['projections']}")
    
    # Extract Category / Values / From / Select
    proto = lv["prototypeQuery"]
    from_entities = [f.get("Entity") for f in proto.get("From", [])]
    selects = proto.get("Select", [])
    print(f"   From Entities: {from_entities}")
    print(f"   Select Properties:")
    for sel in selects:
        if "Column" in sel:
            col_info = sel["Column"]
            src = col_info.get("Expression", {}).get("SourceRef", {}).get("Source")
            prop = col_info.get("Property")
            print(f"     - Column: Source '{src}' -> Property '{prop}' (Name: '{sel.get('Name')}')")
        elif "Measure" in sel:
            meas_info = sel["Measure"]
            src = meas_info.get("Expression", {}).get("SourceRef", {}).get("Source")
            prop = meas_info.get("Property")
            print(f"     - Measure: Source '{src}' -> Property '{prop}' (Name: '{sel.get('Name')}')")
    print()

# 6. Deep Filter Propagation & DAX Analysis
print("=" * 80)
print("6. DEEP DATA & FILTER CONTEXT SIMULATION FOR LOCATION VISUALS")
print("=" * 80)

# Load CSV data to test actual calculations
with open(os.path.join(RAW_DIR, "raw_dim_location.csv"), "r", encoding="utf-8") as f:
    raw_locs = list(csv.DictReader(f))

with open(os.path.join(RAW_DIR, "raw_fact_sales.csv"), "r", encoding="utf-8") as f:
    raw_sales = [r for r in csv.DictReader(f) if r.get("OrderStatus", "").strip().title() == "Completed"]

with open(os.path.join(RAW_DIR, "raw_fact_returns.csv"), "r", encoding="utf-8") as f:
    raw_returns = list(csv.DictReader(f))

with open(os.path.join(RAW_DIR, "raw_dim_customer.csv"), "r", encoding="utf-8") as f:
    raw_customers = list(csv.DictReader(f))

# Check LocationKey matching between DimLocation and FactSales
dim_loc_keys = set(r["LocationKey"].strip() for r in raw_locs)
sales_loc_keys = set(r["ShippingLocationKey"].strip() for r in raw_sales)
returns_loc_keys = set(r["ShippingLocationKey"].strip() for r in raw_returns)

print(f"Total Unique LocationKey in DimLocation: {len(dim_loc_keys)}")
print(f"Total Unique ShippingLocationKey in FactSales: {len(sales_loc_keys)}")
print(f"FactSales FKs matching DimLocation PKs: {len(sales_loc_keys.intersection(dim_loc_keys))} / {len(sales_loc_keys)}")
print(f"FactReturns FKs matching DimLocation PKs: {len(returns_loc_keys.intersection(dim_loc_keys))} / {len(returns_loc_keys)}")

# Test Visual 1: p1_chart_loc_sales (Revenue by Country)
# DimLocation[Country] -> FactSales[NetRevenue]
country_rev = defaultdict(float)
loc_to_country = {r["LocationKey"].strip(): r["Country"].strip() for r in raw_locs}

for s in raw_sales:
    loc_id = s["ShippingLocationKey"].strip()
    country = loc_to_country.get(loc_id, "Unknown")
    country_rev[country] += float(s["NetRevenue"])

print("\n--- Visual 1: p1_chart_loc_sales (Revenue by Country) Simulation ---")
for c, rev in sorted(country_rev.items(), key=lambda x: x[1], reverse=True):
    print(f"   Country '{c}': Net Revenue = ${rev:,.2f}")

# Test Visual 2: p3_chart_loc_cust in Page 3 (Customer Analysis)
# Visual uses: Category = DimLocation[Country], Measure = [Active Customers]
# Active Customers DAX: DISTINCTCOUNT(FactSales[CustomerKey])
# How does DimLocation filter Active Customers?
# DimLocation -> FactSales (via ShippingLocationKey) -> FactSales has CustomerKey!
# When DimLocation[Country] is placed on Category axis, FactSales is filtered to that Country,
# and DISTINCTCOUNT(FactSales[CustomerKey]) calculates customers who ordered shipping to that Country!
country_cust_via_sales = defaultdict(set)
for s in raw_sales:
    loc_id = s["ShippingLocationKey"].strip()
    country = loc_to_country.get(loc_id, "Unknown")
    country_cust_via_sales[country].add(s["CustomerKey"].strip())

print("\n--- Visual 2: p3_chart_loc_cust (Customers by Country via FactSales) Simulation ---")
for c, cust_set in sorted(country_cust_via_sales.items(), key=lambda x: len(x), reverse=True):
    print(f"   Country '{c}': Active Customers (Unique Customers shipping to {c}) = {len(cust_set):,}")

print("\n" + "=" * 80)
print("DIAGNOSTIC SCRIPT EXECUTION COMPLETED")
print("=" * 80)
