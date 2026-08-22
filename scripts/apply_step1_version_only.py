from pathlib import Path
"""
Apex Retail Group - Step 1: Modify ONLY defaultPowerBIDataSourceVersion in model.bim
"""

import json
import os

BIM_PATH = os.path.join(str(Path(__file__).resolve().parent.parent), "powerbi_project", "E-Commerce Analytics.Dataset", "model.bim")

with open(BIM_PATH, "r", encoding="utf-8") as f:
    bim_data = json.load(f)

# Add ONLY defaultPowerBIDataSourceVersion to model
bim_data["model"]["defaultPowerBIDataSourceVersion"] = "powerBI_V3"

with open(BIM_PATH, "w", encoding="utf-8") as f:
    json.dump(bim_data, f, indent=2)

print(f"Successfully modified ONLY model.defaultPowerBIDataSourceVersion = 'powerBI_V3' in {BIM_PATH}")
