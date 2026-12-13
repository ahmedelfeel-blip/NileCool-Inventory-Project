# Seasonal lot-sizing module — validation notes

The seasonal module now uses a consistent setup + holding cost basis for all four methods.

- **Wagner–Whitin:** dynamic programming over all feasible order-start periods. This is the exact finite-horizon optimum under deterministic demand, fixed setup cost, and linear unit holding cost.
- **Silver–Meal:** extends coverage while average setup + holding cost per covered period does not increase.
- **Least Unit Cost (LUC):** extends coverage while setup + holding cost per unit does not increase.
- **Part Period Balancing (PPB):** selects the horizon whose cumulative part-periods are closest to the economic part-period quantity (setup cost / holding cost per unit-period).

All methods use the same cost basis: setup cost per order plus holding cost on units carried from the order month into later forecast months. Purchase cost is omitted because total forecast demand is identical across feasible plans under the constant-price assumption. Seasonal quantity discounts are not integrated yet.

## Dataset results (12 seasonal SKUs, 12 months each)

| Method | Total relevant cost (EGP) | Mean cost per SKU (EGP) | Mean orders per SKU |
|---|---:|---:|---:|
| Wagner–Whitin | 496,181.38 | 41,348.45 | 5.08 |
| Silver–Meal | 501,856.38 | 41,821.36 | 5.00 |
| LUC | 535,840.38 | 44,653.36 | 5.17 |
| PPB | 521,319.38 | 43,443.28 | 4.75 |

These are deterministic planning comparisons, not a stochastic service-level simulation. Supplier lead-time release timing, MOQ/pack constraints, shelf-life limits, and seasonal price breaks still need integration and validation before operational use.
