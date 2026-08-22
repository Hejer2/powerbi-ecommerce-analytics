# Business Requirements Document (BRD)
# Project: E-Commerce Business Intelligence & Sales Analytics
**Document Version:** 1.1 (Revised)  
**Phase:** 01 — Business Requirements & Scope Definition  
**Status:** Under Review (Pending Phase 1 Revision Sign-Off)

---

## 1. Business Scenario & Fictional Company Profile

### 1.1 Company Overview
* **Company Name:** *Apex Retail Group* (trading online as *ApexDirect*)
* **Industry:** Multi-Category Online Retail (E-Commerce)
* **Business Model:** Hybrid Direct-to-Consumer (D2C) and Business-to-Business (B2B) Wholesale.
* **Standardized Sales Channels:**
  1. `Website` (Direct desktop/browser consumer storefront)
  2. `Mobile App` (Direct iOS/Android consumer mobile app)
  3. `B2B Wholesale` (Commercial wholesale partner orders)
  4. `Affiliate` (Partner referral and marketing network)
* **Geographical Scope:** North America (United States, Canada) and Europe (United Kingdom, Germany, France, Netherlands). Multi-currency transactions are consolidated into USD as the standard reporting currency.
* **Product Catalog (4 Core Categories):**
  1. *Consumer Electronics* (Audio, Smart Home, Accessories, Wearables)
  2. *Home & Living* (Kitchenware, Lighting, Home Decor, Organization)
  3. *Apparel & Footwear* (Men's, Women's, Athleisure, Outdoor Gear)
  4. *Health & Personal Care* (Grooming, Wellness, Nutrition, Skincare)
* **Transaction Profile:** 60,000–80,000 order lines annually across ~10,000 registered customer accounts, exhibiting realistic seasonality (Q4 holiday surges and promotional peaks).

### 1.2 The Core Business Problem
Apex Retail Group has grown gross sales significantly, yet **Gross Profit Margins have declined**. Executive leadership lacks an integrated business intelligence system to diagnose the root causes of margin compression:
1. **Uncontrolled Promotional Discounting:** Frequent marketing discounts increase sales volume but significantly degrade Gross Profit and Gross Margin.
2. **Channel & Geographic Profitability Opacity:** Management cannot identify which sales channels (`Website`, `Mobile App`, `B2B Wholesale`, `Affiliate`) and geographic regions generate healthy Gross Profit versus those with razor-thin margins.
3. **Customer Value & Repeat Behavior Blindness:** Marketing spend is distributed uniformly without visibility into repeat customer behavior, order frequency, or customer-level revenue contribution.
4. **Returns & Order Cancellations:** Management lacks clear visibility into the commercial impact of returns and cancellations on realized Net Revenue.
5. **Data Fragmentation & Latency:** Business teams rely on disjointed CSV dumps and manual spreadsheet modeling, leading to data inconsistencies and a 2-to-3-week reporting lag.

---

## 2. BI Project Objectives & Success Criteria

### 2.1 Strategic BI Objectives
1. **Establish a Single Source of Truth (SSOT):** Build a consolidated, enterprise-grade dimensional data model in Microsoft Power BI.
2. **End-to-End Gross Profitability Transparency:** Deliver complete visibility from company-level Gross Margin down to category, subcategory, SKU, sales channel, geographic region, and customer cohort.
3. **Discount Impact Analysis:** Quantify the exact financial impact of discounts on Gross Profit across product lines and channels.
4. **Customer Performance & Repeat Behavior:** Analyze customer-level revenue, order frequency, and repeat purchase patterns to support targeted marketing strategies.
5. **Interactive Executive Decision Support:** Deliver an intuitive, responsive Power BI solution that allows management to explore sales trends, profitability, and customer behavior seamlessly.

### 2.2 Success Criteria
| Category | Success Criterion | Verification Method |
| :--- | :--- | :--- |
| **Financial Integrity** | 100% mathematical reconciliation across all financial measures ($\text{Gross Revenue} - \text{Discounts} = \text{Net Revenue}$; $\text{Net Revenue} - \text{COGS} = \text{Gross Profit}$). | Automated DAX reconciliation audit checks and test matrices. |
| **Data Architecture** | Clean Kimball Star Schema with 1-to-many single-directional relationships, strictly defined table grains, and zero circular ambiguity. | Power BI Model View inspection & schema validation. |
| **User Experience & Performance** | Highly responsive user experience with smooth visual interactions, slicer filtering, and drill-throughs under standard enterprise dataset volume. Formal performance tuning conducted post-implementation using Performance Analyzer. | Power BI Performance Analyzer & user testing review. |
| **Actionability** | Leadership can answer key strategic questions (e.g., top margin detractors, best-performing channels, repeat customer behavior) within 3 clicks. | Scenario-based usability walkthrough. |

---

## 3. Stakeholder Analysis & Target Business Questions

| Stakeholder Role | Primary Responsibilities | Target Business Questions |
| :--- | :--- | :--- |
| **Chief Executive Officer (CEO)** | Corporate strategy, investor reporting, sustainable growth | • What is our total Gross Revenue, Net Revenue, and Gross Profit trajectory YoY?<br>• Which international markets deliver the highest Gross Profit Margin?<br>• Are we meeting corporate Gross Margin targets? |
| **VP of Commercial Sales** | Revenue targets, sales channels, regional sales pacing | • How do our 4 sales channels (`Website`, `Mobile App`, `B2B Wholesale`, `Affiliate`) compare in Gross Revenue, Net Revenue, and Average Order Value (AOV)?<br>• How do Order Count, Order Line Count, and Units Sold trend over time?<br>• What are our top-performing and underperforming cities/regions? |
| **Chief Marketing Officer (CMO)** | Customer acquisition, retention, promotional strategy | • What is our overall Repeat Customer Rate, and how does it vary across acquisition channels?<br>• What is the average Customer Revenue and Orders per Customer?<br>• What is the Discount Penetration Rate, and are deep discounts attracting repeat buyers or one-off shoppers? |
| **Head of Merchandising & Products** | Category mix, product pricing, vendor margin negotiations | • Which products are our "Volume Drivers" (high Gross Revenue, lower Gross Margin) vs. "Profit Engines" (high Gross Margin)?<br>• Which SKUs or subcategories are generating negative or near-zero Gross Profit after discounts?<br>• Which brands and product lines have the highest return rates? |
| **Head of Financial Planning & Analysis (FP&A)** | Cost accounting, margin audit, variance analysis | • What is the realized Gross Margin % across product categories and calendar quarters?<br>• What is the total dollar value of discounts granted across channels?<br>• What is the total Cost of Goods Sold (COGS) variance over time? |

---

## 4. Key Performance Indicators (KPIs) & Metrics Catalog

### 4.1 Core Financial Metrics & Terminology
* **Gross Revenue (Total Sales Amount):**  
  $$\text{Gross Revenue} = \sum (\text{Quantity} \times \text{UnitPrice})$$
  *The total nominal value of merchandise sold before applying any discounts.*
* **Discount Amount:**  
  $$\text{Discount Amount} = \sum (\text{Gross Revenue} \times \text{DiscountRate})$$
  *The total monetary reduction granted to customers.*
* **Net Revenue (Realized Revenue):**  
  $$\text{Net Revenue} = \text{Gross Revenue} - \text{Discount Amount}$$
  *The actual revenue realized by the business after deducting all promotional discounts.*
* **Cost of Goods Sold (COGS):**  
  $$\text{COGS} = \sum (\text{Quantity} \times \text{UnitCost})$$
  *The direct product acquisition/manufacturing cost associated with the units sold.*
* **Gross Profit:**  
  $$\text{Gross Profit} = \text{Net Revenue} - \text{COGS}$$
  *The direct profit generated after deducting product costs from realized Net Revenue (excludes indirect operational overhead).*
* **Gross Profit Margin (%):**  
  $$\text{Gross Margin \%} = \left( \frac{\text{Gross Profit}}{\text{Net Revenue}} \right) \times 100$$
  *The percentage of realized revenue retained as gross profit.*

### 4.2 Core Volume & Transaction Metrics (Clarification of Grains)
* **Order Count:** Distinct count of unique orders (`DISTINCTCOUNT(FactSales[OrderID])`). Represents completed checkout transactions.
* **Order Line Count:** Total count of rows in the sales fact table (`COUNTROWS(FactSales)`). Represents individual SKU line items within orders.
* **Units Sold:** Total quantity of physical items purchased across all order lines (`SUM(FactSales[Quantity])`).

### 4.3 Customer Behavior Metrics
* **Customer Revenue:** Total Net Revenue generated by an individual customer or customer group ($\sum \text{Net Revenue}$).
* **Orders per Customer:**  
  $$\text{Orders per Customer} = \frac{\text{Order Count}}{\text{Active Customer Count}}$$
* **Average Order Value (AOV):**  
  $$\text{AOV} = \frac{\text{Net Revenue}}{\text{Order Count}}$$
* **Repeat Customer Rate (%):**  
  $$\text{Repeat Customer Rate} = \frac{\text{Customers with } \ge 2 \text{ completed orders}}{\text{Total Customers with completed orders}} \times 100$$
* **Discount Penetration Rate (%):**  
  $$\text{Discount Penetration Rate} = \frac{\text{Orders with Discount} > 0}{\text{Order Count}} \times 100$$

*(Note: Customer Lifetime Value (LTV) is not included as a mandatory KPI at this initial stage. It may be considered later as an advanced metric once the underlying data model is established).*

### 4.4 Time Intelligence & Variance Measures
* **Month-over-Month (MoM) Growth %:**  
  $$\text{MoM Growth \%} = \frac{\text{Net Revenue}_{\text{Current Month}} - \text{Net Revenue}_{\text{Prior Month}}}{\text{Net Revenue}_{\text{Prior Month}}} \times 100$$
* **Year-over-Year (YoY) Growth %:**  
  $$\text{YoY Growth \%} = \frac{\text{Net Revenue}_{\text{Current Period}} - \text{Net Revenue}_{\text{Prior Year Period}}}{\text{Net Revenue}_{\text{Prior Year Period}}} \times 100$$
* **Year-to-Date (YTD) Measures:** Dynamic cumulative Net Revenue and Gross Profit calculations across calendar and fiscal periods.

---

## 5. Conceptual Dimensional Architecture & Grain Definition

### 5.1 Fact Table Grain Definition (MANDATORY)
* **FactSales Grain:** **One row represents one product line within one customer order.**
  * *Example:* If Order `#1001` contains 2 units of Laptop A and 1 unit of Mouse B, `FactSales` contains exactly **two rows**:
    - Row 1: `OrderID = 1001`, `ProductID = Laptop A`, `Quantity = 2`
    - Row 2: `OrderID = 1001`, `ProductID = Mouse B`, `Quantity = 1`

### 5.2 Dimension Tables (Star Schema)
1. **`DimDate`**: Continuous date table supporting Gregorian calendar hierarchies (`Year`, `Quarter`, `Month`, `MonthName`, `MonthYear`, `DayOfWeek`, `IsWeekend`).
2. **`DimCustomer`**: Customer demographic profile (`CustomerID`, `CustomerName`, `Gender`, `Age`, `AgeGroup`, `CustomerSegment`, `RegistrationDate`).
3. **`DimProduct`**: Product hierarchy (`ProductID`, `SKU`, `ProductName`, `Category`, `Subcategory`, `Brand`, `UnitCost`, `StandardUnitPrice`).
4. **`DimLocation`**: Geographic hierarchy (`LocationID`, `City`, `State_Province`, `Country`, `Region`, `PostalCode`).
5. **`DimSalesChannel`**: Standardized channels (`ChannelID`, `ChannelName` [`Website`, `Mobile App`, `B2B Wholesale`, `Affiliate`]).
6. **`DimPaymentMethod`**: Payment instruments (`PaymentMethodID`, `PaymentMethodName`, `PaymentCategory`).

---

## 6. Business Consideration: Returns & Cancellations

In e-commerce operations, order cancellations (pre-fulfillment) and customer returns (post-fulfillment) directly impact realized revenue and reporting accuracy:
* **Phase 2 Architectural Mandate:** During Phase 2 (Data Architecture), we will formally analyze and compare two architectural patterns:
  1. *Option A (Single Fact Design):* Handling return/cancellation status directly as an attribute/flag or negative quantity within `FactSales`.
  2. *Option B (Multi-Fact Design):* Creating a dedicated `FactReturns` table linked to `FactSales` via `OrderID`/`ProductKey`.
* **Decision Rule:** We do **NOT** decide this in Phase 1. Both options will be evaluated in Phase 2 based on reporting simplicity, DAX complexity, and business fidelity.

---

## 7. Data Quality & Power Query Strategy

* **Controlled Imperfections in RAW Data Only:** Data quality imperfections (e.g., inconsistent string casing, trailing whitespace, varied date formats, missing postal codes) will exist **strictly in the raw source files**.
* **Power Query Cleaning Boundary:** Power Query will serve as the automated ETL barrier. All transformations and cleanings will be applied in Power Query before the data is loaded into the final Power BI data model.
* **Integrity Guarantee:** The final data model in Power BI will be clean, referentially sound, and 100% mathematically consistent.

---

## 8. Strategic Decisions Supported

1. **Category Discount Guardrails:** Set maximum allowable discount rates by product category to prevent transactions from becoming Gross Margin negative.
2. **Catalog & SKU Optimization:** Identify high-volume/low-margin SKUs for supplier cost renegotiations or pricing adjustments.
3. **Sales Channel Capital Allocation:** Reallocate marketing and development spend toward high-AOV, high-Gross Margin channels (`Website`, `Mobile App`, `B2B Wholesale`).
4. **Geographic Focus:** Optimize regional marketing and logistics based on Gross Profit contributions by city and country.
5. **Retention & Repeat Purchase Strategy:** Build retention initiatives targeted at increasing the `Repeat Customer Rate` and average `Orders per Customer`.

---

## 9. Scope Boundaries & Technical Governance

### 9.1 In-Scope Deliverables
* Complete Business Requirements & Data Dictionary.
* Synthetic data generation script in Python enforcing realistic business logic, seasonality, and referential integrity.
* Controlled data quality imperfections in raw CSVs to showcase Power Query cleaning and transformation.
* Power Query ETL transformation pipeline (data types, cleaning steps, parameterization).
* Star schema relational data model with surrogate keys, strictly defined grains, and 1-to-many single-directional filter flows.
* Organized DAX Measure Library categorized into structured display folders.
* 6 dedicated interactive report pages:
  1. *Executive Overview*
  2. *Sales & Revenue Trends*
  3. *Product & Category Profitability*
  4. *Customer Performance & Repeat Behavior*
  5. *Geographic & Regional Performance*
  6. *Discount & Margin Impact Analysis*
* Comprehensive project portfolio walkthrough documentation.

### 9.2 Out-of-Scope (Design Constraints)
* Real-time DirectQuery streaming pipelines (Import Mode is selected for speed, DAX flexibility, and in-memory compression).
* Live inventory warehouse management and supply chain logistics tracking.
* Dynamic multi-currency real-time exchange rate tables (all sales are consolidated to USD).
* Black-box Machine Learning models (focus is strictly descriptive and diagnostic BI).
