# Data Modeling, Relationships & DAX Calculation Engine Documentation (Phase 5)
# Project: E-Commerce Business Intelligence & Sales Analytics
**Document Version:** 1.0  
**Phase:** 05 — Data Modeling, Star Schema Configuration & DAX Calculation Engine  
**Status:** Completed & Validated (Pending Phase 5 Sign-Off)

---

## 1. Relational Model Architecture & Star Schema Configuration

The relational data model follows a **Pure Kimball Star Schema** with shared **Conformed Dimensions (Bus Matrix Architecture)**.

### 1.1 Model Summary Statistics
* **Fact Tables:** 2 (`FactSales`, `FactReturns`)
* **Dimension Tables:** 6 (`DimDate`, `DimCustomer`, `DimProduct`, `DimLocation`, `DimSalesChannel`, `DimPaymentMethod`)
* **Dedicated Measure Table:** 1 (`_Measures`)
* **Total Active Relationships:** **11 Relationships**
* **Relationship Cardinality:** **100% One-to-Many (`1:*`)**
* **Cross-Filter Direction:** **100% Single Direction (`Dimension -> Fact`)**
* **Fact-to-Fact Relationships:** **Zero (`0`)**
* **Bi-Directional Relationships:** **Zero (`0`)**

---

## 2. Complete Relationship Matrix (11 Active Relationships)

| No. | Primary Table (1 - Side) | Primary Key (PK) | Foreign Table (* - Side) | Foreign Key (FK) | Cardinality | Filter Direction | Relationship Role & Business Context |
| :---: | :--- | :--- | :--- | :--- | :---: | :---: | :--- |
| **1** | `DimDate` | `DateKey` | `FactSales` | `OrderDateKey` | `1:*` | Single (`Dim -> Fact`) | Filters sales by transaction order date. |
| **2** | `DimCustomer` | `CustomerKey` | `FactSales` | `CustomerKey` | `1:*` | Single (`Dim -> Fact`) | Filters sales by customer demographics/type. |
| **3** | `DimProduct` | `ProductKey` | `FactSales` | `ProductKey` | `1:*` | Single (`Dim -> Fact`) | Filters sales by product catalog hierarchy. |
| **4** | `DimLocation` | `LocationKey` | `FactSales` | `ShippingLocationKey`| `1:*` | Single (`Dim -> Fact`) | Filters sales by delivery/shipping location. |
| **5** | `DimSalesChannel`| `ChannelKey` | `FactSales` | `ChannelKey` | `1:*` | Single (`Dim -> Fact`) | Filters sales by purchasing channel. |
| **6** | `DimPaymentMethod`| `PaymentMethodKey`| `FactSales` | `PaymentMethodKey` | `1:*` | Single (`Dim -> Fact`) | Filters sales by payment instrument. |
| **7** | `DimDate` | `DateKey` | `FactReturns` | `ReturnDateKey` | `1:*` | Single (`Dim -> Fact`) | Filters returns by actual return date. |
| **8** | `DimCustomer` | `CustomerKey` | `FactReturns` | `CustomerKey` | `1:*` | Single (`Dim -> Fact`) | Conformed filter for customer returns. |
| **9** | `DimProduct` | `ProductKey` | `FactReturns` | `ProductKey` | `1:*` | Single (`Dim -> Fact`) | Conformed filter for returned product lines. |
| **10**| `DimLocation` | `LocationKey` | `FactReturns` | `ShippingLocationKey`| `1:*` | Single (`Dim -> Fact`) | Conformed filter for return geography. |
| **11**| `DimSalesChannel`| `ChannelKey` | `FactReturns` | `ChannelKey` | `1:*` | Single (`Dim -> Fact`) | Conformed filter for return channels. |

---

## 3. Dedicated `_Measures` Table Architecture

All DAX calculations are centralized inside a dedicated disconnected table named `_Measures`.
* **Power BI Setup Query:**
```powerquery
// Dedicated Measure Table in Power Query
let
    Source = Table.FromRows(Json.Document(Binary.Decompress(Binary.FromText("i44FAA==", BinaryEncoding.Base64), Compression.Deflate)), let _t = ((type nullable text) meta [Serialized.Text = true]) in type table [Column1 = _t]),
    #"Changed Type" = Table.TransformColumnTypes(Source,{{"Column1", type text}})
in
    #"Changed Type"
```
*(Once the first DAX measure is added to `_Measures`, `Column1` is hidden/deleted, converting the table into a pure measure container at the top of the Fields pane).*

---

## 4. Comprehensive DAX Measure Library (32 Explicit Measures across 9 Display Folders)

### 📁 Folder 01: `01 Financial & Sales`

#### 1. `[Gross Revenue]`
* **Business Definition:** Total sales amount before any promotional discounts.
* **DAX Formula:**
```dax
Gross Revenue = 
SUM ( FactSales[GrossRevenue] )
```
* **Format:** Currency (`$#,##0.00`)

#### 2. `[Discount Amount]`
* **Business Definition:** Total dollar value of promotional discounts granted.
* **DAX Formula:**
```dax
Discount Amount = 
SUM ( FactSales[DiscountAmount] )
```
* **Format:** Currency (`$#,##0.00`)

#### 3. `[Net Revenue]`
* **Business Definition:** Actual realized revenue earned after deducting discounts.
* **DAX Formula:**
```dax
Net Revenue = 
SUM ( FactSales[NetRevenue] )
```
* **Format:** Currency (`$#,##0.00`)

#### 4. `[COGS]`
* **Business Definition:** Direct Cost of Goods Sold associated with completed sales.
* **DAX Formula:**
```dax
COGS = 
SUM ( FactSales[COGS] )
```
* **Format:** Currency (`$#,##0.00`)

#### 5. `[Gross Profit]`
* **Business Definition:** Direct gross profit realized ($\text{Net Revenue} - \text{COGS}$).
* **DAX Formula:**
```dax
Gross Profit = 
[Net Revenue] - [COGS]
```
* **Format:** Currency (`$#,##0.00`)

#### 6. `[Gross Margin %]`
* **Business Definition:** Proportion of net revenue retained as gross profit.
* **DAX Formula:**
```dax
Gross Margin % = 
DIVIDE ( [Gross Profit], [Net Revenue], 0 )
```
* **Format:** Percentage (`0.0%`)

---

### 📁 Folder 02: `02 Volume & Orders`

#### 7. `[Orders]`
* **Business Definition:** Total count of completed, unique customer orders.
* **DAX Formula:**
```dax
Orders = 
DISTINCTCOUNT ( FactSales[OrderID] )
```
* **Format:** Whole Number (`#,##0`)

#### 8. `[Order Lines]`
* **Business Definition:** Total count of individual SKU lines across completed orders.
* **DAX Formula:**
```dax
Order Lines = 
COUNTROWS ( FactSales )
```
* **Format:** Whole Number (`#,##0`)

#### 9. `[Units Sold]`
* **Business Definition:** Total physical units of merchandise sold.
* **DAX Formula:**
```dax
Units Sold = 
SUM ( FactSales[Quantity] )
```
* **Format:** Whole Number (`#,##0`)

#### 10. `[Average Order Value (AOV)]`
* **Business Definition:** Average net revenue generated per completed order.
* **DAX Formula:**
```dax
Average Order Value = 
DIVIDE ( [Net Revenue], [Orders], 0 )
```
* **Format:** Currency (`$#,##0.00`)

#### 11. `[Average Basket Size]`
* **Business Definition:** Average number of physical items per order.
* **DAX Formula:**
```dax
Average Basket Size = 
DIVIDE ( [Units Sold], [Orders], 0 )
```
* **Format:** Decimal Number (`0.0`)

---

### 📁 Folder 03: `03 Pricing & Cost Dynamics`

#### 12. `[Average Selling Price (ASP)]`
* **Business Definition:** Average gross unit selling price realized across sold items (Non-Additive weighted metric).
* **DAX Formula:**
```dax
Average Selling Price = 
DIVIDE ( [Gross Revenue], [Units Sold], 0 )
```
* **Format:** Currency (`$#,##0.00`)

#### 13. `[Average Unit Cost]`
* **Business Definition:** Average acquisition cost per unit sold (Non-Additive weighted metric).
* **DAX Formula:**
```dax
Average Unit Cost = 
DIVIDE ( [COGS], [Units Sold], 0 )
```
* **Format:** Currency (`$#,##0.00`)

#### 14. `[Weighted Discount Rate %]`
* **Business Definition:** True overall discount percentage realized on gross merchandise value.
* **DAX Formula:**
```dax
Weighted Discount Rate % = 
DIVIDE ( [Discount Amount], [Gross Revenue], 0 )
```
* **Format:** Percentage (`0.0%`)

---

### 📁 Folder 04: `04 Customer Performance`

#### 15. `[Active Customers]`
* **Business Definition:** Count of unique registered customers with completed orders in the active filter context.
* **DAX Formula:**
```dax
Active Customers = 
DISTINCTCOUNT ( FactSales[CustomerKey] )
```
* **Format:** Whole Number (`#,##0`)

#### 16. `[Repeat Customers]`
* **Business Definition:** Count of active customers in the current filter context who placed 2 or more completed orders.
* **DAX Formula:**
```dax
Repeat Customers = 
COUNTROWS (
    FILTER (
        VALUES ( FactSales[CustomerKey] ),
        [Orders] >= 2
    )
)
```
* **Format:** Whole Number (`#,##0`)

#### 17. `[Repeat Customer Rate %]`
* **Business Definition:** Proportion of active customers who are repeat buyers.
* **DAX Formula:**
```dax
Repeat Customer Rate % = 
DIVIDE ( [Repeat Customers], [Active Customers], 0 )
```
* **Format:** Percentage (`0.0%`)

#### 18. `[Customer Revenue]`
* **Business Definition:** Average net revenue contribution per active customer.
* **DAX Formula:**
```dax
Customer Revenue = 
DIVIDE ( [Net Revenue], [Active Customers], 0 )
```
* **Format:** Currency (`$#,##0.00`)

#### 19. `[Orders per Customer]`
* **Business Definition:** Average order purchase frequency per active customer.
* **DAX Formula:**
```dax
Orders per Customer = 
DIVIDE ( [Orders], [Active Customers], 0 )
```
* **Format:** Decimal Number (`0.0`)

---

### 📁 Folder 05: `05 Returns & Refunds`

#### 20. `[Return Quantity]`
* **Business Definition:** Total physical units returned by customers.
* **DAX Formula:**
```dax
Return Quantity = 
SUM ( FactReturns[ReturnQuantity] )
```
* **Format:** Whole Number (`#,##0`)

#### 21. `[Refund Amount]`
* **Business Definition:** Total monetary dollar refunds issued to customers.
* **DAX Formula:**
```dax
Refund Amount = 
SUM ( FactReturns[RefundAmount] )
```
* **Format:** Currency (`$#,##0.00`)

#### 22. `[Return Rate % (Units)]`
* **Business Definition:** Ratio of returned items to sold items.
* **DAX Formula:**
```dax
Return Rate % (Units) = 
DIVIDE ( [Return Quantity], [Units Sold], 0 )
```
* **Format:** Percentage (`0.0%`)

#### 23. `[Net Realized Revenue]`
* **Business Definition:** True net top-line revenue after deducting customer refunds ($\text{Net Revenue} - \text{Refund Amount}$).
* **DAX Formula:**
```dax
Net Realized Revenue = 
[Net Revenue] - [Refund Amount]
```
* **Format:** Currency (`$#,##0.00`)

---

### 📁 Folder 06: `06 Time Intelligence - YoY`

#### 24. `[Net Revenue PY]`
* **Business Definition:** Net Revenue generated in the same period of the prior year.
* **DAX Formula:**
```dax
Net Revenue PY = 
CALCULATE (
    [Net Revenue],
    SAMEPERIODLASTYEAR ( DimDate[FullDate] )
)
```
* **Format:** Currency (`$#,##0.00`)

#### 25. `[YoY Net Revenue Growth]`
* **Business Definition:** Dollar change in net revenue compared to the prior year.
* **DAX Formula:**
```dax
YoY Net Revenue Growth = 
IF (
    NOT ISBLANK ( [Net Revenue PY] ),
    [Net Revenue] - [Net Revenue PY]
)
```
* **Format:** Currency (`$#,##0.00`)

#### 26. `[YoY Net Revenue Growth %]`
* **Business Definition:** Percentage growth in net revenue compared to prior year.
* **DAX Formula:**
```dax
YoY Net Revenue Growth % = 
DIVIDE ( [YoY Net Revenue Growth], [Net Revenue PY], BLANK() )
```
* **Format:** Percentage (`+0.0%;-0.0%;0.0%`)

#### 27. `[Gross Profit PY]`
* **Business Definition:** Gross Profit realized in the same period of the prior year.
* **DAX Formula:**
```dax
Gross Profit PY = 
CALCULATE (
    [Gross Profit],
    SAMEPERIODLASTYEAR ( DimDate[FullDate] )
)
```
* **Format:** Currency (`$#,##0.00`)

#### 28. `[YoY Gross Profit Growth %]`
* **Business Definition:** Percentage growth in gross profit compared to prior year.
* **DAX Formula:**
```dax
YoY Gross Profit Growth % = 
VAR _PriorProfit = [GrossProfit PY]
VAR _Diff = [Gross Profit] - _PriorProfit
RETURN
    DIVIDE ( _Diff, _PriorProfit, BLANK() )
```
* **Format:** Percentage (`+0.0%;-0.0%;0.0%`)

---

### 📁 Folder 07: `07 Time Intelligence - MoM`

#### 29. `[Net Revenue PM]`
* **Business Definition:** Net revenue generated in the prior calendar month.
* **DAX Formula:**
```dax
Net Revenue PM = 
CALCULATE (
    [Net Revenue],
    DATEADD ( DimDate[FullDate], -1, MONTH )
)
```
* **Format:** Currency (`$#,##0.00`)

#### 30. `[MoM Net Revenue Growth %]`
* **Business Definition:** Month-over-Month percentage revenue pacing.
* **DAX Formula:**
```dax
MoM Net Revenue Growth % = 
VAR _PriorMonth = [Net Revenue PM]
VAR _Diff = [Net Revenue] - _PriorMonth
RETURN
    DIVIDE ( _Diff, _PriorMonth, BLANK() )
```
* **Format:** Percentage (`+0.0%;-0.0%;0.0%`)

---

### 📁 Folder 08: `08 Time Intelligence - Cumulative`

#### 31. `[YTD Net Revenue]`
* **Business Definition:** Year-to-date cumulative net revenue pacing.
* **DAX Formula:**
```dax
YTD Net Revenue = 
TOTALYTD ( [Net Revenue], DimDate[FullDate] )
```
* **Format:** Currency (`$#,##0.00`)

#### 32. `[YTD Gross Profit]`
* **Business Definition:** Year-to-date cumulative gross profit.
* **DAX Formula:**
```dax
YTD Gross Profit = 
TOTALYTD ( [Gross Profit], DimDate[FullDate] )
```
* **Format:** Currency (`$#,##0.00`)

---

## 5. Non-Additive Semantics & Best Practice Safeguards

1. **`DiscountRate` is Non-Additive:**
   - Summing discount rates ($10\% + 20\% = 30\%$) is mathematically invalid.
   - *Safeguard:* In DAX, `[Weighted Discount Rate %]` is explicitly defined as $\frac{\text{[Discount Amount]}}{\text{[Gross Revenue]}}$, computing the true weighted average discount across all filter contexts.
2. **`UnitPrice` & `UnitCost` are Non-Additive:**
   - Averaging unit prices without weighting by quantity produces misleading arithmetic averages.
   - *Safeguard:* In DAX, `[Average Selling Price]` and `[Average Unit Cost]` are weighted by physical volume: $\frac{\text{[Gross Revenue]}}{\text{[Units Sold]}}$ and $\frac{\text{[COGS]}}{\text{[Units Sold]}}$.
3. **Date Table Marking (`DimDate`):**
   - In Power BI Desktop, `DimDate` must be marked as the official Date Table (`Mark as Date Table` on `DimDate[FullDate]`), enabling internal Time Intelligence optimizations.

---

## 6. Programmatic Verification & Benchmark Values

The validation script [`scripts/validate_dax_logic.py`](file:///c:/Users/user/.gemini/antigravity/scratch/BI/scripts/validate_dax_logic.py) computed the benchmark values on the processed analytical layer:

* **Total Completed Gross Revenue:** **$8,809,792.86**
* **Total Completed Discounts:** **$489,366.33**
* **Total Completed Net Revenue:** **$8,320,426.53**
* **Total Cost of Goods Sold (COGS):** **$3,901,517.59**
* **Total Gross Profit:** **$4,418,908.94**
* **Overall Gross Profit Margin:** **53.11%**
* **Total Orders:** **32,273**
* **Total Units Sold:** **123,515**
* **Average Order Value (AOV):** **$257.81**
* **Average Selling Price (ASP):** **$71.33**
* **Weighted Discount Rate:** **5.55%**
* **Active Customers:** **8,164**
* **Repeat Customers:** **3,000**
* **Repeat Customer Rate:** **36.75%**
* **Returned Units:** **4,971 units**
* **Refund Dollars:** **$341,238.63**
* **Net Realized Revenue:** **$7,979,187.90**
* **Year-over-Year Growth:**
  - 2023: $2,117,888.79
  - 2024: $2,743,356.15 (+29.53% YoY)
  - 2025: $3,459,181.59 (+26.09% YoY)
