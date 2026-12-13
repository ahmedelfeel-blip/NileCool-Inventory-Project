# NileCool IDSS — Release status (13 Dec 2026)

## What has been completed
- Updated the Streamlit application, dashboard, M1–M5 modules and validation screens.
- Added schema/type/key/reference checks and Open_POs-to-Inventory_Status reconciliation.
- Added demand-pattern classification, M2 EOQ cost-impact comparison, M3 trade-off curve, M4 release dates and M5 seasonal release recommendations.
- Updated the technical report, management memo, user guide and Milestone 1 design-review PDF.
- Added per-SKU policy output, representative hand-checks, AI-use declaration, QA records and final submission checklist.
- Tested Python compilation, default workbook calculation path and synthetic same-schema ZIP upload path. Package v14 passed a Windows user smoke test (launch, all seven tabs, original workbook upload). Package v15 was smoke-tested in the Windows browser by the user across all seven tabs and original XLSX upload. A further date-safety patch is now applied; Python compilation and local default-workbook shim execution pass, but the patched GUI must be relaunched once for a final visual check.

## Current supplied-data results
- 116 SKUs; annualized usage value EGP 94,006,754.50.
- Regular-item cycle stock EGP 5,357,092.50, below the EGP 7,050,000 budget.
- Baseline expected PO lines 658.6/year, above the 500-line capacity.
- Regular-item safety stock value EGP 1,078,540.
- Open_POs = Inventory_Status.on_order_units = 30,071 units across all 116 SKUs.
- Wagner–Whitin has the lowest seasonal setup + holding cost under the deterministic assumptions.

## What is not complete / cannot be guaranteed
- The instructor's hidden dataset has not been supplied; the synthetic ZIP is only a parser test fixture.
- The 52-week back-test is diagnostic, not a fully reconstructed historical ERP replay.
- The class-specific 8-replication calibration candidate is narrow and is not the default live policy.
- The inventory snapshot is dated 22-Nov-2026. In the current 13-Dec-2026 run, M5 is explicitly historical-preview-only and the Excel PO export is disabled until a fresh Inventory_Status and Open_POs snapshot is uploaded.
- Seasonal releases with release dates before the current date are flagged as missed and excluded from the upcoming-release preview; no backdated PO is recommended.
- The team must fill actual member names/contributions, create and push the genuine Git repository/tag, record the 5-minute demo video and submit peer evaluation.

This package is a substantially revised project draft, not a claim of zero possible errors or production approval.

## Additional correction — 13 Dec 2026
- Fixed misleading green PO-capacity indicator on the dashboard and M2 page. The 658.6 baseline is now explicitly shown as exceeding the 500-line limit by about 158.6 lines/year; green status is reserved for scenarios that actually meet capacity.
- This UI correction has passed Python compilation but still requires a Windows browser visual check in the new package.
