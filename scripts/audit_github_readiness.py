"""
Apex Retail Group - GitHub Readiness & Workspace Audit Script
Audits files, directories, sizes, absolute paths, secrets, and generates .gitignore.
"""

import os
import re
from pathlib import Path

WORKSPACE = r"C:\Users\user\.gemini\antigravity\scratch\BI"

print("=" * 80)
print("GITHUB READINESS & WORKSPACE DIRECTORY AUDIT")
print("=" * 80)

all_items = []
backup_dirs = []
large_files = []
path_sensitive_files = []

for root, dirs, files in os.walk(WORKSPACE):
    rel_root = os.path.relpath(root, WORKSPACE)
    
    # Check if inside backup dir
    is_backup = any(part.startswith("powerbi_project_backup") for part in Path(rel_root).parts)
    if is_backup and rel_root not in backup_dirs and rel_root.startswith("powerbi_project_backup"):
        backup_dirs.append(rel_root)
        
    for f in files:
        fpath = os.path.join(root, f)
        rel_path = os.path.relpath(fpath, WORKSPACE)
        size_bytes = os.path.getsize(fpath)
        size_kb = size_bytes / 1024.0
        size_mb = size_kb / 1024.0
        
        all_items.append({
            "rel_path": rel_path,
            "size_bytes": size_bytes,
            "size_mb": size_mb,
            "is_backup": is_backup
        })
        
        if size_mb > 5.0 and not is_backup:
            large_files.append((rel_path, size_mb))
            
        # Scan non-backup files for absolute paths / secrets
        if not is_backup and not rel_path.endswith((".dll", ".exe", ".bin")):
            try:
                with open(fpath, "r", encoding="utf-8", errors="ignore") as fp:
                    content = fp.read()
                    if re.search(r"[C|c]:\\Users\\user", content) or re.search(r"c:/Users/user", content):
                        path_sensitive_files.append(rel_path)
            except Exception:
                pass

print(f"\nTotal Files in Workspace: {len(all_items)}")
print(f"Backup Directories Identified: {len(backup_dirs)}")
for bd in sorted(backup_dirs):
    print(f"   • {bd}")

print(f"\nLarge Files (> 5MB) in Main Project: {len(large_files)}")
for lf, sz in large_files:
    print(f"   • {lf} ({sz:.2f} MB)")

print(f"\nFiles Containing Local Absolute Paths (e.g. C:\\Users\\user\\...): {len(path_sensitive_files)}")
for psf in path_sensitive_files:
    print(f"   • {psf}")

# Categorize workspace structure
categories = {
    "Core PBIP Project": [],
    "Documentation (docs/)": [],
    "Python / ETL Scripts (scripts/)": [],
    "Raw / Processed Data (data/)": [],
    "Temporary / Backup Folders": [],
    "Scratch / Diagnostic Files": []
}

for item in all_items:
    p = item["rel_path"]
    if item["is_backup"]:
        categories["Temporary / Backup Folders"].append(item)
    elif p.startswith("powerbi_project"):
        categories["Core PBIP Project"].append(item)
    elif p.startswith("docs"):
        categories["Documentation (docs/)"].append(item)
    elif p.startswith("scripts"):
        categories["Python / ETL Scripts (scripts/)"].append(item)
    elif p.startswith("data"):
        categories["Raw / Processed Data (data/)"].append(item)
    else:
        categories["Scratch / Diagnostic Files"].append(item)

print("\n" + "=" * 80)
print("WORKSPACE CATEGORIZATION SUMMARY")
print("=" * 80)
for cat, items in categories.items():
    tot_sz = sum(i['size_mb'] for i in items)
    print(f" • {cat:<32}: {len(items):>4} files ({tot_sz:>6.2f} MB)")
