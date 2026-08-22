"""
Apex Retail Group - Master CI/CD Automated Test Suite
Runs all data integrity, TMSL model, DAX calculation, and report AST validation checks.
Exit Code 0 = All Checks Passed. Exit Code 1 = Validation Failure.
"""

import sys
import subprocess
import os
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

TEST_SCRIPTS = [
    ("Python Syntax & Compilation Check", [sys.executable, "-m", "compileall", "-q", "scripts"]),
    ("Raw & Processed Data Integrity Validation", [sys.executable, str(REPO_ROOT / "scripts" / "validate_data.py")]),
    ("ETL Pipeline Transformation Validation", [sys.executable, str(REPO_ROOT / "scripts" / "validate_etl.py")]),
    ("Power BI PBIP & TMSL Model Schema Validation", [sys.executable, str(REPO_ROOT / "scripts" / "validate_tmsl_model.py")]),
    ("DAX Measure Logic & Financial Math Reconciliation", [sys.executable, str(REPO_ROOT / "scripts" / "validate_dax_logic.py")]),
    ("Report AST & Visual Expression Formatting Validation", [sys.executable, str(REPO_ROOT / "scripts" / "diagnose_visual_expressions.py")]),
    ("End-to-End Dashboard Quality Assurance Verification", [sys.executable, str(REPO_ROOT / "scripts" / "validate_dashboard_qa.py")]),
]

print("=" * 80)
print("RUNNING APEX RETAIL BI CI/CD VALIDATION SUITE")
print(f"Repository Root: {REPO_ROOT}")
print("=" * 80)

failures = []
passed = 0

for test_name, cmd in TEST_SCRIPTS:
    print(f"\n>> Executing: {test_name}...")
    try:
        res = subprocess.run(cmd, cwd=str(REPO_ROOT), capture_output=True, text=True, check=False)
        if res.returncode == 0:
            print(f"  [PASS] {test_name}")
            passed += 1
        else:
            print(f"  [FAIL] {test_name} (Exit Code: {res.returncode})")
            print("  --- STDOUT ---")
            print(res.stdout[:500])
            print("  --- STDERR ---")
            print(res.stderr[:500])
            failures.append((test_name, res.returncode, res.stderr or res.stdout))
    except Exception as ex:
        print(f"  [ERROR] Could not execute {test_name}: {ex}")
        failures.append((test_name, -1, str(ex)))

print("\n" + "=" * 80)
print(f"CI/CD SUITE SUMMARY: {passed}/{len(TEST_SCRIPTS)} CHECKS PASSED")
print("=" * 80)

if failures:
    print(f"\nFAILED CHECKS ({len(failures)}):")
    for name, code, err in failures:
        print(f"  * {name} (Code: {code})")
    sys.exit(1)
else:
    print("\nALL CI/CD AUTOMATED CHECKS PASSED SUCCESSFULLY (100%)!")
    sys.exit(0)
