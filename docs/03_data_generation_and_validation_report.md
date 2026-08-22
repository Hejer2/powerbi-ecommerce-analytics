# Phase 3: Synthetic Data Generation & Automated Validation Report (Audited)
# Project: E-Commerce Business Intelligence & Sales Analytics
**Document Version:** 1.1 (Final Phase 3 Audit)  
**Phase:** 03 — Synthetic Data Generation & Data Quality Assurance  
**Status:** Completed, Audited & Validated (Pending Phase 3 Sign-Off)

---

## 1. Executive Summary

In **Phase 3**, the production-grade synthetic dataset for *Apex Retail Group* was generated in raw CSV format under `c:\Users\user\.gemini\antigravity\scratch\BI\data\raw\`.
* Total Records Generated: **78,717 rows** across 8 structured raw CSV files.
* Time Horizon: **2023-01-01 to 2025-12-31** (3 continuous calendar years, 1,096 days).
* Automated Programmatic Validation: **42 out of 42 assertions passed (100% success rate)**.

---

## 2. Table Summary & RAW vs. Analytical Record Distinction

| Table Name | File Name | RAW Row Count | Analytical Row Count (Post-ETL) | Primary Key (PK) | Grain & Business Role |
| :--- | :--- | :---: | :---: | :--- | :--- |
| **`DimDate`** | `raw_dim_date.csv` | **1,096** | **1,096** | `DateKey` (PK) | 3-year continuous Gregorian calendar hierarchy (2023–2025). |
| **`DimCustomer`** | `raw_dim_customer.csv` | **10,000** | **10,000** | `CustomerKey` (PK) | 10,000 customer accounts (95% B2C, 5% B2B; email excluded in model). |
| **`DimProduct`** | `raw_dim_product.csv` | **80** | **80** | `ProductKey` (PK) | 80 SKUs across 4 categories and 16 subcategories. |
| **`DimLocation`** | `raw_dim_location.csv` | **50** | **50** | `LocationKey` (PK) | 50 cities/postal code combinations across North America & Europe. |
| **`DimSalesChannel`** | `raw_dim_sales_channel.csv`| **4** | **4** | `ChannelKey` (PK) | `Website`, `Mobile App`, `B2B Wholesale`, `Affiliate`. |
| **`DimPaymentMethod`**| `raw_dim_payment_method.csv`| **5** | **5** | `PaymentMethodKey` (PK) | `Credit Card`, `Debit Card`, `PayPal`, `BNPL (Klarna)`, `Bank Transfer`. |
| **`FactSales`** | `raw_fact_sales.csv` | **63,220** | **59,472** | `SalesKey` (PK) | **RAW:** 63,220 rows (59,472 Completed, 2,299 Cancelled, 1,449 Processing).<br>**Analytical:** 59,472 Completed rows after ETL filtering. |
| **`FactReturns`** | `raw_fact_returns.csv` | **4,282** | **4,282** | `ReturnKey` (PK) | 4,282 verified return lines (~7.2% return rate). |

---

## 3. Key Audit & Methodological Clarifications

1. **Assertion Count Verification:** Exactly **42 explicit validation assertions** are evaluated in `scripts/validate_data.py`, and all 42 passed (100% success).
2. **RAW vs. Analytical FactSales Distinction:**
   - **`FactSales (RAW)`:** Contains 63,220 transactional records, including operational states (`Cancelled` and `Processing`).
   - **`FactSales (Analytical)`:** In Phase 4 Power Query ETL, filtering `OrderStatus = "Completed"` yields exactly **59,472 completed sales rows**.
3. **Financial Reconciliation Scope:** The mathematical reconciliation test ($Gross - Discount = Net; Net - COGS = GrossProfit$) is explicitly documented as **RAW FactSales Financial Reconciliation**, verifying that even before filtering, every single transaction in the source data is mathematically consistent.
4. **Returns-to-Sales Line Uniqueness & Mapping:**
   - Within `FactSales`, each `(OrderID, ProductKey)` combination is unique per order (verified by assertion #15).
   - This guarantees that `FactReturns` can deterministically reference the exact sales line using `OrderID` and `ProductKey` without needing a direct relationship between `FactSales` and `FactReturns` in Power BI.
5. **Return Date Sequence Rule:**
   - The date rule is verified and standardized strictly as: **`ReturnDate > OrderDate`** (every return occurs strictly 3 to 25 days after the original order date, with zero returns on or before the order date).

---

## 4. Complete Audit Log (42/42 Assertions Passed)

### 4.1 Row Count Assertions (9 Assertions)
1. `DimDate Row Count == 1096` **[PASS]**
2. `DimCustomer Row Count == 10000` **[PASS]**
3. `DimProduct Row Count == 80` **[PASS]**
4. `DimLocation Row Count == 50` **[PASS]**
5. `DimSalesChannel Row Count == 4` **[PASS]**
6. `DimPaymentMethod Row Count == 5` **[PASS]**
7. `FactSales RAW Row Count == 63220` **[PASS]**
8. `FactReturns Row Count == 4282` **[PASS]**
9. `FactSales Analytical Completed Target Row Count == 59472` **[PASS]**

### 4.2 Uniqueness & Key Assertions (15 Assertions)
10. `DimDate[DateKey]` Uniqueness **[PASS]**
11. `DimCustomer[CustomerKey]` Uniqueness **[PASS]**
12. `DimCustomer[CustomerID]` Uniqueness **[PASS]**
13. `DimProduct[ProductKey]` Uniqueness **[PASS]**
14. `DimProduct[ProductID]` Uniqueness **[PASS]**
15. `DimProduct[SKU]` Uniqueness **[PASS]**
16. `DimLocation[LocationKey]` Uniqueness **[PASS]**
17. `DimLocation[LocationID]` Uniqueness **[PASS]**
18. `DimSalesChannel[ChannelKey]` Uniqueness **[PASS]**
19. `DimPaymentMethod[PaymentMethodKey]` Uniqueness **[PASS]**
20. `FactSales[SalesKey]` Uniqueness **[PASS]**
21. `FactReturns[ReturnKey]` Uniqueness **[PASS]**
22. `FactReturns[ReturnID]` Uniqueness **[PASS]**
23. `FactSales Composite (OrderID + OrderLineNumber)` Uniqueness **[PASS]**
24. `FactSales (OrderID + ProductKey)` Uniqueness per Order Line **[PASS]**

### 4.3 Referential Integrity Assertions (11 Assertions - Zero Orphans)
25. `FactSales -> DimDate[DateKey]` (0 orphans / 63,220) **[PASS]**
26. `FactSales -> DimCustomer[CustomerKey]` (0 orphans / 63,220) **[PASS]**
27. `FactSales -> DimProduct[ProductKey]` (0 orphans / 63,220) **[PASS]**
28. `FactSales -> DimLocation[LocationKey]` (0 orphans / 63,220) **[PASS]**
29. `FactSales -> DimSalesChannel[ChannelKey]` (0 orphans / 63,220) **[PASS]**
30. `FactSales -> DimPaymentMethod[PaymentMethodKey]` (0 orphans / 63,220) **[PASS]**
31. `FactReturns -> DimDate[DateKey]` (0 orphans / 4,282) **[PASS]**
32. `FactReturns -> DimCustomer[CustomerKey]` (0 orphans / 4,282) **[PASS]**
33. `FactReturns -> DimProduct[ProductKey]` (0 orphans / 4,282) **[PASS]**
34. `FactReturns -> DimLocation[LocationKey]` (0 orphans / 4,282) **[PASS]**
35. `FactReturns -> DimSalesChannel[ChannelKey]` (0 orphans / 4,282) **[PASS]**

### 4.4 Financial & Integrity Assertions (7 Assertions)
36. `RAW FactSales Financial Reconciliation` ($Gross - Discount = Net; Net - COGS = Profit$) **[PASS]**
37. `FactReturns Completed Order Lineage` (100% of returns map to completed sales) **[PASS]**
38. `FactReturns Date Sequence Rule (ReturnDate > OrderDate)` (100% return lag 3–25 days) **[PASS]**
39. `FactReturns Aggregate Quantity Rule` ($\sum ReturnQty \le \sum SoldQty$) **[PASS]**
40. `Mandatory Field Null Value Checks` (0 nulls across all datasets) **[PASS]**
41. `Repeat Customer Rate Sanity` (36.75% within benchmark 25%–50%) **[PASS]**
42. `Completed Sales Net Revenue Sanity` ($8,320,426.53 completed revenue) **[PASS]**
