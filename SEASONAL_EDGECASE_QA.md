# Seasonal edge-case QA — latest revision

Python source compilation: PASS.

Synthetic checks:
1. All-zero demand `[0, 0, 0, 0]`: all four methods return no orders and zero relevant cost.
2. Leading/trailing zero demand `[0, 10, 0, 0, 5, 0]`: all methods conserve 15 forecast units and start ordering in the first positive-demand period.
3. Intermittent demand `[10, 0, 0, 10]`: all methods conserve 20 units; method-specific lot partitions differ according to their stopping rules.
4. Level demand `[5, 5, 5, 5]`: all methods conserve 20 units.

The tests exposed a zero-demand defect: PPB could create setup-cost orders even when demand was zero. All four methods now skip zero-demand periods. The supplied dataset totals remain unchanged because none of its 12 seasonal SKUs has zero total forecast demand.

Supplied dataset relevant costs:
- Wagner–Whitin: EGP 496,181.38
- Silver–Meal: EGP 501,856.38
- LUC: EGP 535,840.38
- PPB: EGP 521,319.38

This is algorithm edge-case testing, not a substitute for GUI runtime testing or operational validation.
