# Task for Claude Code (Windows): build the Power BI demand-planning dashboard

Paste this whole file into Claude Code on the Windows PC (or say: "Read powerbi/CLAUDE_CODE_TASK.md and do it").

## Context
- Repo: this folder (`retail-demand-planning`, branch `powerbi-data-pack`). If it isn't cloned yet: `git clone -b powerbi-data-pack https://github.com/dodo5037/retail-demand-planning.git`
- Data is ready in `powerbi/data/` (CSV, star schema). Numbers the report must match: `powerbi/data/expected_values.csv`.
- Full spec of tables, relationships, DAX measures and the 3 pages: `powerbi/GUIDE.md`. Follow it exactly. Don't invent new data or numbers.
- Power BI Desktop is installed from the Microsoft Store. The user is a student, not a Power BI expert. Explain each step you need them to click in one short line.

## What to build
A **Power BI Project (.pbip)** saved at `powerbi/RetailDemandPlanning.pbip`, because it's text-based (TMDL + JSON), so you can write it and git can track it.

1. **Check the setup first.** Ask the user to open Power BI Desktop → File → Options and settings → Options → Preview features, and turn on **"Power BI Project (.pbip) save option"**, **"Store semantic model using TMDL format"** and **"Store reports using enhanced metadata format (PBIR)"**. Restart Power BI.
2. **Get a valid skeleton from Power BI itself** (don't hand-write the folder structure from memory): ask the user to open a blank report and do File → Save as → `powerbi/RetailDemandPlanning.pbip`, then close Power BI. Read the generated `RetailDemandPlanning.SemanticModel/` and `RetailDemandPlanning.Report/` folders to learn the exact format this Power BI version uses.
3. **Semantic model (TMDL)**, as specified in GUIDE.md sections 1-4:
   - Tables from the CSVs in `powerbi/data/` (FactWeeklySales, FactForecastBacktest, DimProduct, DimMethod, InventoryPolicy), loaded with Power Query (M) using a **relative path parameter** to the data folder. Types: StockCode = text everywhere, WeekStart = date, Units/Actual/Forecast = whole number, Revenue = decimal.
   - DimDate calculated table (DAX in GUIDE.md section 2), marked as the date table.
   - Relationships from GUIDE.md section 3 (one-to-many, single direction).
   - A `_Measures` table with every measure in GUIDE.md section 4, with % formats on WAPE, Bias, Error vs Naive and Revenue Share. Add short descriptions to each measure.
   - DimMethod[Method] sorted by MethodOrder; DimDate[Month] sorted by MonthNo.
4. **Report pages (PBIR)**, as specified in GUIDE.md section 5: Overview, Forecast accuracy, Inventory policy. Use the visual JSON format you saw in the skeleton. Keep it clean: clear titles, one colour for Actual and one for Forecast.
   - If writing visuals as JSON fails to open, **don't loop on it**. Keep the model and give the user a short click-list to add the visuals in the UI (about 30 minutes; all the measures already exist).
5. **Open and refresh**: the user opens the .pbip and clicks Refresh. Fix any errors they paste back.
6. **Reconcile** (GUIDE.md section 6). Have the user read the card and table values, or use a DAX query in Power BI's DAX query view, and compare with `powerbi/data/expected_values.csv`. Everything must match: revenue 9,239,387.33, units 5,043,761, 3,878 products, A/B/C = 843/974/2,061, WAPE 57.3/45.1/43.6/42.6%, Bias -6.8/-14.8/-20.5/-17.9%. Also do the Excel pivot check from GUIDE.md.
7. **Screenshots**: the user takes one full-window screenshot per page and saves them to `powerbi/screenshots/01_overview.png`, `02_forecast_accuracy.png`, `03_inventory_policy.png`.
8. **Write `powerbi/BUILD_REPORT.md`**, which the user brings back to the other Claude session:
   - What was built (tables, relationships, measures, pages).
   - The reconciliation table: each check, expected, actual shown in Power BI, ✓ or ✗.
   - Anything done by hand in the UI instead of in files.
   - Problems hit and how they were fixed.
   - A plain-English explanation the user can say in an interview (5-6 sentences): star schema, why WAPE, what bias means, what the dashboard shows.
9. **Commit** on branch `powerbi-data-pack` (the .pbip folders, screenshots, BUILD_REPORT.md) and push. Don't merge to main.

## Rules
- Use only the data in `powerbi/data/`. Don't make up numbers, products or results.
- Don't add claims to the README or CV. The other session does that after checking BUILD_REPORT.md.
- If something can't be done in files, say so and give the user exact clicks instead of guessing.
