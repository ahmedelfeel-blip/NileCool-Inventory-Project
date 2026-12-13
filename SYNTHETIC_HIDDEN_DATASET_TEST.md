# Synthetic Hidden-Style Dataset Test — 13 Dec 2026

## Purpose
The professor's actual hidden dataset was not provided. To exercise the upload-data path, a separate synthetic test dataset was generated from the supplied source tables. It preserves the same table names and columns while changing demand, stock, open-PO quantities, seasonal forecasts and supplier lead-time inputs. This is a test fixture only and must never be described as the professor's actual hidden dataset.

## Upload/schema test
- ZIP contains all 8 required CSV tables in a nested `Data/` folder, matching the application's ZIP parser assumptions.
- All 8 tables loaded successfully using the same filename-to-table-name parsing rule used by the app.
- All required columns are present; no schema errors.
- Item master contains 116 unique SKUs; supplier table contains 8 unique supplier IDs.
- Synthetic demand and seasonal forecast values are nonnegative; discount thresholds and open-PO quantities are positive.
- `app.py` passes Python AST syntax parsing after updating the validation-tab calibration message.

## Important limitation
This is a parser/schema and basic data-integrity test, not a full Streamlit browser test or full end-to-end calculation test. Streamlit is not installed in the build environment. The synthetic fixture does not replace testing with the instructor's actual hidden dataset.

## Artifacts
- `synthetic_hidden_test/NileCool_Synthetic_Hidden_Dataset_TEST_ONLY.zip`
- `B_CLASS_SPECIFIC_CALIBRATION.md`
- `B_CLASS_SPECIFIC_CALIBRATION.csv`

## Next step
Run the app in an environment with project requirements installed, upload this synthetic ZIP, confirm all tabs render, then repeat with the actual hidden dataset when supplied.
