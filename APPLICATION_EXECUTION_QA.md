# Application Execution QA — 13 Dec 2026

## Full calculation-path checks
Because Streamlit is not installed in the build environment, the app was executed with a lightweight Streamlit API shim. The shim supplies no-op UI methods and does not render a browser UI. This allowed the complete Python application path and calculations to execute.

### Default workbook
- Full application calculation path: PASS.
- Computed item rows: 116.
- Seasonal planning output rows: 240.
- Current recommended Sunday order lines: 40.

### Synthetic ZIP upload
- The app's actual ZIP upload parsing branch was exercised using `NileCool_Synthetic_Hidden_Dataset_TEST_ONLY.zip`.
- Full application calculation path: PASS.
- Computed item rows: 116.
- Seasonal planning output rows: 238 (the changed synthetic forecast creates a different number of plan lines).
- ABC classes computed: A=54, B=56, C=6.
- Current recommended Sunday order lines: 44.

## Defect found and fixed
The first full-path execution exposed a stale reference to `po_scale`, which was no longer defined after the PO-capacity logic had been changed to report the capacity gap without auto-inflating quantities. The obsolete conditional warning block was removed. The app then completed both full calculation-path executions successfully.

## Remaining limitations
- The shim does not render Streamlit widgets, charts, layout, or browser interactions. A real `streamlit run app.py` smoke test is still required in an environment with Streamlit installed.
- The synthetic dataset is not the instructor's actual hidden dataset.
- A pandas deprecation warning remains around `DataFrameGroupBy.apply` in the class-level expected fill-rate calculation; it does not stop execution but should be cleaned up in a future maintenance pass.
- This test is not a production sign-off.

## UI launch preparation
- Added `run_nilecool.bat` for Windows: installs `requirements.txt` and launches Streamlit.
- Replaced deprecated `DataFrameGroupBy.apply` with an explicit weighted-mean loop; the class-level expected fill-rate calculation remains the same.
- Attempted to install Streamlit in the build environment, but package installation failed because outbound DNS/network access is unavailable and no cached Streamlit wheel exists.
- Therefore, a real browser-based Streamlit smoke test is still blocked by the environment. Run `run_nilecool.bat` on a Windows machine with internet access, or install requirements in a network-enabled Python environment.

## Final rerun after cleanup
- Default workbook calculation path: PASS (116 items, 240 seasonal result rows, 40 current order lines).
- Synthetic ZIP upload calculation path: PASS (116 items, 238 seasonal result rows, 44 current order lines).
- Python AST parse: PASS.
- The pandas deprecation warning was removed by replacing the grouped apply with an explicit weighted-average calculation.

## Latest application update — 13 Dec 2026
After the M1–M5/dashboard revisions:
- `python -m py_compile app.py`: PASS.
- Default workbook execution through the lightweight Streamlit shim: PASS (116 SKUs; 240 seasonal result rows; 16 current regular-item order lines; 12 seasonal release rows due by the next review).
- Synthetic same-schema ZIP upload branch through the lightweight shim: PASS (116 SKUs; 238 seasonal result rows). This is a synthetic parser test fixture only, not the instructor's hidden dataset.
- Open-PO reconciliation: PASS (30,071 units; zero difference across 116 SKUs).
- Streamlit is still not installed in the build container, so this environment cannot independently perform browser-level interaction tests. The user separately confirmed a Windows browser smoke test on package v14 with all seven tabs opened and the original workbook uploaded successfully. Package v15 adds further UI changes and still needs a final browser smoke test on Windows.
