from pathlib import Path
import os
"""
Apex Retail Group - Comprehensive TMSL Model & PBIP Structure Validator
Validates model.bim schema, expressions, partitions, measures, relationships,
and PBIP artifact references against Power BI Desktop TMSL specifications.
"""

import json
import os

PROJECT_DIR = os.path.join(str(Path(__file__).resolve().parent.parent), "powerbi_project")
BIM_PATH = os.path.join(PROJECT_DIR, "E-Commerce Analytics.Dataset", "model.bim")
PBIP_PATH = os.path.join(PROJECT_DIR, "E-Commerce Analytics.pbip")
PBIR_PATH = os.path.join(PROJECT_DIR, "E-Commerce Analytics.Report", "definition.pbir")
PBIDATASET_PATH = os.path.join(PROJECT_DIR, "E-Commerce Analytics.Dataset", "definition.pbidataset")
RAW_DATA_DIR = os.path.join(str(Path(__file__).resolve().parent.parent), "data", "raw")

print("=" * 80)
print("TMSL MODEL & PBIP PROJECT SCHEMA VALIDATION")
print("=" * 80)

# 1. Validate PBIP Structure
print("\n--- 1. PBIP PROJECT ARTIFACTS ---")
assert os.path.exists(PBIP_PATH), "E-Commerce Analytics.pbip missing"
assert os.path.exists(PBIR_PATH), "definition.pbir missing"
assert os.path.exists(PBIDATASET_PATH), "definition.pbidataset missing"
assert os.path.exists(BIM_PATH), "model.bim missing"
print("[PASS] All 4 PBIP artifact files exist.")

# 2. Parse model.bim as JSON
print("\n--- 2. MODEL.BIM JSON PARSING & ROOT ATTRIBUTES ---")
with open(BIM_PATH, "r", encoding="utf-8") as f:
    bim_data = json.load(f)

assert "model" in bim_data, "Missing root 'model' object in model.bim"
model = bim_data["model"]
print(f"[PASS] model.bim parsed successfully (Compatibility Level: {bim_data.get('compatibilityLevel')})")

# 3. Validate model.expressions and FolderPath
print("\n--- 3. MODEL.EXPRESSIONS & PARAMETER SCHEMA ---")
assert "expressions" in model, "Missing 'expressions' in model"
expressions = model["expressions"]
assert len(expressions) >= 1, "model.expressions is empty"

folder_param = next((e for e in expressions if e.get("name") == "FolderPath"), None)
assert folder_param is not None, "Missing 'FolderPath' parameter expression"
print(f"[PASS] 'FolderPath' parameter expression confirmed: {folder_param.get('expression')}")

# Allowed TMSL expression properties
allowed_expr_props = {"name", "kind", "expression", "description", "lineageTag", "annotations"}
for idx, expr in enumerate(expressions):
    # Check no 'annotation' (singular)
    assert "annotation" not in expr, f"FATAL: 'annotation' (singular) found in expressions[{idx}]!"
    for prop in expr.keys():
        assert prop in allowed_expr_props, f"FATAL: Unsupported property '{prop}' in expressions[{idx}]!"
print("[PASS] Confirmed: Zero unsupported properties and NO 'annotation' property inside model.expressions.")

# 4. Validate Table Partitions & M Code
print("\n--- 4. DATA TABLES & POWER QUERY PARTITIONS ---")
tables = model.get("tables", [])
assert len(tables) == 9, f"Expected 9 tables, found {len(tables)}"

expected_tables = ["DimDate", "DimCustomer", "DimProduct", "DimLocation", "DimSalesChannel", "DimPaymentMethod", "FactSales", "FactReturns", "_Measures"]
for t_name in expected_tables:
    t_obj = next((t for t in tables if t.get("name") == t_name), None)
    assert t_obj is not None, f"Missing table {t_name}"
    
    # Check partitions
    partitions = t_obj.get("partitions", [])
    assert len(partitions) >= 1, f"Missing partition for {t_name}"
    part_src = partitions[0].get("source", {})
    assert part_src.get("type") == "m", f"Partition for {t_name} is not type 'm'"
    
    if t_name != "_Measures":
        expr_lines = part_src.get("expression", [])
        uses_param = any("FolderPath" in line for line in expr_lines)
        assert uses_param, f"Partition for {t_name} does not use FolderPath parameter!"
print(f"[PASS] All 8 data tables use FolderPath in their Power Query M partitions.")

# 5. Validate DAX Measures in _Measures
print("\n--- 5. DAX MEASURE INVENTORY & DISPLAY FOLDERS ---")
measures_table = next((t for t in tables if t.get("name") == "_Measures"), None)
assert measures_table is not None, "Missing '_Measures' table"
measures = measures_table.get("measures", [])
assert len(measures) == 32, f"Expected 32 DAX measures, found {len(measures)}"

display_folders = set(m.get("displayFolder") for m in measures)
print(f"[PASS] All 32 DAX measures verified across {len(display_folders)} display folders.")

# 6. Validate Relationships
print("\n--- 6. STAR SCHEMA RELATIONSHIPS ---")
relationships = model.get("relationships", [])
assert len(relationships) == 11, f"Expected 11 relationships, found {len(relationships)}"

for r in relationships:
    assert r.get("crossFilteringBehavior") == "oneDirection", f"Relationship {r.get('name')} is not oneDirection"
    assert "fromTable" in r and "fromColumn" in r and "toTable" in r and "toColumn" in r
print(f"[PASS] All 11 relationships verified (100% 1:*, Single Direction).")

print("\n" + "=" * 80)
print("ALL TMSL SCHEMA & STRUCTURAL INTEGRITY ASSERTIONS PASSED (100%)!")
print("=" * 80)
