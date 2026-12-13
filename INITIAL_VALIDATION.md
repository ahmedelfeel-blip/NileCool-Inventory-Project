# NileCool IDSS – Initial Data & Calculation Validation

Dataset checked: supplied NileCool_Inventory_Data.xlsx / CSV tables.

## Data integrity
- 116 SKUs; 8 suppliers; 104 distinct demand weeks.
- Demand history: 12,065 rows versus 116 x 104 = 12,064 expected SKU-week combinations.
- 116 missing demand values; prototype imputes zero for the weekly issue series and logs the count.
- 3 negative demand records; prototype clips them to zero for demand estimation and logs the count.
- 1 duplicate SKU-week key; aggregation by SKU-week is used. The duplicate should be disclosed as a data-quality finding.
- 42 open PO records; 13 SKUs with backorders; 12 seasonal SKUs; 13 critical SKUs; 10 shelf-life-controlled SKUs.

## Cross-checks from supplied data
- Current on-hand inventory value at unit cost: EGP 8,953,117 (consistent with the case's approximately EGP 9.0m snapshot).
- Cleaned 52-week annualized usage value: EGP 94,006,754.5 (consistent with the case's approximately EGP 94.5m annual usage at cost).
- Annualized demand uses 104 observed weeks normalized to 52 weeks; do not use the raw 104-week total as annual demand.
- ABC split using 80% / 95% cumulative annual EGP usage: A=22 SKUs (81.3% of value), B=32 (13.8%), C=62 (4.9%).
- EOQ-only baseline for 104 regular (non-seasonal) SKUs: estimated cycle stock EGP 3,229,168, below the EGP 7,050,000 budget.
- EOQ-only baseline purchasing workload: approximately 795 PO lines/year, above the 500-line capacity. A lot-size/frequency adjustment is therefore needed, and its cost and shelf-life effects must be reviewed.
- Slow movers below 1 unit/week: 11 SKUs.
- Inventory position below the preliminary reorder point: 23 SKUs (model output, not a historical achieved service result).

## Important model qualifications
- P2 is a unit fill-rate target. For normal lead-time demand, the prototype uses a normal-loss-function approximation to estimate the safety factor; this is more appropriate than treating P2 directly as a cycle-service probability.
- For slow movers, a Poisson quantile is used as a discrete approximation. It should be documented as an approximation.
- The weekly stochastic back-test against the legacy MIN/MAX policy is not yet implemented in this prototype.
- The user interface has not been runtime-tested in this environment because Streamlit is not installed here. Python syntax was checked; install requirements and run the app locally for UI testing.
- Seasonal lot-sizing costs and order-release dates still require detailed verification before final submission.
