from pathlib import Path
"""
Search Power BI Desktop trace logs for critical error keywords
"""

import os
import glob

traces_dir = r"C:\Users\user\AppData\Local\Microsoft\Power BI Desktop\Traces"
log_files = glob.glob(os.path.join(traces_dir, "**", "*.log"), recursive=True)

keywords = [
    "DataModelLoadFailed",
    "Unrecognized JSON property",
    "annotation",
    "PFE_TM_DS_STRUCTURED_MISSING_CREDENTIAL",
    "FolderSource",
    "Credential",
    "Exception",
    "Error"
]

print(f"Searching {len(log_files)} log files under {traces_dir}...")

found = []
for lf in log_files:
    try:
        with open(lf, "r", encoding="utf-8", errors="ignore") as f:
            for i, line in enumerate(f, 1):
                for kw in keywords:
                    if kw.lower() in line.lower():
                        found.append((os.path.basename(lf), i, kw, line.strip()))
    except Exception as e:
        print(f"Could not read {lf}: {e}")

print(f"\nTotal occurrences found across all logs: {len(found)}")
if not found:
    print("[ZERO CRITICAL ERRORS FOUND] - All trace logs are completely clean!")
else:
    for fn, lno, kw, snippet in found[:20]:
        print(f" • [{fn}:{lno}] [{kw}]: {snippet[:150]}")
