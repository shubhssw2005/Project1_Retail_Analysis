# Retail Analytics - Power BI Dashboard Build Guide

## Status and source model

The prepared model uses a star schema: `FactSales` is related many-to-one to
`DimCustomer`, `DimProduct`, and `DimDate`. CSV source tables are in
`data/processed/`. The preview PNGs are static portfolio previews, not an
interactive Power BI report. Power BI Desktop is required to create and save
`Retail_Analytics.pbix`; it was not available when these assets were prepared.

## 1. Import

1. Open Power BI Desktop and import the four CSV tables from `data/processed/`.
2. Name the tables `FactSales`, `DimCustomer`, `DimProduct`, and `DimDate`.
3. Check inferred data types (date columns as Date; IDs as Text; measures as Decimal or Whole Number).
4. Create one-to-many, single-direction relationships from each dimension key to its fact foreign key:
   - `DimCustomer[Customer_ID]` → `FactSales[Customer_ID]`
   - `DimProduct[Product_ID]` → `FactSales[Product_ID]`
   - `DimDate[Date]` → `FactSales[Order_Date]`
5. Mark `DimDate` as the date table using its `Date` column.

`DateTable.dax` is an alternative way to create the date dimension. Use either
that table or the supplied `DimDate.csv`; do not import/create both.

## 2. Measures

Open **Table tools > New measure** and paste the measures from `Retail_DAX_Measures.dax`.
Create a dedicated measure table or place measures on `FactSales`.

## 3. Theme

Use **View > Themes > Browse for themes** and select `PowerBI_Theme.json`.

## 4. Page 1 - Executive Overview

Cards:
- Total Revenue
- Total Profit
- Profit Margin %
- Total Orders
- Total Customers
- Return Rate %

Visuals:
- Line chart: Month Name vs Total Revenue
- Bar chart: Category vs Total Revenue
- Bar chart: Region vs Total Revenue
- Bar chart: Customer Segment vs Total Profit
- Table: Year and Revenue YoY %

Slicers:
- Year
- Quarter
- Region
- Category
- Customer Segment

## 5. Page 2 - Customer Analysis

Cards:
- Total Customers
- Repeat Customer Count
- Revenue per Customer
- Average Order Value
- Pareto Revenue %

Visuals:
- Top 10 customers table
- Customer segment donut chart
- Revenue by city bar chart
- Customer value segment column chart
- RFM segmentation table
- Scatter chart: Customer revenue vs order count

Slicers:
- Region
- City
- Customer Segment
- Customer Value Segment

## 6. Page 3 - Product Analysis

Cards:
- Total Products
- Total Units Sold
- Average Discount %
- Return Rate %

Visuals:
- Top 10 products by revenue
- Bottom 10 products by revenue
- Category profit margin bar chart
- Sub-category revenue table
- Discount level vs profit
- Sales vs profit scatter chart

Slicers:
- Category
- Sub Category
- Region
- Product Performance Category

## 7. Formatting

- Use 16:9 canvas.
- Place title and filters consistently across pages.
- Turn off unnecessary chart headers.
- Sort monthly visuals by Month Number.
- Use the 2022 and 2023 year slicer to compare performance.
- Export each page as PNG for portfolio screenshots.

## 8. Save and publish

1. Save as `Retail_Analytics.pbix`.
2. If publishing is required, publish to Power BI Service and configure refresh.
3. Do not claim a report has been published until it is available in the service.
