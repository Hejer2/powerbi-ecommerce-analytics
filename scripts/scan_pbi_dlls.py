from pathlib import Path
"""
Search all binary DLL files in Power BI Desktop bin for target symbols
"""

import os
import glob

bin_dir = r"C:\Program Files\Microsoft Power BI Desktop\bin"
dll_files = glob.glob(os.path.join(bin_dir, "*.dll"))

targets = [
    b"ThrowIfNotV3Model",
    b"PowerBI_V1",
    b"PowerBI_V3",
    b"defaultPowerBIDataSourceVersion",
    b"ModelingQueryAdapter",
    b"SynchronizeLooselyWithQueriesAsync",
    b"PBI_QueryOrder",
    b"PBI_NavigationStepName",
    b"PBI_ResultType",
    b"DataModelVersion"
]

print(f"Scanning {len(dll_files)} DLLs in {bin_dir}...")

results = {t: [] for t in targets}

for dll in dll_files:
    try:
        with open(dll, "rb") as f:
            content = f.read()
            for t in targets:
                if t in content:
                    results[t].append(os.path.basename(dll))
    except Exception as e:
        pass

for t, matches in results.items():
    print(f"\nTarget: {t.decode('utf-8')}")
    print(f"  Found in ({len(matches)} DLLs): {matches}")
