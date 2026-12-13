# NileCool IDSS — User Guide (Draft)

## Purpose
The application supports weekly inventory decisions by identifying regular items below their reorder points, estimating practical order quantities, and comparing seasonal replenishment methods.

## Start the application
1. Install Python 3.10 or later.
2. Open a terminal in the extracted `NileCool_IDSS` folder.
3. Double-click `run_nilecool.bat`; it installs dependencies and starts the app.
4. Keep the command window open.
5. Open the local address printed by Streamlit in the browser.

## Load data
The app loads `data/NileCool_Inventory_Data.xlsx` by default. Alternatively, use the sidebar uploader to select the supplied XLSX workbook or a ZIP containing the eight CSV tables. The application checks that required tables and columns exist.

## Main modules
- Executive Dashboard: overall SKU count, annual usage value, backorders, cycle-stock estimate and projected PO lines.
- M1 Data & ABC: data-quality log, annual usage value and ABC/Pareto classification.
- M2 EOQ & Discounts: EOQ, all-units discount candidates, MOQ, pack-size and estimated shelf-life feasibility.
- M3 Safety Stock: target unit fill rate (P2), protection period, safety stock and reorder point.
- M4 Seasonal Plan: comparison of Wagner–Whitin, Silver–Meal, LUC and PPB for seasonal monthly forecasts.
- M5 Sunday Orders: regular-SKU purchase recommendations, seasonal releases due by the next review, open-PO netting and Excel export.
- Validation: current validation status and limitations.

## Important operating cautions
Treat the output as decision support, not an automatic purchase authorization. Review warnings for MOQ/pack-size versus shelf-life conflicts, supplier lead-time assumptions, open purchase orders and stale inventory snapshots. The app uses the Open_POs register for pipeline quantities and reconciles it to Inventory_Status. The back-test is preliminary and should not be used as proof of achieved service levels. Validate all order quantities with purchasing and warehouse teams before issuing purchase orders.
