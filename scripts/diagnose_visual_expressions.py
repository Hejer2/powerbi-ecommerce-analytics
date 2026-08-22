from pathlib import Path
import os
"""
Apex Retail Group - Diagnostic Script for Visual Formatting Expressions in report.json
Inspects all objects, fills, colors, font sizes, and titles across all visuals in report.json.
"""

import json
import os

REPORT_JSON_PATH = os.path.join(str(Path(__file__).resolve().parent.parent), "powerbi_project", "E-Commerce Analytics.Report", "report.json")

with open(REPORT_JSON_PATH, "r", encoding="utf-8") as f:
    report_data = json.load(f)

sections = report_data.get("sections", [])
print(f"Inspecting {len(sections)} report sections...")

suspicious_items = []

for s_idx, section in enumerate(sections):
    sec_name = section.get("displayName", f"Section {s_idx}")
    visuals = section.get("visualContainers", [])
    
    for v_idx, vc in enumerate(visuals):
        config_str = vc.get("config", "{}")
        try:
            config = json.loads(config_str)
        except Exception:
            config = {}
            
        sv = config.get("singleVisual", {})
        v_name = config.get("name", f"Visual_{v_idx}")
        v_type = sv.get("visualType", "unknown")
        objects = sv.get("objects", {})
        
        # Walk through objects
        for obj_name, obj_list in objects.items():
            for p_idx, prop_group in enumerate(obj_list):
                props = prop_group.get("properties", {})
                for prop_name, prop_val in props.items():
                    # Check for nested expr structures
                    val_str = json.dumps(prop_val)
                    if "expr" in val_str or "solid" in val_str or "color" in val_str:
                        # Check if color definition is malformed
                        # Power BI FillDefinition: "solid": { "color": { "expr": { "Literal": { "Value": "'#...'" } } } }
                        # If solid.color is {"expr": {"Literal": {"Value": "#..."}}} without quotes or nested weirdly
                        is_suspicious = False
                        reason = ""
                        
                        if "solid" in prop_val:
                            solid_obj = prop_val.get("solid", {})
                            if isinstance(solid_obj, dict):
                                col_val = solid_obj.get("color")
                                if isinstance(col_val, dict) and "expr" in col_val:
                                    expr_val = col_val.get("expr", {})
                                    if "Literal" in expr_val:
                                        lit_val = expr_val["Literal"].get("Value", "")
                                        # In Power BI expressions, string literals in AST must be enclosed in single quotes like "'#0F172A'"
                                        if not (lit_val.startswith("'") and lit_val.endswith("'")):
                                            is_suspicious = True
                                            reason = f"String literal in expr AST is not single-quoted: {lit_val} (should be '{lit_val}')"
                        
                        suspicious_items.append({
                            "section": sec_name,
                            "visual_name": v_name,
                            "visual_type": v_type,
                            "json_path": f"sections[{s_idx}].visualContainers[{v_idx}].objects.{obj_name}[{p_idx}].properties.{prop_name}",
                            "current_value": prop_val,
                            "is_suspicious": is_suspicious,
                            "reason": reason
                        })

print(f"\nTotal visual properties inspected with expr/color/solid: {len(suspicious_items)}")
suspicious_only = [item for item in suspicious_items if item["is_suspicious"]]
print(f"Total Suspicious properties found: {len(suspicious_only)}\n")

for item in suspicious_items:
    status = " [SUSPICIOUS]" if item["is_suspicious"] else " [OK]"
    print(f"{status} Visual: {item['visual_name']} ({item['visual_type']}) in '{item['section']}'")
    print(f"   Path: {item['json_path']}")
    print(f"   Value: {item['current_value']}")
    if item["reason"]:
        print(f"   Reason: {item['reason']}")
    print()
