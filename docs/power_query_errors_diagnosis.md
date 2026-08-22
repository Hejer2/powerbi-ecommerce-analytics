# Root Cause Diagnostic Report: Power Query Data-Loading Errors
# Project: E-Commerce Business Intelligence & Sales Analytics
**Document Version:** 1.0 (Comprehensive Forensic Analysis)  
**Status:** Diagnosis Complete — Zero Project Modifications Applied  

---

## 1. Executive Summary & Root Cause Determination

### Problem Statement:
During dataset refresh in Power BI Desktop, three specific tables fail data loading with a 100% error rate on every row:
* **`DimProduct`:** 80 rows loaded, **80 errors** (100% error rate).
* **`FactSales`:** 59,472 rows loaded, **59,472 errors** (100% error rate).
* **`FactReturns`:** 4,282 rows loaded, **4,282 errors** (100% error rate).
* **Other Tables (`DimDate`, `DimCustomer`, `DimLocation`, `DimSalesChannel`, `DimPaymentMethod`):** 0 errors (100% success).

### Exact Root Cause:
* **Classification:** **`e) Incorrect data type conversion due to client locale/culture mismatch (Implicit French/European Client Locale vs. US-English CSV Decimal Period '.')`**.
* **Mechanism:**  
  The host Windows operating system runs under a European/French locale (`fr-FR`) where the standard decimal separator is a comma (`,`) and the period (`.`) is interpreted as a thousands separator.  
  The raw CSV source files contain standard US-formatted decimal numbers with periods (e.g., `33.94`, `129.99`, `88.99`, `0.3`).  
  In the Power Query M partitions, the step `#"Changed Type" = Table.TransformColumnTypes(...)` was called **without the optional 3rd argument specifying the source culture `en-US`**.  
  Consequently, Power Query attempts to parse strings with decimal periods using the host French regional settings, causing a fatal `DataFormat.Error: We couldn't convert to Number` on every row containing currency, decimal, or percentage fields.
* **Why the other 5 tables succeeded:**  
  `DimDate`, `DimCustomer`, `DimLocation`, `DimSalesChannel`, and `DimPaymentMethod` only contain integers (`Int64.Type`) and text (`type text`), which have identical parsing semantics across all locales. Only tables containing float, decimal, or currency columns failed.

---

## 2. Table-by-Table Deep Diagnostic Analysis

---

### 2.1 Table: `DimProduct`
* **Total Rows:** 80
* **Error Rows:** 80 (100%)
* **Failing M Step:** `#"Changed Type"` (`Table.TransformColumnTypes(#"Standardized Category", { ... })`)
* **Exact Error Message in Power Query:** `DataFormat.Error: We couldn't convert to Number. / Impossible de convertir en type Nombre.`
* **Affected Columns:**
  1. `UnitCost` (`Currency.Type`)
  2. `StandardUnitPrice` (`Currency.Type`)
* **Expected Data Type:** Fixed Decimal / Currency (`Currency.Type` / `Decimal`)
* **Actual Source Format in CSV:** String with decimal period (e.g., `'65.0'`, `'129.99'`)
* **Example Error Values from `raw_dim_product.csv`:**
  1. **Row 1 (ProductKey 1, SKU `CONS-AUD-001`):** `UnitCost = '65.0'`, `StandardUnitPrice = '129.99'`
  2. **Row 2 (ProductKey 2, SKU `CONS-AUD-002`):** `UnitCost = '45.0'`, `StandardUnitPrice = '89.99'`
  3. **Row 3 (ProductKey 3, SKU `CONS-AUD-003`):** `UnitCost = '30.0'`, `StandardUnitPrice = '59.99'`

---

### 2.2 Table: `FactSales`
* **Total Rows (Completed):** 59,472
* **Error Rows:** 59,472 (100%)
* **Failing M Step:** `#"Changed Type"` (`Table.TransformColumnTypes(#"Removed Status", { ... })`)
* **Exact Error Message in Power Query:** `DataFormat.Error: We couldn't convert to Number / Percentage.`
* **Affected Columns:**
  1. `UnitPrice` (`Currency.Type`)
  2. `UnitCost` (`Currency.Type`)
  3. `DiscountRate` (`Percentage.Type`)
  4. `GrossRevenue` (`Currency.Type`)
  5. `DiscountAmount` (`Currency.Type`)
  6. `NetRevenue` (`Currency.Type`)
  7. `COGS` (`Currency.Type`)
  8. `GrossProfit` (`Currency.Type`)
* **Expected Data Types:** `Currency.Type` and `Percentage.Type`
* **Actual Source Format in CSV:** US standard dot-decimal strings (e.g., `'33.94'`, `'13.63'`, `'0.0'`, `'0.3'`)
* **Example Error Values from `raw_fact_sales.csv`:**
  1. **Row 1 (SalesKey 1, OrderID `ORD-10001`):**  
     `UnitPrice = '33.94'`, `UnitCost = '13.63'`, `DiscountRate = '0.0'`, `GrossRevenue = '33.94'`, `NetRevenue = '33.94'`, `COGS = '13.63'`, `GrossProfit = '20.31'`
  2. **Row 2 (SalesKey 2, OrderID `ORD-10001`):**  
     `UnitPrice = '101.15'`, `UnitCost = '49.43'`, `DiscountRate = '0.0'`, `GrossRevenue = '101.15'`, `NetRevenue = '101.15'`, `COGS = '49.43'`, `GrossProfit = '51.72'`
  3. **Row 4 (SalesKey 4, OrderID `ORD-10003`):**  
     `UnitPrice = '120.08'`, `UnitCost = '57.87'`, `DiscountRate = '0.15'`, `GrossRevenue = '120.08'`, `DiscountAmount = '18.01'`, `NetRevenue = '102.07'`, `COGS = '57.87'`, `GrossProfit = '44.20'`

---

### 2.3 Table: `FactReturns`
* **Total Rows:** 4,282
* **Error Rows:** 4,282 (100%)
* **Failing M Step:** `#"Changed Type"` (`Table.TransformColumnTypes(#"Trimmed Text", { ... })`)
* **Exact Error Message in Power Query:** `DataFormat.Error: We couldn't convert to Number.`
* **Affected Column:**
  1. `RefundAmount` (`Currency.Type`)
* **Expected Data Type:** `Currency.Type`
* **Actual Source Format in CSV:** Dot-decimal string (e.g., `'88.99'`, `'26.71'`, `'60.21'`)
* **Example Error Values from `raw_fact_returns.csv`:**
  1. **Row 1 (ReturnKey 1, ReturnID `RET-5001`):** `RefundAmount = '88.99'`
  2. **Row 2 (ReturnKey 2, ReturnID `RET-5002`):** `RefundAmount = '26.71'`
  3. **Row 3 (ReturnKey 3, ReturnID `RET-5003`):** `RefundAmount = '60.21'`

---

## 3. Detailed Verification of Specific M Transformations

| Transformation Step | Query | Assessment | Finding |
| :--- | :--- | :---: | :--- |
| **`Csv.Document`** | All | **PASS** | File path, delimiter (`,`), column counts (10, 19, 11), and UTF-8 encoding are 100% correct. |
| **`Table.PromoteHeaders`** | All | **PASS** | Column headers promote properly with scalar matching. |
| **`Trimmed Text` / `Trimmed OrderID`** | All | **PASS** | Text trimming executes cleanly on string columns. |
| **`Normalized Status`** | `FactSales` | **PASS** | Status strings normalize cleanly to proper case (`Completed`). |
| **`Filtered Completed`** | `FactSales` | **PASS** | Accurately filters 63,220 raw rows to exactly 59,472 completed rows. |
| **`Removed Status`** | `FactSales` | **PASS** | `OrderStatus` column is removed cleanly. |
| **`Standardized Category`** | `DimProduct` | **PASS** | Categories standardize cleanly to proper case. |
| **`Changed Type` (Type Conversion)** | `DimProduct`, `FactSales`, `FactReturns` | **FAIL (Root Cause)** | Fails due to lack of `"en-US"` culture parameter during numeric string parsing under host French locale. |

---

## 4. Remediation Path (For Approval / Next Phase)

When authorized, the solution consists of appending `, "en-US"` to `Table.TransformColumnTypes` in the 3 affected M partitions:

* **`DimProduct`:**
  ```powerquery
  #"Changed Type" = Table.TransformColumnTypes(#"Standardized Category", {{"ProductKey", Int64.Type}, {"ProductID", type text}, {"SKU", type text}, {"ProductName", type text}, {"Category", type text}, {"Subcategory", type text}, {"Brand", type text}, {"UnitCost", Currency.Type}, {"StandardUnitPrice", Currency.Type}, {"PriceTier", type text}}, "en-US")
  ```

* **`FactSales`:**
  ```powerquery
  #"Changed Type" = Table.TransformColumnTypes(#"Removed Status", {{"SalesKey", Int64.Type}, {"OrderID", type text}, {"OrderLineNumber", Int64.Type}, {"OrderDateKey", Int64.Type}, {"CustomerKey", Int64.Type}, {"ProductKey", Int64.Type}, {"ShippingLocationKey", Int64.Type}, {"ChannelKey", Int64.Type}, {"PaymentMethodKey", Int64.Type}, {"Quantity", Int64.Type}, {"UnitPrice", Currency.Type}, {"UnitCost", Currency.Type}, {"DiscountRate", Percentage.Type}, {"GrossRevenue", Currency.Type}, {"DiscountAmount", Currency.Type}, {"NetRevenue", Currency.Type}, {"COGS", Currency.Type}, {"GrossProfit", Currency.Type}}, "en-US")
  ```

* **`FactReturns`:**
  ```powerquery
  #"Changed Type" = Table.TransformColumnTypes(#"Trimmed Text", {{"ReturnKey", Int64.Type}, {"ReturnID", type text}, {"OrderID", type text}, {"ReturnDateKey", Int64.Type}, {"CustomerKey", Int64.Type}, {"ProductKey", Int64.Type}, {"ShippingLocationKey", Int64.Type}, {"ChannelKey", Int64.Type}, {"ReturnQuantity", Int64.Type}, {"RefundAmount", Currency.Type}, {"ReturnReason", type text}}, "en-US")
  ```
