"""
03_Data_Transformation.py
─────────────────────────────────────────────────────────────────────────────
Project  : Retail Analytics
Purpose  : Engineer new features from the cleaned dataset and save the
           result as transformed_retail_sales.csv.

New columns created:
  Temporal   : Year, Month, Month_Name, Quarter, Day_of_Week
  Financial  : Profit_Margin, Revenue_Category, Total_Revenue_Impact
  Encoding   : Customer_Segment_Code, Is_Discounted
  Behavioural: Customer_Value_Segment, Product_Performance_Category
─────────────────────────────────────────────────────────────────────────────
"""

import pandas as pd
import numpy as np
import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# ── Paths ────────────────────────────────────────────────────────────────────
BASE_DIR        = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLEANED_PATH    = os.path.join(BASE_DIR, "data", "processed", "cleaned_retail_sales.csv")
TRANSFORMED_PATH= os.path.join(BASE_DIR, "data", "processed", "transformed_retail_sales.csv")
RPT_DIR         = os.path.join(BASE_DIR, "reports")
REPORT_PATH     = os.path.join(RPT_DIR, "03_transformation_report.txt")
os.makedirs(RPT_DIR, exist_ok=True)


def sep(title: str = "", width: int = 65):
    if title:
        pad = (width - len(title) - 2) // 2
        print("=" * pad + f" {title} " + "=" * (width - pad - len(title) - 2))
    else:
        print("=" * width)


# ── Load ──────────────────────────────────────────────────────────────────────
def load_cleaned() -> pd.DataFrame:
    sep("Loading Cleaned Data")
    df = pd.read_csv(CLEANED_PATH, parse_dates=["Order_Date"])
    print(f"Loaded : {CLEANED_PATH}")
    print(f"Shape  : {df.shape}")
    return df


# ── 1. Temporal Features ──────────────────────────────────────────────────────
def add_temporal_features(df: pd.DataFrame) -> pd.DataFrame:
    sep("1. Temporal Features")
    df["Year"]        = df["Order_Date"].dt.year
    df["Month"]       = df["Order_Date"].dt.month
    df["Month_Name"]  = df["Order_Date"].dt.strftime("%B")
    df["Quarter"]     = df["Order_Date"].dt.quarter.apply(lambda q: f"Q{q}")
    df["Day_of_Week"] = df["Order_Date"].dt.strftime("%A")

    print("Created: Year, Month, Month_Name, Quarter, Day_of_Week")
    print(df[["Order_Date", "Year", "Month", "Month_Name", "Quarter", "Day_of_Week"]].head(3).to_string())
    return df


# ── 2. Financial Features ─────────────────────────────────────────────────────
def add_financial_features(df: pd.DataFrame) -> pd.DataFrame:
    sep("2. Financial Features")

    # Profit_Margin %
    df["Profit_Margin"] = np.where(
        df["Sales"] != 0,
        (df["Profit"] / df["Sales"] * 100).round(2),
        0.0
    )

    # Revenue_Category
    df["Revenue_Category"] = pd.cut(
        df["Sales"],
        bins=[0, 500, 1000, np.inf],
        labels=["Low", "Medium", "High"],
        right=True
    )

    # Total_Revenue_Impact = Sales - Shipping_Cost
    df["Total_Revenue_Impact"] = (df["Sales"] - df["Shipping_Cost"]).round(2)

    print("Created: Profit_Margin, Revenue_Category, Total_Revenue_Impact")
    print(f"\nRevenue_Category distribution:")
    print(df["Revenue_Category"].value_counts().to_string())
    print(f"\nProfit_Margin summary:")
    print(df["Profit_Margin"].describe().round(2).to_string())
    return df


# ── 3. Encoding Features ──────────────────────────────────────────────────────
def add_encoding_features(df: pd.DataFrame) -> pd.DataFrame:
    sep("3. Encoding Features")

    seg_map = {"Corporate": 1, "Consumer": 2, "Home Office": 3}
    df["Customer_Segment_Code"] = df["Customer_Segment"].map(seg_map).fillna(0).astype(int)

    df["Is_Discounted"] = (df["Discount"] > 0).astype(int)

    print("Created: Customer_Segment_Code (Corporate=1, Consumer=2, Home Office=3)")
    print("Created: Is_Discounted (1=discounted, 0=full price)")
    print(f"\nIs_Discounted distribution:")
    print(df["Is_Discounted"].value_counts().to_string())
    return df


# ── 4. Customer Value Segment ─────────────────────────────────────────────────
def add_customer_value_segment(df: pd.DataFrame) -> pd.DataFrame:
    sep("4. Customer Value Segment")

    cust_stats = df.groupby("Customer_ID").agg(
        purchase_count=("Order_ID", "count"),
        total_spending=("Sales", "sum")
    ).reset_index()

    # Score = normalised frequency + normalised spending
    cust_stats["freq_norm"]  = (cust_stats["purchase_count"] - cust_stats["purchase_count"].min()) / \
                               (cust_stats["purchase_count"].max() - cust_stats["purchase_count"].min() + 1e-9)
    cust_stats["spend_norm"] = (cust_stats["total_spending"] - cust_stats["total_spending"].min()) / \
                               (cust_stats["total_spending"].max() - cust_stats["total_spending"].min() + 1e-9)
    cust_stats["value_score"]= (cust_stats["freq_norm"] + cust_stats["spend_norm"]) / 2

    low_cut  = cust_stats["value_score"].quantile(0.33)
    high_cut = cust_stats["value_score"].quantile(0.67)

    def classify(score):
        if score >= high_cut:
            return "High"
        elif score >= low_cut:
            return "Medium"
        else:
            return "Low"

    cust_stats["Customer_Value_Segment"] = cust_stats["value_score"].apply(classify)

    df = df.merge(
        cust_stats[["Customer_ID", "Customer_Value_Segment"]],
        on="Customer_ID",
        how="left"
    )

    print("Created: Customer_Value_Segment (High / Medium / Low)")
    print(df["Customer_Value_Segment"].value_counts().to_string())
    return df


# ── 5. Product Performance Category ──────────────────────────────────────────
def add_product_performance(df: pd.DataFrame) -> pd.DataFrame:
    sep("5. Product Performance Category")

    prod_stats = df.groupby("Product_ID").agg(
        total_sales  =("Sales",  "sum"),
        total_profit =("Profit", "sum"),
        order_count  =("Order_ID","count")
    ).reset_index()

    low_sales  = prod_stats["total_sales"].quantile(0.33)
    high_sales = prod_stats["total_sales"].quantile(0.67)

    def classify_product(row):
        if row["total_profit"] < 0:
            return "Loss-Making"
        elif row["total_sales"] >= high_sales:
            return "Top Performer"
        elif row["total_sales"] >= low_sales:
            return "Average Performer"
        else:
            return "Low Performer"

    prod_stats["Product_Performance_Category"] = prod_stats.apply(classify_product, axis=1)

    df = df.merge(
        prod_stats[["Product_ID", "Product_Performance_Category"]],
        on="Product_ID",
        how="left"
    )

    print("Created: Product_Performance_Category (Top Performer / Average Performer / Low Performer / Loss-Making)")
    print(df["Product_Performance_Category"].value_counts().to_string())
    return df


# ── Save & Report ─────────────────────────────────────────────────────────────
def save_transformed(df: pd.DataFrame):
    df.to_csv(TRANSFORMED_PATH, index=False)
    print(f"\nTransformed data saved to: {TRANSFORMED_PATH}")


def save_report(df: pd.DataFrame):
    lines = [
        "RETAIL ANALYTICS — DATA TRANSFORMATION REPORT",
        f"Generated: {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "=" * 65,
        "",
        f"Final Shape  : {df.shape[0]} rows × {df.shape[1]} columns",
        "",
        "COLUMNS ADDED",
        "  Temporal     : Year, Month, Month_Name, Quarter, Day_of_Week",
        "  Financial    : Profit_Margin, Revenue_Category, Total_Revenue_Impact",
        "  Encoding     : Customer_Segment_Code, Is_Discounted",
        "  Behavioural  : Customer_Value_Segment, Product_Performance_Category",
        "",
        "REVENUE CATEGORY DISTRIBUTION",
        df["Revenue_Category"].value_counts().to_string(),
        "",
        "CUSTOMER VALUE SEGMENT DISTRIBUTION",
        df["Customer_Value_Segment"].value_counts().to_string(),
        "",
        "PRODUCT PERFORMANCE DISTRIBUTION",
        df["Product_Performance_Category"].value_counts().to_string(),
        "",
        "OUTPUT",
        f"  {TRANSFORMED_PATH}",
    ]
    with open(REPORT_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"Report saved to: {REPORT_PATH}")


# ── Main ──────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    df = load_cleaned()
    df = add_temporal_features(df)
    df = add_financial_features(df)
    df = add_encoding_features(df)
    df = add_customer_value_segment(df)
    df = add_product_performance(df)

    sep("Final Column List")
    for col in df.columns:
        print(f"  {col}")

    save_transformed(df)
    save_report(df)

    sep("Done")
    print(f"Shape: {df.shape[0]} rows × {df.shape[1]} columns")
    print("✓ Data transformation complete.")
