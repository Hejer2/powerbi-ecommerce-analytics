"""
Fix hardcoded paths in validation scripts for cross-platform portability.
"""

import os
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent

# 1. validate_data.py
v_data = SCRIPTS_DIR / "validate_data.py"
if v_data.exists():
    content = v_data.read_text(encoding="utf-8")
    content = content.replace('DATA_DIR = os.path.join(str(Path(__file__).resolve().parent.parent), "data", "raw")',
                              'REPO_ROOT = Path(__file__).resolve().parent.parent\nDATA_DIR = os.path.join(str(REPO_ROOT), "data", "raw")')
    content = content.replace('with open(f"{DATA_DIR}\\\\{filename}"',
                              'with open(os.path.join(DATA_DIR, filename)')
    if "from pathlib import Path" not in content:
        content = "from pathlib import Path\nimport os\n" + content
    v_data.write_text(content, encoding="utf-8")
    print("Fixed validate_data.py")

# 2. validate_etl.py
v_etl = SCRIPTS_DIR / "validate_etl.py"
if v_etl.exists():
    content = v_etl.read_text(encoding="utf-8")
    content = content.replace('DATA_RAW_DIR = os.path.join(str(Path(__file__).resolve().parent.parent), "data", "raw")',
                              'REPO_ROOT = Path(__file__).resolve().parent.parent\nDATA_RAW_DIR = os.path.join(str(REPO_ROOT), "data", "raw")')
    content = content.replace('DATA_PROCESSED_DIR = os.path.join(str(Path(__file__).resolve().parent.parent), "data", "processed")',
                              'DATA_PROCESSED_DIR = os.path.join(str(REPO_ROOT), "data", "processed")')
    content = content.replace('f"{DATA_RAW_DIR}\\\\{filename}"', 'os.path.join(DATA_RAW_DIR, filename)')
    content = content.replace('f"{DATA_PROCESSED_DIR}\\\\{filename}"', 'os.path.join(DATA_PROCESSED_DIR, filename)')
    if "from pathlib import Path" not in content:
        content = "from pathlib import Path\nimport os\n" + content
    v_etl.write_text(content, encoding="utf-8")
    print("Fixed validate_etl.py")

# 3. validate_tmsl_model.py
v_tmsl = SCRIPTS_DIR / "validate_tmsl_model.py"
if v_tmsl.exists():
    content = v_tmsl.read_text(encoding="utf-8")
    content = content.replace('PROJECT_DIR = os.path.join(str(Path(__file__).resolve().parent.parent), "powerbi_project")',
                              'REPO_ROOT = Path(__file__).resolve().parent.parent\nPROJECT_DIR = os.path.join(str(REPO_ROOT), "powerbi_project")')
    if "from pathlib import Path" not in content:
        content = "from pathlib import Path\nimport os\n" + content
    v_tmsl.write_text(content, encoding="utf-8")
    print("Fixed validate_tmsl_model.py")

# 4. validate_dax_logic.py
v_dax = SCRIPTS_DIR / "validate_dax_logic.py"
if v_dax.exists():
    content = v_dax.read_text(encoding="utf-8")
    content = content.replace('DATA_DIR = os.path.join(str(Path(__file__).resolve().parent.parent), "data", "processed")',
                              'REPO_ROOT = Path(__file__).resolve().parent.parent\nDATA_DIR = os.path.join(str(REPO_ROOT), "data", "processed")')
    content = content.replace('f"{DATA_DIR}\\\\{filename}"', 'os.path.join(DATA_DIR, filename)')
    if "from pathlib import Path" not in content:
        content = "from pathlib import Path\nimport os\n" + content
    v_dax.write_text(content, encoding="utf-8")
    print("Fixed validate_dax_logic.py")

# 5. diagnose_visual_expressions.py
v_diag = SCRIPTS_DIR / "diagnose_visual_expressions.py"
if v_diag.exists():
    content = v_diag.read_text(encoding="utf-8")
    content = content.replace('PROJECT_DIR = os.path.join(str(Path(__file__).resolve().parent.parent), "powerbi_project")',
                              'REPO_ROOT = Path(__file__).resolve().parent.parent\nPROJECT_DIR = os.path.join(str(REPO_ROOT), "powerbi_project")')
    if "from pathlib import Path" not in content:
        content = "from pathlib import Path\nimport os\n" + content
    v_diag.write_text(content, encoding="utf-8")
    print("Fixed diagnose_visual_expressions.py")

# 6. validate_dashboard_qa.py
v_qa = SCRIPTS_DIR / "validate_dashboard_qa.py"
if v_qa.exists():
    content = v_qa.read_text(encoding="utf-8")
    content = content.replace('PROJECT_DIR = os.path.join(str(Path(__file__).resolve().parent.parent), "powerbi_project")',
                              'REPO_ROOT = Path(__file__).resolve().parent.parent\nPROJECT_DIR = os.path.join(str(REPO_ROOT), "powerbi_project")')
    content = content.replace('DATA_RAW_DIR = os.path.join(str(Path(__file__).resolve().parent.parent), "data", "raw")',
                              'DATA_RAW_DIR = os.path.join(str(REPO_ROOT), "data", "raw")')
    content = content.replace('DATA_PROCESSED_DIR = os.path.join(str(Path(__file__).resolve().parent.parent), "data", "processed")',
                              'DATA_PROCESSED_DIR = os.path.join(str(REPO_ROOT), "data", "processed")')
    if "from pathlib import Path" not in content:
        content = "from pathlib import Path\nimport os\n" + content
    v_qa.write_text(content, encoding="utf-8")
    print("Fixed validate_dashboard_qa.py")

print("ALL VALIDATION SCRIPTS UPDATED TO RELATIVE PORTABLE PATHS.")
