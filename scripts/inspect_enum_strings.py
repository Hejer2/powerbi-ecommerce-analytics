import os
from pathlib import Path
"""
Inspect enum values and exact representation for PowerBIDataSourceVersion
"""

import re

dll_path = r"C:\Program Files\Microsoft Power BI Desktop\bin\Microsoft.AnalysisServices.Server.Tabular.dll"
with open(dll_path, "rb") as f:
    data = f.read()

# Search for powerBI_V patterns in ascii / utf-16
ascii_matches = re.findall(b"powerBI_V[0-9]+|PowerBI_V[0-9]+", data)
print("ASCII Matches in Tabular DLL:", set(m.decode("utf-8") for m in ascii_matches))

dll_path2 = r"C:\Program Files\Microsoft Power BI Desktop\bin\Microsoft.PowerBI.Tabular.dll"
with open(dll_path2, "rb") as f:
    data2 = f.read()

ascii_matches2 = re.findall(b"powerBI_V[0-9]+|PowerBI_V[0-9]+", data2)
print("ASCII Matches in PowerBI.Tabular DLL:", set(m.decode("utf-8") for m in ascii_matches2))
