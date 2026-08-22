from pathlib import Path
"""
Apex Retail Group - Power BI Project (.pbip) & Model.bim Generator (Clean & Robust)
"""

import json
import os

PROJECT_DIR = os.path.join(str(Path(__file__).resolve().parent.parent), "powerbi_project")
RAW_DATA_PATH = os.path.join(str(Path(__file__).resolve().parent.parent), "data", "raw").replace("\\", "/")

os.makedirs(os.path.join(PROJECT_DIR, "E-Commerce Analytics.Report"), exist_ok=True)
os.makedirs(os.path.join(PROJECT_DIR, "E-Commerce Analytics.Dataset"), exist_ok=True)

# 1. PBIP Project Root Pointer
pbip_content = {
    "version": "1.0",
    "artifacts": [
        {
            "report": {
                "path": "E-Commerce Analytics.Report"
            }
        }
    ],
    "settings": {
        "enableAutoRecovery": True
    }
}
with open(os.path.join(PROJECT_DIR, "E-Commerce Analytics.pbip"), "w", encoding="utf-8") as f:
    json.dump(pbip_content, f, indent=2)

# 2. Report Definition (definition.pbir)
pbir_content = {
    "version": "1.0",
    "datasetReference": {
        "byPath": {
            "path": "../E-Commerce Analytics.Dataset"
        },
        "byConnection": None
    }
}
with open(os.path.join(PROJECT_DIR, "E-Commerce Analytics.Report", "definition.pbir"), "w", encoding="utf-8") as f:
    json.dump(pbir_content, f, indent=2)

# 3. Dataset Definition (definition.pbidataset)
pbidataset_content = {
    "version": "1.0",
    "settings": {}
}
with open(os.path.join(PROJECT_DIR, "E-Commerce Analytics.Dataset", "definition.pbidataset"), "w", encoding="utf-8") as f:
    json.dump(pbidataset_content, f, indent=2)

# 4. Model.bim
m_date = [
    "let",
    f'    Source = Csv.Document(File.Contents("{RAW_DATA_PATH}/raw_dim_date.csv"), [Delimiter=",", Columns=12, Encoding=65001, QuoteStyle=QuoteStyle.None]),',
    '    #"Promoted Headers" = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),',
    '    #"Changed Type" = Table.TransformColumnTypes(#"Promoted Headers", {{"DateKey", Int64.Type}, {"FullDate", type date}, {"Year", Int64.Type}, {"YearQuarter", type text}, {"Quarter", Int64.Type}, {"MonthNumber", Int64.Type}, {"MonthName", type text}, {"MonthYear", type text}, {"DayOfMonth", Int64.Type}, {"DayOfWeekNumber", Int64.Type}, {"DayOfWeekName", type text}, {"IsWeekend", type logical}})',
    "in",
    '    #"Changed Type"'
]

m_customer = [
    "let",
    f'    Source = Csv.Document(File.Contents("{RAW_DATA_PATH}/raw_dim_customer.csv"), [Delimiter=",", Columns=11, Encoding=65001, QuoteStyle=QuoteStyle.None]),',
    '    #"Promoted Headers" = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),',
    '    #"Removed Email" = Table.RemoveColumns(#"Promoted Headers", {"Email"}),',
    '    #"Trimmed Text" = Table.TransformColumns(#"Removed Email", {{"CustomerID", Text.Trim}, {"FirstName", Text.Trim}, {"LastName", Text.Trim}, {"FullName", Text.Trim}, {"Gender", Text.Trim}, {"AgeGroup", Text.Trim}, {"CustomerType", Text.Trim}}),',
    '    #"Normalized RegDate" = Table.TransformColumns(#"Trimmed Text", {{"RegistrationDate", each Date.From(Text.Replace(_, "/", "-")), type date}}),',
    '    #"Changed Type" = Table.TransformColumnTypes(#"Normalized RegDate", {{"CustomerKey", Int64.Type}, {"CustomerID", type text}, {"FirstName", type text}, {"LastName", type text}, {"FullName", type text}, {"Gender", type text}, {"Age", Int64.Type}, {"AgeGroup", type text}, {"CustomerType", type text}, {"RegistrationDate", type date}})',
    "in",
    '    #"Changed Type"'
]

m_product = [
    "let",
    f'    Source = Csv.Document(File.Contents("{RAW_DATA_PATH}/raw_dim_product.csv"), [Delimiter=",", Columns=10, Encoding=65001, QuoteStyle=QuoteStyle.None]),',
    '    #"Promoted Headers" = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),',
    '    #"Trimmed Text" = Table.TransformColumns(#"Promoted Headers", {{"ProductID", Text.Trim}, {"SKU", Text.Trim}, {"ProductName", Text.Trim}, {"Subcategory", Text.Trim}, {"Brand", Text.Trim}, {"PriceTier", Text.Trim}}),',
    '    #"Standardized Category" = Table.TransformColumns(#"Trimmed Text", {{"Category", each Text.Proper(Text.Trim(_)), type text}}),',
    '    #"Changed Type" = Table.TransformColumnTypes(#"Standardized Category", {{"ProductKey", Int64.Type}, {"ProductID", type text}, {"SKU", type text}, {"ProductName", type text}, {"Category", type text}, {"Subcategory", type text}, {"Brand", type text}, {"UnitCost", Currency.Type}, {"StandardUnitPrice", Currency.Type}, {"PriceTier", type text}})',
    "in",
    '    #"Changed Type"'
]

m_location = [
    "let",
    f'    Source = Csv.Document(File.Contents("{RAW_DATA_PATH}/raw_dim_location.csv"), [Delimiter=",", Columns=7, Encoding=65001, QuoteStyle=QuoteStyle.None]),',
    '    #"Promoted Headers" = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),',
    '    #"Trimmed Text" = Table.TransformColumns(#"Promoted Headers", {{"LocationID", Text.Trim}, {"City", Text.Trim}, {"StateProvince", Text.Trim}, {"Country", Text.Trim}, {"Region", Text.Trim}, {"PostalCode", Text.Trim}}),',
    '    #"Changed Type" = Table.TransformColumnTypes(#"Trimmed Text", {{"LocationKey", Int64.Type}, {"LocationID", type text}, {"City", type text}, {"StateProvince", type text}, {"Country", type text}, {"Region", type text}, {"PostalCode", type text}})',
    "in",
    '    #"Changed Type"'
]

m_channel = [
    "let",
    f'    Source = Csv.Document(File.Contents("{RAW_DATA_PATH}/raw_dim_sales_channel.csv"), [Delimiter=",", Columns=4, Encoding=65001, QuoteStyle=QuoteStyle.None]),',
    '    #"Promoted Headers" = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),',
    '    #"Trimmed Text" = Table.TransformColumns(#"Promoted Headers", {{"ChannelID", Text.Trim}, {"ChannelName", Text.Trim}, {"ChannelType", Text.Trim}}),',
    '    #"Changed Type" = Table.TransformColumnTypes(#"Trimmed Text", {{"ChannelKey", Int64.Type}, {"ChannelID", type text}, {"ChannelName", type text}, {"ChannelType", type text}})',
    "in",
    '    #"Changed Type"'
]

m_pm = [
    "let",
    f'    Source = Csv.Document(File.Contents("{RAW_DATA_PATH}/raw_dim_payment_method.csv"), [Delimiter=",", Columns=4, Encoding=65001, QuoteStyle=QuoteStyle.None]),',
    '    #"Promoted Headers" = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),',
    '    #"Trimmed Text" = Table.TransformColumns(#"Promoted Headers", {{"PaymentMethodID", Text.Trim}, {"PaymentMethodName", Text.Trim}, {"PaymentCategory", Text.Trim}}),',
    '    #"Changed Type" = Table.TransformColumnTypes(#"Trimmed Text", {{"PaymentMethodKey", Int64.Type}, {"PaymentMethodID", type text}, {"PaymentMethodName", type text}, {"PaymentCategory", type text}})',
    "in",
    '    #"Changed Type"'
]

m_sales = [
    "let",
    f'    Source = Csv.Document(File.Contents("{RAW_DATA_PATH}/raw_fact_sales.csv"), [Delimiter=",", Columns=19, Encoding=65001, QuoteStyle=QuoteStyle.None]),',
    '    #"Promoted Headers" = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),',
    '    #"Trimmed OrderID" = Table.TransformColumns(#"Promoted Headers", {{"OrderID", Text.Trim, type text}}),',
    '    #"Normalized Status" = Table.TransformColumns(#"Trimmed OrderID", {{"OrderStatus", each Text.Proper(Text.Trim(_)), type text}}),',
    '    #"Filtered Completed" = Table.SelectRows(#"Normalized Status", each ([OrderStatus] = "Completed")),',
    '    #"Removed Status" = Table.RemoveColumns(#"Filtered Completed", {"OrderStatus"}),',
    '    #"Changed Type" = Table.TransformColumnTypes(#"Removed Status", {{"SalesKey", Int64.Type}, {"OrderID", type text}, {"OrderLineNumber", Int64.Type}, {"OrderDateKey", Int64.Type}, {"CustomerKey", Int64.Type}, {"ProductKey", Int64.Type}, {"ShippingLocationKey", Int64.Type}, {"ChannelKey", Int64.Type}, {"PaymentMethodKey", Int64.Type}, {"Quantity", Int64.Type}, {"UnitPrice", Currency.Type}, {"UnitCost", Currency.Type}, {"DiscountRate", Percentage.Type}, {"GrossRevenue", Currency.Type}, {"DiscountAmount", Currency.Type}, {"NetRevenue", Currency.Type}, {"COGS", Currency.Type}, {"GrossProfit", Currency.Type}})',
    "in",
    '    #"Changed Type"'
]

m_returns = [
    "let",
    f'    Source = Csv.Document(File.Contents("{RAW_DATA_PATH}/raw_fact_returns.csv"), [Delimiter=",", Columns=11, Encoding=65001, QuoteStyle=QuoteStyle.None]),',
    '    #"Promoted Headers" = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),',
    '    #"Trimmed Text" = Table.TransformColumns(#"Promoted Headers", {{"ReturnID", Text.Trim}, {"OrderID", Text.Trim}, {"ReturnReason", Text.Trim}}),',
    '    #"Changed Type" = Table.TransformColumnTypes(#"Trimmed Text", {{"ReturnKey", Int64.Type}, {"ReturnID", type text}, {"OrderID", type text}, {"ReturnDateKey", Int64.Type}, {"CustomerKey", Int64.Type}, {"ProductKey", Int64.Type}, {"ShippingLocationKey", Int64.Type}, {"ChannelKey", Int64.Type}, {"ReturnQuantity", Int64.Type}, {"RefundAmount", Currency.Type}, {"ReturnReason", type text}})',
    "in",
    '    #"Changed Type"'
]

model_bim = {
    "name": "E-Commerce Analytics Model",
    "compatibilityLevel": 1567,
    "model": {
        "culture": "en-US",
        "dataSources": [
            {
                "type": "structured",
                "name": "FolderSource",
                "connectionDetails": {
                    "protocol": "file",
                    "address": {
                        "path": RAW_DATA_PATH
                    }
                }
            }
        ],
        "tables": [
            {
                "name": "DimDate",
                "dataCategory": "Time",
                "columns": [
                    {"name": "DateKey", "dataType": "int64", "isKey": True, "sourceColumn": "DateKey"},
                    {"name": "FullDate", "dataType": "dateTime", "formatString": "yyyy-MM-dd", "sourceColumn": "FullDate"},
                    {"name": "Year", "dataType": "int64", "sourceColumn": "Year"},
                    {"name": "YearQuarter", "dataType": "string", "sourceColumn": "YearQuarter"},
                    {"name": "Quarter", "dataType": "int64", "sourceColumn": "Quarter"},
                    {"name": "MonthNumber", "dataType": "int64", "sourceColumn": "MonthNumber"},
                    {"name": "MonthName", "dataType": "string", "sourceColumn": "MonthName", "sortByColumn": "MonthNumber"},
                    {"name": "MonthYear", "dataType": "string", "sourceColumn": "MonthYear"},
                    {"name": "DayOfMonth", "dataType": "int64", "sourceColumn": "DayOfMonth"},
                    {"name": "DayOfWeekNumber", "dataType": "int64", "sourceColumn": "DayOfWeekNumber"},
                    {"name": "DayOfWeekName", "dataType": "string", "sourceColumn": "DayOfWeekName", "sortByColumn": "DayOfWeekNumber"},
                    {"name": "IsWeekend", "dataType": "boolean", "sourceColumn": "IsWeekend"}
                ],
                "partitions": [
                    {
                        "name": "DimDate-Partition",
                        "mode": "import",
                        "source": {
                            "type": "m",
                            "expression": m_date
                        }
                    }
                ]
            },
            {
                "name": "DimCustomer",
                "columns": [
                    {"name": "CustomerKey", "dataType": "int64", "isKey": True, "sourceColumn": "CustomerKey"},
                    {"name": "CustomerID", "dataType": "string", "sourceColumn": "CustomerID"},
                    {"name": "FirstName", "dataType": "string", "sourceColumn": "FirstName"},
                    {"name": "LastName", "dataType": "string", "sourceColumn": "LastName"},
                    {"name": "FullName", "dataType": "string", "sourceColumn": "FullName"},
                    {"name": "Gender", "dataType": "string", "sourceColumn": "Gender"},
                    {"name": "Age", "dataType": "int64", "sourceColumn": "Age"},
                    {"name": "AgeGroup", "dataType": "string", "sourceColumn": "AgeGroup"},
                    {"name": "CustomerType", "dataType": "string", "sourceColumn": "CustomerType"},
                    {"name": "RegistrationDate", "dataType": "dateTime", "formatString": "yyyy-MM-dd", "sourceColumn": "RegistrationDate"}
                ],
                "partitions": [
                    {
                        "name": "DimCustomer-Partition",
                        "mode": "import",
                        "source": {
                            "type": "m",
                            "expression": m_customer
                        }
                    }
                ]
            },
            {
                "name": "DimProduct",
                "columns": [
                    {"name": "ProductKey", "dataType": "int64", "isKey": True, "sourceColumn": "ProductKey"},
                    {"name": "ProductID", "dataType": "string", "sourceColumn": "ProductID"},
                    {"name": "SKU", "dataType": "string", "sourceColumn": "SKU"},
                    {"name": "ProductName", "dataType": "string", "sourceColumn": "ProductName"},
                    {"name": "Category", "dataType": "string", "sourceColumn": "Category"},
                    {"name": "Subcategory", "dataType": "string", "sourceColumn": "Subcategory"},
                    {"name": "Brand", "dataType": "string", "sourceColumn": "Brand"},
                    {"name": "UnitCost", "dataType": "decimal", "formatString": "$#,##0.00", "sourceColumn": "UnitCost"},
                    {"name": "StandardUnitPrice", "dataType": "decimal", "formatString": "$#,##0.00", "sourceColumn": "StandardUnitPrice"},
                    {"name": "PriceTier", "dataType": "string", "sourceColumn": "PriceTier"}
                ],
                "partitions": [
                    {
                        "name": "DimProduct-Partition",
                        "mode": "import",
                        "source": {
                            "type": "m",
                            "expression": m_product
                        }
                    }
                ]
            },
            {
                "name": "DimLocation",
                "columns": [
                    {"name": "LocationKey", "dataType": "int64", "isKey": True, "sourceColumn": "LocationKey"},
                    {"name": "LocationID", "dataType": "string", "sourceColumn": "LocationID"},
                    {"name": "City", "dataType": "string", "sourceColumn": "City", "dataCategory": "City"},
                    {"name": "StateProvince", "dataType": "string", "sourceColumn": "StateProvince", "dataCategory": "StateOrProvince"},
                    {"name": "Country", "dataType": "string", "sourceColumn": "Country", "dataCategory": "Country"},
                    {"name": "Region", "dataType": "string", "sourceColumn": "Region"},
                    {"name": "PostalCode", "dataType": "string", "sourceColumn": "PostalCode", "dataCategory": "PostalCode"}
                ],
                "partitions": [
                    {
                        "name": "DimLocation-Partition",
                        "mode": "import",
                        "source": {
                            "type": "m",
                            "expression": m_location
                        }
                    }
                ]
            },
            {
                "name": "DimSalesChannel",
                "columns": [
                    {"name": "ChannelKey", "dataType": "int64", "isKey": True, "sourceColumn": "ChannelKey"},
                    {"name": "ChannelID", "dataType": "string", "sourceColumn": "ChannelID"},
                    {"name": "ChannelName", "dataType": "string", "sourceColumn": "ChannelName"},
                    {"name": "ChannelType", "dataType": "string", "sourceColumn": "ChannelType"}
                ],
                "partitions": [
                    {
                        "name": "DimSalesChannel-Partition",
                        "mode": "import",
                        "source": {
                            "type": "m",
                            "expression": m_channel
                        }
                    }
                ]
            },
            {
                "name": "DimPaymentMethod",
                "columns": [
                    {"name": "PaymentMethodKey", "dataType": "int64", "isKey": True, "sourceColumn": "PaymentMethodKey"},
                    {"name": "PaymentMethodID", "dataType": "string", "sourceColumn": "PaymentMethodID"},
                    {"name": "PaymentMethodName", "dataType": "string", "sourceColumn": "PaymentMethodName"},
                    {"name": "PaymentCategory", "dataType": "string", "sourceColumn": "PaymentCategory"}
                ],
                "partitions": [
                    {
                        "name": "DimPaymentMethod-Partition",
                        "mode": "import",
                        "source": {
                            "type": "m",
                            "expression": m_pm
                        }
                    }
                ]
            },
            {
                "name": "FactSales",
                "columns": [
                    {"name": "SalesKey", "dataType": "int64", "isKey": True, "sourceColumn": "SalesKey"},
                    {"name": "OrderID", "dataType": "string", "sourceColumn": "OrderID"},
                    {"name": "OrderLineNumber", "dataType": "int64", "sourceColumn": "OrderLineNumber"},
                    {"name": "OrderDateKey", "dataType": "int64", "sourceColumn": "OrderDateKey"},
                    {"name": "CustomerKey", "dataType": "int64", "sourceColumn": "CustomerKey"},
                    {"name": "ProductKey", "dataType": "int64", "sourceColumn": "ProductKey"},
                    {"name": "ShippingLocationKey", "dataType": "int64", "sourceColumn": "ShippingLocationKey"},
                    {"name": "ChannelKey", "dataType": "int64", "sourceColumn": "ChannelKey"},
                    {"name": "PaymentMethodKey", "dataType": "int64", "sourceColumn": "PaymentMethodKey"},
                    {"name": "Quantity", "dataType": "int64", "sourceColumn": "Quantity"},
                    {"name": "UnitPrice", "dataType": "decimal", "formatString": "$#,##0.00", "sourceColumn": "UnitPrice"},
                    {"name": "UnitCost", "dataType": "decimal", "formatString": "$#,##0.00", "sourceColumn": "UnitCost"},
                    {"name": "DiscountRate", "dataType": "double", "formatString": "0.0%", "sourceColumn": "DiscountRate"},
                    {"name": "GrossRevenue", "dataType": "decimal", "formatString": "$#,##0.00", "sourceColumn": "GrossRevenue"},
                    {"name": "DiscountAmount", "dataType": "decimal", "formatString": "$#,##0.00", "sourceColumn": "DiscountAmount"},
                    {"name": "NetRevenue", "dataType": "decimal", "formatString": "$#,##0.00", "sourceColumn": "NetRevenue"},
                    {"name": "COGS", "dataType": "decimal", "formatString": "$#,##0.00", "sourceColumn": "COGS"},
                    {"name": "GrossProfit", "dataType": "decimal", "formatString": "$#,##0.00", "sourceColumn": "GrossProfit"}
                ],
                "partitions": [
                    {
                        "name": "FactSales-Partition",
                        "mode": "import",
                        "source": {
                            "type": "m",
                            "expression": m_sales
                        }
                    }
                ]
            },
            {
                "name": "FactReturns",
                "columns": [
                    {"name": "ReturnKey", "dataType": "int64", "isKey": True, "sourceColumn": "ReturnKey"},
                    {"name": "ReturnID", "dataType": "string", "sourceColumn": "ReturnID"},
                    {"name": "OrderID", "dataType": "string", "sourceColumn": "OrderID"},
                    {"name": "ReturnDateKey", "dataType": "int64", "sourceColumn": "ReturnDateKey"},
                    {"name": "CustomerKey", "dataType": "int64", "sourceColumn": "CustomerKey"},
                    {"name": "ProductKey", "dataType": "int64", "sourceColumn": "ProductKey"},
                    {"name": "ShippingLocationKey", "dataType": "int64", "sourceColumn": "ShippingLocationKey"},
                    {"name": "ChannelKey", "dataType": "int64", "sourceColumn": "ChannelKey"},
                    {"name": "ReturnQuantity", "dataType": "int64", "sourceColumn": "ReturnQuantity"},
                    {"name": "RefundAmount", "dataType": "decimal", "formatString": "$#,##0.00", "sourceColumn": "RefundAmount"},
                    {"name": "ReturnReason", "dataType": "string", "sourceColumn": "ReturnReason"}
                ],
                "partitions": [
                    {
                        "name": "FactReturns-Partition",
                        "mode": "import",
                        "source": {
                            "type": "m",
                            "expression": m_returns
                        }
                    }
                ]
            },
            {
                "name": "_Measures",
                "columns": [
                    {"name": "RowId", "dataType": "int64", "isHidden": True, "sourceColumn": "RowId"}
                ],
                "partitions": [
                    {
                        "name": "_Measures-Partition",
                        "mode": "import",
                        "source": {
                            "type": "m",
                            "expression": [
                                "let",
                                "    Source = #table(type table [RowId = Int64.Type], {{1}})",
                                "in",
                                "    Source"
                            ]
                        }
                    }
                ],
                "measures": [
                    # Folder 01: Financial & Sales
                    {"name": "Gross Revenue", "expression": "SUM(FactSales[GrossRevenue])", "formatString": "$#,##0.00", "displayFolder": "01 Financial & Sales"},
                    {"name": "Discount Amount", "expression": "SUM(FactSales[DiscountAmount])", "formatString": "$#,##0.00", "displayFolder": "01 Financial & Sales"},
                    {"name": "Net Revenue", "expression": "SUM(FactSales[NetRevenue])", "formatString": "$#,##0.00", "displayFolder": "01 Financial & Sales"},
                    {"name": "COGS", "expression": "SUM(FactSales[COGS])", "formatString": "$#,##0.00", "displayFolder": "01 Financial & Sales"},
                    {"name": "Gross Profit", "expression": "[Net Revenue] - [COGS]", "formatString": "$#,##0.00", "displayFolder": "01 Financial & Sales"},
                    {"name": "Gross Margin %", "expression": "DIVIDE([Gross Profit], [Net Revenue], 0)", "formatString": "0.0%", "displayFolder": "01 Financial & Sales"},

                    # Folder 02: Volume & Orders
                    {"name": "Orders", "expression": "DISTINCTCOUNT(FactSales[OrderID])", "formatString": "#,##0", "displayFolder": "02 Volume & Orders"},
                    {"name": "Order Lines", "expression": "COUNTROWS(FactSales)", "formatString": "#,##0", "displayFolder": "02 Volume & Orders"},
                    {"name": "Units Sold", "expression": "SUM(FactSales[Quantity])", "formatString": "#,##0", "displayFolder": "02 Volume & Orders"},
                    {"name": "Average Order Value", "expression": "DIVIDE([Net Revenue], [Orders], 0)", "formatString": "$#,##0.00", "displayFolder": "02 Volume & Orders"},
                    {"name": "Average Basket Size", "expression": "DIVIDE([Units Sold], [Orders], 0)", "formatString": "0.0", "displayFolder": "02 Volume & Orders"},

                    # Folder 03: Pricing & Cost Dynamics
                    {"name": "Average Selling Price", "expression": "DIVIDE([Gross Revenue], [Units Sold], 0)", "formatString": "$#,##0.00", "displayFolder": "03 Pricing & Cost Dynamics"},
                    {"name": "Average Unit Cost", "expression": "DIVIDE([COGS], [Units Sold], 0)", "formatString": "$#,##0.00", "displayFolder": "03 Pricing & Cost Dynamics"},
                    {"name": "Weighted Discount Rate %", "expression": "DIVIDE([Discount Amount], [Gross Revenue], 0)", "formatString": "0.0%", "displayFolder": "03 Pricing & Cost Dynamics"},

                    # Folder 04: Customer Performance
                    {"name": "Active Customers", "expression": "DISTINCTCOUNT(FactSales[CustomerKey])", "formatString": "#,##0", "displayFolder": "04 Customer Performance"},
                    {"name": "Repeat Customers", "expression": "COUNTROWS(FILTER(VALUES(FactSales[CustomerKey]), [Orders] >= 2))", "formatString": "#,##0", "displayFolder": "04 Customer Performance"},
                    {"name": "Repeat Customer Rate %", "expression": "DIVIDE([Repeat Customers], [Active Customers], 0)", "formatString": "0.0%", "displayFolder": "04 Customer Performance"},
                    {"name": "Customer Revenue", "expression": "DIVIDE([Net Revenue], [Active Customers], 0)", "formatString": "$#,##0.00", "displayFolder": "04 Customer Performance"},
                    {"name": "Orders per Customer", "expression": "DIVIDE([Orders], [Active Customers], 0)", "formatString": "0.0", "displayFolder": "04 Customer Performance"},

                    # Folder 05: Returns & Refunds
                    {"name": "Return Quantity", "expression": "SUM(FactReturns[ReturnQuantity])", "formatString": "#,##0", "displayFolder": "05 Returns & Refunds"},
                    {"name": "Refund Amount", "expression": "SUM(FactReturns[RefundAmount])", "formatString": "$#,##0.00", "displayFolder": "05 Returns & Refunds"},
                    {"name": "Return Rate % (Units)", "expression": "DIVIDE([Return Quantity], [Units Sold], 0)", "formatString": "0.0%", "displayFolder": "05 Returns & Refunds"},
                    {"name": "Net Realized Revenue", "expression": "[Net Revenue] - [Refund Amount]", "formatString": "$#,##0.00", "displayFolder": "05 Returns & Refunds"},

                    # Folder 06: Time Intelligence - YoY
                    {"name": "Net Revenue PY", "expression": "CALCULATE([Net Revenue], SAMEPERIODLASTYEAR(DimDate[FullDate]))", "formatString": "$#,##0.00", "displayFolder": "06 Time Intelligence - YoY"},
                    {"name": "YoY Net Revenue Growth", "expression": "IF(NOT ISBLANK([Net Revenue PY]), [Net Revenue] - [Net Revenue PY])", "formatString": "$#,##0.00", "displayFolder": "06 Time Intelligence - YoY"},
                    {"name": "YoY Net Revenue Growth %", "expression": "DIVIDE([YoY Net Revenue Growth], [Net Revenue PY], BLANK())", "formatString": "+0.0%;-0.0%;0.0%", "displayFolder": "06 Time Intelligence - YoY"},
                    {"name": "Gross Profit PY", "expression": "CALCULATE([Gross Profit], SAMEPERIODLASTYEAR(DimDate[FullDate]))", "formatString": "$#,##0.00", "displayFolder": "06 Time Intelligence - YoY"},
                    {"name": "YoY Gross Profit Growth %", "expression": "VAR _Prior = [Gross Profit PY] VAR _Diff = [Gross Profit] - _Prior RETURN DIVIDE(_Diff, _Prior, BLANK())", "formatString": "+0.0%;-0.0%;0.0%", "displayFolder": "06 Time Intelligence - YoY"},

                    # Folder 07: Time Intelligence - MoM
                    {"name": "Net Revenue PM", "expression": "CALCULATE([Net Revenue], DATEADD(DimDate[FullDate], -1, MONTH))", "formatString": "$#,##0.00", "displayFolder": "07 Time Intelligence - MoM"},
                    {"name": "MoM Net Revenue Growth %", "expression": "VAR _Prior = [Net Revenue PM] VAR _Diff = [Net Revenue] - _Prior RETURN DIVIDE(_Diff, _Prior, BLANK())", "formatString": "+0.0%;-0.0%;0.0%", "displayFolder": "07 Time Intelligence - MoM"},

                    # Folder 08: Time Intelligence - Cumulative
                    {"name": "YTD Net Revenue", "expression": "TOTALYTD([Net Revenue], DimDate[FullDate])", "formatString": "$#,##0.00", "displayFolder": "08 Time Intelligence - Cumulative"},
                    {"name": "YTD Gross Profit", "expression": "TOTALYTD([Gross Profit], DimDate[FullDate])", "formatString": "$#,##0.00", "displayFolder": "08 Time Intelligence - Cumulative"}
                ]
            }
        ],
        "relationships": [
            {"name": "DimDate_FactSales", "fromTable": "FactSales", "fromColumn": "OrderDateKey", "toTable": "DimDate", "toColumn": "DateKey", "crossFilteringBehavior": "oneDirection"},
            {"name": "DimCustomer_FactSales", "fromTable": "FactSales", "fromColumn": "CustomerKey", "toTable": "DimCustomer", "toColumn": "CustomerKey", "crossFilteringBehavior": "oneDirection"},
            {"name": "DimProduct_FactSales", "fromTable": "FactSales", "fromColumn": "ProductKey", "toTable": "DimProduct", "toColumn": "ProductKey", "crossFilteringBehavior": "oneDirection"},
            {"name": "DimLocation_FactSales", "fromTable": "FactSales", "fromColumn": "ShippingLocationKey", "toTable": "DimLocation", "toColumn": "LocationKey", "crossFilteringBehavior": "oneDirection"},
            {"name": "DimSalesChannel_FactSales", "fromTable": "FactSales", "fromColumn": "ChannelKey", "toTable": "DimSalesChannel", "toColumn": "ChannelKey", "crossFilteringBehavior": "oneDirection"},
            {"name": "DimPaymentMethod_FactSales", "fromTable": "FactSales", "fromColumn": "PaymentMethodKey", "toTable": "DimPaymentMethod", "toColumn": "PaymentMethodKey", "crossFilteringBehavior": "oneDirection"},
            {"name": "DimDate_FactReturns", "fromTable": "FactReturns", "fromColumn": "ReturnDateKey", "toTable": "DimDate", "toColumn": "DateKey", "crossFilteringBehavior": "oneDirection"},
            {"name": "DimCustomer_FactReturns", "fromTable": "FactReturns", "fromColumn": "CustomerKey", "toTable": "DimCustomer", "toColumn": "CustomerKey", "crossFilteringBehavior": "oneDirection"},
            {"name": "DimProduct_FactReturns", "fromTable": "FactReturns", "fromColumn": "ProductKey", "toTable": "DimProduct", "toColumn": "ProductKey", "crossFilteringBehavior": "oneDirection"},
            {"name": "DimLocation_FactReturns", "fromTable": "FactReturns", "fromColumn": "ShippingLocationKey", "toTable": "DimLocation", "toColumn": "LocationKey", "crossFilteringBehavior": "oneDirection"},
            {"name": "DimSalesChannel_FactReturns", "fromTable": "FactReturns", "fromColumn": "ChannelKey", "toTable": "DimSalesChannel", "toColumn": "ChannelKey", "crossFilteringBehavior": "oneDirection"}
        ]
    }
}

with open(os.path.join(PROJECT_DIR, "E-Commerce Analytics.Dataset", "model.bim"), "w", encoding="utf-8") as f:
    json.dump(model_bim, f, indent=2)

print(f"SUCCESS: Power BI Project (.pbip) & Model.bim generated at: {PROJECT_DIR}")
