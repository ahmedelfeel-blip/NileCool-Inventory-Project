# Runtime and Dataset QA — updated 13 Dec 2026

## Automated / local checks completed
- `app.py` compiles successfully with Python.
- All eight required tables and their required columns are present in the supplied workbook.
- The application calculation path was executed using a lightweight Streamlit shim because Streamlit is not installed in this build container.
- Default workbook path executed: 116 items, 240 seasonal method rows, 16 current regular-item order lines, and 12 seasonal release-plan rows due by the next review.
- Open_POs totals 30,071 units and reconciles exactly to Inventory_Status.on_order_units for all 116 SKUs.
- Demand cleaning identifies 116 missing values, 3 negative values, and 1 duplicate SKU-week key; duplicate rows are aggregated after cleaning.
- Python syntax compilation passed after the latest changes.

## Windows GUI smoke test
On 13-Dec-2026, the user launched package v14 on a Windows laptop using `run_nilecool.bat`. The app opened in a browser at localhost, all seven tabs were opened without a fatal error, and the supplied `NileCool_Inventory_Data.xlsx` workbook was uploaded successfully. Package v15 contains further UI and calculation changes; its calculation and upload paths passed shim tests in the build environment, but the updated v15 GUI still requires one final Windows browser smoke test.

## Current model outputs
- Annual usage value: EGP 94,006,754.50.
- Regular-item cycle stock: EGP 5,357,092.50 (below EGP 7,050,000 budget).
- Expected regular-item PO lines: 658.6/year (above 500 capacity).
- Regular-item safety-stock value: EGP 1,078,540.
- Seasonal lot-sizing relevant cost totals: Wagner–Whitin EGP 496,181.38; Silver–Meal EGP 501,856.38; PPB EGP 521,319.38; LUC EGP 535,840.38.

## Hidden-dataset limitation
The instructor's hidden same-schema dataset has not been supplied. The XLSX and ZIP upload paths are implemented, but the actual hidden-data requirement remains unverified.

## Important operating limitation
The supplied inventory snapshot is dated 22-Nov-2026. Refresh Inventory_Status and Open_POs before treating any Sunday recommendations as current. The 52-week replay remains diagnostic, not a fully reconstructed ERP back-test.
