# Interactive Power BI Dashboard Design & Portfolio Architecture (Phase 6)
# Project: E-Commerce Business Intelligence & Sales Analytics
**Document Version:** 1.0  
**Phase:** 06 — Interactive Dashboard Architecture & Visual Design Specification  
**Status:** Completed & Validated

---

## 1. Design System & Corporate Visual Guidelines

### 1.1 Brand Identity & Color Palette
* **Primary Accent (Navy Blue):** `#1B365D` (Headers, Primary KPI Cards, Brand Containers)
* **Secondary Accent (Slate Blue):** `#336699` (Bar/Column series, active tab indicators)
* **Success / Profitability (Emerald Green):** `#2E7D32` (Gross Profit, YoY Growth %, Positive Variances)
* **Warning / Deductions (Coral/Amber):** `#D32F2F` (Discounts, Return Rates, Negative Variances)
* **Neutral Background (Off-White / Cool Canvas):** `#F4F6F9` (Canvas Background)
* **Card Container Background (Pure White):** `#FFFFFF` (Visual Containers, KPI Cards with subtle 1px border `#E0E0E0`)
* **Primary Typography (Dark Charcoal):** `#212121` (Card values, axis labels, headers)
* **Secondary Typography (Medium Slate):** `#666666` (Card subtitle labels, micro-copy, legends)

### 1.2 Layout Grid & Canvas Dimensions
* **Canvas Size:** 16:9 Standard (`1280 x 720` px or `1920 x 1080` px Responsive).
* **Navigation Bar:** Fixed Left Sidebar (`180px` width) containing page icons, report title, active page highlighter, and report-level reset button.
* **Top KPI Deck:** Fixed Top Container (`120px` height) across all analytical pages for executive continuity.
* **Main Analytical Grid:** 2x2 or 2x3 Modular Visual Grid with 12px padding between cards.

### 1.3 Global Slicer & Interaction Architecture
* **Global Header Slicers (Sync Slicers across all pages):**
  1. `Year` (`DimDate[Year]`) — Tile / Dropdown Slicer.
  2. `Sales Channel` (`DimSalesChannel[ChannelName]`) — Dropdown with 'Select All'.
  3. `Product Category` (`DimProduct[Category]`) — Dropdown with 'Select All'.
* **Cross-Filtering:** Enabled across all category/channel/country charts to allow intuitive exploratory analysis.

---

## 2. Comprehensive Page-by-Page Visual Architecture

---

### 📄 Page 1: Executive Overview
* **Business Objective:** Provide C-suite executives and VP of Sales with an immediate, bird's-eye view of revenue, profitability, transaction volume, customer loyalty, and strategic growth drivers.
* **Target Audience:** CEO, CFO, VP of Sales, Chief Commercial Officer.
* **Key Business Questions Answered:**
  - What is our top-line net revenue and gross profit margin, and how do they compare to last year?
  - Are we growing sustainably across orders, active customers, and repeat buyers?
  - What is the net impact of returns and discounts on our realized revenue?
  - Which categories and channels are driving the majority of our financial performance?

#### Visual Inventory & Layout Grid:
1. **Visual 1.1 — Top KPI Deck (Card Visuals / New Card):**
   - **Card A:** `[Net Revenue]` ($8.32M) + Subtitle: `[YoY Net Revenue Growth %]` (+26.1% in 2025).
   - **Card B:** `[Gross Profit]` ($4.42M) + Subtitle: `[Gross Margin %]` (53.1%).
   - **Card C:** `[Orders]` (32,273) + Subtitle: `[Average Order Value]` ($257.81).
   - **Card D:** `[Active Customers]` (8,164) + Subtitle: `[Repeat Customer Rate %]` (36.8%).
   - **Card E:** `[Net Realized Revenue]` ($7.98M) + Subtitle: `[Refund Amount]` ($341.2K).
2. **Visual 1.2 — Monthly Revenue Pacing & YoY Comparison (Line & Clustered Column Chart):**
   - **X-Axis:** `DimDate[MonthYear]` (Sorted by `Year` & `MonthNumber`).
   - **Column Values:** `[Net Revenue]`.
   - **Line Values:** `[Net Revenue PY]`.
   - **Business Value:** Highlights seasonal peaks (Q4 Black Friday/Holiday spike) and tracks annual momentum against the prior year baseline.
3. **Visual 1.3 — Category Revenue & Margin Matrix (Bar & Ribbon Chart):**
   - **Y-Axis:** `DimProduct[Category]`.
   - **X-Axis:** `[Net Revenue]`.
   - **Color / Tooltip:** `[Gross Margin %]`, `[Gross Profit]`.
   - **Business Value:** Identifies which categories generate the bulk of revenue and which deliver the highest profit margin.
4. **Visual 1.4 — Channel Contribution Donut (Donut Chart):**
   - **Legend:** `DimSalesChannel[ChannelName]`.
   - **Values:** `[Net Revenue]`.
   - **Tooltips:** `[Orders]`, `[AOV]`.
5. **Visual 1.5 — Executive Summary Table (Table / Matrix):**
   - **Rows:** `DimSalesChannel[ChannelName]` $\rightarrow$ `DimProduct[Category]`.
   - **Values:** `[Net Revenue]`, `[YoY Net Revenue Growth %]`, `[Gross Profit]`, `[Gross Margin %]`, `[Orders]`, `[Return Rate % (Units)]`.

---

### 📄 Page 2: Sales & Revenue Analysis
* **Business Objective:** Deep dive into top-line drivers, price realization, volume vs. value relationships, and promotional discount leakage.
* **Target Audience:** VP of Sales, Commercial Finance Director, Pricing Manager.
* **Key Business Questions Answered:**
  - What is the variance between gross merchandise value and realized net revenue?
  - Are promotions eroding our gross profit margins?
  - What is our Average Order Value across various ticket sizes?

#### Visual Inventory:
1. **Visual 2.1 — Revenue Waterfall / Bridge (Waterfall Chart):**
   - **Category:** Breakdown items (`Gross Revenue` $\rightarrow$ `Less: Discount Amount` $\rightarrow$ `Net Revenue` $\rightarrow$ `Less: COGS` $\rightarrow$ `Gross Profit`).
   - **Measures:** `[Gross Revenue]`, `[Discount Amount]`, `[COGS]`, `[Gross Profit]`.
   - **Business Value:** Visually illustrates the dollar leakage from gross sales down to retained gross profit.
2. **Visual 2.2 — Pricing & Discount Dynamics (Scatter Plot / Bubble Chart):**
   - **X-Axis:** `[Weighted Discount Rate %]`.
   - **Y-Axis:** `[Gross Margin %]`.
   - **Size:** `[Net Revenue]`.
   - **Details:** `DimProduct[Subcategory]`.
   - **Business Value:** Evaluates if high discount rates correlate with higher volume or merely destroy margin.
3. **Visual 2.3 — Daily & Weekly Sales Heatmap (Matrix with Conditional Formatting):**
   - **Rows:** `DimDate[DayOfWeekName]` (Monday to Sunday).
   - **Columns:** `DimDate[MonthName]`.
   - **Values:** `[Net Revenue]`.
4. **Visual 2.4 — Order Value Distribution (Clustered Bar Chart):**
   - **Y-Axis:** `DimSalesChannel[ChannelName]`.
   - **X-Axis:** `[Average Order Value]`, `[Average Basket Size]`.

---

### 📄 Page 3: Product & Category Performance (Drill-Through Target)
* **Business Objective:** Analyze SKU-level velocity, product profitability, price tier performance, and brand dynamics.
* **Target Audience:** Merchandising Director, Category Managers, Inventory Planners.
* **Drill-Through Filter:** `DimProduct[ProductKey]`, `DimProduct[Category]`, `DimProduct[Subcategory]`.

#### Visual Inventory:
1. **Visual 3.1 — Category Profitability Treemap (Treemap):**
   - **Category:** `DimProduct[Category]` $\rightarrow$ `DimProduct[Subcategory]`.
   - **Values:** `[Net Revenue]`.
   - **Color Saturation:** `[Gross Margin %]`.
2. **Visual 3.2 — Price Tier Contribution (100% Stacked Bar Chart):**
   - **Y-Axis:** `DimProduct[Category]`.
   - **X-Axis:** `[Net Revenue]`.
   - **Legend:** `DimProduct[PriceTier]` (`Budget`, `Mid-Range`, `Premium`).
3. **Visual 3.3 — Top 10 vs. Bottom 10 Products by Revenue (Ranked Horizontal Bar):**
   - **Y-Axis:** `DimProduct[ProductName]`.
   - **X-Axis:** `[Net Revenue]`.
   - **Data Labels:** `[Units Sold]`, `[Gross Margin %]`.
4. **Visual 3.4 — Product Catalog Deep Dive Grid (Matrix):**
   - **Rows:** `Category` $\rightarrow$ `Subcategory` $\rightarrow$ `ProductName` $\rightarrow$ `SKU`.
   - **Values:** `[Units Sold]`, `[Average Selling Price]`, `[Average Unit Cost]`, `[Net Revenue]`, `[Gross Profit]`, `[Gross Margin %]`, `[Return Rate % (Units)]`.

---

### 📄 Page 4: Customer Analytics & Loyalty (Drill-Through Target)
* **Business Objective:** Understand customer demographics, acquisition cohorts, repeat purchase loyalty, and B2B vs. B2C contribution.
* **Target Audience:** VP of Marketing, CRM Manager, Customer Retention Lead.
* **Drill-Through Filter:** `DimCustomer[CustomerKey]`, `DimCustomer[CustomerID]`.

#### Visual Inventory:
1. **Visual 4.1 — Customer Segment & Loyalty Summary Cards:**
   - `[Active Customers]`, `[Repeat Customers]`, `[Repeat Customer Rate %]`, `[Customer Revenue]`, `[Orders per Customer]`.
2. **Visual 4.2 — Customer Type Comparison (B2C vs. B2B Wholesale) (Gauge / Split Bar):**
   - **Dimension:** `DimCustomer[CustomerType]`.
   - **Measures:** `[Net Revenue]`, `[Orders]`, `[AOV]`, `[Gross Margin %]`.
   - **Business Value:** Highlights that while B2B accounts represent ~5% of customers, they drive ~40.8% of net revenue with higher AOV.
3. **Visual 4.3 — Age Demographics & Gender Breakdown (Clustered Column Chart):**
   - **X-Axis:** `DimCustomer[AgeGroup]` (`18-24`, `25-34`, `35-44`, `45-54`, `55+`).
   - **Y-Axis:** `[Net Revenue]`.
   - **Legend:** `DimCustomer[Gender]`.
4. **Visual 4.4 — Repeat Purchase Frequency Distribution (Histogram / Column):**
   - **X-Axis:** Order count bins (1 Order, 2-4 Orders, 5-9 Orders, 10+ Orders).
   - **Y-Axis:** Customer count & `[Net Revenue]`.

---

### 📄 Page 5: Returns & Refunds Analysis
* **Business Objective:** Monitor product return rates, quantify refund dollars, diagnose return reasons, and safeguard net realized revenue.
* **Target Audience:** Supply Chain Director, Quality Assurance Lead, Customer Experience Manager.

#### Visual Inventory:
1. **Visual 5.1 — Returns KPI Deck:**
   - `[Return Quantity]`, `[Refund Amount]`, `[Return Rate % (Units)]`, `[Net Realized Revenue]`.
2. **Visual 5.2 — Return Reasons Pareto Analysis (Pareto / Clustered Column with Line):**
   - **X-Axis:** `FactReturns[ReturnReason]` (`Defective/Damaged`, `Size/Fit Issue`, `Buyer Remorse`, `Wrong Item Shipped`, `Late Delivery`).
   - **Column Values:** `[Return Quantity]`.
   - **Line Values:** Cumulative % of Returns.
   - **Business Value:** Identifies the top 20% of operational failure reasons causing 80% of return volume.
3. **Visual 5.3 — Category & Subcategory Return Rate Heatmap (Matrix):**
   - **Rows:** `DimProduct[Category]` $\rightarrow$ `DimProduct[Subcategory]`.
   - **Values:** `[Units Sold]`, `[Return Quantity]`, `[Return Rate % (Units)]`, `[Refund Amount]`.
4. **Visual 5.4 — Channel Return Propensity (Bar Chart):**
   - **Y-Axis:** `DimSalesChannel[ChannelName]`.
   - **X-Axis:** `[Return Rate % (Units)]`, `[Refund Amount]`.

---

### 📄 Page 6: Geographic & Regional Performance (Drill-Through Target)
* **Business Objective:** Map revenue distribution, regional profitability, and cross-border shipping density across North America and Europe.
* **Target Audience:** Head of International Logistics, Regional Sales Directors.
* **Drill-Through Filter:** `DimLocation[Country]`, `DimLocation[Region]`, `DimLocation[City]`.

#### Visual Inventory:
1. **Visual 6.1 — Global Revenue Bubble Map (Azure Map / Shape Map):**
   - **Location:** `DimLocation[City]`, `DimLocation[Country]`.
   - **Bubble Size:** `[Net Revenue]`.
   - **Bubble Color:** `[Gross Margin %]`.
2. **Visual 6.2 — Country Performance Ranking (Horizontal Bar Chart):**
   - **Y-Axis:** `DimLocation[Country]` (`United States`, `Canada`, `United Kingdom`, `Germany`, `France`, `Netherlands`).
   - **X-Axis:** `[Net Revenue]`.
   - **Tooltips:** `[Orders]`, `[Gross Profit]`, `[Return Rate % (Units)]`.
3. **Visual 6.3 — Top 10 Metro Markets (Clustered Bar):**
   - **Y-Axis:** `DimLocation[City]`.
   - **X-Axis:** `[Net Revenue]`, `[Orders]`.
4. **Visual 6.4 — Geographic Financial Matrix (Matrix):**
   - **Rows:** `Country` $\rightarrow$ `StateProvince` $\rightarrow$ `City`.
   - **Values:** `[Orders]`, `[Units Sold]`, `[Net Revenue]`, `[Gross Profit]`, `[Gross Margin %]`, `[Refund Amount]`.

---

### 📄 Page 7: Sales Channel & Payment Method Dynamics
* **Business Objective:** Evaluate channel conversion efficiency, payment method adoption, and financing/BNPL trends.
* **Target Audience:** Chief Commercial Officer, Head of Payments & Checkout.

#### Visual Inventory:
1. **Visual 7.1 — Channel Mix & AOV Comparison (Combo Column & Line):**
   - **X-Axis:** `DimSalesChannel[ChannelName]`.
   - **Column Values:** `[Net Revenue]`.
   - **Line Values:** `[Average Order Value]`.
2. **Visual 7.2 — Payment Method Adoption & Revenue Share (Donut / Treemap):**
   - **Category:** `DimPaymentMethod[PaymentMethodName]`.
   - **Values:** `[Net Revenue]`.
   - **Tooltips:** `[Orders]`, `[AOV]`.
3. **Visual 7.3 — Channel-to-Payment Method Affinity (Matrix with Heatmap):**
   - **Rows:** `DimSalesChannel[ChannelName]`.
   - **Columns:** `DimPaymentMethod[PaymentMethodName]`.
   - **Values:** `[Net Revenue]`.
4. **Visual 7.4 — Channel Profitability & Discounting (Scatter Plot):**
   - **X-Axis:** `[Weighted Discount Rate %]`.
   - **Y-Axis:** `[Gross Margin %]`.
   - **Bubble Size:** `[Net Revenue]`.
   - **Details:** `DimSalesChannel[ChannelName]`.

---

### 📄 Page 8: Time & Trend Analysis (Seasonal Decomposition)
* **Business Objective:** Track long-term growth trajectories, quarterly performance pacing, and seasonal anomalies.
* **Target Audience:** Financial Planning & Analysis (FP&A) Team, Executive Committee.

#### Visual Inventory:
1. **Visual 8.1 — 3-Year Monthly Revenue Pacing (Multi-Line Chart):**
   - **X-Axis:** `DimDate[MonthName]` (Jan to Dec).
   - **Y-Axis:** `[Net Revenue]`.
   - **Legend:** `DimDate[Year]` (`2023`, `2024`, `2025`).
   - **Business Value:** Directly overlays the 3 calendar years to expose seasonal repeatability.
2. **Visual 8.2 — Cumulative YTD Revenue Trajectory (Area Chart):**
   - **X-Axis:** `DimDate[DayOfMonth]` / `Month`.
   - **Values:** `[YTD Net Revenue]`, `[YTD Gross Profit]`.
3. **Visual 8.3 — Quarterly Financial Growth Table (Matrix):**
   - **Rows:** `DimDate[Year]` $\rightarrow$ `DimDate[YearQuarter]`.
   - **Values:** `[Net Revenue]`, `[YoY Net Revenue Growth %]`, `[Gross Profit]`, `[Gross Margin %]`, `[Orders]`, `[Units Sold]`.
4. **Visual 8.4 — Day of Week vs. Weekend Performance (Clustered Column):**
   - **X-Axis:** `DimDate[DayOfWeekName]`.
   - **Y-Axis:** `[Net Revenue]`, `[Orders]`.
   - **Color:** `DimDate[IsWeekend]`.

---

## 3. Interactive Navigation & Drill-Through Specification

### 3.1 Sidebar Page Navigation System
* **Button Style:** Clean corporate pills with page icons (`Overview`, `Sales`, `Products`, `Customers`, `Returns`, `Locations`, `Channels`, `Trends`).
* **Active State:** Navy Blue highlight `#1B365D` with white text.
* **Action:** `Type = Page Navigation` $\rightarrow$ Target Page.
* **Global Reset Button:** `Type = Bookmark` (Resets all slicers and cross-filtering to default).

### 3.2 Analytical Drill-Through Paths
1. **Product Drill-Through:** Right-clicking any product visual on Pages 1, 2, or 8 routes to **Page 3 (Product Performance)**, filtering the page down to that specific product SKU, displaying its historical revenue, pricing, cost, and return rate.
2. **Customer Drill-Through:** Right-clicking any customer group routes to **Page 4 (Customer Analytics)**.
3. **Geographic Drill-Through:** Right-clicking a country/city on Page 1 or 7 routes to **Page 6 (Geographic Performance)**.

---

## 4. Visual Quality Assurance & Accessibility Standards

* **Formatting Consistency:**
  - Currency: `$#,##0.00` for unit prices/AOV, `$#,##0` (or `$#,##0.00`) for top-level revenue.
  - Percentages: `0.0%` (e.g. `53.1%`, `36.8%`).
  - Numbers: `#,##0` (e.g. `32,273` orders).
* **Color Blindness Accessibility:** Palette tested for Deuteranopia/Protanopia readability (avoiding red/green without redundant icons or position markers).
* **Zero Chart Junk:** All gridlines dimmed to light gray (`#EFEFEF`), zero 3D visual distortions, high data-to-ink ratio.
