from pathlib import Path
"""
Apex Retail Group - Real Runtime Power BI Desktop Verifier
Executes real PBIDesktop launch with PBIP project, monitors processes (PBIDesktop, msmdsrv, Mashup),
inspects trace logs, and checks for any exceptions/errors.
"""

import subprocess
import time
import os
import glob
import datetime

PBI_EXE = r"C:\Program Files\Microsoft Power BI Desktop\bin\PBIDesktop.exe"
PBIP_PATH = os.path.join(str(Path(__file__).resolve().parent.parent), "powerbi_project", "E-Commerce Analytics.pbip")
LOCAL_APPDATA = os.environ.get("LOCALAPPDATA", r"C:\Users\user\AppData\Local")
TRACES_DIR = os.path.join(LOCAL_APPDATA, r"Microsoft\Power BI Desktop\Traces")

print("=" * 80)
print("REAL RUNTIME VERIFICATION OF POWER BI DESKTOP PBIP PROJECT")
print("=" * 80)

# Step 1: Kill existing PBIDesktop processes
print("\n1. Closing all existing PBIDesktop & msmdsrv processes...")
subprocess.run(["taskkill", "/F", "/IM", "PBIDesktop.exe", "/T"], capture_output=True)
subprocess.run(["taskkill", "/F", "/IM", "msmdsrv.exe", "/T"], capture_output=True)
time.sleep(2)

# Record timestamp before launch
start_time = datetime.datetime.now()
print(f"Launch start timestamp: {start_time.isoformat()}")

# Step 2: Start PBIDesktop with PBIP path
print(f"\n2. Starting PBIDesktop with project: {PBIP_PATH}...")
proc = subprocess.Popen([PBI_EXE, PBIP_PATH])
print(f"   -> PBIDesktop Process PID: {proc.pid}")

# Step 3: Wait at least 35 seconds for full engine initialization
print("\n3. Waiting 35 seconds for full VertiPaq/Analysis Services engine load...")
for sec in range(1, 36, 5):
    time.sleep(5)
    print(f"   -> Elapsed: {sec+4} seconds...")

# Step 4: Check running processes
print("\n4. Checking active Power BI sub-processes & Windows...")
ps_cmd = """
Get-Process -Name 'PBIDesktop', 'msmdsrv', 'Microsoft.Mashup.Container*' -ErrorAction SilentlyContinue | Select-Object Id, ProcessName, MainWindowTitle, Responding, WorkingSet64, CPU | Format-Table -AutoSize
"""
ps_result = subprocess.run(["powershell", "-Command", ps_cmd], capture_output=True, text=True)
print(ps_result.stdout)

# Step 5: Locate and inspect newest trace logs
print("\n5. Searching newest Power BI Desktop trace logs...")
log_files = glob.glob(os.path.join(TRACES_DIR, "**", "*.log"), recursive=True)
log_files += glob.glob(os.path.join(TRACES_DIR, "*.log"))

# Also check %temp% for Power BI logs
temp_dir = os.environ.get("TEMP", r"C:\Users\user\AppData\Local\Temp")
temp_logs = glob.glob(os.path.join(temp_dir, "**", "PowerBI*.log"), recursive=True)
temp_logs += glob.glob(os.path.join(temp_dir, "PBIDesktop*.log"))
all_logs = list(set(log_files + temp_logs))

# Sort by last modified time
all_logs.sort(key=lambda f: os.path.getmtime(f), reverse=True)
recent_logs = [f for f in all_logs if datetime.datetime.fromtimestamp(os.path.getmtime(f)) >= (start_time - datetime.timedelta(minutes=2))]

print(f"   -> Found {len(all_logs)} total log files, {len(recent_logs)} modified during this run.")

target_keywords = [
    "DataModelLoadFailed",
    "Unrecognized JSON property",
    "annotation",
    "PFE_TM_DS_STRUCTURED_MISSING_CREDENTIAL",
    "FolderSource",
    "Credential",
    "Exception",
    "Error"
]

found_issues = []
for log_path in recent_logs[:5]:
    print(f"\n   --- Inspecting: {log_path} ({os.path.getsize(log_path):,} bytes) ---")
    try:
        with open(log_path, "r", encoding="utf-8", errors="ignore") as f:
            lines = f.readlines()
            for line_idx, line in enumerate(lines, start=1):
                for kw in target_keywords:
                    if kw.lower() in line.lower():
                        found_issues.append((os.path.basename(log_path), line_idx, kw, line.strip()[:180]))
    except Exception as e:
        print(f"       Could not read {log_path}: {e}")

print(f"\n6. Log Search Results for Critical Error Keywords:")
if not found_issues:
    print("   -> [ZERO ERRORS FOUND] None of the critical error keywords were detected in recent trace logs!")
else:
    print(f"   -> Found {len(found_issues)} matching lines across logs:")
    for fn, lno, kw, snippet in found_issues[:15]:
        print(f"      • [{fn}:{lno}] [{kw}]: {snippet}")

print("\n" + "=" * 80)
print("RUNTIME DIAGNOSTIC SEQUENCE COMPLETE")
print("=" * 80)
