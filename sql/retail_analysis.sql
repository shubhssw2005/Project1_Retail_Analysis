-- ============================================================
-- RETAIL ANALYTICS — SQL ANALYSIS
-- Dataset  : retail_sales (cleaned / transformed)
-- Dialect  : Standard SQL (compatible with MySQL / PostgreSQL)
-- ============================================================
-- TABLE ASSUMED:
--   retail_sales (
--     Order_ID, Order_Date, Customer_ID, Customer_Name,
--     Customer_Segment, City, Region, Product_ID, Product_Name,
--     Category, Sub_Category, Quantity, Unit_Price, Discount,
--     Sales, Profit, Shipping_Cost, Payment_Method,
--     Is_Return, Return_Flag, Year, Month, Month_Name, Quarter,
--     Day_of_Week, Profit_Margin, Revenue_Category,
--     Total_Revenue_Impact, Customer_Segment_Code, Is_Discounted,
--     Customer_Value_Segment, Product_Performance_Category
--   )
-- ============================================================


-- ────────────────────────────────────────────────────────────
-- SECTION 1: BASIC KPIs
-- ────────────────────────────────────────────────────────────

-- Query 1: Overall Business KPIs
-- Business Question: What are the headline numbers for the entire dataset?
SELECT
    COUNT(DISTINCT Order_ID)           AS Total_Orders,
    COUNT(DISTINCT Customer_ID)        AS Total_Customers,
    COUNT(DISTINCT Product_ID)         AS Total_Products,
    ROUND(SUM(Sales), 2)               AS Total_Revenue,
    ROUND(SUM(Profit), 2)              AS Total_Profit,
    ROUND(AVG(Sales), 2)               AS Avg_Order_Value,
    ROUND(SUM(Profit) / SUM(Sales) * 100, 2) AS Overall_Profit_Margin_Pct,
    ROUND(SUM(Sales) / COUNT(DISTINCT Customer_ID), 2) AS Revenue_Per_Customer,
    SUM(Quantity)                      AS Total_Units_Sold,
    ROUND(SUM(Shipping_Cost), 2)       AS Total_Shipping_Cost
FROM retail_sales;


-- Query 2: Revenue and Profit by Year
-- Business Question: How did business grow year-over-year?
SELECT
    Year,
    COUNT(DISTINCT Order_ID)              AS Total_Orders,
    ROUND(SUM(Sales), 2)                  AS Total_Revenue,
    ROUND(SUM(Profit), 2)                 AS Total_Profit,
    ROUND(AVG(Sales), 2)                  AS Avg_Order_Value,
    ROUND(SUM(Profit) / SUM(Sales) * 100, 2) AS Profit_Margin_Pct
FROM retail_sales
GROUP BY Year
ORDER BY Year;


-- Query 3: Monthly Revenue Summary
-- Business Question: Which months generate the highest and lowest revenue?
SELECT
    Year,
    Month,
    Month_Name,
    COUNT(DISTINCT Order_ID)   AS Orders,
    ROUND(SUM(Sales), 2)       AS Monthly_Revenue,
    ROUND(SUM(Profit), 2)      AS Monthly_Profit,
    ROUND(AVG(Sales), 2)       AS Avg_Order_Value
FROM retail_sales
GROUP BY Year, Month, Month_Name
ORDER BY Year, Month;


-- Query 4: Quarterly Revenue with YoY Change
-- Business Question: How does each quarter compare between 2022 and 2023?
SELECT
    Quarter,
    Year,
    ROUND(SUM(Sales), 2)   AS Quarterly_Revenue,
    ROUND(SUM(Profit), 2)  AS Quarterly_Profit,
    COUNT(DISTINCT Order_ID) AS Orders
FROM retail_sales
GROUP BY Quarter, Year
ORDER BY Quarter, Year;


-- ────────────────────────────────────────────────────────────
-- SECTION 2: CATEGORY ANALYSIS
-- ────────────────────────────────────────────────────────────

-- Query 5: Sales and Profit by Category
-- Business Question: Which product categories drive the most revenue and profit?
SELECT
    Category,
    COUNT(DISTINCT Order_ID)              AS Total_Orders,
    SUM(Quantity)                         AS Units_Sold,
    ROUND(SUM(Sales), 2)                  AS Total_Revenue,
    ROUND(SUM(Profit), 2)                 AS Total_Profit,
    ROUND(AVG(Sales), 2)                  AS Avg_Order_Value,
    ROUND(SUM(Profit) / SUM(Sales) * 100, 2) AS Profit_Margin_Pct,
    ROUND(SUM(Sales) / (SELECT SUM(Sales) FROM retail_sales) * 100, 2) AS Revenue_Share_Pct
FROM retail_sales
GROUP BY Category
ORDER BY Total_Revenue DESC;


-- Query 6: Sub-Category Performance
-- Business Question: Within each category, which sub-categories perform best?
SELECT
    Category,
    Sub_Category,
    COUNT(DISTINCT Order_ID)   AS Orders,
    ROUND(SUM(Sales), 2)       AS Revenue,
    ROUND(SUM(Profit), 2)      AS Profit,
    ROUND(AVG(Discount) * 100, 1) AS Avg_Discount_Pct
FROM retail_sales
GROUP BY Category, Sub_Category
ORDER BY Category, Revenue DESC;


-- Query 7: Category Revenue Trend (Monthly)
-- Business Question: How does each category's revenue trend over months?
SELECT
    Category,
    Year,
    Month_Name,
    ROUND(SUM(Sales), 2) AS Monthly_Revenue
FROM retail_sales
GROUP BY Category, Year, Month_Name
ORDER BY Category, Year, MIN(Month);


-- ────────────────────────────────────────────────────────────
-- SECTION 3: REGIONAL ANALYSIS
-- ────────────────────────────────────────────────────────────

-- Query 8: Sales by Region
-- Business Question: Which region generates the highest revenue?
SELECT
    Region,
    COUNT(DISTINCT Order_ID)              AS Orders,
    COUNT(DISTINCT Customer_ID)           AS Customers,
    ROUND(SUM(Sales), 2)                  AS Total_Revenue,
    ROUND(SUM(Profit), 2)                 AS Total_Profit,
    ROUND(AVG(Sales), 2)                  AS Avg_Order_Value,
    ROUND(SUM(Profit) / SUM(Sales) * 100, 2) AS Profit_Margin_Pct
FROM retail_sales
GROUP BY Region
ORDER BY Total_Revenue DESC;


-- Query 9: Sales by City
-- Business Question: Which cities are the top revenue contributors?
SELECT
    City,
    Region,
    COUNT(DISTINCT Order_ID)   AS Orders,
    COUNT(DISTINCT Customer_ID) AS Customers,
    ROUND(SUM(Sales), 2)       AS Total_Revenue,
    ROUND(SUM(Profit), 2)      AS Total_Profit
FROM retail_sales
GROUP BY City, Region
ORDER BY Total_Revenue DESC;


-- Query 10: Category Performance by Region
-- Business Question: Which categories sell best in each region?
SELECT
    Region,
    Category,
    ROUND(SUM(Sales), 2)   AS Revenue,
    ROUND(SUM(Profit), 2)  AS Profit
FROM retail_sales
GROUP BY Region, Category
ORDER BY Region, Revenue DESC;


-- ────────────────────────────────────────────────────────────
-- SECTION 4: CUSTOMER ANALYSIS
-- ────────────────────────────────────────────────────────────

-- Query 11: Top 10 Customers by Revenue
-- Business Question: Who are our highest-value customers?
SELECT
    Customer_ID,
    Customer_Name,
    Customer_Segment,
    City,
    COUNT(DISTINCT Order_ID)   AS Total_Orders,
    SUM(Quantity)              AS Units_Purchased,
    ROUND(SUM(Sales), 2)       AS Total_Spending,
    ROUND(SUM(Profit), 2)      AS Profit_Contributed,
    ROUND(AVG(Sales), 2)       AS Avg_Order_Value
FROM retail_sales
GROUP BY Customer_ID, Customer_Name, Customer_Segment, City
ORDER BY Total_Spending DESC
LIMIT 10;


-- Query 12: Customer Count by Segment
-- Business Question: How is the customer base distributed across segments?
SELECT
    Customer_Segment,
    COUNT(DISTINCT Customer_ID)           AS Customers,
    COUNT(DISTINCT Order_ID)              AS Orders,
    ROUND(SUM(Sales), 2)                  AS Total_Revenue,
    ROUND(AVG(Sales), 2)                  AS Avg_Order_Value,
    ROUND(SUM(Sales) / (SELECT SUM(Sales) FROM retail_sales) * 100, 2) AS Revenue_Share_Pct
FROM retail_sales
GROUP BY Customer_Segment
ORDER BY Total_Revenue DESC;


-- Query 13: Repeat Customers
-- Business Question: How many customers placed more than one order?
SELECT
    purchase_frequency,
    COUNT(*) AS Customer_Count
FROM (
    SELECT
        Customer_ID,
        COUNT(DISTINCT Order_ID) AS purchase_frequency
    FROM retail_sales
    GROUP BY Customer_ID
) freq_tbl
GROUP BY purchase_frequency
ORDER BY purchase_frequency;


-- Query 14: Average Spending per Customer by City
-- Business Question: Where do customers spend the most on average?
SELECT
    City,
    Region,
    COUNT(DISTINCT Customer_ID)      AS Customers,
    ROUND(AVG(cust_total.total_spend), 2) AS Avg_Customer_Spend
FROM (
    SELECT
        Customer_ID,
        City,
        Region,
        SUM(Sales) AS total_spend
    FROM retail_sales
    GROUP BY Customer_ID, City, Region
) cust_total
GROUP BY City, Region
ORDER BY Avg_Customer_Spend DESC;


-- ────────────────────────────────────────────────────────────
-- SECTION 5: PRODUCT ANALYSIS
-- ────────────────────────────────────────────────────────────

-- Query 15: Top 10 Products by Revenue
-- Business Question: Which are the best-selling products?
SELECT
    Product_ID,
    Product_Name,
    Category,
    COUNT(DISTINCT Order_ID)   AS Orders,
    SUM(Quantity)              AS Units_Sold,
    ROUND(SUM(Sales), 2)       AS Total_Revenue,
    ROUND(SUM(Profit), 2)      AS Total_Profit,
    ROUND(AVG(Unit_Price), 2)  AS Avg_Unit_Price
FROM retail_sales
GROUP BY Product_ID, Product_Name, Category
ORDER BY Total_Revenue DESC
LIMIT 10;


-- Query 16: Bottom 10 Products by Revenue
-- Business Question: Which products underperform and need attention?
SELECT
    Product_ID,
    Product_Name,
    Category,
    COUNT(DISTINCT Order_ID)   AS Orders,
    SUM(Quantity)              AS Units_Sold,
    ROUND(SUM(Sales), 2)       AS Total_Revenue,
    ROUND(SUM(Profit), 2)      AS Total_Profit
FROM retail_sales
GROUP BY Product_ID, Product_Name, Category
ORDER BY Total_Revenue ASC
LIMIT 10;


-- Query 17: Most Profitable Products
-- Business Question: Which products deliver the highest profit margins?
SELECT
    Product_Name,
    Category,
    ROUND(SUM(Sales), 2)                  AS Total_Revenue,
    ROUND(SUM(Profit), 2)                 AS Total_Profit,
    ROUND(SUM(Profit) / SUM(Sales) * 100, 2) AS Profit_Margin_Pct
FROM retail_sales
GROUP BY Product_Name, Category
ORDER BY Profit_Margin_Pct DESC
LIMIT 10;


-- Query 18: Products with Negative Total Profit (Loss-Makers)
-- Business Question: Which products are consistently returning losses?
SELECT
    Product_ID,
    Product_Name,
    Category,
    COUNT(*) AS Orders,
    ROUND(SUM(Sales), 2)   AS Total_Revenue,
    ROUND(SUM(Profit), 2)  AS Total_Profit
FROM retail_sales
GROUP BY Product_ID, Product_Name, Category
HAVING Total_Profit < 0
ORDER BY Total_Profit ASC;


-- ────────────────────────────────────────────────────────────
-- SECTION 6: DISCOUNT ANALYSIS
-- ────────────────────────────────────────────────────────────

-- Query 19: Sales and Profit by Discount Level
-- Business Question: Does higher discount hurt overall profitability?
SELECT
    ROUND(Discount * 100, 0) AS Discount_Pct,
    COUNT(DISTINCT Order_ID)              AS Orders,
    ROUND(AVG(Sales), 2)                  AS Avg_Sales,
    ROUND(SUM(Sales), 2)                  AS Total_Sales,
    ROUND(SUM(Profit), 2)                 AS Total_Profit,
    ROUND(SUM(Profit) / SUM(Sales) * 100, 2) AS Profit_Margin_Pct
FROM retail_sales
GROUP BY Discount_Pct
ORDER BY Discount_Pct;


-- Query 20: Return Rate Analysis
-- Business Question: What percentage of orders are returns?
SELECT
    Return_Flag,
    COUNT(*)                                             AS Orders,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM retail_sales), 2) AS Pct_of_Total,
    ROUND(SUM(Sales), 2)                                 AS Total_Sales,
    ROUND(ABS(SUM(Profit)), 2)                           AS Total_Impact
FROM retail_sales
GROUP BY Return_Flag;


-- ────────────────────────────────────────────────────────────
-- SECTION 7: WINDOW FUNCTIONS
-- ────────────────────────────────────────────────────────────

-- Query 21: Running Total Revenue by Order Date
-- Business Question: How does cumulative revenue grow over time?
SELECT
    Order_Date,
    Order_ID,
    Sales,
    ROUND(SUM(Sales) OVER (ORDER BY Order_Date ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW), 2)
        AS Running_Total_Revenue
FROM retail_sales
ORDER BY Order_Date
LIMIT 50;


-- Query 22: Customer Revenue Rank
-- Business Question: What is each customer's rank by total spending?
SELECT
    Customer_ID,
    Customer_Name,
    ROUND(SUM(Sales), 2) AS Total_Spending,
    RANK() OVER (ORDER BY SUM(Sales) DESC) AS Revenue_Rank
FROM retail_sales
GROUP BY Customer_ID, Customer_Name
ORDER BY Revenue_Rank
LIMIT 20;


-- Query 23: Product Revenue Rank within Category
-- Business Question: Which product ranks highest within its own category?
SELECT
    Category,
    Product_Name,
    ROUND(SUM(Sales), 2) AS Total_Revenue,
    RANK() OVER (PARTITION BY Category ORDER BY SUM(Sales) DESC) AS Rank_In_Category
FROM retail_sales
GROUP BY Category, Product_Name
ORDER BY Category, Rank_In_Category;


-- Query 24: Month-over-Month Revenue Growth
-- Business Question: What is the percentage change in revenue each month?
WITH monthly_rev AS (
    SELECT
        Year,
        Month,
        Month_Name,
        ROUND(SUM(Sales), 2) AS Monthly_Revenue
    FROM retail_sales
    GROUP BY Year, Month, Month_Name
)
SELECT
    Year,
    Month,
    Month_Name,
    Monthly_Revenue,
    LAG(Monthly_Revenue) OVER (ORDER BY Year, Month) AS Prev_Month_Revenue,
    ROUND(
        (Monthly_Revenue - LAG(Monthly_Revenue) OVER (ORDER BY Year, Month))
        / NULLIF(LAG(Monthly_Revenue) OVER (ORDER BY Year, Month), 0) * 100,
        2
    ) AS MoM_Growth_Pct
FROM monthly_rev
ORDER BY Year, Month;


-- Query 25: Contribution of Top 20% Customers to Total Revenue (Pareto)
-- Business Question: Do 20% of customers drive 80% of revenue?
WITH customer_rev AS (
    SELECT
        Customer_ID,
        SUM(Sales) AS Total_Revenue,
        NTILE(5) OVER (ORDER BY SUM(Sales) DESC) AS Quintile
    FROM retail_sales
    GROUP BY Customer_ID
)
SELECT
    Quintile,
    COUNT(*) AS Customers,
    ROUND(SUM(Total_Revenue), 2) AS Quintile_Revenue,
    ROUND(SUM(Total_Revenue) / (SELECT SUM(Sales) FROM retail_sales) * 100, 2) AS Revenue_Share_Pct
FROM customer_rev
GROUP BY Quintile
ORDER BY Quintile;


-- ────────────────────────────────────────────────────────────
-- SECTION 8: CTEs FOR COMPLEX ANALYSIS
-- ────────────────────────────────────────────────────────────

-- Query 26: Category Profitability vs Company Average
-- Business Question: Which categories perform above the company average margin?
WITH company_avg AS (
    SELECT ROUND(SUM(Profit) / SUM(Sales) * 100, 2) AS Avg_Margin
    FROM retail_sales
),
cat_margin AS (
    SELECT
        Category,
        ROUND(SUM(Sales), 2)                  AS Revenue,
        ROUND(SUM(Profit), 2)                 AS Profit,
        ROUND(SUM(Profit) / SUM(Sales) * 100, 2) AS Margin_Pct
    FROM retail_sales
    GROUP BY Category
)
SELECT
    c.Category,
    c.Revenue,
    c.Profit,
    c.Margin_Pct,
    a.Avg_Margin AS Company_Avg_Margin,
    CASE
        WHEN c.Margin_Pct >= a.Avg_Margin THEN 'Above Average'
        ELSE 'Below Average'
    END AS Performance_vs_Avg
FROM cat_margin c
CROSS JOIN company_avg a
ORDER BY c.Margin_Pct DESC;


-- Query 27: RFM Segmentation (Recency, Frequency, Monetary)
-- Business Question: Which customers are high-value based on RFM scoring?
WITH rfm_base AS (
    SELECT
        Customer_ID,
        Customer_Name,
        MAX(Order_Date)              AS Last_Order_Date,
        COUNT(DISTINCT Order_ID)     AS Frequency,
        ROUND(SUM(Sales), 2)         AS Monetary
    FROM retail_sales
    GROUP BY Customer_ID, Customer_Name
),
rfm_scores AS (
    SELECT
        Customer_ID,
        Customer_Name,
        DATEDIFF('2023-12-31', Last_Order_Date) AS Recency_Days,
        Frequency,
        Monetary,
        NTILE(5) OVER (ORDER BY DATEDIFF('2023-12-31', Last_Order_Date) ASC)  AS R_Score,
        NTILE(5) OVER (ORDER BY Frequency  DESC) AS F_Score,
        NTILE(5) OVER (ORDER BY Monetary   DESC) AS M_Score
    FROM rfm_base
)
SELECT
    Customer_ID,
    Customer_Name,
    Recency_Days,
    Frequency,
    Monetary,
    R_Score,
    F_Score,
    M_Score,
    (R_Score + F_Score + M_Score) AS RFM_Total,
    CASE
        WHEN (R_Score + F_Score + M_Score) >= 12 THEN 'Champion'
        WHEN (R_Score + F_Score + M_Score) >= 9  THEN 'Loyal'
        WHEN (R_Score + F_Score + M_Score) >= 6  THEN 'Potential'
        ELSE 'At Risk'
    END AS RFM_Segment
FROM rfm_scores
ORDER BY RFM_Total DESC
LIMIT 20;


-- Query 28: Monthly Revenue with 3-Month Rolling Average
-- Business Question: What is the smoothed revenue trend (removes noise)?
WITH monthly AS (
    SELECT
        Year,
        Month,
        ROUND(SUM(Sales), 2) AS Revenue
    FROM retail_sales
    GROUP BY Year, Month
)
SELECT
    Year,
    Month,
    Revenue,
    ROUND(AVG(Revenue) OVER (
        ORDER BY Year, Month
        ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
    ), 2) AS Rolling_3M_Avg
FROM monthly
ORDER BY Year, Month;


-- Query 29: Category Share of Revenue per Region
-- Business Question: Does category preference differ by region?
WITH reg_total AS (
    SELECT Region, SUM(Sales) AS Region_Revenue
    FROM retail_sales
    GROUP BY Region
)
SELECT
    r.Region,
    s.Category,
    ROUND(SUM(s.Sales), 2)                             AS Category_Revenue,
    ROUND(SUM(s.Sales) / r.Region_Revenue * 100, 2)   AS Category_Share_Pct
FROM retail_sales s
JOIN reg_total r ON s.Region = r.Region
GROUP BY r.Region, s.Category, r.Region_Revenue
ORDER BY r.Region, Category_Share_Pct DESC;


-- Query 30: Top 3 Products per Category by Revenue (Window Function)
-- Business Question: Which three products lead each category in revenue?
WITH prod_rank AS (
    SELECT
        Category,
        Product_Name,
        ROUND(SUM(Sales), 2)                                        AS Revenue,
        ROW_NUMBER() OVER (PARTITION BY Category ORDER BY SUM(Sales) DESC) AS rn
    FROM retail_sales
    GROUP BY Category, Product_Name
)
SELECT
    Category,
    Product_Name,
    Revenue,
    rn AS Category_Rank
FROM prod_rank
WHERE rn <= 3
ORDER BY Category, Category_Rank;

-- ============================================================
-- END OF retail_analysis.sql
-- Total queries: 30
-- ============================================================
