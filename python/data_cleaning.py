"""
02_Data_Cleaning.py
─────────────────────────────────────────────────────────────────────────────
Project  : Retail Analytics
Purpose  : Identify and fix all data quality issues in retail_sales.csv,
           then save the result to processed/cleaned_retail_sales.csv.

Steps:
  1. Load raw data
  2. Audit data quality
  3. Fix missing values
  4. Fix data types
  5. Standardise category and product catalog values
  6. Remove duplicate records
  7. Handle negative profits (flag as return proxy)
  8. Validate and save
  9. Print cleaning summary report
─────────────────────────────────────────────────────────────────────────────
"""

import pandas as pd
import numpy as np
import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# ── Paths ────────────────────────────────────────────────────────────────────
BASE_DIR      = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_PATH      = os.path.join(BASE_DIR, "data", "raw",       "retail_sales.csv")
PROC_DIR      = os.path.join(BASE_DIR, "data", "processed")
CLEANED_PATH  = os.path.join(PROC_DIR, "cleaned_retail_sales.csv")
RPT_DIR       = os.path.join(BASE_DIR, "reports")
REPORT_PATH   = os.path.join(RPT_DIR,  "02_data_cleaning_report.txt")

os.makedirs(PROC_DIR, exist_ok=True)
os.makedirs(RPT_DIR,  exist_ok=True)


def sep(title: str = "", width: int = 65):
    if title:
        pad = (width - len(title) - 2) // 2
        print("=" * pad + f" {title} " + "=" * (width - pad - len(title) - 2))
    else:
        print("=" * width)


# ── 1. Load ───────────────────────────────────────────────────────────────────
def load_raw(path: str) -> pd.DataFrame:
    sep("1. Loading Raw Data")
    df = pd.read_csv(path)
    print(f"Loaded : {path}")
    print(f"Shape  : {df.shape[0]} rows × {df.shape[1]} columns")
    return df


# ── 2. Audit ──────────────────────────────────────────────────────────────────
def audit(df: pd.DataFrame) -> dict:
    sep("2. Data Quality Audit")

    issues = {}

    # Missing values
    mv = df.isna().sum()
    mv = mv[mv > 0]
    issues["missing"] = mv.to_dict()
    print(f"\nMissing values:")
    for col, cnt in mv.items():
        print(f"  {col:<25} → {cnt} missing ({cnt/len(df)*100:.1f}%)")

    # Duplicates
    dup_count = df.duplicated().sum()
    issues["duplicates"] = int(dup_count)
    print(f"\nDuplicate rows : {dup_count}")

    # Negative profits
    neg_count = (df["Profit"].dropna() < 0).sum()
    issues["negative_profit"] = int(neg_count)
    print(f"Negative profits: {neg_count}")

    negative_sales = int((df["Sales"].dropna() < 0).sum())
    issues["negative_sales"] = negative_sales
    print(f"Negative sales  : {negative_sales}")

    parsed_dates = pd.to_datetime(df["Order_Date"], errors="coerce")
    invalid_dates = int(parsed_dates.isna().sum())
    future_dates = int((parsed_dates > pd.Timestamp.today().normalize()).sum())
    issues["invalid_dates"] = invalid_dates
    issues["future_dates"] = future_dates
    print(f"Invalid dates   : {invalid_dates}")
    print(f"Future dates    : {future_dates}")

    # Inconsistent Category names
    valid = {"Electronics", "Clothing", "Food", "Books", "Furniture"}
    bad_cat = df["Category"].apply(
        lambda x: (isinstance(x, str) and x not in valid)
    ).sum()
    issues["bad_category"] = int(bad_cat)
    unique_cats = sorted(df["Category"].dropna().unique())
    print(f"\nCategory unique values ({len(unique_cats)}):")
    for c in unique_cats:
        marker = "✓" if c in valid else "✗"
        print(f"  {marker} '{c}'")

    normalized_catalog = df.copy()
    normalized_catalog["Category"] = normalized_catalog["Category"].str.strip().str.title()
    category_conflicts = normalized_catalog.groupby("Product_ID")["Category"].nunique().gt(1)
    subcategory_conflicts = normalized_catalog.groupby("Product_ID")["Sub_Category"].nunique().gt(1)
    issues["product_category_conflicts"] = int(category_conflicts.sum())
    issues["product_subcategory_conflicts"] = int(subcategory_conflicts.sum())
    print(f"\nProduct IDs with conflicting categories    : {issues['product_category_conflicts']}")
    print(f"Product IDs with conflicting sub-categories: {issues['product_subcategory_conflicts']}")

    # Data-type issues
    print(f"\nOrder_Date dtype : {df['Order_Date'].dtype}  (needs datetime)")

    return issues


# ── 3. Fix Missing Values ─────────────────────────────────────────────────────
def fix_missing(df: pd.DataFrame) -> pd.DataFrame:
    sep("3. Fixing Missing Values")
    before_profit = df["Profit"].isna().sum()
    before_seg    = df["Customer_Segment"].isna().sum()

    # Profit → median of non-null, non-negative values
    profit_median = df.loc[df["Profit"] >= 0, "Profit"].median()
    df["Profit"]           = df["Profit"].fillna(profit_median)

    # Customer_Segment → mode
    seg_mode = df["Customer_Segment"].mode()[0]
    df["Customer_Segment"] = df["Customer_Segment"].fillna(seg_mode)

    after_profit = df["Profit"].isna().sum()
    after_seg    = df["Customer_Segment"].isna().sum()

    print(f"Profit missing          : {before_profit} → {after_profit}  (filled with median = {profit_median:.2f})")
    print(f"Customer_Segment missing: {before_seg} → {after_seg}  (filled with mode = '{seg_mode}')")
    return df


# ── 4. Remove Duplicates ──────────────────────────────────────────────────────
def remove_duplicates(df: pd.DataFrame) -> pd.DataFrame:
    sep("4. Removing Duplicates")
    before = len(df)
    df = df.drop_duplicates()
    after  = len(df)
    print(f"Rows before : {before}")
    print(f"Rows after  : {after}")
    print(f"Removed     : {before - after} duplicate rows")
    return df


# ── 5. Fix Data Types ─────────────────────────────────────────────────────────
def fix_dtypes(df: pd.DataFrame) -> pd.DataFrame:
    sep("5. Fixing Data Types")

    df["Order_Date"] = pd.to_datetime(df["Order_Date"], errors="coerce")
    parse_errors = df["Order_Date"].isna().sum()
    print(f"Order_Date → datetime64  (parse errors: {parse_errors})")

    df["Quantity"]     = df["Quantity"].astype(int)
    df["Unit_Price"]   = df["Unit_Price"].astype(float)
    df["Discount"]     = df["Discount"].astype(float)
    df["Sales"]        = df["Sales"].astype(float)
    df["Profit"]       = df["Profit"].astype(float)
    df["Shipping_Cost"]= df["Shipping_Cost"].astype(float)
    print("Numeric columns confirmed as correct types.")
    return df


# ── 6. Standardise Category Names ────────────────────────────────────────────
def standardise_categories(df: pd.DataFrame) -> pd.DataFrame:
    sep("6. Standardising Category Names")
    before = df["Category"].value_counts().sort_index()
    df["Category"] = df["Category"].str.strip().str.title()
    after  = df["Category"].value_counts().sort_index()

    print(f"{'Category':<20} {'Before':>8} {'After':>8}")
    print("-" * 40)
    all_cats = sorted(set(before.index) | set(after.index))
    for cat in all_cats:
        b = before.get(cat, 0)
        a = after.get(cat, 0)
        print(f"{cat:<20} {b:>8} {a:>8}")
    return df


def standardise_product_catalog(df: pd.DataFrame) -> pd.DataFrame:
    sep("7. Enforcing Product Catalog Consistency")
    category_by_product = df.groupby("Product_ID")["Category"].agg(
        lambda values: values.mode().iloc[0]
    )
    subcategory_by_product = df.groupby("Product_ID")["Sub_Category"].agg(
        lambda values: values.mode().iloc[0]
    )
    category_changes = int(df["Category"].ne(df["Product_ID"].map(category_by_product)).sum())
    subcategory_changes = int(
        df["Sub_Category"].ne(df["Product_ID"].map(subcategory_by_product)).sum()
    )
    df["Category"] = df["Product_ID"].map(category_by_product)
    df["Sub_Category"] = df["Product_ID"].map(subcategory_by_product)
    print(f"Category values reconciled to product-ID mode    : {category_changes} rows")
    print(f"Sub-category values reconciled to product-ID mode: {subcategory_changes} rows")
    return df


# ── 8. Handle Negative Profits ────────────────────────────────────────────────
def handle_negative_profits(df: pd.DataFrame) -> pd.DataFrame:
    sep("7. Handling Negative Profits (Returns)")
    neg_mask = df["Profit"] < 0
    neg_count = neg_mask.sum()

    df["Is_Return"] = neg_mask.astype(int)
    df["Return_Flag"] = neg_mask.map({True: "Return", False: "Normal"})

    print(f"Negative profit rows flagged as returns : {neg_count}")
    print(f"New columns added : Is_Return (0/1), Return_Flag (Return/Normal)")
    print(f"\nNote: Profit values are RETAINED as-is (negative = returned item cost).")
    return df


# ── 9. Final Validation ───────────────────────────────────────────────────────
def final_validation(df: pd.DataFrame):
    sep("8. Final Validation")
    remaining_missing = df.isna().sum()
    remaining_missing = remaining_missing[remaining_missing > 0]
    if remaining_missing.empty:
        print("✓ No missing values remain.")
    else:
        print("Remaining missing values:")
        print(remaining_missing)

    remaining_dups = df.duplicated().sum()
    print(f"✓ Remaining duplicates : {remaining_dups}")

    print(f"✓ Final shape          : {df.shape[0]} rows × {df.shape[1]} columns")
    print(f"✓ Order_Date dtype     : {df['Order_Date'].dtype}")
    unique_cats = sorted(df["Category"].unique())
    print(f"✓ Unique categories    : {unique_cats}")
    category_counts = df.groupby("Product_ID")["Category"].nunique()
    subcategory_counts = df.groupby("Product_ID")["Sub_Category"].nunique()
    print(f"✓ Product IDs with mixed categories    : {category_counts.gt(1).sum()}")
    print(f"✓ Product IDs with mixed sub-categories: {subcategory_counts.gt(1).sum()}")


# ── 10. Save ──────────────────────────────────────────────────────────────────
def save_cleaned(df: pd.DataFrame):
    df.to_csv(CLEANED_PATH, index=False)
    print(f"\nCleaned data saved to: {CLEANED_PATH}")


# ── 11. Summary Report ────────────────────────────────────────────────────────
def save_report(raw_df: pd.DataFrame, clean_df: pd.DataFrame):
    standardized_raw = raw_df.copy()
    standardized_raw["Category"] = standardized_raw["Category"].str.strip().str.title()
    category_conflicts = standardized_raw.groupby("Product_ID")["Category"].nunique().gt(1)
    subcategory_conflicts = standardized_raw.groupby("Product_ID")["Sub_Category"].nunique().gt(1)
    category_modes = standardized_raw.groupby("Product_ID")["Category"].transform(
        lambda values: values.mode().iloc[0]
    )
    subcategory_modes = standardized_raw.groupby("Product_ID")["Sub_Category"].transform(
        lambda values: values.mode().iloc[0]
    )
    category_changes = int(standardized_raw["Category"].ne(category_modes).sum())
    subcategory_changes = int(standardized_raw["Sub_Category"].ne(subcategory_modes).sum())
    lines = [
        "RETAIL ANALYTICS — DATA CLEANING REPORT",
        f"Generated: {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "=" * 65,
        "",
        "BEFORE CLEANING",
        f"  Rows              : {len(raw_df)}",
        f"  Columns           : {len(raw_df.columns)}",
        f"  Missing Profit    : {raw_df['Profit'].isna().sum()}",
        f"  Missing Segment   : {raw_df['Customer_Segment'].isna().sum()}",
        f"  Exact duplicate rows before category standardization: {raw_df.duplicated().sum()}",
        f"  Duplicate rows after category standardization       : {standardized_raw.duplicated().sum()}",
        f"  Product IDs with conflicting source categories     : {category_conflicts.sum()}",
        f"  Product IDs with conflicting source sub-categories: {subcategory_conflicts.sum()}",
        f"  Negative profits  : {(raw_df['Profit'].dropna() < 0).sum()}",
        f"  Negative sales    : {(raw_df['Sales'].dropna() < 0).sum()}",
        f"  Invalid dates     : {pd.to_datetime(raw_df['Order_Date'], errors='coerce').isna().sum()}",
        "",
        "AFTER CLEANING",
        f"  Rows              : {len(clean_df)}",
        f"  Columns           : {len(clean_df.columns)}",
        f"  Missing values    : {clean_df.isna().sum().sum()}",
        f"  Duplicate rows    : {clean_df.duplicated().sum()}",
        f"  Return rows flagged: {clean_df['Is_Return'].sum()}",
        "",
        "ACTIONS TAKEN",
        "  1. Filled missing Profit with median of positive profits",
        "  2. Filled missing Customer_Segment with mode",
        "  3. Removed duplicate rows",
        "  4. Converted Order_Date to datetime",
        "  5. Standardised Category to Title Case",
        "  6. Reconciled category and sub-category to each Product_ID's mode",
        f"     Category rows reconciled: {category_changes}",
        f"     Sub-category rows reconciled: {subcategory_changes}",
        "  7. Flagged negative profits as returns (Is_Return, Return_Flag)",
        "",
        "OUTPUT",
        f"  {CLEANED_PATH}",
    ]
    with open(REPORT_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"Cleaning report saved to: {REPORT_PATH}")


# ── Main ──────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    raw_df  = load_raw(RAW_PATH)
    issues  = audit(raw_df)

    df = raw_df.copy()
    df = fix_missing(df)
    df = fix_dtypes(df)
    df = standardise_categories(df)
    df = standardise_product_catalog(df)
    df = remove_duplicates(df)
    df = handle_negative_profits(df)

    final_validation(df)
    save_cleaned(df)
    save_report(raw_df, df)

    sep("Done")
    print(f"Raw rows    : {len(raw_df)}")
    print(f"Cleaned rows: {len(df)}")
    print("✓ Data cleaning complete.")
