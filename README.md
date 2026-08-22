# 📊 E-Commerce Business Intelligence & Sales Analytics
### End-to-End Enterprise Power BI Project (PBIP) • Dimensional Modeling • DAX Architecture • Python ETL Pipeline

[![Power BI](https://img.shields.io/badge/Power_BI_Desktop-2.157-F2C811?logo=powerbi&logoColor=black)](https://powerbi.microsoft.com/)
[![Analysis Services](https://img.shields.io/badge/Engine-VertiPaq_V3-0078D4?logo=microsoft)](https://learn.microsoft.com/en-us/analysis-services/)
[![Python](https://img.shields.io/badge/ETL_Engine-Python_3.12-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![CI/CD Pipeline](https://github.com/Hejer2/powerbi-ecommerce-analytics/actions/workflows/ci.yml/badge.svg)](https://github.com/Hejer2/powerbi-ecommerce-analytics/actions/workflows/ci.yml)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

---

## 📑 Table of Contents
1. [Project Overview](#1-project-overview)
2. [Business Objectives & Problem Statement](#2-business-objectives--problem-statement)
3. [Technologies Used](#3-technologies-used)
4. [Data Architecture & Pipeline](#4-data-architecture--pipeline)
5. [ETL & Power Query Transformations](#5-etl--power-query-transformations)
6. [Dimensional Star Schema Model](#6-dimensional-star-schema-model)
7. [DAX Measures Architecture (32 Measures)](#7-dax-measures-architecture-32-measures)
8. [Interactive Dashboard Pages (5 Pages)](#8-interactive-dashboard-pages-5-pages)
9. [Geographic Drill-Down Hierarchy](#9-geographic-drill-down-hierarchy)
10. [Searchable Filter Slicers](#10-searchable-filter-slicers)
11. [Data Quality & Forensic Validation](#11-data-quality--forensic-validation)
12. [How to Open the PBIP Project](#12-how-to-open-the-pbip-project)
13. [How to Configure FolderPath After Cloning](#13-how-to-configure-folderpath-after-cloning)
14. [How to Refresh Data](#14-how-to-refresh-data)
15. [Repository Structure](#15-repository-structure)
16. [Future Improvements & Roadmap](#16-future-improvements--roadmap)

---

## 1. Project Overview
This repository contains an **Enterprise-Grade Power BI Business Intelligence & Sales Analytics Solution** built using the official **Microsoft Power BI Project (`.pbip`) Developer Mode format**. 

The solution delivers a 360-degree analytical ecosystem for a multi-channel retail organization (**Apex Retail Group**), spanning **74,889 transaction records** across 6 international markets, 10,000 customers, and 80 product SKUs over a 3-year historical horizon (2023–2025).

---

## 2. Business Objectives & Problem Statement
Modern multi-channel e-commerce retailers face critical visibility challenges across fragmented sales channels, return volatility, dynamic discounting, and geographic customer acquisition. 

### Key Business Goals:
* **Executive Revenue Visibility:** Real-time visibility into Gross Revenue, Net Revenue, COGS, and Gross Margins across channels.
* **Return Rate Mitigation:** Isolating refund amounts and unit return rates by reason code and merchandising category.
* **Customer Lifetime Dynamics:** Tracking repeat purchasing behavior, customer retention rates, and demographic velocity.
* **Geographic Expansion:** Evaluating continental (Europe vs. North America), national, and municipal market penetration.

---

## 3. Technologies Used
* **Business Intelligence:** Microsoft Power BI Desktop (Version 2.157.879.0+), Power BI Project Format (`.pbip`, Enhanced Metadata V3, TMSL / Tabular Model).
* **Data Modeling & Analytics Engine:** VertiPaq In-Memory Engine, Tabular Model Scripting Language (TMSL), Advanced DAX (Data Analysis Expressions).
* **ETL & Data Engineering:** Power Query M (with `en-US` invariant culture handling), Python 3.12 (Pandas, NumPy).
* **Version Control & CI/CD:** Git, GitHub, Power BI Desktop Developer Mode (`PBIP`).

---

## 4. Data Architecture & Pipeline

```mermaid
flowchart LR
    A[Synthetic Generator Engine<br/>Python 3.12] -->|Generates 8 CSVs| B[(data/raw/<br/>Raw Transactional Data)]
    B -->|Power Query M Engine<br/>Culture-Aware Parsing| C[(In-Memory VertiPaq Model<br/>Star Schema Architecture)]
    C -->|DAX Measure Engine<br/>32 Optimized Measures| D[Power BI Desktop Report<br/>5 Interactive Pages]
```

---

## 5. ETL & Power Query Transformations
The ETL pipeline in Power Query M extracts data from parameter-driven CSV sources, cleanses transactional statuses, enforces invariant numeric culture, and loads analytical tables:

1. **Parameter-Driven Source (`FolderPath`):** Dynamic parameter allowing portable path configuration without hardcoding.
2. **Transactional Cleansing (`FactSales`):** Trims order strings, normalizes `OrderStatus`, filters exclusively completed transactions (`Completed`), and strips transient operational columns.
3. **Locale-Invariant Type Casting:** Enforces `"en-US"` culture parameter across all numeric, decimal, currency, and percentage transformations (`Table.TransformColumnTypes(..., "en-US")`) to guarantee 0 loading errors across European/international OS locales.

---

## 6. Dimensional Star Schema Model
The data model is engineered as a **Pure Kimball 1:* Star Schema** with single-direction filter propagation:

```mermaid
erDiagram
    DimDate ||--o{ FactSales : "1:* (DateKey -> OrderDateKey)"
    DimCustomer ||--o{ FactSales : "1:* (CustomerKey -> CustomerKey)"
    DimProduct ||--o{ FactSales : "1:* (ProductKey -> ProductKey)"
    DimLocation ||--o{ FactSales : "1:* (LocationKey -> ShippingLocationKey)"
    DimSalesChannel ||--o{ FactSales : "1:* (ChannelKey -> ChannelKey)"
    DimPaymentMethod ||--o{ FactSales : "1:* (PaymentMethodKey -> PaymentMethodKey)"
    DimDate ||--o{ FactReturns : "1:* (DateKey -> ReturnDateKey)"
    DimCustomer ||--o{ FactReturns : "1:* (CustomerKey -> CustomerKey)"
    DimProduct ||--o{ FactReturns : "1:* (ProductKey -> ProductKey)"
    DimLocation ||--o{ FactReturns : "1:* (LocationKey -> ShippingLocationKey)"
    DimSalesChannel ||--o{ FactReturns : "1:* (ChannelKey -> ChannelKey)"
```

### Table Inventory:
* **`FactSales` (59,472 rows):** Completed revenue transactions with 18 analytical attributes.
* **`FactReturns` (4,282 rows):** Refund and return transactions with return reasons.
* **`DimDate` (1,096 rows):** Full 3-year date dimension marked as the official Date Table.
* **`DimCustomer` (10,000 rows):** Customer demographics, age groups, and segments.
* **`DimProduct` (80 rows):** SKU catalog, product hierarchy, cost, and price tiers.
* **`DimLocation` (50 rows):** 50 municipal markets across 6 countries and 2 continental regions.
* **`DimSalesChannel` (4 rows):** Web, Mobile App, In-Store, Affiliate.
* **`DimPaymentMethod` (5 rows):** Credit Card, PayPal, Apple Pay, Debit Card, Bank Transfer.
* **`_Measures`:** Dedicated disconnected measure repository table.

---

## 7. DAX Measures Architecture (32 Measures)
All 32 DAX measures are organized into dedicated display folders with strict formatting strings:

| Display Folder | Key Measures | Formula / Description |
| :--- | :--- | :--- |
| **01 Financial & Sales** | `[Net Revenue]`, `[Gross Revenue]`, `[Discount Amount]`, `[COGS]`, `[Gross Profit]`, `[Gross Margin %]` | `SUM(FactSales[NetRevenue])`, `[Net Revenue] - [COGS]`, `DIVIDE([Gross Profit], [Net Revenue], 0)` |
| **02 Volume & Orders** | `[Orders]`, `[Order Lines]`, `[Units Sold]`, `[Average Order Value]`, `[Average Basket Size]` | `DISTINCTCOUNT(FactSales[OrderID])`, `DIVIDE([Net Revenue], [Orders], 0)` |
| **03 Pricing Dynamics** | `[Average Selling Price]`, `[Average Unit Cost]`, `[Weighted Discount Rate %]` | `DIVIDE([Gross Revenue], [Units Sold], 0)`, `DIVIDE([Discount Amount], [Gross Revenue], 0)` |
| **04 Customer Performance**| `[Active Customers]`, `[Repeat Customers]`, `[Repeat Customer Rate %]`, `[Customer Revenue]`, `[Orders per Customer]` | `DISTINCTCOUNT(FactSales[CustomerKey])`, `COUNTROWS(FILTER(VALUES(FactSales[CustomerKey]), [Orders] >= 2))` |
| **05 Returns & Refunds** | `[Return Quantity]`, `[Refund Amount]`, `[Return Rate % (Units)]`, `[Net Realized Revenue]` | `SUM(FactReturns[RefundAmount])`, `[Net Revenue] - [Refund Amount]` |
| **06 Time Intelligence YoY**| `[Net Revenue PY]`, `[YoY Net Revenue Growth]`, `[YoY Net Revenue Growth %]`, `[Gross Profit PY]`, `[YoY Gross Profit Growth %]` | `CALCULATE([Net Revenue], SAMEPERIODLASTYEAR(DimDate[FullDate]))` |
| **07 Time Intelligence MoM**| `[Net Revenue PM]`, `[MoM Net Revenue Growth %]` | `CALCULATE([Net Revenue], DATEADD(DimDate[FullDate], -1, MONTH))` |
| **08 Cumulative YTD** | `[YTD Net Revenue]`, `[YTD Gross Profit]` | `TOTALYTD([Net Revenue], DimDate[FullDate])` |

---

## 8. Interactive Dashboard Pages (5 Pages)
The Power BI report contains 5 dedicated analytical pages with 70 interactive visuals:

1. **Executive Overview:** High-level KPI deck ($8.32M Net Revenue, 29,886 Orders, 8,164 Customers, 38.61% Margin, 4.31% Return Rate), monthly revenue trends, category splits, channel distribution, and top 10 products.
2. **Sales Analysis:** Deep-dive into gross vs. net revenue, discounting impact, prior year comparisons, monthly order volume, and a full product profitability matrix.
3. **Customer Analysis:** Customer acquisition cohorts, age group distributions, gender breakdown, customer value contribution, and top customer rankings.
4. **Product Performance:** Merchandising velocity, units sold by category, price tier dynamics, margin contributions, and complete SKU catalog grid.
5. **Returns & Refunds:** Return volume by reason code, monthly refund trends, category return rates, and Net Realized Revenue impact.

---

## 9. Geographic Drill-Down Hierarchy
The geographic analytics visuals on the **Executive Overview** and **Customer Analysis** pages implement a multi-level hierarchical drill-down:

```text
Level 1 (Top): Region    -> Europe ($4.66M) vs. North America ($3.66M)
     ↓
Level 2 (Mid): Country   -> United States, United Kingdom, France, Netherlands, Germany, Canada
     ↓
Level 3 (Low): City      -> 50 Municipal Markets (Paris, London, New York, Toronto, Berlin, etc.)
```
Users can interactively click the drill-down icon ($\downarrow\downarrow$) to transition seamlessly from continental executive metrics down to municipal city performance.

---

## 10. Searchable Filter Slicers
All slicers across the report pages utilize **Compact Searchable Dropdowns (`selfFilterEnabled: true`)**:
* Users can open the dropdown and type search text into the embedded **🔍 Search Box** (e.g., typing `fra` filters `France`, typing `uni` filters `United Kingdom` and `United States`).
* Values populate dynamically from the active data model with zero hardcoded entries.

---

## 11. Data Quality & Forensic Validation
The project underwent strict algorithmic quality audits:
* **Reconciliation Integrity:** Net Revenue ($8,320,426.53) = Gross Revenue ($8,995,739.06) - Discounts ($675,312.53) with zero variance ($0.00).
* **Referential Integrity:** 100% of foreign keys in fact tables match dimension keys (0 orphan records).
* **Load Reliability:** 74,889 clean rows evaluated and loaded with **0 errors**.

---

## 12. How to Open the PBIP Project
1. Install [Microsoft Power BI Desktop](https://powerbi.microsoft.com/) (August 2026 / Version 2.157+ recommended).
2. Clone this repository:
   ```bash
   git clone https://github.com/<your-username>/powerbi-ecommerce-analytics.git
   ```
3. Navigate to `powerbi_project/` and open **`E-Commerce Analytics.pbip`**.

---

## 13. How to Configure FolderPath After Cloning
Because this project uses parameter-driven data sources:
1. In Power BI Desktop, navigate to the **Home** tab ribbon.
2. Click the dropdown arrow on **Transform Data** $\rightarrow$ select **Edit Parameters**.
3. In the **`FolderPath`** parameter field, enter the absolute path to your cloned `data/raw` directory (e.g., `C:\path\to\repository\data\raw`).
4. Click **OK**, then click **Apply Changes**.

---

## 14. How to Refresh Data
* Simply click the **Refresh** button on the Power BI Desktop **Home** ribbon.
* Power Query will evaluate all 8 M partitions and reload the in-memory VertiPaq engine with 0 errors.

---

## 15. Repository Structure
```
├── .gitignore                          # Git ignore rules for Power BI & Python
├── README.md                           # Project documentation & portfolio guide
├── docs/                               # 15 Architecture, ETL, DAX & QA audit reports
├── data/
│   ├── raw/                            # 8 raw CSV datasets
│   └── processed/                      # 8 transformed star-schema CSV datasets
├── scripts/                            # Python data generation, ETL & verifiers
└── powerbi_project/                    # Official Power BI Project (PBIP)
    ├── E-Commerce Analytics.pbip       # Main PBIP project entrypoint
    ├── E-Commerce Analytics.Dataset/   # Dataset metadata & model.bim
    └── E-Commerce Analytics.Report/    # Visual report canvas & report.json
```

---

## 16. Future Improvements & Roadmap
* [ ] Automated CI/CD deployment pipeline to Power BI Service via Azure DevOps / GitHub Actions.
* [ ] Incremental Refresh policies for real-time streaming fact tables.
* [ ] Row-Level Security (RLS) implementation by Continental Region (`Europe` vs. `North America`).
* [ ] Advanced Paginated Report (`.rdl`) export for executive PDF financial distribution.

---

## 👤 Author
**Hajer ([@Hejer2](https://github.com/Hejer2))**  
*Power BI Developer & Business Intelligence Analytics Specialist*  

* **GitHub:** [https://github.com/Hejer2](https://github.com/Hejer2)  
* **Repository:** [https://github.com/Hejer2/powerbi-ecommerce-analytics](https://github.com/Hejer2/powerbi-ecommerce-analytics)  
* **Email:** [hajerjb2@gmail.com](mailto:hajerjb2@gmail.com)  

---
*Developed as an Enterprise End-to-End Power BI Portfolio Project.*

