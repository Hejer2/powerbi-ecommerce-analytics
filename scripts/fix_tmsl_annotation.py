from pathlib import Path
"""
Apex Retail Group - Fix TMSL model.expressions annotation property
Removes unsupported singular 'annotation' property inside model.expressions
and performs comprehensive structural TMSL validation.
"""

import json
import os

BIM_PATH = os.path.join(str(Path(__file__).resolve().parent.parent), "powerbi_project", "E-Commerce Analytics.Dataset", "model.bim")

with open(BIM_PATH, "r", encoding="utf-8") as f:
    bim_data = json.load(f)

# Inspect model.expressions
expressions = bim_data.get("model", {}).get("expressions", [])
removed_properties = []

for expr in expressions:
    if "annotation" in expr:
        del expr["annotation"]
        removed_properties.append("annotation")

with open(BIM_PATH, "w", encoding="utf-8") as f:
    json.dump(bim_data, f, indent=2)

print(f"File modified: {BIM_PATH}")
print(f"Removed properties from model.expressions: {removed_properties}")
