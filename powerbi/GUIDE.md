# Power BI demand-planning dashboard: build guide

Goal: a 3-page Power BI report on your retail demand data, with numbers that match the Python results exactly. About 6-10 hours. You build it yourself so you can explain every step in an interview.

Data: `powerbi/data/` (made by `src/05_powerbi_export.py`). Expected numbers: `powerbi/data/expected_values.csv`.

---

## 0. Get Power BI (you're on a Mac)
Power BI **Desktop** only runs on Windows. Options, best first:
1. **UoS lab PC** (engineering or library labs usually have it). Bring the `powerbi` folder on a USB stick or OneDrive.
2. **app.powerbi.com** with your UoS Microsoft account. You can upload CSVs and build reports in the browser, but Power Query and the modelling options are more limited there. Use it for practice if you can't get to a lab.
3. A Windows PC at home or a friend's.

Save your work as `RetailDemandPlanning.pbix` in this folder.

---

## 1. Load the data (Power Query), about 1 hour
Home → Get data → Text/CSV, and load these one at a time:

| File | What it is | Rows |
|---|---|---|
| FactWeeklySales.csv | units and revenue per product per week | 201,656 |
| FactForecastBacktest.csv | actual vs forecast for 20 products × 12 weeks × 4 methods | 960 |
| DimProduct.csv | one row per product: description, ABC, XYZ | 3,878 |
| DimMethod.csv | the 4 forecasting methods, in order | 4 |
| InventoryPolicy.csv | safety stock and reorder point for the top 20 | 20 |

For each one, click **Transform Data** (not Load) and in Power Query:
- Set **StockCode** to *Text* in every table (some codes have letters, e.g. 85123A).
- Set **WeekStart** to *Date*.
- Set Units, Actual and Forecast to *Whole number*, and Revenue to *Decimal* / *Fixed decimal*.
- Rename steps so they read like a log, e.g. "Changed types", "Removed blank rows".
- Then Close & Apply.

(Interview line: *"I cleaned and typed the data in Power Query, so codes like 85123A didn't get turned into numbers and lost."*)

## 2. Date table (DAX), about 15 min
Modeling → New table:
```DAX
DimDate =
ADDCOLUMNS (
    CALENDAR ( DATE ( 2010, 12, 6 ), DATE ( 2011, 12, 4 ) ),
    "WeekStart", [Date] - WEEKDAY ( [Date], 3 ),
    "Year", YEAR ( [Date] ),
    "MonthNo", MONTH ( [Date] ),
    "Month", FORMAT ( [Date], "MMM yyyy" )
)
```
Mark it as a date table (Table tools → Mark as date table → Date). Sort **Month** by **MonthNo** (or by Date).

## 3. Relationships (star schema), about 15 min
Model view, all one-to-many, single direction:
- DimProduct[StockCode] → FactWeeklySales[StockCode]
- DimProduct[StockCode] → FactForecastBacktest[StockCode]
- DimProduct[StockCode] → InventoryPolicy[StockCode]
- DimMethod[Method] → FactForecastBacktest[Method]
- DimDate[Date] → FactWeeklySales[WeekStart]
- DimDate[Date] → FactForecastBacktest[WeekStart]

Take a screenshot of this view. It's your "star schema" proof.

## 4. Measures (DAX), about 1 hour
Make a table called `_Measures` (Enter data → one blank column) and add these to it:

```DAX
Revenue = SUM ( FactWeeklySales[Revenue] )
Units = SUM ( FactWeeklySales[Units] )
Products Sold = DISTINCTCOUNT ( FactWeeklySales[StockCode] )

Actual = SUM ( FactForecastBacktest[Actual] )
Forecast = SUM ( FactForecastBacktest[Forecast] )
Abs Error = SUM ( FactForecastBacktest[AbsError] )

WAPE = DIVIDE ( [Abs Error], [Actual] )
Bias = DIVIDE ( [Forecast] - [Actual], [Actual] )

Naive WAPE = CALCULATE ( [WAPE], DimMethod[Method] = "Naive" )
Error vs Naive = DIVIDE ( [WAPE] - [Naive WAPE], [Naive WAPE] )

Revenue Share = DIVIDE ( [Revenue], CALCULATE ( [Revenue], ALL ( DimProduct ) ) )
```
Format WAPE, Bias, Error vs Naive and Revenue Share as **%** with 1 decimal place.

Why WAPE and not MAPE: MAPE divides by each week's sales and breaks on zero-sales weeks. WAPE = total error ÷ total demand. Bias shows *direction* (negative = under-forecast = stock-outs).

## 5. The 3 pages, 3-5 hours

**Page 1: Overview**
- Cards: Revenue (£9.24M), Units, Products Sold (3,878)
- Line chart: Revenue by DimDate[WeekStart] (the Christmas ramp-up is visible)
- Bar chart: Revenue by DimProduct[ABC]
- Slicer: DimProduct[ABC]

**Page 2: Forecast accuracy**
- Clustered bar: WAPE by DimMethod[Method] (sort by MethodOrder). Holt (damped) is lowest.
- Table: Method | WAPE | Bias | Error vs Naive
- Line chart: Actual and Forecast by WeekStart, with a slicer on Method and on DimProduct[Description] (top 20 only: filter InTop20 = True)
- Text box: "Holt (damped) cuts error 26% vs naive; every method under-forecasts before Christmas, so planners should add a manual uplift."

**Page 3: Inventory policy**
- Matrix: DimProduct[ABC] rows × DimProduct[XYZ] columns, value = count of StockCode (should show A-Z = 576)
- Table from InventoryPolicy: Description, ABC, XYZ, method, forecast_per_week, safety_stock, reorder_point (sorted by reorder point)
- Card or text: "576 of 843 A items are erratic (Z): review by hand, don't trust a formula."

Keep it clean: one colour for actual and one for forecast, short titles, no 3D charts.

## 6. Check your numbers, about 30 min (important)
Compare with `powerbi/data/expected_values.csv`:

| Check | Must show |
|---|---|
| Total revenue | 9,239,387.33 |
| Total units | 5,043,761 |
| Products | 3,878 |
| A / B / C products | 843 / 974 / 2,061 |
| WAPE Naive / 4-week MA / SES / Holt | 57.3% / 45.1% / 43.6% / 42.6% |
| Bias Naive / 4-week MA / SES / Holt | -6.8% / -14.8% / -20.5% / -17.9% |

Then do one check in **Excel**: open FactForecastBacktest.csv, make a pivot (Rows = Method, Values = sum of AbsError and sum of Actual), and divide. You should get the same WAPE. That's the "reconciled to an Excel pivot" part.

If a number is off, it's almost always a relationship (wrong direction) or StockCode loaded as a number.

## 7. Publish
- Screenshot each page (full window) into `powerbi/screenshots/`.
- Add them to the GitHub README under a "Power BI dashboard" heading, and commit the .pbix file too.
- Then tell Claude it's done, so your CVs can get the line below.

**CV line (only after it's built and the checks pass):**
> Built a 3-page Power BI demand-planning dashboard on 495k real retail transactions (Power Query, star schema, DAX measures for WAPE and bias), reconciled to the Python results and an Excel pivot

## 8. Questions you'll be asked
- *Why a star schema?* Facts (sales, forecasts) hold numbers; dimensions (product, date, method) describe them. Filters flow one way, measures stay fast and correct.
- *What's the difference between a measure and a calculated column?* A measure is calculated at query time for whatever is filtered (e.g. WAPE for one method). A column is stored per row.
- *Why is WAPE better here?* Many weeks have zero or tiny sales; MAPE explodes there.
- *What would you do next?* Two years of data for seasonality, and a separate method (Croston) for intermittent items.
