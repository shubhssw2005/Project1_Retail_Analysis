# 🛒 Project 1 — Retail Analytics

> End-to-end retail sales analysis covering dataset profiling, cleaning,
> feature engineering, exploratory analysis, and SQL-based business intelligence.

---

## 📌 Business Problem Statement

A multi-city Indian retail business wants to understand its sales performance
across product categories, regions, customer segments, and time periods.
The goal is to identify:

- Which categories and products drive the most revenue and profit
- Which regions and cities are underperforming
- How discounts affect profitability
- Which customers are most valuable (RFM segmentation)
- Seasonal patterns to inform inventory and marketing decisions

---

## 📂 Dataset Description

| Attribute        | Detail                                      |
|------------------|---------------------------------------------|
| Source           | Synthetically generated (realistic Indian retail data) |
| Rows             | 1,015 raw (1,000 unique orders + 15 duplicate orders) |
| Columns          | 18 raw → 32 after transformation            |
| Date Range       | 2022-01-01 to 2023-12-31                    |
| Geography        | 7 Indian cities across 4 regions            |
| Products         | 50 products across 5 categories             |
| Customers        | 167 unique customers in the included data   |

### Intentional Data Quality Issues (for practice)
| Issue                       | Count |
|-----------------------------|-------|
| Missing values in `Profit`  | 51    |
| Missing `Customer_Segment`  | 20    |
| Duplicate rows              | 15    |
| Negative profits (returns)  | ~25   |
| Duplicate rows before category standardization | 10 exact; 15 after category normalization |
| Product sub-category inconsistency | Resolved to the modal sub-category per Product_ID |

---

## 🗂️ Folder Structure

```
Project1_Retail_Analytics/
│
├── data/
│   ├── raw/
│   │   └── retail_sales.csv                  # Raw dataset (1,015 rows × 18 columns)
│   └── processed/
│       ├── cleaned_retail_sales.csv           # After cleaning (1,000 rows × 20 columns)
│       ├── transformed_retail_sales.csv       # After feature engineering (32 columns)
│       ├── FactSales.csv                      # Star schema: fact table
│       ├── DimCustomer.csv                    # Star schema: customer dimension
│       ├── DimProduct.csv                     # Star schema: product dimension
│       └── DimDate.csv                        # Star schema: date dimension
│
├── python/
│   ├── data_cleaning.py                       # Full cleaning pipeline
│   ├── data_transformation.py                 # Feature engineering (12 new columns)
│   ├── analysis.py                            # KPIs + 12 EDA charts
│   ├── customer_analysis.py                   # Customer metrics and charts
│   ├── product_analysis.py                    # Product metrics and charts
│   └── data_understanding.py                  # Data profiling and EDA
│
├── notebooks/
│   ├── 01_Data_Understanding.ipynb
│   ├── 02_Data_Cleaning.ipynb
│   ├── 03_Data_Transformation.ipynb
│   ├── 04_Sales_Analysis.ipynb
│   ├── 05_Customer_Analysis.ipynb
│   └── 06_Product_Analysis.ipynb
│
├── sql/
│   └── retail_analysis.sql                    # 30 SQL queries across 8 sections
│
├── dashboard/
│   ├── Retail_DAX_Measures.dax                # 30+ Power BI DAX measures
│   ├── DateTable.dax                          # Date dimension DAX alternative
│   ├── PowerBI_Theme.json                     # Custom dashboard colour theme
│   ├── POWERBI_BUILD_GUIDE.md                 # Step-by-step build instructions
│   ├── executive_overview_preview.png         # Page 1 preview
│   ├── customer_analysis_preview.png          # Page 2 preview
│   └── product_analysis_preview.png           # Page 3 preview
│
├── screenshots/                               # 18 chart exports from Python
│   ├── 01_monthly_sales_trend.png
│   ├── 02_category_sales_bar.png
│   ├── 03_category_profit_bar.png
│   ├── 04_regional_sales_pie.png
│   ├── 05_top10_products.png
│   ├── 06_bottom10_products.png
│   ├── 07_discount_impact.png
│   ├── 08_quarterly_trend.png
│   ├── 09_sales_vs_profit_scatter.png
│   ├── 10_payment_method_distribution.png
│   ├── 11_heatmap_monthly_category.png
│   ├── 12_customer_segment_sales_box.png
│   ├── 13_top10_customers.png
│   ├── 14_customer_value_segments.png
│   ├── 15_top10_products.png
│   ├── 16_bottom10_products.png
│   ├── 17_customer_contribution.png
│   └── 18_repeat_customer_distribution.png
│
├── reports/
│   └── Final_Report.md                        # 18-section final project report
│
├── ppt/
│   └── Project_Presentation.html             # 8-slide presentation (open in browser)
│
└── README.md
```

---

## 🛠️ Tech Stack

| Tool / Library   | Purpose                              |
|------------------|--------------------------------------|
| Python 3.x       | Core language                        |
| Pandas           | Data manipulation and analysis       |
| NumPy            | Numerical computations               |
| Matplotlib       | Base visualisation library           |
| Seaborn          | Statistical visualisations           |
| SQL (MySQL / PostgreSQL) | Business intelligence queries |

---

## 🚀 How to Run

### Prerequisites
```bash
pip install -r ../requirements.txt
```

### Step-by-step execution

```powershell
python python\data_understanding.py
python python\clean_data.py
python python\data_transformation.py
python python\analysis.py
python python\customer_analysis.py
python python\product_analysis.py
```

> Each script prints a summary to the terminal and saves a text report to `reports/`.

### SQL Analysis
Import `transformed_retail_sales.csv` into PostgreSQL or SQLite as a table named
`retail_sales`, then run the queries in `sql/retail_analysis.sql`.

---

## 📊 KPIs Tracked

| KPI                        | Description                                     |
|----------------------------|-------------------------------------------------|
| Total Revenue              | Sum of all sales (net of discount)              |
| Total Profit               | Sum of all profits (after costs and returns)    |
| Total Orders               | Count of unique Order_IDs                       |
| Total Customers            | Count of unique Customer_IDs                    |
| Average Order Value (AOV)  | Total Revenue ÷ Total Orders                    |
| Profit Margin %            | Total Profit ÷ Total Revenue × 100              |
| Revenue per Customer       | Total Revenue ÷ Total Customers                 |
| Return Rate                | % of orders flagged as returns                  |
| Avg Discount %             | Mean discount across all orders                 |

---

## 🔍 Key Findings

- **Top Category**: Furniture
- **Top City**: Chennai
- **Peak Month**: December
- **Highest Profit Margin Category**: Books (37.94%)
- **Avg Discount Across All Orders**: 12.90%
- **Return Rate**: 2.40% (negative-profit proxy)
- **Top Customer**: Aadhya Bansal

---

## 📈 Visualisations Produced

| # | Chart                              | Insight Focus                     |
|---|------------------------------------|------------------------------------|
| 1 | Monthly Sales Trend (line)         | Seasonality, growth pattern        |
| 2 | Category Sales (bar)               | Revenue contribution per category  |
| 3 | Category Profit (horizontal bar)   | Profitability by category          |
| 4 | Regional Sales (pie)               | Geographic revenue share           |
| 5 | Top 10 Products (bar)              | Star products                      |
| 6 | Bottom 10 Products (bar)           | Weak products                      |
| 7 | Discount Impact (bar + pie)        | Discount strategy effectiveness    |
| 8 | Quarterly Trend (grouped bar)      | YoY quarterly comparison           |
| 9 | Sales vs Profit (scatter)          | Margin distribution by category    |
|10 | Payment Method (bar)               | Customer payment preferences       |
|11 | Monthly × Category Heatmap         | Demand patterns by time & category |
|12 | Customer Segment Sales (boxplot)   | Segment-wise order value spread    |

---

## 🗃️ SQL Analysis Summary

The `sql/retail_analysis.sql` file contains **30 queries** organised into:

| Section | Topic                   | Queries     |
|---------|-------------------------|-------------|
| 1       | Basic KPIs              | 1 – 4       |
| 2       | Category Analysis       | 5 – 7       |
| 3       | Regional Analysis       | 8 – 10      |
| 4       | Customer Analysis       | 11 – 14     |
| 5       | Product Analysis        | 15 – 18     |
| 6       | Discount & Returns      | 19 – 20     |
| 7       | Window Functions        | 21 – 25     |
| 8       | CTEs & Complex Queries  | 26 – 30     |

Highlights: RFM segmentation, 3-month rolling average, Pareto analysis,
month-over-month growth, and product ranking within category.

---

## 👤 Author

Internship Data Analytics Project — Retail Project, Days 21–35.
