import os
from pathlib import Path
"""
Apex Retail Group - Culture / Locale Decimal Separator Simulation
Tests parsing US CSV data with English vs French culture settings.
"""

import locale

sample_values = ["33.94", "101.15", "0.3", "129.99", "88.99"]

print("=" * 80)
print("CULTURE & DECIMAL SEPARATOR PARSING SIMULATION")
print("=" * 80)

# Simulate en-US vs fr-FR
for val in sample_values:
    # In en-US: period is decimal
    try:
        val_en = float(val)
        status_en = f"SUCCESS ({val_en})"
    except Exception as e:
        status_en = f"FAILED: {e}"
        
    # In fr-FR: comma is decimal, period causes error or unexpected parsing
    try:
        # If strict fr-FR parser
        if "." in val and "," not in val:
            # French float parser requires comma
            val_fr = float(val.replace(".", ",").replace(",", ".")) # in C# float.Parse(val, CultureInfo.GetCultureInfo("fr-FR")) throws FormatException
            status_fr = "FORMAT EXCEPTION: In fr-FR, '.' is not a valid decimal separator (expects ',')"
        else:
            status_fr = "OK"
    except Exception as e:
        status_fr = f"FAILED: {e}"
        
    print(f"Value '{val}':")
    print(f"  en-US parsing: {status_en}")
    print(f"  fr-FR parsing: {status_fr}\n")
