# Preliminary 52-week back-test — method and limitations

## Setup
- Uses the last 52 weeks in Demand_History.
- Demand records are cleaned by coercing missing values to zero and clipping negative issues to zero; duplicate SKU-week transactions are summed.
- Includes regular (non-seasonal) SKUs only.
- Both policies start each SKU from the same on-hand quantity in Inventory_Status.
- Weekly lead times are sampled from each supplier's normal distribution, truncated to at least one day; both policies use the same sampled lead-time draw for a given SKU/week.
- Legacy policy: if inventory position is below current_min, order enough to restore current_max.
- New policy: periodic weekly review; if inventory position is below calculated reorder point, order in EOQ-sized multiples sufficient to cover the shortfall.
- Fill rate is fulfilled demand / total demand. Average inventory value is the mean weekly on-hand units valued at the SKU unit cost. PO lines count replenishment orders.

## Important limitations
This is a preliminary simulation, not yet the final course-required validated back-test. It initializes from the 22-Nov-2026 snapshot while replaying a historical 52-week demand sequence, and does not fully reconstruct dated open-PO pipelines or historical inventory states. It uses a simplified stochastic lead-time model and does not yet report fill rate by ABC class or sensitivity analysis. The results are diagnostic only and must not be presented as definitive causal proof. A final version should use a clearly aligned starting date and inventory state, reconstruct open purchase orders, test multiple random seeds or common random-number replications, and report results by class.
