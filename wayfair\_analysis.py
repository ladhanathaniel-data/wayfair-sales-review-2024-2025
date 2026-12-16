#python_WAYFAIR
import os
import glob
import zipfile
import shutil
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick

# ==========================================
# 1. UNZIP UPLOADED FILE & LOCATE CSVs
# ==========================================
zip_files = glob.glob("/content/*.zip")
if not zip_files:
    raise FileNotFoundError("No .zip file found! Please upload your .zip file using the left Files sidebar first.")

extract_dir = "/content/wayfair_data"
os.makedirs(extract_dir, exist_ok=True)

for zf in zip_files:
    print(f"Unzipping: {zf} ...")
    with zipfile.ZipFile(zf, "r") as z:
        z.extractall(extract_dir)

def find_csv(filename):
    matches = glob.glob(f"{extract_dir}/**/{filename}", recursive=True)
    if not matches:
        matches = glob.glob(f"/content/**/{filename}", recursive=True)
    if not matches:
        raise FileNotFoundError(f"Could not find {filename} inside the uploaded zip.")
    return matches[0]

orders = pd.read_csv(find_csv("orders.csv"), parse_dates=["order_date"])
order_items = pd.read_csv(find_csv("order_items.csv"))
products = pd.read_csv(find_csv("products.csv"))
customers = pd.read_csv(find_csv("customers.csv"), parse_dates=["signup_date"])
print("All 4 CSV files loaded successfully!\n")

# ==========================================
# 2. DATA CLEANING
# ==========================================
# Remove 38 exact duplicate order rows (9,245 -> 9,207 unique orders)
raw_order_count = len(orders)
orders = orders.drop_duplicates().copy()
print(f"Removed {raw_order_count - len(orders)} duplicate orders. Unique orders: {len(orders):,}")

orders["order_year"] = orders["order_date"].dt.year
orders["order_month_num"] = orders["order_date"].dt.month
orders["order_month"] = orders["order_date"].dt.to_period("M")

# Standardise inconsistent product category labels (whitespace & casing)
products["category"] = products["category"].astype(str).str.strip().str.title()

# Merge datasets
df = (
    order_items
    .merge(orders[["order_id", "customer_id", "order_date", "order_year", "order_month_num", "order_month", "status", "payment_method", "shipping_fee"]], on="order_id", how="left")
    .merge(products[["product_id", "product_name", "category", "list_price", "unit_cost"]], on="product_id", how="left")
    .merge(customers[["customer_id", "state", "acquisition_channel"]], on="customer_id", how="left")
)

# Rebuild missing unit prices from catalog list_price (x1.05 for 2025)
missing_mask = df["unit_price"].isna()
print(f"Rebuilding {missing_mask.sum()} missing unit prices from product catalog...")

df.loc[missing_mask & (df["order_year"] == 2024), "unit_price"] = df.loc[missing_mask & (df["order_year"] == 2024), "list_price"]
df.loc[missing_mask & (df["order_year"] == 2025), "unit_price"] = df.loc[missing_mask & (df["order_year"] == 2025), "list_price"] * 1.05

# ==========================================
# 3. REVENUE DEFINITION & KPI CALCULATIONS
# ==========================================
# Revenue = (unit_price * quantity - discount_amount) for COMPLETED orders only; shipping excluded.
df["discount_amount"] = df["discount_amount"].fillna(0)
df["line_revenue"] = 0.0
completed_mask = df["status"] == "completed"
df.loc[completed_mask, "line_revenue"] = (
    df.loc[completed_mask, "unit_price"] * df.loc[completed_mask, "quantity"] - df.loc[completed_mask, "discount_amount"]
)

total_orders = orders["order_id"].nunique()
completed_orders = orders[orders["status"] == "completed"]["order_id"].nunique()
returned_orders = orders[orders["status"] == "returned"]["order_id"].nunique()
canceled_orders = orders[orders["status"] == "canceled"]["order_id"].nunique()

total_revenue = df["line_revenue"].sum()
aov = total_revenue / completed_orders
return_rate = (returned_orders / total_orders) * 100
cancel_rate = (canceled_orders / total_orders) * 100

print("\n=== EXECUTIVE SUMMARY (2024–2025) ===")
print(f"Total Revenue:    ${total_revenue:,.2f}")
print(f"Total Orders:     {total_orders:,}")
print(f"Completed Orders: {completed_orders:,}")
print(f"Avg Order Value:  ${aov:,.2f}")
print(f"Return Rate:      {return_rate:.2f}% ({returned_orders} orders)")
print(f"Cancel Rate:      {cancel_rate:.2f}% ({canceled_orders} orders)")

# ==========================================
# 4. GENERATE CHARTS
# ==========================================
os.makedirs("/content/charts", exist_ok=True)
plt.rcParams["figure.dpi"] = 150

# Chart 1: Monthly Revenue 2024 vs 2025
monthly_rev = df.groupby(["order_month_num", "order_year"])["line_revenue"].sum().unstack()
fig, ax = plt.subplots(figsize=(10, 5))
ax.plot(monthly_rev.index, monthly_rev / 1000, marker="o", label="2024", linewidth=2)
ax.plot(monthly_rev.index, monthly_rev / 1000, marker="o", label="2025", linewidth=2)
ax.set_title("Monthly Revenue: 2024 vs 2025 (Completed Orders)", fontsize=13, fontweight="bold")
ax.set_xlabel("Month")
ax.set_ylabel("Revenue ($K)")
ax.set_xticks(range(1, 13))
ax.set_xticklabels(["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])
ax.yaxis.set_major_formatter(mtick.StrMethodFormatter("${x:,.0f}K"))
ax.legend()
ax.grid(axis="y", linestyle="--", alpha=0.5)
plt.tight_layout()
plt.savefig("/content/charts/01_monthly_revenue_2024_vs_2025.png")
plt.show()
plt.close()

# Chart 2: Revenue by Category
cat_rev = df.groupby("category")["line_revenue"].sum().sort_values(ascending=True)
fig, ax = plt.subplots(figsize=(9, 5))
bars = ax.barh(cat_rev.index, cat_rev.values / 1000, color="#2E6B9E")
ax.set_title("Total Revenue by Product Category (2024–2025)", fontsize=13, fontweight="bold")
ax.set_xlabel("Revenue ($K)")
ax.xaxis.set_major_formatter(mtick.StrMethodFormatter("${x:,.0f}K"))
for bar in bars:
    w = bar.get_width()
    ax.text(w + 3, bar.get_y() + bar.get_height()/2, f"${w:,.0f}K", va="center", fontsize=9)
plt.tight_layout()
plt.savefig("/content/charts/02_revenue_by_category.png")
plt.show()
plt.close()

# Chart 3: Return Rate by Category
cat_orders = df.groupby(["category", "order_id"])["status"].first().reset_index()
cat_return = (
    cat_orders.groupby("category")
    .agg(total=("order_id", "count"), returned=("status", lambda s: (s == "returned").sum()))
)
cat_return["return_rate"] = (cat_return["returned"] / cat_return["total"]) * 100
cat_return = cat_return.sort_values("return_rate", ascending=True)

fig, ax = plt.subplots(figsize=(9, 5))
colors = ["#C0392B" if cat == "Furniture" else "#7F8C8D" for cat in cat_return.index]
bars = ax.barh(cat_return.index, cat_return["return_rate"], color=colors)
ax.set_title("Order Return Rate by Category (Furniture Highlighted)", fontsize=13, fontweight="bold")
ax.set_xlabel("Return Rate (%)")
ax.xaxis.set_major_formatter(mtick.PercentFormatter())
for bar in bars:
    w = bar.get_width()
    ax.text(w + 0.2, bar.get_y() + bar.get_height()/2, f"{w:.2f}%", va="center", fontsize=9)
plt.tight_layout()
plt.savefig("/content/charts/03_return_rate_by_category.png")
plt.show()
plt.close()

# ==========================================
# 5. EXPORT CLEANED DATA & ZIP FOR DOWNLOAD
# ==========================================
df.to_csv("/content/cleaned_wayfair_sales.csv", index=False)
shutil.make_archive("/content/wayfair_charts", "zip", "/content/charts")
print("\nDone! Look in the left Files sidebar for 'cleaned_wayfair_sales.csv' and 'wayfair_charts.zip'.")
