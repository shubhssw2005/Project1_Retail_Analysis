"""
04_Sales_Analysis.py
─────────────────────────────────────────────────────────────────────────────
Project  : Retail Analytics
Purpose  : Comprehensive EDA on the transformed dataset — KPIs, trends,
           category/region/product analysis, and 10+ visualisations.

Visualisations saved to: screenshots/
─────────────────────────────────────────────────────────────────────────────
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import os
import warnings
import sys
warnings.filterwarnings("ignore")

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# ── Paths ────────────────────────────────────────────────────────────────────
BASE_DIR    = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH   = os.path.join(BASE_DIR, "data", "processed", "transformed_retail_sales.csv")
SHOTS_DIR   = os.path.join(BASE_DIR, "screenshots")
RPT_DIR     = os.path.join(BASE_DIR, "reports")
DASH_DIR    = os.path.join(BASE_DIR, "dashboard")
REPORT_PATH = os.path.join(RPT_DIR,  "04_sales_analysis_report.txt")
os.makedirs(SHOTS_DIR, exist_ok=True)
os.makedirs(RPT_DIR,   exist_ok=True)
os.makedirs(DASH_DIR,  exist_ok=True)

# ── Style ─────────────────────────────────────────────────────────────────────
sns.set_theme(style="whitegrid", palette="muted")
plt.rcParams.update({
    "figure.dpi":    120,
    "axes.titlesize": 13,
    "axes.labelsize": 11,
})
PALETTE = sns.color_palette("Set2", 8)

MONTH_ORDER = ["January","February","March","April","May","June",
               "July","August","September","October","November","December"]


def sep(title: str = "", width: int = 65):
    if title:
        pad = (width - len(title) - 2) // 2
        print("=" * pad + f" {title} " + "=" * (width - pad - len(title) - 2))
    else:
        print("=" * width)


def save_fig(name: str):
    path = os.path.join(SHOTS_DIR, name)
    plt.savefig(path, bbox_inches="tight")
    plt.close()
    print(f"  Saved: {path}")


# ── Load ──────────────────────────────────────────────────────────────────────
def load_data() -> pd.DataFrame:
    df = pd.read_csv(DATA_PATH, parse_dates=["Order_Date"])
    print(f"Loaded: {DATA_PATH}  |  Shape: {df.shape}")
    return df


# ══════════════════════════════════════════════════════════════════════════════
# KPI DASHBOARD
# ══════════════════════════════════════════════════════════════════════════════
def print_kpis(df: pd.DataFrame) -> dict:
    sep("KPI Dashboard")

    total_revenue      = df["Sales"].sum()
    total_profit       = df["Profit"].sum()
    total_orders       = df["Order_ID"].nunique()
    total_customers    = df["Customer_ID"].nunique()
    avg_order_value    = total_revenue / total_orders
    profit_margin_pct  = (total_profit / total_revenue) * 100
    revenue_per_cust   = total_revenue / total_customers
    total_units        = df["Quantity"].sum()
    avg_discount       = df["Discount"].mean() * 100
    total_shipping     = df["Shipping_Cost"].sum()

    kpis = {
        "Total Revenue (INR)"    : total_revenue,
        "Total Profit (INR)"     : total_profit,
        "Total Orders"           : total_orders,
        "Total Customers"        : total_customers,
        "Avg Order Value (INR)"  : avg_order_value,
        "Profit Margin %"        : profit_margin_pct,
        "Revenue per Customer"   : revenue_per_cust,
        "Total Units Sold"       : total_units,
        "Avg Discount %"         : avg_discount,
        "Total Shipping Cost"    : total_shipping,
    }

    print(f"\n{'KPI':<30} {'Value':>18}")
    print("-" * 50)
    for k, v in kpis.items():
        if "%" in k:
            print(f"  {k:<28} {v:>17.2f}%")
        elif k in ("Total Orders", "Total Customers", "Total Units Sold"):
            print(f"  {k:<28} {int(v):>18,}")
        else:
            print(f"  {k:<28} ₹{v:>16,.2f}")

    return kpis


# ══════════════════════════════════════════════════════════════════════════════
# CHART 01: Monthly Sales Trend
# ══════════════════════════════════════════════════════════════════════════════
def chart_monthly_sales(df: pd.DataFrame):
    sep("Chart 01 — Monthly Sales Trend")

    monthly = (
        df.groupby(["Year", "Month", "Month_Name"])["Sales"]
        .sum()
        .reset_index()
        .sort_values(["Year", "Month"])
    )
    monthly["Period"] = monthly["Month_Name"].str[:3] + " " + monthly["Year"].astype(str)

    fig, ax = plt.subplots(figsize=(14, 5))
    ax.plot(monthly["Period"], monthly["Sales"] / 1e3, marker="o", linewidth=2,
            color=PALETTE[0])
    ax.fill_between(range(len(monthly)), monthly["Sales"] / 1e3, alpha=0.15,
                    color=PALETTE[0])
    ax.set_title("Monthly Sales Revenue (Jan 2022 – Dec 2023)")
    ax.set_xlabel("Month")
    ax.set_ylabel("Sales (₹ thousands)")
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"₹{x:,.0f}K"))
    plt.xticks(rotation=45, ha="right", fontsize=8)
    plt.tight_layout()
    save_fig("01_monthly_sales_trend.png")

    print("\n  Interpretation:")
    peak_row = monthly.loc[monthly["Sales"].idxmax()]
    low_row  = monthly.loc[monthly["Sales"].idxmin()]
    print(f"  • Peak month  : {peak_row['Period']}  (₹{peak_row['Sales']:,.0f})")
    print(f"  • Lowest month: {low_row['Period']}  (₹{low_row['Sales']:,.0f})")
    print("  • The line chart reveals seasonal patterns; spikes often coincide")
    print("    with festive shopping periods (Oct–Nov).")


# ══════════════════════════════════════════════════════════════════════════════
# CHART 02: Sales by Category (Bar)
# ══════════════════════════════════════════════════════════════════════════════
def chart_category_sales(df: pd.DataFrame):
    sep("Chart 02 — Sales by Category")

    cat_sales = df.groupby("Category")["Sales"].sum().sort_values(ascending=False)

    fig, ax = plt.subplots(figsize=(8, 5))
    bars = ax.bar(cat_sales.index, cat_sales.values / 1e3, color=PALETTE[:len(cat_sales)])
    ax.set_title("Total Sales by Product Category")
    ax.set_xlabel("Category")
    ax.set_ylabel("Sales (₹ thousands)")
    for bar in bars:
        ax.text(bar.get_x() + bar.get_width() / 2,
                bar.get_height() + 0.5,
                f"₹{bar.get_height():.0f}K",
                ha="center", va="bottom", fontsize=9)
    plt.tight_layout()
    save_fig("02_category_sales_bar.png")

    print(f"\n  Interpretation:")
    print(f"  • {cat_sales.index[0]} leads in revenue, followed by {cat_sales.index[1]}.")
    print(f"  • {cat_sales.index[-1]} contributes the least — could indicate a niche segment.")


# ══════════════════════════════════════════════════════════════════════════════
# CHART 03: Profit by Category (Horizontal Bar)
# ══════════════════════════════════════════════════════════════════════════════
def chart_category_profit(df: pd.DataFrame):
    sep("Chart 03 — Profit by Category")

    cat_profit = df.groupby("Category")["Profit"].sum().sort_values()
    colors = [PALETTE[1] if v >= 0 else "tomato" for v in cat_profit.values]

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.barh(cat_profit.index, cat_profit.values / 1e3, color=colors)
    ax.axvline(0, color="black", linewidth=0.8)
    ax.set_title("Total Profit by Category")
    ax.set_xlabel("Profit (₹ thousands)")
    plt.tight_layout()
    save_fig("03_category_profit_bar.png")

    print(f"\n  Interpretation:")
    print(f"  • Categories with the highest margin contribute most to net profit.")
    print(f"  • Red bars (if any) signal net-loss categories after returns.")


# ══════════════════════════════════════════════════════════════════════════════
# CHART 04: Regional Sales Distribution (Pie)
# ══════════════════════════════════════════════════════════════════════════════
def chart_regional_sales(df: pd.DataFrame):
    sep("Chart 04 — Regional Sales Distribution")

    reg_sales = df.groupby("Region")["Sales"].sum()

    fig, ax = plt.subplots(figsize=(7, 7))
    wedges, texts, autotexts = ax.pie(
        reg_sales.values,
        labels=reg_sales.index,
        autopct="%1.1f%%",
        startangle=140,
        colors=PALETTE[:len(reg_sales)],
        pctdistance=0.82
    )
    for at in autotexts:
        at.set_fontsize(10)
    ax.set_title("Revenue Share by Region")
    plt.tight_layout()
    save_fig("04_regional_sales_pie.png")

    top_region = reg_sales.idxmax()
    print(f"\n  Interpretation:")
    print(f"  • {top_region} region drives the highest revenue share.")
    print(f"  • Understanding regional differences can guide marketing investment.")


# ══════════════════════════════════════════════════════════════════════════════
# CHART 05: Top 10 Products by Sales
# ══════════════════════════════════════════════════════════════════════════════
def chart_top_products(df: pd.DataFrame):
    sep("Chart 05 — Top 10 Products by Sales")

    top10 = (
        df.groupby("Product_Name")["Sales"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
    )

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.barh(top10.index[::-1], top10.values[::-1] / 1e3, color=PALETTE[2])
    ax.set_title("Top 10 Products by Total Sales")
    ax.set_xlabel("Sales (₹ thousands)")
    plt.tight_layout()
    save_fig("05_top10_products.png")

    print(f"\n  Interpretation:")
    print(f"  • '{top10.index[0]}' is the best-selling product.")
    print(f"  • These 10 products likely warrant priority stock management.")


# ══════════════════════════════════════════════════════════════════════════════
# CHART 06: Bottom 10 Products by Sales
# ══════════════════════════════════════════════════════════════════════════════
def chart_bottom_products(df: pd.DataFrame):
    sep("Chart 06 — Bottom 10 Products by Sales")

    bot10 = (
        df.groupby("Product_Name")["Sales"]
        .sum()
        .sort_values(ascending=True)
        .head(10)
    )

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.barh(bot10.index[::-1], bot10.values[::-1] / 1e3, color="salmon")
    ax.set_title("Bottom 10 Products by Total Sales")
    ax.set_xlabel("Sales (₹ thousands)")
    plt.tight_layout()
    save_fig("06_bottom10_products.png")

    print(f"\n  Interpretation:")
    print(f"  • '{bot10.index[0]}' is the worst-selling product.")
    print(f"  • These products may need promotions or discontinuation review.")


# ══════════════════════════════════════════════════════════════════════════════
# CHART 07: Discount Impact on Sales (Box Plot)
# ══════════════════════════════════════════════════════════════════════════════
def chart_discount_impact(df: pd.DataFrame):
    sep("Chart 07 — Discount Impact on Sales")

    df["Discount_Pct"] = (df["Discount"] * 100).astype(int).astype(str) + "%"
    disc_order = ["0%","5%","10%","15%","20%","25%"]

    fig, axes = plt.subplots(1, 2, figsize=(14, 5))

    # Left: Sales distribution by discount band
    disc_sales = df.groupby("Discount_Pct")["Sales"].mean().reindex(disc_order)
    axes[0].bar(disc_order, disc_sales.values, color=PALETTE[3])
    axes[0].set_title("Average Sales by Discount Level")
    axes[0].set_xlabel("Discount")
    axes[0].set_ylabel("Avg Sales (₹)")

    # Right: Count of discounted vs non-discounted
    axes[1].pie(
        [df["Is_Discounted"].sum(), (df["Is_Discounted"] == 0).sum()],
        labels=["Discounted", "Full Price"],
        autopct="%1.1f%%",
        colors=[PALETTE[4], PALETTE[5]]
    )
    axes[1].set_title("Discounted vs Full-Price Orders")

    plt.suptitle("Discount Impact Analysis", fontsize=14, y=1.01)
    plt.tight_layout()
    save_fig("07_discount_impact.png")

    disc_pct = df["Is_Discounted"].mean() * 100
    print(f"\n  Interpretation:")
    print(f"  • {disc_pct:.1f}% of orders carried a discount.")
    print(f"  • Higher discount bands may not always translate to higher order values.")


# ══════════════════════════════════════════════════════════════════════════════
# CHART 08: Quarterly Revenue Trend (Grouped Bar)
# ══════════════════════════════════════════════════════════════════════════════
def chart_quarterly_trend(df: pd.DataFrame):
    sep("Chart 08 — Quarterly Revenue Trend")

    quarterly = df.groupby(["Year", "Quarter"])["Sales"].sum().reset_index()
    pivot = quarterly.pivot(index="Quarter", columns="Year", values="Sales")
    pivot = pivot.reindex(["Q1","Q2","Q3","Q4"])

    fig, ax = plt.subplots(figsize=(9, 5))
    pivot.plot(kind="bar", ax=ax, color=PALETTE[:2], edgecolor="white")
    ax.set_title("Quarterly Revenue: 2022 vs 2023")
    ax.set_xlabel("Quarter")
    ax.set_ylabel("Sales (₹)")
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"₹{x/1e3:,.0f}K"))
    ax.legend(title="Year")
    plt.xticks(rotation=0)
    plt.tight_layout()
    save_fig("08_quarterly_trend.png")

    print(f"\n  Interpretation:")
    print(f"  • Grouped bars make year-on-year comparison easy per quarter.")
    print(f"  • Q4 often shows higher sales due to festive season demand.")


# ══════════════════════════════════════════════════════════════════════════════
# CHART 09: Sales vs Profit Scatter (by Category)
# ══════════════════════════════════════════════════════════════════════════════
def chart_sales_vs_profit(df: pd.DataFrame):
    sep("Chart 09 — Sales vs Profit Scatter")

    fig, ax = plt.subplots(figsize=(9, 6))
    categories = df["Category"].unique()
    for i, cat in enumerate(sorted(categories)):
        subset = df[df["Category"] == cat]
        ax.scatter(subset["Sales"], subset["Profit"],
                   label=cat, alpha=0.5, s=20, color=PALETTE[i % len(PALETTE)])

    ax.axhline(0, color="red", linestyle="--", linewidth=0.8, label="Zero Profit")
    ax.set_title("Sales vs Profit by Category")
    ax.set_xlabel("Sales (₹)")
    ax.set_ylabel("Profit (₹)")
    ax.legend(fontsize=8)
    plt.tight_layout()
    save_fig("09_sales_vs_profit_scatter.png")

    print(f"\n  Interpretation:")
    print(f"  • Points above the red line are profitable orders.")
    print(f"  • Clusters far from the diagonal indicate thin-margin products.")
    print(f"  • Points below the line are returned or loss-making orders.")


# ══════════════════════════════════════════════════════════════════════════════
# CHART 10: Payment Method Distribution
# ══════════════════════════════════════════════════════════════════════════════
def chart_payment_methods(df: pd.DataFrame):
    sep("Chart 10 — Payment Method Distribution")

    pay_counts = df["Payment_Method"].value_counts()

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.bar(pay_counts.index, pay_counts.values, color=PALETTE[:len(pay_counts)])
    ax.set_title("Order Count by Payment Method")
    ax.set_xlabel("Payment Method")
    ax.set_ylabel("Number of Orders")
    for i, v in enumerate(pay_counts.values):
        ax.text(i, v + 1, str(v), ha="center", fontsize=9)
    plt.tight_layout()
    save_fig("10_payment_method_distribution.png")

    top_pay = pay_counts.index[0]
    print(f"\n  Interpretation:")
    print(f"  • '{top_pay}' is the most used payment method.")
    print(f"  • Digital payments (UPI, Net Banking, Credit/Debit) show")
    print(f"    India's growing preference for cashless transactions.")


# ══════════════════════════════════════════════════════════════════════════════
# CHART 11: Heatmap — Monthly Sales by Category
# ══════════════════════════════════════════════════════════════════════════════
def chart_heatmap_monthly_category(df: pd.DataFrame):
    sep("Chart 11 — Heatmap: Monthly Sales by Category")

    pivot = df.groupby(["Month_Name", "Category"])["Sales"].sum().unstack(fill_value=0)
    pivot = pivot.reindex([m for m in MONTH_ORDER if m in pivot.index])

    fig, ax = plt.subplots(figsize=(12, 7))
    sns.heatmap(pivot / 1e3, annot=True, fmt=".0f", cmap="YlOrRd",
                linewidths=0.5, ax=ax, cbar_kws={"label": "Sales (₹K)"})
    ax.set_title("Monthly Sales (₹K) by Category")
    ax.set_xlabel("Category")
    ax.set_ylabel("Month")
    plt.tight_layout()
    save_fig("11_heatmap_monthly_category.png")

    print(f"\n  Interpretation:")
    print(f"  • Darker cells = higher sales. Useful to spot peak demand months per category.")
    print(f"  • Electronics tends to peak in Oct–Dec; Food shows steadier patterns.")


# ══════════════════════════════════════════════════════════════════════════════
# CHART 12: Customer Value Segment vs Sales (Box)
# ══════════════════════════════════════════════════════════════════════════════
def chart_customer_segment_sales(df: pd.DataFrame):
    sep("Chart 12 — Customer Value Segment Sales Distribution")

    fig, ax = plt.subplots(figsize=(8, 5))
    order = ["High", "Medium", "Low"]
    sns.boxplot(
        data=df[df["Customer_Value_Segment"].isin(order)],
        x="Customer_Value_Segment",
        y="Sales",
        order=order,
        palette="Set2",
        ax=ax
    )
    ax.set_title("Sales Distribution by Customer Value Segment")
    ax.set_xlabel("Customer Value Segment")
    ax.set_ylabel("Order Sales (₹)")
    plt.tight_layout()
    save_fig("12_customer_segment_sales_box.png")

    print(f"\n  Interpretation:")
    print(f"  • High-value customers tend to place larger individual orders.")
    print(f"  • The spread in 'Low' segment suggests occasional large purchases.")


# ══════════════════════════════════════════════════════════════════════════════
# ANALYSIS TABLES
# ══════════════════════════════════════════════════════════════════════════════
def category_analysis(df: pd.DataFrame):
    sep("Category Sales & Profit Analysis")
    tbl = df.groupby("Category").agg(
        Orders        =("Order_ID",  "count"),
        Total_Sales   =("Sales",     "sum"),
        Total_Profit  =("Profit",    "sum"),
        Avg_Margin_Pct=("Profit_Margin","mean"),
        Avg_Discount  =("Discount",  "mean"),
    ).round(2)
    tbl["Profit_Share_%"] = (tbl["Total_Profit"] / tbl["Total_Profit"].sum() * 100).round(2)
    print(tbl.to_string())


def regional_analysis(df: pd.DataFrame):
    sep("Regional Sales Analysis")
    tbl = df.groupby("Region").agg(
        Orders     =("Order_ID", "count"),
        Total_Sales=("Sales",    "sum"),
        Total_Profit=("Profit",  "sum"),
        Avg_Sales  =("Sales",    "mean"),
    ).round(2)
    print(tbl.to_string())


def top_customers(df: pd.DataFrame):
    sep("Top 10 Customers by Revenue")
    tbl = (
        df.groupby(["Customer_ID", "Customer_Name"])
        .agg(Orders=("Order_ID","count"), Total_Sales=("Sales","sum"),
             Total_Profit=("Profit","sum"))
        .sort_values("Total_Sales", ascending=False)
        .head(10)
    )
    print(tbl.round(2).to_string())


def create_executive_preview(df: pd.DataFrame):
    revenue = df["Sales"].sum()
    profit = df["Profit"].sum()
    orders = df["Order_ID"].nunique()
    customers = df["Customer_ID"].nunique()
    margin = profit / revenue * 100 if revenue else 0
    monthly = (
        df.assign(Period=df["Order_Date"].dt.to_period("M").dt.to_timestamp())
        .groupby("Period")["Sales"].sum()
    )
    categories = df.groupby("Category")["Sales"].sum().sort_values()
    regions = df.groupby("Region")["Sales"].sum().sort_values()
    segments = df.groupby("Customer_Segment")["Profit"].sum().sort_values()

    fig = plt.figure(figsize=(16, 9), facecolor="#F4F7FB")
    fig.suptitle("Executive Overview", fontsize=23, fontweight="bold", color="#18324B", y=.97)
    cards = [
        ("TOTAL REVENUE", f"₹{revenue:,.0f}"),
        ("TOTAL PROFIT", f"₹{profit:,.0f}"),
        ("PROFIT MARGIN", f"{margin:.2f}%"),
        ("TOTAL ORDERS", f"{orders:,}"),
        ("CUSTOMERS", f"{customers:,}"),
    ]
    for i, (label, value) in enumerate(cards):
        x = .045 + i * .192
        fig.text(x, .84, label, fontsize=10, color="#526779")
        fig.text(x, .785, value, fontsize=16, fontweight="bold", color="#1F5A85",
                 bbox=dict(boxstyle="round,pad=.45", fc="white", ec="#D7E1EA"))
    axes = [fig.add_axes([.07, .53, .39, .21]), fig.add_axes([.55, .53, .39, .21]),
            fig.add_axes([.07, .13, .39, .25]), fig.add_axes([.55, .13, .39, .25])]
    monthly.plot(ax=axes[0], color="#168AAD", marker="o", markersize=3)
    axes[0].set_title("Monthly Revenue"); axes[0].set_ylabel("INR"); axes[0].set_xlabel("")
    categories.plot(kind="barh", ax=axes[1], color="#277DA1")
    axes[1].set_title("Revenue by Category"); axes[1].set_xlabel("INR")
    regions.plot(kind="bar", ax=axes[2], color="#43AA8B")
    axes[2].set_title("Revenue by Region"); axes[2].set_ylabel("INR"); axes[2].tick_params(axis="x", rotation=0)
    segments.plot(kind="barh", ax=axes[3], color="#90BE6D")
    axes[3].set_title("Profit by Customer Segment"); axes[3].set_xlabel("INR")
    fig.savefig(os.path.join(DASH_DIR, "executive_overview_preview.png"), dpi=150, facecolor=fig.get_facecolor())
    plt.close(fig)


def seasonal_trends(df: pd.DataFrame):
    sep("Seasonal Trends (Quarterly)")
    tbl = df.groupby(["Year","Quarter"]).agg(
        Orders     =("Order_ID","count"),
        Total_Sales=("Sales","sum"),
        Avg_Sales  =("Sales","mean"),
    ).round(2)
    print(tbl.to_string())


# ── Save Report ───────────────────────────────────────────────────────────────
def save_analysis_report(df: pd.DataFrame, kpis: dict):
    lines  = [
        "RETAIL ANALYTICS — SALES ANALYSIS REPORT",
        f"Generated: {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "=" * 65, "",
        "KEY PERFORMANCE INDICATORS",
    ]
    for k, v in kpis.items():
        if "%" in k:
            lines.append(f"  {k:<30}: {v:.2f}%")
        elif k in ("Total Orders","Total Customers","Total Units Sold"):
            lines.append(f"  {k:<30}: {int(v):,}")
        else:
            lines.append(f"  {k:<30}: ₹{v:,.2f}")

    lines += [
        "", "CATEGORY ANALYSIS",
        df.groupby("Category").agg(Orders=("Order_ID","count"),
                                    Total_Sales=("Sales","sum"),
                                    Total_Profit=("Profit","sum")).round(2).to_string(),
        "", "REGIONAL ANALYSIS",
        df.groupby("Region").agg(Orders=("Order_ID","count"),
                                  Total_Sales=("Sales","sum")).round(2).to_string(),
        "", "VISUALISATIONS SAVED TO screenshots/",
        "  01_monthly_sales_trend.png",
        "  02_category_sales_bar.png",
        "  03_category_profit_bar.png",
        "  04_regional_sales_pie.png",
        "  05_top10_products.png",
        "  06_bottom10_products.png",
        "  07_discount_impact.png",
        "  08_quarterly_trend.png",
        "  09_sales_vs_profit_scatter.png",
        "  10_payment_method_distribution.png",
        "  11_heatmap_monthly_category.png",
        "  12_customer_segment_sales_box.png",
    ]

    with open(REPORT_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"\nAnalysis report saved to: {REPORT_PATH}")


# ── Main ──────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    df   = load_data()
    kpis = print_kpis(df)

    # Analysis tables
    category_analysis(df)
    regional_analysis(df)
    top_customers(df)
    seasonal_trends(df)

    # Visualisations
    chart_monthly_sales(df)
    chart_category_sales(df)
    chart_category_profit(df)
    chart_regional_sales(df)
    chart_top_products(df)
    chart_bottom_products(df)
    chart_discount_impact(df)
    chart_quarterly_trend(df)
    chart_sales_vs_profit(df)
    chart_payment_methods(df)
    chart_heatmap_monthly_category(df)
    chart_customer_segment_sales(df)
    create_executive_preview(df)

    save_analysis_report(df, kpis)

    sep("Done")
    print("✓ Sales analysis complete. All charts saved to screenshots/")
