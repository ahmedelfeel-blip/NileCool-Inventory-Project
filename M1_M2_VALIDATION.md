# M1/M2 validation update

## M1 — Data and ABC
- Demand history is cleaned and aggregated at SKU-week level.
- Annual usage is annualized from the 104-week history.
- ABC is assigned using cumulative annual usage value and configured cutoffs; the SKU crossing a cutoff remains in the class whose cumulative boundary it crosses.
- Critical items retain the critical P2 target override.

## M2 — EOQ and all-units quantity discounts
- EOQ uses annual demand, ordering cost, and annual holding cost (unit cost × holding-rate).
- Candidate quantities include pack-rounded EOQ and pack-rounded discount break quantities.
- Discount price is recalculated after MOQ/pack rounding, so the applicable all-units price tier is not stale.
- Candidates are rejected if they exceed estimated consumption within shelf life.
- If MOQ/pack cannot fit within estimated shelf-life consumption, the SKU is explicitly flagged for buyer review rather than silently claiming a feasible order.

## Purchase-order capacity
The prototype no longer silently increases all lot sizes to force the 500-line limit. It reports the projected line count and gap instead. A blanket lot-size increase can violate shelf-life and the EGP 7.05m cycle-stock budget, so the trade-off must be optimized explicitly.

## Scope
Static syntax validation passed. This is not a substitute for executing the Streamlit GUI and hand-checking representative SKUs against lecture examples.
