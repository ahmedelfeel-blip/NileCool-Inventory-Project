# Latest QA update

- Corrected the M2 PO-capacity message: the previous app text incorrectly described lot sizes as scaled even though no scaling was applied.
- The application now reports the PO-line capacity gap without claiming a simulated consolidation scenario.
- Python source compilation passed after the correction.
- Runtime Streamlit test remains unavailable in this build environment because Streamlit is not installed and package installation cannot reach the package index.
- A concise live-demo Q&A preparation document has been added.

## Update — 13 Dec 2026
- Added dashboard inventory value, turnover, days of supply and class-level expected P2.
- Inventory position now uses Open_POs detail and reconciles it against Inventory_Status; supplied data match for all 116 SKUs (30,071 units).
- Added practical-quantity cost impact versus theoretical EOQ reference cost.
- Corrected M5 MOQ/pack rounding and added explicit IP/trigger/quantity reason text.
- Added seasonal receipt/release dates, practical MOQ/pack quantities, open-PO netting and a separate seasonal release list/export sheet.
- Added stale-snapshot warning; the supplied 22-Nov-2026 snapshot must be refreshed before live use.
- Replaced deprecated Streamlit `use_container_width` arguments with `width`.
- Updated report, memo and user guide to match current code and known limitations.
- Windows user smoke test: application launched, all seven tabs opened, and original XLSX upload succeeded. Hidden-dataset test remains outstanding.
- Added explicit demand-pattern labels (Seasonal / Slow-moving / Smooth / Variable) with the rule shown in M1.
- Added an analytical safety-stock versus P2 trade-off curve to M3.
- Added type, key uniqueness, and cross-table reference validation for uploaded datasets.
- Added representative hand-checked cases and a 116-SKU policy output CSV.
- Added the five-page Milestone 1 design review, AI-use declaration, contribution-table placeholder, Git release steps and final submission checklist.
- Excluded zero-demand critical items from theoretical EOQ cost-impact comparison and flagged their M5 orders for manual review.


## Update — 13 Dec 2026 (snapshot date-safety)
- Confirmed the only supplied inventory snapshot is dated 22-Nov-2026; no newer Inventory_Status/Open_POs file is available.
- M5 now labels recommendations as historical preview when the snapshot is more than seven days old and disables Excel purchase-order export until a current snapshot is uploaded.
- Seasonal release dates before the current date are flagged as missed and excluded from the upcoming-release preview; no backdated purchase order is suggested.
- Upcoming seasonal releases are preview-only while the inventory snapshot is stale because open-PO coverage cannot be trusted as current.
- Python compilation passed; the full default-workbook calculation path passed using a lightweight Streamlit shim. A final Windows browser check of this patch remains required.

## Update — 13 Dec 2026 (capacity status display)
- Corrected the Executive Dashboard and M2 capacity indicators: the app no longer passes a neutral capacity label as a positive metric delta (which Streamlit colored green even when 659 exceeded the 500-line limit).
- Dashboard and M2 now show an explicit red error when estimated PO lines exceed capacity, including the numerical gap; they show green success only when the limit is met.
- Python compilation passed. Windows visual smoke test of this specific display correction is still required after relaunching the new package.
