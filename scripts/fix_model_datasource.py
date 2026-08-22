from pathlib import Path
"""
Apex Retail Group - Fix PBIP model.bim Data Source Credential Error
Removes problematic 'dataSources' block that triggers PFE_TM_DS_STRUCTURED_MISSING_CREDENTIAL
and adds standard M Parameter 'FolderPath' under 'expressions'.
"""

import json
import os

PROJECT_DIR = os.path.join(str(Path(__file__).resolve().parent.parent), "powerbi_project")
RAW_DATA_PATH = os.path.join(str(Path(__file__).resolve().parent.parent), "data", "raw")
RAW_PATH_ESCAPED = RAW_DATA_PATH.replace("\\", "\\\\")

bim_file = os.path.join(PROJECT_DIR, "E-Commerce Analytics.Dataset", "model.bim")

with open(bim_file, "r", encoding="utf-8") as f:
    bim_data = json.load(f)

# 1. Remove top-level structured dataSources to eliminate PFE_TM_DS_STRUCTURED_MISSING_CREDENTIAL
if "dataSources" in bim_data["model"]:
    del bim_data["model"]["dataSources"]

# 2. Add FolderPath as standard Power Query M Parameter in expressions
bim_data["model"]["expressions"] = [
    {
        "name": "FolderPath",
        "kind": "m",
        "expression": [
            f'"{RAW_PATH_ESCAPED}" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]'
        ],
        "annotation": [
            {
                "name": "PBI_NavigationStepName",
                "value": "Navigation"
            },
            {
                "name": "PBI_ResultType",
                "value": "Text"
            }
        ]
    }
]

# 3. Update table partitions to use FolderPath parameter dynamically
m_date = [
    "let",
    '    Source = Csv.Document(File.Contents(FolderPath & "\\raw_dim_date.csv"), [Delimiter=",", Columns=12, Encoding=65001, QuoteStyle=QuoteStyle.None]),',
    '    #"Promoted Headers" = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),',
    '    #"Changed Type" = Table.TransformColumnTypes(#"Promoted Headers", {{"DateKey", Int64.Type}, {"FullDate", type date}, {"Year", Int64.Type}, {"YearQuarter", type text}, {"Quarter", Int64.Type}, {"MonthNumber", Int64.Type}, {"MonthName", type text}, {"MonthYear", type text}, {"DayOfMonth", Int64.Type}, {"DayOfWeekNumber", Int64.Type}, {"DayOfWeekName", type text}, {"IsWeekend", type logical}})',
    "in",
    '    #"Changed Type"'
]

m_customer = [
    "let",
    '    Source = Csv.Document(File.Contents(FolderPath & "\\raw_dim_customer.csv"), [Delimiter=",", Columns=11, Encoding=65001, QuoteStyle=QuoteStyle.None]),',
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
    '    Source = Csv.Document(File.Contents(FolderPath & "\\raw_dim_product.csv"), [Delimiter=",", Columns=10, Encoding=65001, QuoteStyle=QuoteStyle.None]),',
    '    #"Promoted Headers" = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),',
    '    #"Trimmed Text" = Table.TransformColumns(#"Promoted Headers", {{"ProductID", Text.Trim}, {"SKU", Text.Trim}, {"ProductName", Text.Trim}, {"Subcategory", Text.Trim}, {"Brand", Text.Trim}, {"PriceTier", Text.Trim}}),',
    '    #"Standardized Category" = Table.TransformColumns(#"Trimmed Text", {{"Category", each Text.Proper(Text.Trim(_)), type text}}),',
    '    #"Changed Type" = Table.TransformColumnTypes(#"Standardized Category", {{"ProductKey", Int64.Type}, {"ProductID", type text}, {"SKU", type text}, {"ProductName", type text}, {"Category", type text}, {"Subcategory", type text}, {"Brand", type text}, {"UnitCost", Currency.Type}, {"StandardUnitPrice", Currency.Type}, {"PriceTier", type text}})',
    "in",
    '    #"Changed Type"'
]

m_location = [
    "let",
    '    Source = Csv.Document(File.Contents(FolderPath & "\\raw_dim_location.csv"), [Delimiter=",", Columns=7, Encoding=65001, QuoteStyle=QuoteStyle.None]),',
    '    #"Promoted Headers" = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),',
    '    #"Trimmed Text" = Table.TransformColumns(#"Promoted Headers", {{"LocationID", Text.Trim}, {"City", Text.Trim}, {"StateProvince", Text.Trim}, {"Country", Text.Trim}, {"Region", Text.Trim}, {"PostalCode", Text.Trim}}),',
    '    #"Changed Type" = Table.TransformColumnTypes(#"Trimmed Text", {{"LocationKey", Int64.Type}, {"LocationID", type text}, {"City", type text}, {"StateProvince", type text}, {"Country", type text}, {"Region", type text}, {"PostalCode", type text}})',
    "in",
    '    #"Changed Type"'
]

m_channel = [
    "let",
    '    Source = Csv.Document(File.Contents(FolderPath & "\\raw_dim_sales_channel.csv"), [Delimiter=",", Columns=4, Encoding=65001, QuoteStyle=QuoteStyle.None]),',
    '    #"Promoted Headers" = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),',
    '    #"Trimmed Text" = Table.TransformColumns(#"Promoted Headers", {{"ChannelID", Text.Trim}, {"ChannelName", Text.Trim}, {"ChannelType", Text.Trim}}),',
    '    #"Changed Type" = Table.TransformColumnTypes(#"Trimmed Text", {{"ChannelKey", Int64.Type}, {"ChannelID", type text}, {"ChannelName", type text}, {"ChannelType", type text}})',
    "in",
    '    #"Changed Type"'
]

m_pm = [
    "let",
    '    Source = Csv.Document(File.Contents(FolderPath & "\\raw_dim_payment_method.csv"), [Delimiter=",", Columns=4, Encoding=65001, QuoteStyle=QuoteStyle.None]),',
    '    #"Promoted Headers" = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),',
    '    #"Trimmed Text" = Table.TransformColumns(#"Promoted Headers", {{"PaymentMethodID", Text.Trim}, {"PaymentMethodName", Text.Trim}, {"PaymentCategory", Text.Trim}}),',
    '    #"Changed Type" = Table.TransformColumnTypes(#"Trimmed Text", {{"PaymentMethodKey", Int64.Type}, {"PaymentMethodID", type text}, {"PaymentMethodName", type text}, {"PaymentCategory", type text}})',
    "in",
    '    #"Changed Type"'
]

m_sales = [
    "let",
    '    Source = Csv.Document(File.Contents(FolderPath & "\\raw_fact_sales.csv"), [Delimiter=",", Columns=19, Encoding=65001, QuoteStyle=QuoteStyle.None]),',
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
    '    Source = Csv.Document(File.Contents(FolderPath & "\\raw_fact_returns.csv"), [Delimiter=",", Columns=11, Encoding=65001, QuoteStyle=QuoteStyle.None]),',
    '    #"Promoted Headers" = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),',
    '    #"Trimmed Text" = Table.TransformColumns(#"Promoted Headers", {{"ReturnID", Text.Trim}, {"OrderID", Text.Trim}, {"ReturnReason", Text.Trim}}),',
    '    #"Changed Type" = Table.TransformColumnTypes(#"Trimmed Text", {{"ReturnKey", Int64.Type}, {"ReturnID", type text}, {"OrderID", type text}, {"ReturnDateKey", Int64.Type}, {"CustomerKey", Int64.Type}, {"ProductKey", Int64.Type}, {"ShippingLocationKey", Int64.Type}, {"ChannelKey", Int64.Type}, {"ReturnQuantity", Int64.Type}, {"RefundAmount", Currency.Type}, {"ReturnReason", type text}})',
    "in",
    '    #"Changed Type"'
]

m_map = {
    "DimDate": m_date,
    "DimCustomer": m_customer,
    "DimProduct": m_product,
    "DimLocation": m_location,
    "DimSalesChannel": m_channel,
    "DimPaymentMethod": m_pm,
    "FactSales": m_sales,
    "FactReturns": m_returns
}

for t in bim_data["model"]["tables"]:
    if t["name"] in m_map:
        t["partitions"][0]["source"]["expression"] = m_map[t["name"]]

with open(bim_file, "w", encoding="utf-8") as f:
    json.dump(bim_data, f, indent=2)

print(f"Successfully updated model.bim (Removed structured dataSources, added FolderPath parameter expression).")
