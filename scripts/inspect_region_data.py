from pathlib import Path
"""
Apex Retail Group - Region Field & Value Inspection Script
Analyzes distinct values of DimLocation[Region], mapping to Country, Location counts,
FactSales rows, Net Revenue, and Active Customers.
"""

import os
import csv
from collections import defaultdict

RAW_DIR = os.path.join(str(Path(__file__).resolve().parent.parent), "data", "raw")

with open(os.path.join(RAW_DIR, "raw_dim_location.csv"), "r", encoding="utf-8") as f:
    locs = list(csv.DictReader(f))

with open(os.path.join(RAW_DIR, "raw_fact_sales.csv"), "r", encoding="utf-8") as f:
    sales = [r for r in csv.DictReader(f) if r.get("OrderStatus", "").strip().title() == "Completed"]

# Location mapping
loc_map = {}
for l in locs:
    lid = l["LocationKey"].strip()
    loc_map[lid] = {
        "City": l["City"].strip(),
        "StateProvince": l["StateProvince"].strip(),
        "Country": l["Country"].strip(),
        "Region": l["Region"].strip()
    }

# 1. Distinct Region values & location counts & mapping to Country
region_locs = defaultdict(list)
region_countries = defaultdict(set)
region_cities = defaultdict(list)

for lid, linfo in loc_map.items():
    r = linfo["Region"]
    c = linfo["Country"]
    region_locs[r].append(lid)
    region_countries[r].add(c)
    region_cities[r].append(f"{linfo['City']} ({c})")

# 2. Sales rows, Net Revenue, Active Customers by Region
region_sales_rows = defaultdict(int)
region_net_rev = defaultdict(float)
region_customers = defaultdict(set)

for s in sales:
    lid = s["ShippingLocationKey"].strip()
    linfo = loc_map.get(lid, {"Region": "Unknown", "Country": "Unknown"})
    r = linfo["Region"]
    
    region_sales_rows[r] += 1
    region_net_rev[r] += float(s["NetRevenue"])
    region_customers[r].add(s["CustomerKey"].strip())

print("=" * 80)
print("DIMLOCATION[REGION] COMPREHENSIVE DATA ANALYSIS")
print("=" * 80)

print(f"\nTotal Distinct Regions: {len(region_locs)}")
print(f"Distinct Region Names: {sorted(list(region_locs.keys()))}\n")

print(f"{'Region':<20} | {'Countries':<25} | {'Locations':<10} | {'Sales Rows':<12} | {'Net Revenue':<16} | {'Active Cust':<12}")
print("-" * 105)

total_locs = 0
total_sales = 0
total_rev = 0.0
all_custs = set()

for r in sorted(region_locs.keys()):
    loc_count = len(region_locs[r])
    c_str = ", ".join(sorted(list(region_countries[r])))
    s_rows = region_sales_rows[r]
    n_rev = region_net_rev[r]
    cust_count = len(region_customers[r])
    
    total_locs += loc_count
    total_sales += s_rows
    total_rev += n_rev
    all_custs.update(region_customers[r])
    
    print(f"{r:<20} | {c_str:<25} | {loc_count:<10} | {s_rows:<12} | ${n_rev:<15,.2f} | {cust_count:<12,}")

print("-" * 105)
print(f"{'TOTAL':<20} | {'6 Countries':<25} | {total_locs:<10} | {total_sales:<12} | ${total_rev:<15,.2f} | {len(all_custs):<12,}")

# Breakdown of each Region with its Cities
print("\n" + "=" * 80)
print("DETAILED BREAKDOWN: REGION -> COUNTRY -> CITIES")
print("=" * 80)
for r in sorted(region_locs.keys()):
    print(f"\nRegion: '{r}' ({len(region_locs[r])} locations, Countries: {', '.join(sorted(region_countries[r]))}):")
    for city in sorted(region_cities[r]):
        print(f"   • {city}")
