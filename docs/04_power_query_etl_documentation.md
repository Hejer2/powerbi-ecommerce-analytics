# Power Query ETL & Data Cleaning Documentation (Phase 4 - Audited)
# Project: E-Commerce Business Intelligence & Sales Analytics
**Document Version:** 1.1 (Audited Phase 4)  
**Phase:** 04 — Power Query ETL Pipeline & Data Cleaning  
**Status:** Completed & Validated (Pending Phase 4 Sign-Off)

---

## 1. Important Technical & Environmental Distinctions

To ensure professional technical precision and prevent semantic ambiguity, this project strictly distinguishes between three layers of execution:

1. **Python ETL Simulation & Local Verification:**
   * Automated Python scripts ([`scripts/etl_pipeline.py`](file:///c:/Users/user/.gemini/antigravity/scratch/BI/scripts/etl_pipeline.py) and [`scripts/validate_etl.py`](file:///c:/Users/user/.gemini/antigravity/scratch/BI/scripts/validate_etl.py)) executed locally to simulate the exact logic of the Power Query M transformation engine, generating clean analytical benchmark datasets under `data/processed/`.
2. **Power Query M Implementation:**
   * The production-ready M Language scripts documented below, structured with a parameterized `FolderPath`, designed to be copied directly into the Advanced Editor of Power BI Desktop.
3. **Power BI Desktop Execution:**
   * The actual in-memory loading, VertiPaq compression, relational modeling, and DAX calculation execution that takes place inside Power BI Desktop once the queries are loaded.

---

## 2. Table Summary, Row Counts & Column Operations

### 2.1 Deterministic Volume & FactReturns Explanation
* **Deterministic Seed:** The synthetic data generator uses a fixed seed (`random.seed(101)`). Every repeated execution deterministically generates identical datasets.
* **`FactReturns` Volume Calibration (4,282 Rows):** In the final Phase 3 audit, completed sales after December 5, 2025 were excluded from return eligibility to strictly enforce the $\text{ReturnDate} > \text{OrderDate}$ rule (minimum 3 days lag within the 2023–2025 calendar). This calibrated the return volume to exactly **4,282 rows** (~7.2% return rate), which is 100% deterministic and preserved through Phase 4.

| Table Name | RAW Rows | Analytical Rows (Post-ETL) | Filtered Out Rows | Columns In RAW | Columns in Model | Column Transformations & Exclusions |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **`DimDate`** | **1,096** | **1,096** | 0 | 12 | 12 | Types enforced; 3 full calendar years preserved. |
| **`DimCustomer`** | **10,000** | **10,000** | 0 | 11 | **10** | **`Email` removed** (privacy/GDPR & memory optimization). Text trimmed; dates normalized. |
| **`DimProduct`** | **80** | **80** | 0 | 10 | 10 | `Category` casing normalized via `Text.Proper`. Numeric types enforced. |
| **`DimLocation`** | **50** | **50** | 0 | 7 | 7 | Geographic fields trimmed; `PostalCode` stored strictly as Text. |
| **`DimSalesChannel`**| **4** | **4** | 0 | 4 | 4 | 4 approved channels preserved (`Website`, `Mobile App`, `B2B Wholesale`, `Affiliate`). |
| **`DimPaymentMethod`**| **5** | **5** | 0 | 4 | 4 | 5 approved payment methods preserved. |
| **`FactSales`** | **63,220** | **59,472** | **3,748** | 19 | **18** | **`OrderStatus` trimmed & normalized to Title Case, then filtered for `"Completed"` (excluding 2,299 Cancelled, 1,449 Processing). `OrderStatus` removed after filtering.** |
| **`FactReturns`** | **4,282** | **4,282** | 0 | 11 | 11 | 4,282 return lines verified. `PaymentMethodKey` excluded. |
| **Total** | **78,717** | **74,969** | **3,748** | — | — | **Pure Star Schema ready for Power BI modeling.** |

---

## 3. Detailed Power Query M Code Queries

In Power BI, a single parameter `FolderPath` is defined to make the queries fully dynamic:
```powerquery
// Parameter: FolderPath
"C:\Users\user\.gemini\antigravity\scratch\BI\data\raw" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]
```

### 3.1 `DimDate`
```powerquery
let
    Source = Csv.Document(File.Contents(FolderPath & "\raw_dim_date.csv"), [Delimiter=",", Columns=12, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    #"Promoted Headers" = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    #"Changed Type" = Table.TransformColumnTypes(#"Promoted Headers",{
        {"DateKey", Int64.Type},
        {"FullDate", type date},
        {"Year", Int64.Type},
        {"YearQuarter", type text},
        {"Quarter", Int64.Type},
        {"MonthNumber", Int64.Type},
        {"MonthName", type text},
        {"MonthYear", type text},
        {"DayOfMonth", Int64.Type},
        {"DayOfWeekNumber", Int64.Type},
        {"DayOfWeekName", type text},
        {"IsWeekend", type logical}
    })
in
    #"Changed Type"
```

### 3.2 `DimCustomer`
```powerquery
let
    Source = Csv.Document(File.Contents(FolderPath & "\raw_dim_customer.csv"), [Delimiter=",", Columns=11, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    #"Promoted Headers" = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    #"Removed Email Column" = Table.RemoveColumns(#"Promoted Headers", {"Email"}),
    #"Trimmed Text" = Table.TransformColumns(#"Removed Email Column",{
        {"CustomerID", Text.Trim, type text},
        {"FirstName", Text.Trim, type text},
        {"LastName", Text.Trim, type text},
        {"FullName", Text.Trim, type text},
        {"Gender", Text.Trim, type text},
        {"AgeGroup", Text.Trim, type text},
        {"CustomerType", Text.Trim, type text}
    }),
    #"Normalized RegistrationDate" = Table.TransformColumns(#"Trimmed Text", {
        {"RegistrationDate", each Date.From(Text.Replace(_, "/", "-")), type date}
    }),
    #"Changed Type" = Table.TransformColumnTypes(#"Normalized RegistrationDate",{
        {"CustomerKey", Int64.Type},
        {"CustomerID", type text},
        {"FirstName", type text},
        {"LastName", type text},
        {"FullName", type text},
        {"Gender", type text},
        {"Age", Int64.Type},
        {"AgeGroup", type text},
        {"CustomerType", type text},
        {"RegistrationDate", type date}
    })
in
    #"Changed Type"
```

### 3.3 `DimProduct`
* **Decision on `Text.Proper`:** Applied to `Category` to standardize raw casing (e.g., `"consumer electronics"` $\rightarrow$ `"Consumer Electronics"`). This is suitable for our 4 standardized English categories (`Consumer Electronics`, `Home & Living`, `Apparel & Footwear`, `Health & Personal Care`).
```powerquery
let
    Source = Csv.Document(File.Contents(FolderPath & "\raw_dim_product.csv"), [Delimiter=",", Columns=10, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    #"Promoted Headers" = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    #"Trimmed Text" = Table.TransformColumns(#"Promoted Headers",{
        {"ProductID", Text.Trim, type text},
        {"SKU", Text.Trim, type text},
        {"ProductName", Text.Trim, type text},
        {"Subcategory", Text.Trim, type text},
        {"Brand", Text.Trim, type text},
        {"PriceTier", Text.Trim, type text}
    }),
    #"Standardized Category Casing" = Table.TransformColumns(#"Trimmed Text",{
        {"Category", each Text.Proper(Text.Trim(_)), type text}
    }),
    #"Changed Type" = Table.TransformColumnTypes(#"Standardized Category Casing",{
        {"ProductKey", Int64.Type},
        {"ProductID", type text},
        {"SKU", type text},
        {"ProductName", type text},
        {"Category", type text},
        {"Subcategory", type text},
        {"Brand", type text},
        {"UnitCost", Currency.Type},
        {"StandardUnitPrice", Currency.Type},
        {"PriceTier", type text}
    })
in
    #"Changed Type"
```

### 3.4 `DimLocation`
```powerquery
let
    Source = Csv.Document(File.Contents(FolderPath & "\raw_dim_location.csv"), [Delimiter=",", Columns=7, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    #"Promoted Headers" = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    #"Trimmed Text" = Table.TransformColumns(#"Promoted Headers",{
        {"LocationID", Text.Trim, type text},
        {"City", Text.Trim, type text},
        {"StateProvince", Text.Trim, type text},
        {"Country", Text.Trim, type text},
        {"Region", Text.Trim, type text},
        {"PostalCode", Text.Trim, type text}
    }),
    #"Changed Type" = Table.TransformColumnTypes(#"Trimmed Text",{
        {"LocationKey", Int64.Type},
        {"LocationID", type text},
        {"City", type text},
        {"StateProvince", type text},
        {"Country", type text},
        {"Region", type text},
        {"PostalCode", type text}
    })
in
    #"Changed Type"
```

### 3.5 `DimSalesChannel` & `DimPaymentMethod`
```powerquery
// DimSalesChannel
let
    Source = Csv.Document(File.Contents(FolderPath & "\raw_dim_sales_channel.csv"), [Delimiter=",", Columns=4, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    #"Promoted Headers" = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    #"Trimmed Text" = Table.TransformColumns(#"Promoted Headers",{{"ChannelID", Text.Trim}, {"ChannelName", Text.Trim}, {"ChannelType", Text.Trim}}),
    #"Changed Type" = Table.TransformColumnTypes(#"Trimmed Text",{
        {"ChannelKey", Int64.Type},
        {"ChannelID", type text},
        {"ChannelName", type text},
        {"ChannelType", type text}
    })
in
    #"Changed Type"

// DimPaymentMethod
let
    Source = Csv.Document(File.Contents(FolderPath & "\raw_dim_payment_method.csv"), [Delimiter=",", Columns=4, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    #"Promoted Headers" = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    #"Trimmed Text" = Table.TransformColumns(#"Promoted Headers",{{"PaymentMethodID", Text.Trim}, {"PaymentMethodName", Text.Trim}, {"PaymentCategory", Text.Trim}}),
    #"Changed Type" = Table.TransformColumnTypes(#"Trimmed Text",{
        {"PaymentMethodKey", Int64.Type},
        {"PaymentMethodID", type text},
        {"PaymentMethodName", type text},
        {"PaymentCategory", type text}
    })
in
    #"Changed Type"
```

### 3.6 `FactSales` (Robust Normalization & Filtering)
```powerquery
let
    Source = Csv.Document(File.Contents(FolderPath & "\raw_fact_sales.csv"), [Delimiter=",", Columns=19, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    #"Promoted Headers" = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    #"Trimmed OrderID" = Table.TransformColumns(#"Promoted Headers",{{"OrderID", Text.Trim, type text}}),
    #"Normalized OrderStatus" = Table.TransformColumns(#"Trimmed OrderID",{{"OrderStatus", each Text.Proper(Text.Trim(_)), type text}}),
    #"Filtered Completed Orders" = Table.SelectRows(#"Normalized OrderStatus", each ([OrderStatus] = "Completed")),
    #"Removed OrderStatus Column" = Table.RemoveColumns(#"Filtered Completed Orders",{"OrderStatus"}),
    #"Changed Type" = Table.TransformColumnTypes(#"Removed OrderStatus Column",{
        {"SalesKey", Int64.Type},
        {"OrderID", type text},
        {"OrderLineNumber", Int64.Type},
        {"OrderDateKey", Int64.Type},
        {"CustomerKey", Int64.Type},
        {"ProductKey", Int64.Type},
        {"ShippingLocationKey", Int64.Type},
        {"ChannelKey", Int64.Type},
        {"PaymentMethodKey", Int64.Type},
        {"Quantity", Int64.Type},
        {"UnitPrice", Currency.Type},
        {"UnitCost", Currency.Type},
        {"DiscountRate", Percentage.Type},
        {"GrossRevenue", Currency.Type},
        {"DiscountAmount", Currency.Type},
        {"NetRevenue", Currency.Type},
        {"COGS", Currency.Type},
        {"GrossProfit", Currency.Type}
    })
in
    #"Changed Type"
```

### 3.7 `FactReturns`
```powerquery
let
    Source = Csv.Document(File.Contents(FolderPath & "\raw_fact_returns.csv"), [Delimiter=",", Columns=11, Encoding=65001, QuoteStyle=QuoteStyle.None]),
    #"Promoted Headers" = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    #"Trimmed Text" = Table.TransformColumns(#"Promoted Headers",{
        {"ReturnID", Text.Trim, type text},
        {"OrderID", Text.Trim, type text},
        {"ReturnReason", Text.Trim, type text}
    }),
    #"Changed Type" = Table.TransformColumnTypes(#"Trimmed Text",{
        {"ReturnKey", Int64.Type},
        {"ReturnID", type text},
        {"OrderID", type text},
        {"ReturnDateKey", Int64.Type},
        {"CustomerKey", Int64.Type},
        {"ProductKey", Int64.Type},
        {"ShippingLocationKey", Int64.Type},
        {"ChannelKey", Int64.Type},
        {"ReturnQuantity", Int64.Type},
        {"RefundAmount", Currency.Type},
        {"ReturnReason", type text}
    })
in
    #"Changed Type"
```

---

## 4. Post-ETL Validation Results (Exact Arithmetic Breakdown)

The post-ETL validation script [`scripts/validate_etl.py`](file:///c:/Users/user/.gemini/antigravity/scratch/BI/scripts/validate_etl.py) executed exactly **42 distinct programmatic assertions**:

$$\text{Total Assertions} = 8 + 3 + 14 + 11 + 1 + 3 + 2 = 42$$

### Detailed Breakdown:
1. **Row Count Checks (8 Assertions):**
   - `DimDate` = 1,096 **[PASS]**
   - `DimCustomer` = 10,000 **[PASS]**
   - `DimProduct` = 80 **[PASS]**
   - `DimLocation` = 50 **[PASS]**
   - `DimSalesChannel` = 4 **[PASS]**
   - `DimPaymentMethod` = 5 **[PASS]**
   - `FactSales` = 59,472 **[PASS]**
   - `FactReturns` = 4,282 **[PASS]**
2. **Schema & Column Exclusion Checks (3 Assertions):**
   - `Email` excluded from `DimCustomer` **[PASS]**
   - `OrderStatus` excluded from `FactSales` **[PASS]**
   - `PaymentMethodKey` excluded from `FactReturns` **[PASS]**
3. **Uniqueness & Primary Key Checks (14 Assertions):**
   - `DimDate[DateKey]` **[PASS]**
   - `DimCustomer[CustomerKey]` **[PASS]**
   - `DimCustomer[CustomerID]` **[PASS]**
   - `DimProduct[ProductKey]` **[PASS]**
   - `DimProduct[ProductID]` **[PASS]**
   - `DimProduct[SKU]` **[PASS]**
   - `DimLocation[LocationKey]` **[PASS]**
   - `DimLocation[LocationID]` **[PASS]**
   - `DimSalesChannel[ChannelKey]` **[PASS]**
   - `DimPaymentMethod[PaymentMethodKey]` **[PASS]**
   - `FactSales[SalesKey]` **[PASS]**
   - `FactReturns[ReturnKey]` **[PASS]**
   - `FactReturns[ReturnID]` **[PASS]**
   - `FactSales Composite (OrderID + OrderLineNumber)` **[PASS]**
4. **Referential Integrity Checks (11 Assertions - Zero Orphans):**
   - 6 foreign key checks for `FactSales` **[PASS]**
   - 5 foreign key checks for `FactReturns` **[PASS]**
5. **Analytical Financial Reconciliation (1 Assertion):**
   - 0 formula errors across 59,472 completed transactions **[PASS]**
6. **Returns Integrity Checks (3 Assertions):**
   - Lineage to completed sales **[PASS]**
   - $\text{ReturnDate} > \text{OrderDate}$ sequence **[PASS]**
   - $\sum \text{ReturnQuantity} \le \sum \text{SoldQuantity}$ aggregate constraint **[PASS]**
7. **Data Quality & Cleanliness Checks (2 Assertions):**
   - Text whitespace cleanliness (`Text.Trim`) **[PASS]**
   - Category casing standardization (`Text.Proper`) **[PASS]**

**Result:** **All 42 assertions passed with 100% success.**
