from pathlib import Path
"""
Apex Retail Group - Apply Power Query en-US Culture Parameter in model.bim
Modifies ONLY the Table.TransformColumnTypes lines for DimProduct, FactSales, and FactReturns.
"""

import json
import os

PROJECT_DIR = os.path.join(str(Path(__file__).resolve().parent.parent), "powerbi_project")
BIM_PATH = os.path.join(PROJECT_DIR, "E-Commerce Analytics.Dataset", "model.bim")

with open(BIM_PATH, "r", encoding="utf-8") as f:
    bim_data = json.load(f)

tables = bim_data["model"]["tables"]

modified_count = 0

for t in tables:
    t_name = t.get("name")
    if t_name in ["DimProduct", "FactSales", "FactReturns"]:
        for p in t.get("partitions", []):
            expr_lines = p.get("source", {}).get("expression", [])
            new_lines = []
            for line in expr_lines:
                if "Table.TransformColumnTypes" in line and '"en-US"' not in line:
                    # Replace the closing parenthesis of Table.TransformColumnTypes with , "en-US")
                    # Line format: #"Changed Type" = Table.TransformColumnTypes(..., {...})
                    # We want: #"Changed Type" = Table.TransformColumnTypes(..., {...}, "en-US")
                    if line.rstrip().endswith("})"):
                        # Replace last '})' with '}, "en-US")'
                        idx = line.rfind("})")
                        line_fixed = line[:idx] + '}, "en-US")'
                        new_lines.append(line_fixed)
                        modified_count += 1
                        print(f"[{t_name}] Fixed M line:\n  Old: {line}\n  New: {line_fixed}\n")
                    else:
                        new_lines.append(line)
                else:
                    new_lines.append(line)
            p["source"]["expression"] = new_lines

with open(BIM_PATH, "w", encoding="utf-8") as f:
    json.dump(bim_data, f, indent=2)

print(f"SUCCESS: Applied 'en-US' culture parameter to {modified_count} partition expressions in {BIM_PATH}")
