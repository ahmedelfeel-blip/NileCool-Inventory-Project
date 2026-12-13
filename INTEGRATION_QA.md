# Integration QA — Version 8

## Checks completed
- Python syntax compilation: PASS (`python -m py_compile app.py`).
- Required table/column schema: PASS (8 tables; no missing required columns).
- Dataset size: 116 SKUs, 8 suppliers, 12,065 demand rows, 104 distinct weeks.
- Reference integrity: PASS for item-to-supplier and item-to-inventory links; no unknown SKU in discount table.
- Annual usage valuation: EGP 94,006,754.50 using 104-week demand divided by 2 to normalize to 52 weeks.
- Seasonal forecast coverage: 12 seasonal SKUs, 12 monthly periods each.
- Wagner–Whitin demand conservation: PASS for all 12 seasonal SKUs (sum of planned lot quantities equals forecast demand).

## Checks not completed
- Streamlit is not installed in the build environment, so the graphical application could not be launched for a browser smoke test.
- No hidden-dataset test has been run.
- The 52-week back-test remains diagnostic only: the current inventory snapshot is dated 22-Nov-2026 and is not aligned to the historical replay start date; open-PO timing is not reconstructed as of that historical start date.
- Full repeated common-random-number replications and service-level results by ABC class are outstanding.
- The 500 PO-line target and EGP 7.05m cycle-stock budget have not both been proven feasible under MOQ, pack-size and shelf-life constraints.
- Seasonal methods are compared under deterministic monthly forecasts and setup/holding costs; the seasonal output is not yet a fully validated executable release schedule.

## Release status
Version 8 is an integrated prototype package, not a fully validated production system or a submission-ready claim of completed validation. The remaining checks above must be resolved or transparently disclosed in the course report.

## Latest integration update — 13 Dec 2026
- Added class-level inventory turnover, days of supply, inventory value and expected P2 to the dashboard.
- Open-PO detail is now used for inventory position and reconciled to Inventory_Status; supplied workbook matches exactly (30,071 units across 116 SKUs).
- M2 now displays practical-quantity cost impact versus theoretical EOQ reference cost.
- M5 pack rounding now rounds the maximum of MOQ and target quantity to a valid pack multiple.
- M4 now calculates planned receipt and order-release dates; M5 shows seasonal releases due by the next review, nets same-month open POs, and exports regular and seasonal recommendations to separate Excel sheets.
- App syntax and default/synthetic calculation paths pass. Windows user smoke test confirmed launch, all seven tabs, and original workbook upload.
- Outstanding: actual instructor hidden-dataset test; refreshed snapshot and buyer validation; more repeated and historically aligned back-test replications; visual usability review.
