# Data Architecture & Data Dictionary Document (Phase 2 - Final Revision)
# Project: E-Commerce Business Intelligence & Sales Analytics
**Document Version:** 1.2 (Final Phase 2 Architecture)  
**Phase:** 02 — Conceptual & Logical Data Architecture  
**Status:** Under Review (Pending Final Phase 2 Sign-Off)

---

## 1. Conceptual & Logical Data Architecture Overview

The data architecture strictly adheres to **Ralph Kimball's Dimensional Modeling** standards for an enterprise analytical data warehouse in Microsoft Power BI.

### 1.1 Core Architectural Principles
* **Pure Star Schema (No Snowflaking):** Dimensions connect directly and exclusively to Fact tables. There are **no dimension-to-dimension relationships** (e.g., `DimCustomer` has no direct join to `DimLocation`).
* **Conformed Dimensions (Bus Matrix Architecture):** Both `FactSales` and `FactReturns` share standardized conformed dimensions (`DimDate`, `DimCustomer`, `DimProduct`, `DimLocation`, `DimSalesChannel`).
* **Single-Direction Filter Flow (`1:*`):** All relationships are strictly one-to-many with single-direction filter propagation (`Dimension -> Fact`). No bi-directional relationships exist.
* **Numeric Surrogate Keys:** Fast, lightweight integer keys (`DateKey`, `CustomerKey`, `ProductKey`, `ShippingLocationKey`, etc.) are used for all relationship joins to optimize Power BI's VertiPaq columnar compression engine.

---

## 2. Table Grains, Primary Keys & Uniqueness Definitions

| Table Name | Table Type | Precise Grain Definition | Natural / Business Uniqueness Key | Surrogate Primary Key (PK) |
| :--- | :--- | :--- | :--- | :--- |
| **`FactSales`** | Transaction Fact | **One row represents one product line within one completed customer order.** | `OrderID` + `OrderLineNumber` | `SalesKey` (Integer) |
| **`FactReturns`** | Transaction Fact | **One row represents one returned product line from a prior completed order.** | `ReturnID` (or `ReturnID` + `ReturnLineNumber`) | `ReturnKey` (Integer) |
| **`DimDate`** | Conformed Dimension | **One row represents one calendar day (continuous series 2023-01-01 to 2025-12-31).** | `FullDate` | `DateKey` (Integer YYYYMMDD) |
| **`DimCustomer`** | Conformed Dimension | **One row represents one unique registered customer account.** | `CustomerID` | `CustomerKey` (Integer) |
| **`DimProduct`** | Conformed Dimension | **One row represents one unique product item / Stock Keeping Unit (SKU).** | `ProductID` / `SKU` | `ProductKey` (Integer) |
| **`DimLocation`** | Conformed Dimension | **One row represents one unique geographic location/postal-code combination.** | `LocationID` | `LocationKey` (Integer) |
| **`DimSalesChannel`**| Conformed Dimension | **One row represents one standardized sales channel.** | `ChannelID` | `ChannelKey` (Integer) |
| **`DimPaymentMethod`**| Dimension (Sales-only)| **One row represents one standardized payment method instrument.** | `PaymentMethodID` | `PaymentMethodKey` (Integer) |

---

## 3. Fact Metric Classification (Additive vs. Non-Additive)

All numeric measures in `FactSales` and `FactReturns` are strictly classified to prevent incorrect aggregations:

### 3.1 `FactSales` Metric Classification
* **Additive Facts (Can be safely summed across any dimension, including Time):**
  * `Quantity`: $\sum (\text{Units Sold})$
  * `GrossRevenue`: $\sum (\text{Gross Sales Dollars})$
  * `DiscountAmount`: $\sum (\text{Discount Dollars Granted})$
  * `NetRevenue`: $\sum (\text{Realized Sales Dollars})$
  * `COGS`: $\sum (\text{Direct Product Acquisition Cost})$
  * `GrossProfit`: $\sum (\text{Realized Gross Profit})$
* **Non-Additive Facts (Cannot be summed directly; must be averaged or computed via explicit DAX ratios):**
  * `UnitPrice`: Selling price per single unit at the time of sale.
  * `UnitCost`: Acquisition cost per single unit at the time of sale.
  * `DiscountRate`: Promotional discount percentage applied ($0.00 \le \text{rate} \le 0.40$). **Strictly Non-Additive**.

### 3.2 `FactReturns` Metric Classification
* **Additive Facts:**
  * `ReturnQuantity`: $\sum (\text{Physical Units Returned})$
  * `RefundAmount`: $\sum (\text{Monetary Dollars Refunded})$

---

## 4. Analytical Distinctions & Business Rules

### 4.1 `DimProduct` vs. `FactSales` Pricing & Costing
* **`DimProduct[UnitCost]` & `DimProduct[StandardUnitPrice]`:** Current standard catalog baseline attributes (SCD Type 1).
* **`FactSales[UnitCost]` & `FactSales[UnitPrice]`:** Point-in-time historical transactional reality at the time of sale.
* *Rule:* All revenue, cost, and profit measures are calculated exclusively from `FactSales` transaction fields.

### 4.2 Customer Attributes vs. Behavioral Segmentation
* **`DimCustomer[CustomerType]`:** Stable customer profile attribute: `B2C` or `B2B`.
* **Behavioral Segmentation (`VIP`, `Regular`, `Occasional`):** Excluded as static source columns to avoid circular logic. Dynamically derived via DAX based on purchase history.
* **Customer Email:** Excluded from the final analytical model for privacy (GDPR) and memory optimization.

### 4.3 Order Cancellations vs. Completed Sales
* `FactSales` represents **completed transactions only**.
* `OrderStatus` is removed from the analytical `FactSales` table; it exists exclusively in the RAW source data so that Power Query filters `OrderStatus = "Completed"` during ETL before loading.
* The model does not track cancellation metrics because no dedicated cancellation fact table is introduced.

### 4.4 FactReturns Referential Integrity & Aggregate Rules (Phase 3 Mandate)
1. **Lineage Integrity:** Every return in `FactReturns` must reference a valid, existing `OrderID` + `ProductKey` in `FactSales`.
2. **Aggregate Quantity Boundary:** The total returned quantity for any specific `OrderID` + `ProductKey` combination across all return transactions must **never exceed the total sold quantity** for that same combination:
   $$\sum \text{ReturnQuantity}_{(\text{OrderID, ProductKey})} \le \sum \text{Quantity}_{(\text{OrderID, ProductKey})}$$
3. **Refund Formula:**  
   $$\text{RefundAmount} = \text{ReturnQuantity} \times \left[ \text{UnitPrice} \times (1 - \text{DiscountRate}) \right]$$
4. **Payment Method Dimensionality Decision:** `FactReturns` **excludes `PaymentMethodKey`** because return analysis focuses on product quality, customer satisfaction, channel performance, return reasons, and geography. Refunds are routed back through original payment channels automatically, so omitting `PaymentMethodKey` from returns maintains model simplicity without sacrificing analytical value.

---

## 5. Logical Data Model & Entity Relationship Diagram (ERD)

```mermaid
erDiagram
    DimDate ||--o{ FactSales : "DateKey -> OrderDateKey"
    DimCustomer ||--o{ FactSales : "CustomerKey"
    DimProduct ||--o{ FactSales : "ProductKey"
    DimLocation ||--o{ FactSales : "LocationKey -> ShippingLocationKey"
    DimSalesChannel ||--o{ FactSales : "ChannelKey"
    DimPaymentMethod ||--o{ FactSales : "PaymentMethodKey"

    DimDate ||--o{ FactReturns : "DateKey -> ReturnDateKey"
    DimCustomer ||--o{ FactReturns : "CustomerKey"
    DimProduct ||--o{ FactReturns : "ProductKey"
    DimLocation ||--o{ FactReturns : "LocationKey -> ShippingLocationKey"
    DimSalesChannel ||--o{ FactReturns : "ChannelKey"

    DimDate {
        int DateKey PK
        date FullDate
        int Year
        string YearQuarter
        int Quarter
        int MonthNumber
        string MonthName
        string MonthYear
        int DayOfMonth
        int DayOfWeekNumber
        string DayOfWeekName
        boolean IsWeekend
    }

    DimCustomer {
        int CustomerKey PK
        string CustomerID
        string FirstName
        string LastName
        string FullName
        string Gender
        int Age
        string AgeGroup
        string CustomerType
        date RegistrationDate
    }

    DimProduct {
        int ProductKey PK
        string ProductID
        string SKU
        string ProductName
        string Category
        string Subcategory
        string Brand
        decimal UnitCost
        decimal StandardUnitPrice
        string PriceTier
    }

    DimLocation {
        int LocationKey PK
        string LocationID
        string City
        string StateProvince
        string Country
        string Region
        string PostalCode
    }

    DimSalesChannel {
        int ChannelKey PK
        string ChannelID
        string ChannelName
        string ChannelType
    }

    DimPaymentMethod {
        int PaymentMethodKey PK
        string PaymentMethodID
        string PaymentMethodName
        string PaymentCategory
    }

    FactSales {
        int SalesKey PK
        string OrderID
        int OrderLineNumber
        int OrderDateKey FK
        int CustomerKey FK
        int ProductKey FK
        int ShippingLocationKey FK
        int ChannelKey FK
        int PaymentMethodKey FK
        int Quantity
        decimal UnitPrice
        decimal UnitCost
        decimal DiscountRate
        decimal GrossRevenue
        decimal DiscountAmount
        decimal NetRevenue
        decimal COGS
        decimal GrossProfit
    }

    FactReturns {
        int ReturnKey PK
        string ReturnID
        string OrderID
        int ReturnDateKey FK
        int CustomerKey FK
        int ProductKey FK
        int ShippingLocationKey FK
        int ChannelKey FK
        int ReturnQuantity
        decimal RefundAmount
        string ReturnReason
    }
```

---

## 6. Revised Data Dictionary

### 6.1 `DimDate` (Conformed Dimension)
* **Grain:** One row per calendar day (2023-01-01 to 2025-12-31).

| Column Name | Data Type | Key Type | Sample Value | Description / Business Rule |
| :--- | :--- | :--- | :--- | :--- |
| `DateKey` | Integer | Primary Key | `20241125` | YYYYMMDD integer surrogate key. |
| `FullDate` | Date | Natural Key | `2024-11-25` | Standard calendar date. |
| `Year` | Integer | Attribute | `2024` | 4-digit calendar year. |
| `YearQuarter` | Text | Attribute | `2024-Q4` | Concatenated Year-Quarter. |
| `Quarter` | Integer | Attribute | `4` | Calendar quarter (1 to 4). |
| `MonthNumber` | Integer | Attribute | `11` | Month number (1 to 12). |
| `MonthName` | Text | Attribute | `November` | Full English month name. |
| `MonthYear` | Text | Attribute | `Nov 2024` | Short month and year string. |
| `DayOfMonth` | Integer | Attribute | `25` | Day of month (1 to 31). |
| `DayOfWeekNumber`| Integer | Attribute | `2` | 1 = Monday, 7 = Sunday. |
| `DayOfWeekName` | Text | Attribute | `Monday` | Full day name. |
| `IsWeekend` | Boolean | Attribute | `False` | `True` for Saturday/Sunday, else `False`. |

---

### 6.2 `DimCustomer` (Conformed Dimension)
* **Grain:** One row per unique registered customer account.

| Column Name | Data Type | Key Type | Sample Value | Description / Business Rule |
| :--- | :--- | :--- | :--- | :--- |
| `CustomerKey` | Integer | Primary Key | `1001` | Sequential integer surrogate key. |
| `CustomerID` | Text | Natural Key | `CUST-001001` | Source system customer code. |
| `FirstName` | Text | Attribute | `Emma` | Customer first name. |
| `LastName` | Text | Attribute | `Johnson` | Customer last name. |
| `FullName` | Text | Attribute | `Emma Johnson` | Display name for reports. |
| `Gender` | Text | Attribute | `Female` | `Female`, `Male`, `Other`. |
| `Age` | Integer | Attribute | `34` | Customer age (18–75). |
| `AgeGroup` | Text | Attribute | `25-34` | Age bracket: `18-24`, `25-34`, `35-44`, `45-54`, `55+`. |
| `CustomerType` | Text | Attribute | `B2C` | Stable profile attribute: `B2C` or `B2B`. |
| `RegistrationDate`| Date | Attribute | `2023-03-15` | Date account was created. |

---

### 6.3 `DimProduct` (Conformed Dimension)
* **Grain:** One row per unique product item (SKU).

| Column Name | Data Type | Key Type | Sample Value | Description / Business Rule |
| :--- | :--- | :--- | :--- | :--- |
| `ProductKey` | Integer | Primary Key | `205` | Sequential integer surrogate key. |
| `ProductID` | Text | Natural Key | `PROD-00205` | Source system product identifier. |
| `SKU` | Text | Natural Key | `ELEC-AUD-005` | Stock Keeping Unit code. |
| `ProductName` | Text | Attribute | `Apex Pro Wireless Headphones` | Commercial catalog title. |
| `Category` | Text | Attribute | `Consumer Electronics`| Top-level department. |
| `Subcategory` | Text | Attribute | `Audio` | Sub-level classification. |
| `Brand` | Text | Attribute | `ApexSound` | Manufacturer brand name. |
| `UnitCost` | Decimal | Attribute | `85.00` | Baseline standard catalog unit cost (USD). |
| `StandardUnitPrice`| Decimal | Attribute | `149.99` | Baseline standard catalog retail price (USD). |
| `PriceTier` | Text | Attribute | `Mid-Range` | `Budget` (<$50), `Mid-Range` ($50–$200), `Premium` (>$200). |

---

### 6.4 `DimLocation` (Conformed Dimension)
* **Grain:** One row represents one unique geographic location/postal-code combination used by the business.

| Column Name | Data Type | Key Type | Sample Value | Description / Business Rule |
| :--- | :--- | :--- | :--- | :--- |
| `LocationKey` | Integer | Primary Key | `10` | Sequential integer surrogate key. |
| `LocationID` | Text | Natural Key | `LOC-010` | Unique location identifier. |
| `City` | Text | Attribute | `Berlin` | City name. |
| `StateProvince` | Text | Attribute | `Berlin` | State, Province, or Administrative Region. |
| `Country` | Text | Attribute | `Germany` | Standard country name. |
| `Region` | Text | Attribute | `Europe` | Macro region (`North America`, `Europe`). |
| `PostalCode` | Text | Attribute | `10115` | Zip / Postal Code. |

---

### 6.5 `DimSalesChannel` (Conformed Dimension)
* **Grain:** One row per standardized sales channel.

| Column Name | Data Type | Key Type | Sample Value | Description / Business Rule |
| :--- | :--- | :--- | :--- | :--- |
| `ChannelKey` | Integer | Primary Key | `1` | Sequential integer surrogate key. |
| `ChannelID` | Text | Natural Key | `CH-01` | Channel identifier. |
| `ChannelName` | Text | Attribute | `Website` | Standardized: `Website`, `Mobile App`, `B2B Wholesale`, `Affiliate`. |
| `ChannelType` | Text | Attribute | `Direct B2C` | Channel model: `Direct B2C`, `B2B`, `Partner/Indirect`. |

---

### 6.6 `DimPaymentMethod` (Dimension)
* **Grain:** One row per standardized payment method instrument.

| Column Name | Data Type | Key Type | Sample Value | Description / Business Rule |
| :--- | :--- | :--- | :--- | :--- |
| `PaymentMethodKey`| Integer | Primary Key | `1` | Sequential integer surrogate key. |
| `PaymentMethodID` | Text | Natural Key | `PM-01` | Payment method identifier. |
| `PaymentMethodName`| Text | Attribute | `Credit Card` | `Credit Card`, `Debit Card`, `PayPal`, `Buy Now Pay Later (Klarna)`, `Bank Transfer`. |
| `PaymentCategory` | Text | Attribute | `Card` | `Card`, `Digital Wallet`, `Financing/BNPL`, `Direct Bank`. |

---

### 6.7 `FactSales` (Transaction Fact)
* **Grain:** One row represents one product line within one completed customer order.
* **Uniqueness Key:** `OrderID` + `OrderLineNumber` (Composite Business Key) $\rightarrow$ `SalesKey` (Surrogate PK).

| Column Name | Data Type | Classification | Key Type | Sample Value | Formula / Business Rule |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `SalesKey` | Integer | Key | Primary Key | `500001` | Sequential surrogate key per order line. |
| `OrderID` | Text | Degenerate Key | Attribute | `ORD-2024-8842` | Business order identifier. |
| `OrderLineNumber` | Integer | Degenerate Dim | Attribute | `1` | Line item index within the order. |
| `OrderDateKey` | Integer | Key | Foreign Key | `20241125` | FK -> `DimDate[DateKey]`. |
| `CustomerKey` | Integer | Key | Foreign Key | `1001` | FK -> `DimCustomer[CustomerKey]`. |
| `ProductKey` | Integer | Key | Foreign Key | `205` | FK -> `DimProduct[ProductKey]`. |
| `ShippingLocationKey`| Integer | Key | Foreign Key | `10` | FK -> `DimLocation[LocationKey]` (Delivery/Shipping destination). |
| `ChannelKey` | Integer | Key | Foreign Key | `1` | FK -> `DimSalesChannel[ChannelKey]`. |
| `PaymentMethodKey`| Integer | Key | Foreign Key | `1` | FK -> `DimPaymentMethod[PaymentMethodKey]`. |
| `Quantity` | Integer | **Additive** | Fact | `2` | Physical units purchased ($\ge 1$). |
| `UnitPrice` | Decimal | **Non-Additive** | Fact | `149.99` | Transaction unit price at sale (USD). |
| `UnitCost` | Decimal | **Non-Additive** | Fact | `85.00` | Transaction unit cost at sale (USD). |
| `DiscountRate` | Decimal | **Non-Additive** | Fact | `0.10` | Discount applied ($0.00 \le \text{rate} \le 0.40$). |
| `GrossRevenue` | Decimal | **Additive** | Fact | `299.98` | $\text{Quantity} \times \text{UnitPrice}$. |
| `DiscountAmount` | Decimal | **Additive** | Fact | `30.00` | $\text{GrossRevenue} \times \text{DiscountRate}$. |
| `NetRevenue` | Decimal | **Additive** | Fact | `269.98` | $\text{GrossRevenue} - \text{DiscountAmount}$. |
| `COGS` | Decimal | **Additive** | Fact | `170.00` | $\text{Quantity} \times \text{UnitCost}$. |
| `GrossProfit` | Decimal | **Additive** | Fact | `99.98` | $\text{NetRevenue} - \text{COGS}$. |

---

### 6.8 `FactReturns` (Transaction Fact)
* **Grain:** One row represents one returned product line from a prior completed order.
* **Uniqueness Key:** `ReturnID` (Business Key) $\rightarrow$ `ReturnKey` (Surrogate PK).

| Column Name | Data Type | Classification | Key Type | Sample Value | Formula / Business Rule |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `ReturnKey` | Integer | Key | Primary Key | `9001` | Surrogate key per return line. |
| `ReturnID` | Text | Degenerate Key | Natural Key | `RET-2024-0412`| Return authorization identifier. |
| `OrderID` | Text | Degenerate Dim | Attribute | `ORD-2024-8842` | References original `FactSales[OrderID]`. |
| `ReturnDateKey` | Integer | Key | Foreign Key | `20241202` | FK -> `DimDate[DateKey]` (Date of Return). |
| `CustomerKey` | Integer | Key | Foreign Key | `1001` | Conformed FK -> `DimCustomer[CustomerKey]`. |
| `ProductKey` | Integer | Key | Foreign Key | `205` | Conformed FK -> `DimProduct[ProductKey]`. |
| `ShippingLocationKey`| Integer | Key | Foreign Key | `10` | Conformed FK -> `DimLocation[LocationKey]`. |
| `ChannelKey` | Integer | Key | Foreign Key | `1` | Conformed FK -> `DimSalesChannel[ChannelKey]`. |
| `ReturnQuantity` | Integer | **Additive** | Fact | `1` | Units returned ($\sum \text{ReturnQty} \le \sum \text{SoldQty}$). |
| `RefundAmount` | Decimal | **Additive** | Fact | `134.99` | $\text{ReturnQuantity} \times \left[\text{UnitPrice} \times (1 - \text{DiscountRate})\right]$. |
| `ReturnReason` | Text | Attribute | Attribute | `Defective/Damaged`| `Defective/Damaged`, `Wrong Item Shipped`, `Size/Fit Issue`, `Buyer Remorse`, `Late Delivery`. |

---

## 7. Phase 2 Architectural Validation

1. **Grain Validation:**
   - `FactSales`: Strictly defined as one product line within one completed order.
   - `FactReturns`: Strictly defined as one returned product line from a completed order.
   - All 6 dimensions have unambiguous, non-duplicating grains.
2. **Key & Uniqueness Validation:**
   - `FactSales` business uniqueness = `OrderID` + `OrderLineNumber`.
   - `FactReturns` business uniqueness = `ReturnID`.
   - All relationship joins use integer surrogate keys (`*Key`).
3. **Referential Integrity & Aggregate Rules:**
   - Every foreign key maps 100% to dimension primary keys.
   - Total `ReturnQuantity` per `OrderID` + `ProductKey` is constrained at the aggregate level: $\sum \text{ReturnQuantity} \le \sum \text{SoldQuantity}$.
4. **Relationship & Filter-Direction Validation:**
   - Pure Star Schema: 1-to-many (`1:*`) relationships from dimensions to fact tables only.
   - Single-direction filter flow (`Dimension -> Fact`) throughout.
   - No direct `FactSales` $\leftrightarrow$ `FactReturns` relationship.
   - No dimension-to-dimension joins (`DimCustomer` $\rightarrow$ `DimLocation` completely removed).
5. **Additive / Non-Additive Fact Classification:**
   - `DiscountRate`, `UnitPrice`, and `UnitCost` are strictly classified as **Non-Additive**.
   - Financial totals (`GrossRevenue`, `DiscountAmount`, `NetRevenue`, `COGS`, `GrossProfit`, `RefundAmount`) and volume counts (`Quantity`, `ReturnQuantity`) are strictly **Additive**.
6. **Business-Rule Validation:**
   - `OrderStatus` removed from analytical `FactSales` (retained in RAW only for Power Query ETL filtering).
   - Foreign key renamed to `ShippingLocationKey` across facts to accurately describe transaction delivery destination.
   - `PaymentMethodKey` excluded from `FactReturns` to prevent unnecessary dimensional clutter.
   - `Customer Email` excluded from the analytical model for privacy and performance.
