from pathlib import Path
"""
Apex Retail Group - PBIP Schema Comparison Script
Compares Current PBIP Project against Known-Good Microsoft PBIP V3 Specification
for Power BI Desktop 2.157.879.0.
"""

import json
import os

PROJECT_DIR = os.path.join(str(Path(__file__).resolve().parent.parent), "powerbi_project")
BIM_PATH = os.path.join(PROJECT_DIR, "E-Commerce Analytics.Dataset", "model.bim")
REPORT_DIR = os.path.join(PROJECT_DIR, "E-Commerce Analytics.Report")
REPORT_JSON_PATH = os.path.join(REPORT_DIR, "report.json")

print("=" * 80)
print("PBIP SCHEMA COMPARISON & STRUCTURAL DIFFERENCE CLASSIFICATION")
print("Power BI Desktop Version: 2.157.879.0 (August 2026)")
print("=" * 80)

with open(BIM_PATH, "r", encoding="utf-8") as f:
    current_bim = json.load(f)

model = current_bim.get("model", {})

differences = []

# 1. Check defaultPowerBIDataSourceVersion
curr_ds_ver = model.get("defaultPowerBIDataSourceVersion")
if curr_ds_ver != "powerBI_V3":
    differences.append({
        "Component": "model.defaultPowerBIDataSourceVersion",
        "CurrentValue": curr_ds_ver,
        "ExpectedValue": "powerBI_V3",
        "Classification": "REQUIRED",
        "Rationale": "ThrowIfNotV3Model in Microsoft.PowerBI.Modeling.Engine.dll explicitly checks if model is V3; if missing, reports Model Version: PowerBI_V1 and throws 'A data model with version 3 of metadata is required.'"
    })
else:
    differences.append({
        "Component": "model.defaultPowerBIDataSourceVersion",
        "CurrentValue": curr_ds_ver,
        "ExpectedValue": "powerBI_V3",
        "Classification": "SATISFIED",
        "Rationale": "Correctly declared as powerBI_V3"
    })

# 2. Check model.annotations (PBI_QueryOrder, PBI_ProTooling)
model_annotations = model.get("annotations", [])
pbi_query_order = next((a for a in model_annotations if a.get("name") == "PBI_QueryOrder"), None)
if not pbi_query_order:
    differences.append({
        "Component": "model.annotations[PBI_QueryOrder]",
        "CurrentValue": None,
        "ExpectedValue": "[\"FolderPath\",\"DimDate\",...]",
        "Classification": "REQUIRED",
        "Rationale": "ModelingQueryConversions.ToModelingQueries requires explicit query ordering array to map M queries to modeling queries during Report.SynchronizeLooselyWithQueriesAsync; missing ordering causes null query reference."
    })

pbi_pro_tooling = next((a for a in model_annotations if a.get("name") == "PBI_ProTooling"), None)
if not pbi_pro_tooling:
    differences.append({
        "Component": "model.annotations[PBI_ProTooling]",
        "CurrentValue": None,
        "ExpectedValue": "[\"DevMode\"]",
        "Classification": "REQUIRED",
        "Rationale": "Declares PBIP developer mode tooling compatibility in Power BI Desktop."
    })

# 3. Check Table annotations (PBI_NavigationStepName, PBI_ResultType)
tables = model.get("tables", [])
missing_tbl_annotations = []
for t in tables:
    t_ann = t.get("annotations", [])
    has_nav = any(a.get("name") == "PBI_NavigationStepName" for a in t_ann)
    has_res = any(a.get("name") == "PBI_ResultType" for a in t_ann)
    if not (has_nav and has_res):
        missing_tbl_annotations.append(t.get("name"))

if missing_tbl_annotations:
    differences.append({
        "Component": "table.annotations (PBI_NavigationStepName, PBI_ResultType)",
        "CurrentValue": f"Missing on {len(missing_tbl_annotations)} tables: {missing_tbl_annotations}",
        "ExpectedValue": "Navigation & Table annotations present",
        "Classification": "REQUIRED",
        "Rationale": "ModelingQueryAdapter uses navigation step annotation to resolve the query output table; without it, query conversion returns null."
    })

# 4. Check FolderPath expression annotations
expressions = model.get("expressions", [])
folder_expr = next((e for e in expressions if e.get("name") == "FolderPath"), None)
if folder_expr:
    f_ann = folder_expr.get("annotations", [])
    has_nav = any(a.get("name") == "PBI_NavigationStepName" for a in f_ann)
    has_res = any(a.get("name") == "PBI_ResultType" for a in f_ann)
    if not (has_nav and has_res):
        differences.append({
            "Component": "expression[FolderPath].annotations",
            "CurrentValue": "Missing annotations",
            "ExpectedValue": "Navigation & Text annotations present",
            "Classification": "REQUIRED",
            "Rationale": "Identifies FolderPath as a valid M text parameter in Power Query editor."
        })

# 5. Check report.json existence
if not os.path.exists(REPORT_JSON_PATH):
    differences.append({
        "Component": "E-Commerce Analytics.Report/report.json",
        "CurrentValue": "MISSING",
        "ExpectedValue": "Valid report.json definition file",
        "Classification": "REQUIRED",
        "Rationale": "When report.json is absent, Power BI Desktop attempts fallback synchronization via SynchronizeLooselyWithQueriesAsync which fails if query metadata is not fully populated."
    })

# 6. Check optional properties
differences.append({
    "Component": "StaticResources folder",
    "CurrentValue": "None",
    "ExpectedValue": "Optional",
    "Classification": "OPTIONAL",
    "Rationale": "Only needed if custom theme or embedded images are bundled in PBIP."
})

differences.append({
    "Component": "TMDL folder format (definition/)",
    "CurrentValue": "model.bim (Single file)",
    "ExpectedValue": "TMDL / model.bim",
    "Classification": "OPTIONAL",
    "Rationale": "Power BI Desktop 2.157 supports both single-file model.bim and multi-file TMDL formats for dataset definition."
})

print(f"\nTotal Differences / Verification Points Analyzed: {len(differences)}\n")

for i, diff in enumerate(differences, 1):
    print(f"[{i}] Component: {diff['Component']}")
    print(f"    Classification: [{diff['Classification']}]")
    print(f"    Current Value:  {diff['CurrentValue']}")
    print(f"    Expected Value: {diff['ExpectedValue']}")
    print(f"    Rationale:      {diff['Rationale']}\n")

print("=" * 80)
print("COMPARISON AUDIT COMPLETED")
print("=" * 80)
