"""
Universal Path Normalizer for Python scripts in scripts/ directory.
Replaces all hardcoded C:\\Users\\user... paths with dynamic REPO_ROOT paths.
"""

import os
import re
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPTS_DIR.parent

scripts = list(SCRIPTS_DIR.glob("*.py"))

for script in scripts:
    text = script.read_text(encoding="utf-8")
    original = text
    
    # Ensure imports
    lines = text.splitlines()
    has_path = "from pathlib import Path" in text or "import pathlib" in text
    has_os = "import os" in text
    
    prefix = ""
    if not has_os:
        prefix += "import os\n"
    if not has_path:
        prefix += "from pathlib import Path\n"
    
    if prefix:
        text = prefix + text
        
    # Replace standard patterns
    text = re.sub(
        r'r?["\'](?:c|C):[\\/]+Users[\\/]+user[\\/]+\.gemini[\\/]+antigravity[\\/]+scratch[\\/]+BI[\\/]+data[\\/]+raw["\']',
        'os.path.join(str(Path(__file__).resolve().parent.parent), "data", "raw")',
        text
    )
    text = re.sub(
        r'r?["\'](?:c|C):[\\/]+Users[\\/]+user[\\/]+\.gemini[\\/]+antigravity[\\/]+scratch[\\/]+BI[\\/]+data[\\/]+processed["\']',
        'os.path.join(str(Path(__file__).resolve().parent.parent), "data", "processed")',
        text
    )
    text = re.sub(
        r'r?["\'](?:c|C):[\\/]+Users[\\/]+user[\\/]+\.gemini[\\/]+antigravity[\\/]+scratch[\\/]+BI[\\/]+powerbi_project["\']',
        'os.path.join(str(Path(__file__).resolve().parent.parent), "powerbi_project")',
        text
    )
    text = re.sub(
        r'r?["\'](?:c|C):[\\/]+Users[\\/]+user[\\/]+\.gemini[\\/]+antigravity[\\/]+scratch[\\/]+BI["\']',
        'str(Path(__file__).resolve().parent.parent)',
        text
    )
    
    # Also handle specific compound paths
    text = re.sub(
        r'r?["\'](?:c|C):[\\/]+Users[\\/]+user[\\/]+\.gemini[\\/]+antigravity[\\/]+scratch[\\/]+BI[\\/]+powerbi_project[\\/]+E-Commerce Analytics\.Dataset[\\/]+model\.bim["\']',
        'os.path.join(str(Path(__file__).resolve().parent.parent), "powerbi_project", "E-Commerce Analytics.Dataset", "model.bim")',
        text
    )
    text = re.sub(
        r'r?["\'](?:c|C):[\\/]+Users[\\/]+user[\\/]+\.gemini[\\/]+antigravity[\\/]+scratch[\\/]+BI[\\/]+powerbi_project[\\/]+E-Commerce Analytics\.Report[\\/]+report\.json["\']',
        'os.path.join(str(Path(__file__).resolve().parent.parent), "powerbi_project", "E-Commerce Analytics.Report", "report.json")',
        text
    )
    text = re.sub(
        r'r?["\'](?:c|C):[\\/]+Users[\\/]+user[\\/]+\.gemini[\\/]+antigravity[\\/]+scratch[\\/]+BI[\\/]+powerbi_project[\\/]+E-Commerce Analytics\.pbip["\']',
        'os.path.join(str(Path(__file__).resolve().parent.parent), "powerbi_project", "E-Commerce Analytics.pbip")',
        text
    )

    # Fix string concatenations like with open(os.path.join(PROCESSED_DIR, filename) -> with open(os.path.join(PROCESSED_DIR, filename)
    text = re.sub(r'open\(f"\{([^}]+)\}\\\\([^{"]+)"', r'open(os.path.join(\1, "\2")', text)
    text = re.sub(r'open\(f"\{([^}]+)\}\\\\{([^}]+)}"', r'open(os.path.join(\1, \2)', text)
    text = re.sub(r'f"\{([^}]+)\}\\\\{([^}]+)}"', r'os.path.join(\1, \2)', text)

    if text != original:
        script.write_text(text, encoding="utf-8")
        print(f"Normalized paths in: {script.name}")

print("Path normalization complete.")
