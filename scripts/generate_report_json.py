from pathlib import Path
"""
Apex Retail Group - Professional Enterprise Layout & Visual Design Generator
Generates pixel-perfect, aligned 5-page E-Commerce Analytics Dashboard matching Power BI PBIP specifications.
"""

import json
import os

PROJECT_DIR = os.path.join(str(Path(__file__).resolve().parent.parent), "powerbi_project")
REPORT_DIR = os.path.join(PROJECT_DIR, "E-Commerce Analytics.Report")
REPORT_JSON_PATH = os.path.join(REPORT_DIR, "report.json")

def create_textbox(name, title_text, subtitle_text, x, y, width, height):
    config = {
        "name": name,
        "layouts": [{"id": 0, "position": {"x": x, "y": y, "width": width, "height": height, "z": 0}}],
        "singleVisual": {
            "visualType": "textbox",
            "objects": {
                "general": [{
                    "properties": {
                        "paragraphs": [{
                            "textRuns": [
                                {
                                    "value": f"{title_text}\n",
                                    "textStyle": {"fontWeight": "bold", "fontSize": "15pt", "color": "#0F172A"}
                                },
                                {
                                    "value": subtitle_text if subtitle_text else "",
                                    "textStyle": {"fontSize": "9pt", "color": "#64748B"}
                                }
                            ]
                        }]
                    }
                }]
            }
        }
    }
    return {
        "x": float(x),
        "y": float(y),
        "width": float(width),
        "height": float(height),
        "z": 0.0,
        "config": json.dumps(config),
        "filters": "[]"
    }

def create_card_visual(name, title, measure_name, x, y, width, height):
    config = {
        "name": name,
        "layouts": [{"id": 0, "position": {"x": x, "y": y, "width": width, "height": height, "z": 0}}],
        "singleVisual": {
            "visualType": "card",
            "projections": {
                "Values": [{"queryRef": f"_Measures.{measure_name}"}]
            },
            "prototypeQuery": {
                "Version": 2,
                "From": [{"Name": "m", "Entity": "_Measures", "Type": 0}],
                "Select": [{"Measure": {"Expression": {"SourceRef": {"Source": "m"}}, "Property": measure_name}, "Name": f"_Measures.{measure_name}"}]
            },
            "objects": {
                "labels": [{"properties": {"fontSize": {"expr": {"Literal": {"Value": "18D"}}}}}],
                "categoryLabels": [{"properties": {"show": {"expr": {"Literal": {"Value": "true"}}}, "fontSize": {"expr": {"Literal": {"Value": "9D"}}}}}],
                "title": [{"properties": {"show": {"expr": {"Literal": {"Value": "true"}}}, "text": {"expr": {"Literal": {"Value": f"'{title}'"}}}, "fontSize": {"expr": {"Literal": {"Value": "9.5D"}}}}}]
            }
        }
    }
    return {
        "x": float(x),
        "y": float(y),
        "width": float(width),
        "height": float(height),
        "z": 0.0,
        "config": json.dumps(config),
        "filters": "[]"
    }

def create_slicer(name, title, entity, column, x, y, width, height):
    config = {
        "name": name,
        "layouts": [{"id": 0, "position": {"x": x, "y": y, "width": width, "height": height, "z": 0}}],
        "singleVisual": {
            "visualType": "slicer",
            "projections": {
                "Values": [{"queryRef": f"{entity}.{column}"}]
            },
            "prototypeQuery": {
                "Version": 2,
                "From": [{"Name": "e", "Entity": entity, "Type": 0}],
                "Select": [{"Column": {"Expression": {"SourceRef": {"Source": "e"}}, "Property": column}, "Name": f"{entity}.{column}"}]
            },
            "objects": {
                "header": [{"properties": {"text": {"expr": {"Literal": {"Value": f"'{title}'"}}}, "fontSize": {"expr": {"Literal": {"Value": "9D"}}}}}],
                "data": [{"properties": {"mode": {"expr": {"Literal": {"Value": "'Dropdown'"}}}}}],
                "general": [{"properties": {"selfFilterEnabled": {"expr": {"Literal": {"Value": "true"}}}}}]
            }
        }
    }
    return {
        "x": float(x),
        "y": float(y),
        "width": float(width),
        "height": float(height),
        "z": 0.0,
        "config": json.dumps(config),
        "filters": "[]"
    }

def create_line_chart(name, title, cat_entity, cat_col, measure_name, x, y, width, height):
    config = {
        "name": name,
        "layouts": [{"id": 0, "position": {"x": x, "y": y, "width": width, "height": height, "z": 0}}],
        "singleVisual": {
            "visualType": "lineChart",
            "projections": {
                "Category": [{"queryRef": f"{cat_entity}.{cat_col}"}],
                "Y": [{"queryRef": f"_Measures.{measure_name}"}]
            },
            "prototypeQuery": {
                "Version": 2,
                "From": [
                    {"Name": "c", "Entity": cat_entity, "Type": 0},
                    {"Name": "m", "Entity": "_Measures", "Type": 0}
                ],
                "Select": [
                    {"Column": {"Expression": {"SourceRef": {"Source": "c"}}, "Property": cat_col}, "Name": f"{cat_entity}.{cat_col}"},
                    {"Measure": {"Expression": {"SourceRef": {"Source": "m"}}, "Property": measure_name}, "Name": f"_Measures.{measure_name}"}
                ]
            },
            "objects": {
                "title": [{"properties": {"show": {"expr": {"Literal": {"Value": "true"}}}, "text": {"expr": {"Literal": {"Value": f"'{title}'"}}}, "fontSize": {"expr": {"Literal": {"Value": "10.5D"}}}}}]
            }
        }
    }
    return {
        "x": float(x),
        "y": float(y),
        "width": float(width),
        "height": float(height),
        "z": 0.0,
        "config": json.dumps(config),
        "filters": "[]"
    }

def create_bar_chart(name, title, cat_entity, cat_col, measure_name, x, y, width, height, is_horizontal=False):
    v_type = "barChart" if is_horizontal else "clusteredColumnChart"
    
    config = {
        "name": name,
        "layouts": [{"id": 0, "position": {"x": x, "y": y, "width": width, "height": height, "z": 0}}],
        "singleVisual": {
            "visualType": v_type,
            "projections": {
                "Category": [{"queryRef": f"{cat_entity}.{cat_col}"}],
                "Y": [{"queryRef": f"_Measures.{measure_name}"}]
            },
            "prototypeQuery": {
                "Version": 2,
                "From": [
                    {"Name": "c", "Entity": cat_entity, "Type": 0},
                    {"Name": "m", "Entity": "_Measures", "Type": 0}
                ],
                "Select": [
                    {"Column": {"Expression": {"SourceRef": {"Source": "c"}}, "Property": cat_col}, "Name": f"{cat_entity}.{cat_col}"},
                    {"Measure": {"Expression": {"SourceRef": {"Source": "m"}}, "Property": measure_name}, "Name": f"_Measures.{measure_name}"}
                ]
            },
            "objects": {
                "title": [{"properties": {"show": {"expr": {"Literal": {"Value": "true"}}}, "text": {"expr": {"Literal": {"Value": f"'{title}'"}}}, "fontSize": {"expr": {"Literal": {"Value": "10.5D"}}}}}]
            }
        }
    }
    return {
        "x": float(x),
        "y": float(y),
        "width": float(width),
        "height": float(height),
        "z": 0.0,
        "config": json.dumps(config),
        "filters": "[]"
    }

def create_drilldown_bar_chart(name, title, cat_entity, cat_cols, measure_name, x, y, width, height, is_horizontal=False):
    v_type = "barChart" if is_horizontal else "clusteredColumnChart"
    
    projections = {
        "Category": [{"queryRef": f"{cat_entity}.{col}"} for col in cat_cols],
        "Y": [{"queryRef": f"_Measures.{measure_name}"}]
    }
    
    select_list = [
        {"Column": {"Expression": {"SourceRef": {"Source": "c"}}, "Property": col}, "Name": f"{cat_entity}.{col}"}
        for col in cat_cols
    ]
    select_list.append({
        "Measure": {"Expression": {"SourceRef": {"Source": "m"}}, "Property": measure_name}, "Name": f"_Measures.{measure_name}"
    })
    
    config = {
        "name": name,
        "layouts": [{"id": 0, "position": {"x": x, "y": y, "width": width, "height": height, "z": 0}}],
        "singleVisual": {
            "visualType": v_type,
            "projections": projections,
            "prototypeQuery": {
                "Version": 2,
                "From": [
                    {"Name": "c", "Entity": cat_entity, "Type": 0},
                    {"Name": "m", "Entity": "_Measures", "Type": 0}
                ],
                "Select": select_list
            },
            "objects": {
                "title": [{"properties": {"show": {"expr": {"Literal": {"Value": "true"}}}, "text": {"expr": {"Literal": {"Value": f"'{title}'"}}}, "fontSize": {"expr": {"Literal": {"Value": "10.5D"}}}}}]
            }
        }
    }
    return {
        "x": float(x),
        "y": float(y),
        "width": float(width),
        "height": float(height),
        "z": 0.0,
        "config": json.dumps(config),
        "filters": "[]"
    }

def create_donut_chart(name, title, cat_entity, cat_col, measure_name, x, y, width, height):
    config = {
        "name": name,
        "layouts": [{"id": 0, "position": {"x": x, "y": y, "width": width, "height": height, "z": 0}}],
        "singleVisual": {
            "visualType": "donutChart",
            "projections": {
                "Category": [{"queryRef": f"{cat_entity}.{cat_col}"}],
                "Y": [{"queryRef": f"_Measures.{measure_name}"}]
            },
            "prototypeQuery": {
                "Version": 2,
                "From": [
                    {"Name": "c", "Entity": cat_entity, "Type": 0},
                    {"Name": "m", "Entity": "_Measures", "Type": 0}
                ],
                "Select": [
                    {"Column": {"Expression": {"SourceRef": {"Source": "c"}}, "Property": cat_col}, "Name": f"{cat_entity}.{cat_col}"},
                    {"Measure": {"Expression": {"SourceRef": {"Source": "m"}}, "Property": measure_name}, "Name": f"_Measures.{measure_name}"}
                ]
            },
            "objects": {
                "title": [{"properties": {"show": {"expr": {"Literal": {"Value": "true"}}}, "text": {"expr": {"Literal": {"Value": f"'{title}'"}}}, "fontSize": {"expr": {"Literal": {"Value": "10.5D"}}}}}]
            }
        }
    }
    return {
        "x": float(x),
        "y": float(y),
        "width": float(width),
        "height": float(height),
        "z": 0.0,
        "config": json.dumps(config),
        "filters": "[]"
    }

def create_table_visual(name, title, select_items, x, y, width, height):
    projections = {"Values": []}
    select_list = []
    from_dict = {}
    
    for i, (ent, prop, is_meas) in enumerate(select_items):
        ref_name = f"{ent}.{prop}"
        projections["Values"].append({"queryRef": ref_name})
        from_dict[ent] = {"Name": f"src_{ent}", "Entity": ent, "Type": 0}
        
        if is_meas:
            select_list.append({"Measure": {"Expression": {"SourceRef": {"Source": f"src_{ent}"}}, "Property": prop}, "Name": ref_name})
        else:
            select_list.append({"Column": {"Expression": {"SourceRef": {"Source": f"src_{ent}"}}, "Property": prop}, "Name": ref_name})
            
    config = {
        "name": name,
        "layouts": [{"id": 0, "position": {"x": x, "y": y, "width": width, "height": height, "z": 0}}],
        "singleVisual": {
            "visualType": "tableEx",
            "projections": projections,
            "prototypeQuery": {
                "Version": 2,
                "From": list(from_dict.values()),
                "Select": select_list
            },
            "objects": {
                "title": [{"properties": {"show": {"expr": {"Literal": {"Value": "true"}}}, "text": {"expr": {"Literal": {"Value": f"'{title}'"}}}, "fontSize": {"expr": {"Literal": {"Value": "10.5D"}}}}}]
            }
        }
    }
    return {
        "x": float(x),
        "y": float(y),
        "width": float(width),
        "height": float(height),
        "z": 0.0,
        "config": json.dumps(config),
        "filters": "[]"
    }

# ==============================================================================
# BUILD THE 5 REPORT PAGES WITH BALANCED 1280x720 GRID
# ==============================================================================

sections = []

# --- PAGE 1: EXECUTIVE OVERVIEW ---
p1_visuals = [
    create_textbox("p1_header", "E-Commerce Executive Overview", "Executive revenue, orders, active customers, profit & geographic velocity", 20, 12, 480, 52),
    
    # Compact Searchable Slicers (Top Right)
    create_slicer("p1_slicer_year", "Year", "DimDate", "Year", 520, 14, 175, 48),
    create_slicer("p1_slicer_cat", "Category", "DimProduct", "Category", 705, 14, 180, 48),
    create_slicer("p1_slicer_channel", "Channel", "DimSalesChannel", "ChannelName", 895, 14, 180, 48),
    create_slicer("p1_slicer_country", "Country", "DimLocation", "Country", 1085, 14, 175, 48),
    
    # KPI Deck (Y=72, Height=78) - 6 Cards Aligned
    create_card_visual("p1_kpi_rev", "Net Revenue", "Net Revenue", 20, 72, 196, 78),
    create_card_visual("p1_kpi_orders", "Total Orders", "Orders", 228, 72, 196, 78),
    create_card_visual("p1_kpi_cust", "Active Customers", "Active Customers", 436, 72, 196, 78),
    create_card_visual("p1_kpi_aov", "Avg Order Value", "Average Order Value", 644, 72, 196, 78),
    create_card_visual("p1_kpi_profit", "Gross Profit", "Gross Profit", 852, 72, 196, 78),
    create_card_visual("p1_kpi_ret_rate", "Return Rate %", "Return Rate % (Units)", 1060, 72, 200, 78),
    
    # Main Body Charts (Row 1: Y=160, Height=265)
    create_line_chart("p1_chart_rev_trend", "Monthly Net Revenue Trend", "DimDate", "MonthYear", "Net Revenue", 20, 160, 490, 265),
    create_bar_chart("p1_chart_cat_sales", "Revenue by Product Category", "DimProduct", "Category", "Net Revenue", 522, 160, 435, 265),
    create_donut_chart("p1_chart_channel", "Revenue by Sales Channel", "DimSalesChannel", "ChannelName", "Net Revenue", 969, 160, 291, 265),
    
    # Main Body Charts (Row 2: Y=437, Height=268) - Geographic Drill-Down Visual (Region -> Country -> City)
    create_drilldown_bar_chart("p1_chart_loc_sales", "Revenue by Geography (Drill-Down: Region -> Country -> City)", "DimLocation", ["Region", "Country", "City"], "Net Revenue", 20, 437, 410, 268, is_horizontal=True),
    create_bar_chart("p1_chart_top_products", "Top 10 Products by Net Revenue", "DimProduct", "ProductName", "Net Revenue", 442, 437, 515, 268, is_horizontal=True),
    create_donut_chart("p1_chart_pm", "Revenue by Payment Method", "DimPaymentMethod", "PaymentMethodName", "Net Revenue", 969, 437, 291, 268)
]

sections.append({
    "name": "Section_Overview",
    "displayName": "Executive Overview",
    "filters": "[]",
    "ordinal": 0,
    "width": 1280.0,
    "height": 720.0,
    "visualContainers": p1_visuals
})

# --- PAGE 2: SALES ANALYSIS ---
p2_visuals = [
    create_textbox("p2_header", "Sales & Revenue Performance", "Comprehensive sales, orders volume, discounting and gross profitability analysis", 20, 12, 600, 52),
    create_slicer("p2_slicer_year", "Year", "DimDate", "Year", 720, 14, 170, 48),
    create_slicer("p2_slicer_channel", "Channel", "DimSalesChannel", "ChannelName", 900, 14, 175, 48),
    create_slicer("p2_slicer_cat", "Category", "DimProduct", "Category", 1085, 14, 175, 48),
    
    # KPIs (Y=72, Height=78) - 5 Cards Aligned
    create_card_visual("p2_kpi_gross", "Gross Revenue", "Gross Revenue", 20, 72, 238, 78),
    create_card_visual("p2_kpi_discount", "Discounts Given", "Discount Amount", 270, 72, 238, 78),
    create_card_visual("p2_kpi_net", "Net Revenue", "Net Revenue", 520, 72, 238, 78),
    create_card_visual("p2_kpi_profit", "Gross Profit", "Gross Profit", 770, 72, 238, 78),
    create_card_visual("p2_kpi_margin", "Gross Margin %", "Gross Margin %", 1020, 72, 240, 78),
    
    # Row 1 (Y=160, Height=265)
    create_line_chart("p2_chart_rev_py", "Net Revenue Performance Trend", "DimDate", "MonthYear", "Net Revenue", 20, 160, 625, 265),
    create_bar_chart("p2_chart_orders_trend", "Orders Volume by Month", "DimDate", "MonthName", "Orders", 657, 160, 603, 265),
    
    # Row 2 (Y=437, Height=268)
    create_bar_chart("p2_chart_channel_profit", "Gross Profit by Sales Channel", "DimSalesChannel", "ChannelName", "Gross Profit", 20, 437, 430, 268),
    create_table_visual("p2_table_sales_summary", "Detailed Product Sales & Profitability Performance Matrix", [
        ("DimProduct", "ProductName", False),
        ("DimProduct", "Category", False),
        ("_Measures", "Units Sold", True),
        ("_Measures", "Net Revenue", True),
        ("_Measures", "Gross Profit", True),
        ("_Measures", "Gross Margin %", True)
    ], 462, 437, 798, 268)
]

sections.append({
    "name": "Section_Sales",
    "displayName": "Sales Analysis",
    "filters": "[]",
    "ordinal": 1,
    "width": 1280.0,
    "height": 720.0,
    "visualContainers": p2_visuals
})

# --- PAGE 3: CUSTOMER ANALYSIS ---
p3_visuals = [
    create_textbox("p3_header", "Customer Insights & Cohorts", "Customer acquisition, order frequency, demographic segments and geographical reach", 20, 12, 600, 52),
    create_slicer("p3_slicer_type", "Customer Type", "DimCustomer", "CustomerType", 720, 14, 170, 48),
    create_slicer("p3_slicer_age", "Age Group", "DimCustomer", "AgeGroup", 900, 14, 175, 48),
    create_slicer("p3_slicer_country", "Country", "DimLocation", "Country", 1085, 14, 175, 48),
    
    # KPIs (Y=72, Height=78) - 5 Cards Aligned
    create_card_visual("p3_kpi_total_cust", "Active Customers", "Active Customers", 20, 72, 238, 78),
    create_card_visual("p3_kpi_repeat", "Repeat Customers", "Repeat Customers", 270, 72, 238, 78),
    create_card_visual("p3_kpi_repeat_rate", "Repeat Rate %", "Repeat Customer Rate %", 520, 72, 238, 78),
    create_card_visual("p3_kpi_rev_per_cust", "Revenue / Customer", "Customer Revenue", 770, 72, 238, 78),
    create_card_visual("p3_kpi_orders_per_cust", "Orders / Customer", "Orders per Customer", 1020, 72, 240, 78),
    
    # Row 1 (Y=160, Height=265)
    create_bar_chart("p3_chart_type_rev", "Net Revenue by Customer Segment", "DimCustomer", "CustomerType", "Net Revenue", 20, 160, 445, 265),
    create_bar_chart("p3_chart_age_cust", "Active Customers by Age Group", "DimCustomer", "AgeGroup", "Active Customers", 477, 160, 420, 265),
    create_donut_chart("p3_chart_gender", "Customers by Gender", "DimCustomer", "Gender", "Active Customers", 909, 160, 351, 265),
    
    # Row 2 (Y=437, Height=268) - Geographic Drill-Down Visual (Region -> Country -> City)
    create_drilldown_bar_chart("p3_chart_loc_cust", "Customers by Geography (Drill-Down: Region -> Country -> City)", "DimLocation", ["Region", "Country", "City"], "Active Customers", 20, 437, 445, 268, is_horizontal=True),
    create_table_visual("p3_table_cust_matrix", "Top Customer Performance & Value Contribution", [
        ("DimCustomer", "CustomerID", False),
        ("DimCustomer", "CustomerType", False),
        ("DimCustomer", "AgeGroup", False),
        ("_Measures", "Orders", True),
        ("_Measures", "Units Sold", True),
        ("_Measures", "Net Revenue", True)
    ], 477, 437, 783, 268)
]

sections.append({
    "name": "Section_Customers",
    "displayName": "Customer Analysis",
    "filters": "[]",
    "ordinal": 2,
    "width": 1280.0,
    "height": 720.0,
    "visualContainers": p3_visuals
})

# --- PAGE 4: PRODUCT PERFORMANCE ---
p4_visuals = [
    create_textbox("p4_header", "Product & Category Analytics", "Merchandising catalog performance, price tier dynamics and volume velocity", 20, 12, 600, 52),
    create_slicer("p4_slicer_cat", "Category", "DimProduct", "Category", 720, 14, 170, 48),
    create_slicer("p4_slicer_tier", "Price Tier", "DimProduct", "PriceTier", 900, 14, 175, 48),
    create_slicer("p4_slicer_channel", "Channel", "DimSalesChannel", "ChannelName", 1085, 14, 175, 48),
    
    # KPIs (Y=72, Height=78) - 5 Cards Aligned
    create_card_visual("p4_kpi_units", "Total Units Sold", "Units Sold", 20, 72, 238, 78),
    create_card_visual("p4_kpi_asp", "Avg Selling Price", "Average Selling Price", 270, 72, 238, 78),
    create_card_visual("p4_kpi_auc", "Avg Unit Cost", "Average Unit Cost", 520, 72, 238, 78),
    create_card_visual("p4_kpi_discount_rate", "Weighted Discount %", "Weighted Discount Rate %", 770, 72, 238, 78),
    create_card_visual("p4_kpi_net_rev", "Net Revenue", "Net Revenue", 1020, 72, 240, 78),
    
    # Row 1 (Y=160, Height=265)
    create_bar_chart("p4_chart_cat_units", "Units Sold by Category", "DimProduct", "Category", "Units Sold", 20, 160, 410, 265),
    create_bar_chart("p4_chart_tier_rev", "Net Revenue by Price Tier", "DimProduct", "PriceTier", "Net Revenue", 442, 160, 410, 265),
    create_bar_chart("p4_chart_cat_profit", "Gross Profit by Category", "DimProduct", "Category", "Gross Profit", 864, 160, 396, 265),
    
    # Row 2 (Y=437, Height=268)
    create_table_visual("p4_table_sku_deep_dive", "Comprehensive SKU Catalog & Velocity Performance Grid", [
        ("DimProduct", "SKU", False),
        ("DimProduct", "ProductName", False),
        ("DimProduct", "Category", False),
        ("DimProduct", "Subcategory", False),
        ("DimProduct", "PriceTier", False),
        ("_Measures", "Units Sold", True),
        ("_Measures", "Net Revenue", True),
        ("_Measures", "Gross Profit", True),
        ("_Measures", "Gross Margin %", True)
    ], 20, 437, 1240, 268)
]

sections.append({
    "name": "Section_Products",
    "displayName": "Product Performance",
    "filters": "[]",
    "ordinal": 3,
    "width": 1280.0,
    "height": 720.0,
    "visualContainers": p4_visuals
})

# --- PAGE 5: RETURNS & REFUNDS ---
p5_visuals = [
    create_textbox("p5_header", "Returns & Refunds Analytics", "Return volume, refund impact, return reasons and net realized revenue", 20, 12, 600, 52),
    create_slicer("p5_slicer_year", "Year", "DimDate", "Year", 720, 14, 170, 48),
    create_slicer("p5_slicer_cat", "Category", "DimProduct", "Category", 900, 14, 175, 48),
    create_slicer("p5_slicer_reason", "Return Reason", "FactReturns", "ReturnReason", 1085, 14, 175, 48),
    
    # KPIs (Y=72, Height=78) - 5 Cards Aligned
    create_card_visual("p5_kpi_ret_qty", "Returned Units", "Return Quantity", 20, 72, 238, 78),
    create_card_visual("p5_kpi_refund_amt", "Refund Amount", "Refund Amount", 270, 72, 238, 78),
    create_card_visual("p5_kpi_ret_rate", "Return Rate %", "Return Rate % (Units)", 520, 72, 238, 78),
    create_card_visual("p5_kpi_net_rev", "Net Revenue", "Net Revenue", 770, 72, 238, 78),
    create_card_visual("p5_kpi_realized_rev", "Net Realized Revenue", "Net Realized Revenue", 1020, 72, 240, 78),
    
    # Row 1 (Y=160, Height=265)
    create_bar_chart("p5_chart_reasons", "Return Quantity by Reason Breakdown", "FactReturns", "ReturnReason", "Return Quantity", 20, 160, 600, 265, is_horizontal=True),
    create_line_chart("p5_chart_returns_trend", "Monthly Refund Amount Trend", "DimDate", "MonthYear", "Refund Amount", 632, 160, 628, 265),
    
    # Row 2 (Y=437, Height=268)
    create_bar_chart("p5_chart_cat_returns", "Return Quantity by Category", "DimProduct", "Category", "Return Quantity", 20, 437, 430, 268),
    create_table_visual("p5_table_returns_detail", "Product Returns & Financial Impact Details", [
        ("DimProduct", "ProductName", False),
        ("DimProduct", "Category", False),
        ("_Measures", "Units Sold", True),
        ("_Measures", "Return Quantity", True),
        ("_Measures", "Return Rate % (Units)", True),
        ("_Measures", "Refund Amount", True)
    ], 462, 437, 798, 268)
]

sections.append({
    "name": "Section_Returns",
    "displayName": "Returns & Refunds",
    "filters": "[]",
    "ordinal": 4,
    "width": 1280.0,
    "height": 720.0,
    "visualContainers": p5_visuals
})

# ==============================================================================
# COMPOSE FULL REPORT.JSON
# ==============================================================================

report_json_content = {
    "version": "1.0",
    "config": json.dumps({
        "version": "5.50",
        "themeCollection": {
            "baseTheme": {
                "name": "CY24SU08",
                "version": "5.50",
                "type": 2
            }
        },
        "activeSectionIndex": 0,
        "defaultDrillFilterOtherVisuals": True,
        "settings": {
            "useNewFilterPaneExperience": True,
            "allowChangeFilterTypes": True,
            "useStylableVisualContainerHeader": True,
            "queryLimitOption": 6,
            "exportDataMode": 1,
            "useDefaultAggregateDisplayName": True
        }
    }),
    "layoutOptimization": 0,
    "structureVersion": "1.0",
    "sections": sections
}

with open(REPORT_JSON_PATH, "w", encoding="utf-8") as f:
    json.dump(report_json_content, f, indent=2)

print(f"SUCCESS: Generated enterprise layout report.json at: {REPORT_JSON_PATH}")
