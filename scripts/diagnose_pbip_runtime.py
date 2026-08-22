from pathlib import Path
"""
Apex Retail Group - Diagnostic Script for Power BI Desktop PBIP Runtime Errors
Investigates:
1. "A data model with version 3 of metadata is required." (ThrowIfNotV3Model, Model Version: PowerBI_V1)
2. "Non-null assertion failure: query" (ModelingQueryAdapter, SynchronizeLooselyWithQueriesAsync)
"""

import os
import json
import glob

PROJECT_DIR = os.path.join(str(Path(__file__).resolve().parent.parent), "powerbi_project")
PBIP_PATH = os.path.join(PROJECT_DIR, "E-Commerce Analytics.pbip")
REPORT_DIR = os.path.join(PROJECT_DIR, "E-Commerce Analytics.Report")
DATASET_DIR = os.path.join(PROJECT_DIR, "E-Commerce Analytics.Dataset")
PBIR_PATH = os.path.join(REPORT_DIR, "definition.pbir")
PBIDATASET_PATH = os.path.join(DATASET_DIR, "definition.pbidataset")
BIM_PATH = os.path.join(DATASET_DIR, "model.bim")

print("=" * 80)
print("DIAGNOSTIC AUDIT OF PBIP PROJECT RUNTIME STRUCTURE & METADATA")
print("=" * 80)

# 1. PBIP and Definition files
print("\n--- 1. PBIP & DEFINITION FILES ---")
if os.path.exists(PBIP_PATH):
    with open(PBIP_PATH, "r", encoding="utf-8") as f:
        print(f"E-Commerce Analytics.pbip content:\n{json.dumps(json.load(f), indent=2)}")

if os.path.exists(PBIR_PATH):
    with open(PBIR_PATH, "r", encoding="utf-8") as f:
        print(f"\ndefinition.pbir content:\n{json.dumps(json.load(f), indent=2)}")

if os.path.exists(PBIDATASET_PATH):
    with open(PBIDATASET_PATH, "r", encoding="utf-8") as f:
        print(f"\ndefinition.pbidataset content:\n{json.dumps(json.load(f), indent=2)}")

# Check for any other files in Dataset or Report folders
dataset_files = glob.glob(os.path.join(DATASET_DIR, "**", "*"), recursive=True)
report_files = glob.glob(os.path.join(REPORT_DIR, "**", "*"), recursive=True)
print(f"\nFiles in Dataset dir ({len(dataset_files)}): {[os.path.relpath(p, DATASET_DIR) for p in dataset_files]}")
print(f"Files in Report dir ({len(report_files)}): {[os.path.relpath(p, REPORT_DIR) for p in report_files]}")

# 2. Inspect model.bim
print("\n--- 2. MODEL.BIM STRUCTURAL AUDIT ---")
with open(BIM_PATH, "r", encoding="utf-8") as f:
    bim_data = json.load(f)

print(f"Top-level keys in model.bim: {list(bim_data.keys())}")
print(f"CompatibilityLevel: {bim_data.get('compatibilityLevel')}")

model = bim_data.get("model", {})
print(f"Model object keys: {list(model.keys())}")
print(f"defaultPowerBIDataSourceVersion: {model.get('defaultPowerBIDataSourceVersion')}")
print(f"defaultMode: {model.get('defaultMode')}")
print(f"culture: {model.get('culture')}")
print(f"Model annotations: {model.get('annotations')}")

# 3. Inspect Expressions
print("\n--- 3. MODEL.EXPRESSIONS AUDIT ---")
expressions = model.get("expressions", [])
print(f"Total expressions: {len(expressions)}")
for i, exp in enumerate(expressions):
    print(f" Expression [{i}]: Name = '{exp.get('name')}', Kind = '{exp.get('kind')}', Keys = {list(exp.keys())}")
    print(f"   Expression lines: {exp.get('expression')}")
    print(f"   Annotations: {exp.get('annotations')}")

# 4. Inspect Tables and Partitions
print("\n--- 4. TABLES & PARTITIONS AUDIT ---")
tables = model.get("tables", [])
print(f"Total tables in model: {len(tables)}")
for i, tbl in enumerate(tables):
    t_name = tbl.get("name")
    partitions = tbl.get("partitions", [])
    cols = tbl.get("columns", [])
    measures = tbl.get("measures", [])
    tbl_annotations = tbl.get("annotations", [])
    
    print(f"\n Table [{i}]: '{t_name}'")
    print(f"   Columns: {len(cols)}, Measures: {len(measures)}, Partitions: {len(partitions)}")
    print(f"   Annotations: {tbl_annotations}")
    
    for p_idx, part in enumerate(partitions):
        p_name = part.get("name")
        p_mode = part.get("mode")
        p_src = part.get("source", {})
        p_src_type = p_src.get("type")
        p_src_expr = p_src.get("expression", [])
        
        # Check first line of M expression
        first_line = p_src_expr[0] if isinstance(p_src_expr, list) and len(p_src_expr) > 0 else str(p_src_expr)[:60]
        print(f"   Partition [{p_idx}]: Name = '{p_name}', Mode = '{p_mode}', SourceType = '{p_src_type}'")
        print(f"     Source Expr (first line): {first_line}")

# 5. Check for null/missing query references and compare against PBIP V3 requirements
print("\n--- 5. QUERY / MODELING CONVERSIONS ANALYSIS ---")
print("Evaluating potential causes for 'Non-null assertion failure: query':")
# Check if any partition source expression is null or empty
for tbl in tables:
    for part in tbl.get("partitions", []):
        src = part.get("source")
        if not src:
            print(f" [CRITICAL] Table '{tbl.get('name')}' partition '{part.get('name')}' has NULL source!")
        elif not src.get("expression"):
            print(f" [CRITICAL] Table '{tbl.get('name')}' partition '{part.get('name')}' has EMPTY source expression!")

# Check PBI_QueryOrder
pbi_query_order = next((a for a in model.get("annotations", []) if a.get("name") == "PBI_QueryOrder"), None)
print(f"\nPBI_QueryOrder annotation in model: {pbi_query_order}")

# Check PBI_ProTooling
pbi_pro_tooling = next((a for a in model.get("annotations", []) if a.get("name") == "PBI_ProTooling"), None)
print(f"PBI_ProTooling annotation in model: {pbi_pro_tooling}")

print("\n" + "=" * 80)
print("DIAGNOSTIC SCRIPT COMPLETE")
print("=" * 80)
