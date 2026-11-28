# Power BI build report

Built on 2026-11-28 on Windows 11 with Power BI Desktop (Microsoft Store, version 2.160.1151.0), saved as a Power BI Project: `powerbi/RetailDemandPlanning.pbip`, with the semantic model in TMDL and the report in PBIR.

## What was built

**Semantic model** (`RetailDemandPlanning.SemanticModel/definition/`)

| Table | Source | Rows | Notes |
|---|---|---|---|
| FactWeeklySales | FactWeeklySales.csv | 201,656 | StockCode text, WeekStart date, Units whole number, Revenue decimal |
| FactForecastBacktest | FactForecastBacktest.csv | 960 | Actual whole number; Forecast, AbsError and Error decimal (see deviations) |
| DimProduct | DimProduct.csv | 3,878 | InTop20 typed as true/false |
| DimMethod | DimMethod.csv | 4 | Method sorted by MethodOrder |
| InventoryPolicy | InventoryPolicy.csv | 20 | Numeric columns set to "don't summarize" |
| DimDate | DAX calculated table (GUIDE §2) | 364 | Marked as the date table; Month sorted by MonthNo |
| _Measures | measure-only table | n/a | 12 measures, each with a description |

- All CSVs load through Power Query (M) using one parameter, `DataFolder`, with steps named like a log: "Promoted headers", "Changed types", "Removed blank rows", "Added case-safe ProductKey".
- **Relationships** (all one-to-many, single direction):
  - DimProduct → FactWeeklySales, FactForecastBacktest and InventoryPolicy, on the case-safe ProductKey
  - DimMethod[Method] → FactForecastBacktest[Method]
  - DimDate[Date] → FactWeeklySales[WeekStart] and FactForecastBacktest[WeekStart]
- **Measures:** Revenue, Units, Products Sold, Products, Actual, Forecast, Abs Error, WAPE, Bias, Naive WAPE, Error vs Naive, Revenue Share. WAPE, Bias, Error vs Naive and Revenue Share are formatted as % with 1 decimal place.
- Auto date/time is turned off, so there are no hidden date tables.

**Report pages** (`RetailDemandPlanning.Report/definition/pages/`)

1. **Overview**:
   - Cards for Revenue (£9.24M), Units and Products sold (3,878)
   - Weekly revenue line chart on DimDate[WeekStart]
   - Revenue by ABC bar chart
   - ABC slicer
2. **Forecast accuracy**:
   - Page filter InTop20 = True
   - WAPE by method bar chart and Method | WAPE | Bias | Error vs Naive table, both in MethodOrder
   - Actual (dark blue) vs Forecast (orange) weekly line chart
   - Method slicer (single select, defaults to Holt (damped)). It only drives the line chart, so the bar chart and table always show all 4 methods.
   - Product (Description) slicer
   - The insight text from GUIDE §5
3. **Inventory policy**:
   - ABC × XYZ matrix counting products (A-Z = 576)
   - InventoryPolicy table sorted by reorder point, descending
   - The "576 of 843 A items are erratic (Z)" note

Screenshots: `screenshots/01_overview.png`, `02_forecast_accuracy.png`, `03_inventory_policy.png`.

## Reconciliation

The Power BI values come from DAX queries run against the open model through Power BI Desktop's local Analysis Services engine. The same values appear on the report pages in the screenshots. Expected values are from `data/expected_values.csv`.

| Check | Expected | Power BI | |
|---|---|---|---|
| Total revenue | 9,239,387.33 | 9,239,387.33 | ✓ |
| Total units | 5,043,761 | 5,043,761 | ✓ |
| Products | 3,878 | 3,878 (Products Sold and DimProduct rows) | ✓ |
| Weeks | 52 | 52 | ✓ |
| A / B / C products | 843 / 974 / 2,061 | 843 / 974 / 2,061 | ✓ |
| A-Z products (GUIDE §5) | 576 | 576 | ✓ |
| WAPE Naive | 57.3% | 57.3% | ✓ |
| WAPE 4-week MA | 45.1% | 45.1% | ✓ |
| WAPE SES | 43.6% | 43.6% | ✓ |
| WAPE Holt (damped) | 42.6% | 42.6% | ✓ |
| Bias Naive | -6.8% | -6.8% | ✓ |
| Bias 4-week MA | -14.8% | -14.8% | ✓ |
| Bias SES | -20.5% | -20.5% | ✓ |
| Bias Holt (damped) | -17.9% | -17.9% | ✓ |
| Holt error vs naive ("cuts error 26%") | about -26% | -25.7% | ✓ |

Error vs Naive for the other methods: 4-week MA -21.3%, SES -24.0%.

**Excel pivot check (GUIDE §6): partly done.**
- I opened FactForecastBacktest.csv in Excel and gave click-by-click pivot steps (Rows = Method, Values = Sum of AbsError and Sum of Actual).
- **The user did not finish the manual pivot.** The same sums were computed straight from the CSV with a script:

| Method | Sum of AbsError | Sum of Actual | WAPE |
|---|---|---|---|
| Naive | 70,651.0 | 123,256 | 57.3% |
| 4-week MA | 55,614.3 | 123,256 | 45.1% |
| SES | 53,701.0 | 123,256 | 43.6% |
| Holt (damped) | 52,522.8 | 123,256 | 42.6% |

The user should do the pivot in Excel themselves (about 3 minutes) before the CV claims "reconciled to an Excel pivot".

## Deviations from GUIDE.md, and why

1. **Case-safe ProductKey.**
   - **Why:** 107 StockCodes appear twice, differing only in upper/lower case, for example `85123A` (class A, £88.5k) and `85123a` (class B, £1.6k). They are separate rows in the data. Power BI compares text case-insensitively, so a relationship on StockCode fails with "duplicate values", and DISTINCTCOUNT(StockCode) returns 3,771 instead of 3,878.
   - **Fix:** Power Query adds a hidden `ProductKey` to every table: the StockCode, with " (lc)" appended when the code contains lowercase letters. All product relationships use ProductKey, and `Products Sold = DISTINCTCOUNT(FactWeeklySales[ProductKey])`.
   - StockCode is still loaded as text for display. No data values were changed.
2. **Forecast is decimal, not whole number.**
   - SES and Holt forecasts are fractional. Rounding them moves bias slightly (4-week MA -14.79% → -14.77%), so the column stays decimal to match the Python results exactly.
3. **Naive WAPE uses `REMOVEFILTERS(DimMethod)`.**
   - The GUIDE formula `CALCULATE([WAPE], DimMethod[Method] = "Naive")` returned blank Error vs Naive for every method except Naive.
   - **Cause:** with Method sorted by MethodOrder, Power BI also groups by the MethodOrder column, and that filter survives the CALCULATE.
   - **Fix:** `CALCULATE([WAPE], REMOVEFILTERS(DimMethod), DimMethod[Method] = "Naive")`.
4. **Extra measure `Products = COUNTROWS(DimProduct)`.**
   - The ABC × XYZ matrix uses it, because counting StockCode would be hit by the same case-insensitivity issue as point 1.
5. **Data path parameter is absolute, not relative.**
   - Power Query can't resolve a path relative to the .pbip file. `DataFolder` holds the full path to `powerbi/data`.
   - If the repo is cloned somewhere else, change it once: Home → Transform data → Edit parameters.
6. **DimDate Month is sorted by MonthNo, as the task specified.**
   - December 2010 and December 2011 therefore sort together. Month isn't used on any page, so this has no visible effect.
7. **Saved as .pbip (TMDL + PBIR), not .pbix.**
   - The task file asked for this so the model is text and git can track it.

## Done by hand in the Power BI UI

- Opened a blank report and saved it as `.pbip` to get the skeleton (File → Save as).
- Clicked **Refresh** to load the data.
- Re-applied **Sort by column → MethodOrder** on DimMethod[Method] in Table view, then saved with Ctrl+S. When Power BI saved, it rewrote the TMDL/PBIR files in its own layout (adding lineage tags and upgrading the visual schema version).

Everything else (tables, Power Query steps, relationships, measures, the 3 pages and their visuals) was written as files and opened without errors.

## Problems hit and fixes

| Problem | Fix |
|---|---|
| Git and Power BI Desktop were not installed; the repo was not cloned | Installed both with winget and cloned branch `powerbi-data-pack` |
| Case-variant StockCodes would break relationships and the product count | Case-safe ProductKey (deviation 1) |
| Error vs Naive blank for 3 of 4 methods | REMOVEFILTERS(DimMethod) in Naive WAPE (deviation 3) |
| Methods showed A-Z instead of Naive → Holt, even though sortByColumn was set | Removed `isKey` from DimMethod[Method] (and from DimProduct[ProductKey]). With the key flag set, visuals ignored the sort-by column. |
| Changing a single measure in the open model through the engine was rejected ("Unrecognized JSON property: measure") | Edited the TMDL file, then closed Power BI without saving and reopened it |
| Week of 27 Dec 2010 shows £0 revenue | Not a bug: it is £0.00 in FactWeeklySales.csv (Christmas closure) |

## Interview explanation

"I modelled the data as a star schema. The fact tables, weekly sales and the forecast backtest, hold the numbers, and the product, method and date dimensions describe them. Filters flow one way from dimensions to facts, so measures stay fast and correct. I measured forecast accuracy with WAPE, which is total absolute error divided by total actual demand, because MAPE breaks on the many weeks with zero or tiny sales. Bias shows the direction of the error: all four methods come out negative, meaning they under-forecast, which in retail means stock-outs, especially in the run-up to Christmas. The dashboard shows £9.24M revenue across 3,878 products, shows that damped Holt cuts forecast error by about 26% compared with a naive repeat-last-week forecast, and turns that into safety stock and reorder points for the top 20 products. It also flags that 576 of the 843 A-class products have erratic demand and need a planner's judgement rather than a formula. Every headline number was reconciled against the Python results."
