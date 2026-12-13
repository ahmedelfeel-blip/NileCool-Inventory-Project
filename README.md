# NileCool Inventory Decision Support System (IDSS)

IME 452 • Fall 2026 • NileCool Appliances case study

## Run on Windows
1. Install Python 3.9 or later (with the `py` launcher).
2. Extract the project ZIP.
3. Open the extracted `NileCool_IDSS` folder.
4. Double-click `run_nilecool.bat` and allow dependencies to install.
5. Keep the command window open; open the local URL printed by Streamlit in your browser.

The launcher runs `py -m pip install -r requirements.txt` and then `py -m streamlit run app.py`.

## Data input
The app loads `data/NileCool_Inventory_Data.xlsx` by default. The sidebar also accepts the supplied XLSX workbook or a ZIP containing the eight required CSV tables. The app checks required table names and columns and reports missing schema elements.

## Modules
- Executive Dashboard: inventory value, turnover, days of supply, expected P2 by class, backorders and workload.
- M1: schema checks, demand-cleaning log, annual usage, ABC and Pareto.
- M2: EOQ, all-units discounts, MOQ, pack size, shelf-life feasibility and practical-quantity cost impact.
- M3: weekly periodic-review (R,s,S), safety stock, reorder points, P2 estimates and lead-time sensitivity.
- M4: Wagner–Whitin, Silver–Meal, LUC and PPB; planned receipt and release dates.
- M5: regular Sunday replenishment and seasonal releases due by the next review, with Excel export.
- Validation: back-test assumptions, calibration scenario and operating constraints.

## Important limitations
The supplied snapshot is dated 22-Nov-2026 and must be refreshed before operational use. The current baseline estimates about 659 PO lines/year against the 500-line capacity. A separate eight-replication candidate meets the service, cycle-stock and PO-line constraints narrowly, but is not automatically applied to the live recommendations. The historical replay is diagnostic, and the instructor's hidden dataset has not yet been supplied. This is a decision-support prototype, not an automatic PO-issuing system.

## Data freshness and purchase-order safety
The supplied Inventory_Status and Open_POs snapshot is dated 22-Nov-2026. When the snapshot is more than seven days old, M5 is a historical preview only and the application disables Excel purchase-order export. Upload refreshed Inventory_Status and Open_POs data before using Sunday recommendations operationally. Seasonal release dates that have already passed are flagged as missed and excluded from the upcoming-release preview.
