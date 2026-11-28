"""Export star-schema CSVs for the Power BI dashboard and the numbers to check it against.

Run after 01-03:  python src/05_powerbi_export.py
Writes powerbi/data/*.csv and powerbi/data/expected_values.csv
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "powerbi" / "data"
OUT.mkdir(parents=True, exist_ok=True)

weekly = pd.read_csv(ROOT / "data/processed/weekly_demand.csv", dtype={"StockCode": str})
abc = pd.read_csv(ROOT / "outputs/tables/abc_xyz_all_products.csv", dtype={"StockCode": str})
backtest = pd.read_csv(ROOT / "outputs/tables/backtest_detail.csv", dtype={"StockCode": str})
policy = pd.read_csv(ROOT / "outputs/tables/inventory_policy_top20.csv", dtype={"StockCode": str})
best = pd.read_csv(ROOT / "outputs/tables/best_method_per_product.csv", dtype={"StockCode": str})

# Dimension: products (one row per StockCode)
dim_product = abc[["StockCode", "Description", "ABC", "XYZ", "CV", "revenue"]].copy()
dim_product["Description"] = dim_product["Description"].str.strip().str.title()
dim_product["ABC_XYZ"] = dim_product["ABC"] + "-" + dim_product["XYZ"]
dim_product["InTop20"] = dim_product["StockCode"].isin(backtest["StockCode"].unique())
dim_product = dim_product.rename(columns={"revenue": "AnnualRevenue"})
dim_product.to_csv(OUT / "DimProduct.csv", index=False)

# Dimension: forecasting methods (sort order for visuals)
dim_method = pd.DataFrame({
    "Method": ["Naive", "4-week MA", "SES", "Holt (damped)"],
    "MethodOrder": [1, 2, 3, 4],
    "MethodLong": ["Repeat last week", "Average of last 4 weeks",
                   "Simple exponential smoothing", "Holt with damped trend"],
})
dim_method.to_csv(OUT / "DimMethod.csv", index=False)

# Fact: weekly sales (all products, 52 weeks)
fact_sales = weekly.rename(columns={"Week": "WeekStart", "units": "Units", "revenue": "Revenue"})
fact_sales.to_csv(OUT / "FactWeeklySales.csv", index=False)

# Fact: backtest forecasts (top 20 products x 12 weeks x 4 methods)
fact_fc = backtest.rename(columns={"Week": "WeekStart", "method": "Method", "actual": "Actual",
                                   "forecast": "Forecast", "abs_err": "AbsError", "err": "Error"})
fact_fc.to_csv(OUT / "FactForecastBacktest.csv", index=False)

# Inventory policy (top 20) and best method per product
policy.to_csv(OUT / "InventoryPolicy.csv", index=False)
best.rename(columns={"method": "BestMethod"}).to_csv(OUT / "BestMethodPerProduct.csv", index=False)

# Numbers the finished dashboard must show (reconciliation)
rows = [
    ("Total revenue (FactWeeklySales)", round(fact_sales["Revenue"].sum(), 2)),
    ("Total units (FactWeeklySales)", int(fact_sales["Units"].sum())),
    ("Products", fact_sales["StockCode"].nunique()),
    ("Weeks", fact_sales["WeekStart"].nunique()),
    ("A / B / C products", "/".join(str((dim_product["ABC"] == c).sum()) for c in "ABC")),
]
for m, d in fact_fc.groupby("Method"):
    rows.append((f"WAPE {m}", f"{d.AbsError.sum() / d.Actual.sum():.1%}"))
    rows.append((f"Bias {m}", f"{d.Error.sum() / d.Actual.sum():.1%}"))
pd.DataFrame(rows, columns=["Check", "Expected"]).to_csv(OUT / "expected_values.csv", index=False)
print(pd.DataFrame(rows, columns=["Check", "Expected"]).to_string(index=False))
print("Wrote", sorted(p.name for p in OUT.glob("*.csv")))
