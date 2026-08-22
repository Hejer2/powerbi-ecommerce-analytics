from pathlib import Path
"""
Apex Retail Group - Add ONLY PBI_QueryOrder annotation to model.bim
"""

import json
import os

BIM_PATH = os.path.join(str(Path(__file__).resolve().parent.parent), "powerbi_project", "E-Commerce Analytics.Dataset", "model.bim")

with open(BIM_PATH, "r", encoding="utf-8") as f:
    bim_data = json.load(f)

model = bim_data["model"]

# Verify PBI_QueryOrder does not already exist
existing_annotations = model.get("annotations", [])
has_query_order = any(a.get("name") == "PBI_QueryOrder" for a in existing_annotations)
print(f"PBI_QueryOrder already exists: {has_query_order}")

if not has_query_order:
    query_order_ann = {
        "name": "PBI_QueryOrder",
        "value": "[\"FolderPath\",\"DimDate\",\"DimCustomer\",\"DimProduct\",\"DimLocation\",\"DimSalesChannel\",\"DimPaymentMethod\",\"FactSales\",\"FactReturns\",\"_Measures\"]"
    }
    if "annotations" not in model:
        model["annotations"] = []
    model["annotations"].append(query_order_ann)

with open(BIM_PATH, "w", encoding="utf-8") as f:
    json.dump(bim_data, f, indent=2)

print(f"Successfully added ONLY PBI_QueryOrder annotation to {BIM_PATH}")
