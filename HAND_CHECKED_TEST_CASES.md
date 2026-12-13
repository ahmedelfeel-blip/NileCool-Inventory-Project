# Hand-checked calculation cases — supplied workbook

These checks use the supplied workbook and the formulas documented in the project. They are intended as examples the team should be able to explain in the live Q&A.

## Case 1 — Regular, approximately normal demand: PK-1042

Inputs from the workbook / cleaned history:
- Annual demand D = 33,322 units; supplier order cost A = EGP 830; annual holding cost H = EGP 70.50/unit/year.
- EOQ = `sqrt(2DA/H) = sqrt(2 × 33,322 × 830 / 70.5) = 885.78 units`.
- Practical selected quantity = 900 units after pack rounding and price-tier evaluation.
- Cost impact vs theoretical EOQ reference = approximately +EGP 7.92/year (a small penalty).
- Weekly mean = 640.8077; weekly standard deviation = 289.5992.
- Mean lead time = 10 days; lead-time SD = 3 days; R = 1 week; protection interval = 10/7 + 1 = 2.4286 weeks.
- `sigma_(L+R) = sqrt(2.4286 × 289.5992² + 640.8077² × (3/7)²) = 528.30` units.
- P2 target = 98%; solved k = 1.4332; safety stock = `ceil(k × sigma) = 758` units.
- Trigger `s = ceil(640.8077 × 2.4286 + 758) = 2,315`; order-up-to `S = s + Q = 3,215`.
- App-implied expected P2 after integer rounding = 98.007%.

## Case 2 — Slow mover: MR-1084

- Weekly mean = 0.875 units; protection interval = 1.5714 weeks; Poisson lambda = 1.375 units.
- Practical Q = 9 units; target P2 = 93%.
- At reorder point s = 1, Poisson expected shortage is `E[(D-s)+] = lambda × P(D≥1) - 1 × P(D≥2) = 0.62784` units.
- Implied P2 = `1 - 0.62784/9 = 93.024%`, meeting the 93% target.
- The app therefore uses s = 1 and safety stock = 0 units for this example.

## Case 3 — Critical item with zero cleaned demand: MR-1210

- Cleaned annual demand = 0; no demand distribution or statistical P2 can be estimated.
- Existing ERP current_min = 1 and pack size = 1; the app retains a one-unit contingency floor and flags manual review.
- Reorder point s = 1; Q contingency = 1; S = 2. Expected P2 is left blank rather than falsely reported.
- The item must be manually reviewed before purchase; its zero-demand history makes a statistical recommendation inappropriate.

## Case 4 — Seasonal item with all-units discount and open-PO cover: SP-1014

- Supplier lead-time mean = 35 days; the M4 plan for Dec-2026 schedules a forecast lot of 41 units and release date 27-Oct-2026.
- The open-PO register already contains 87 units due in Dec-2026, so the M5 seasonal release view shows the planned lot as covered and recommends no duplicate order for that month.
- The SKU has all-units discount tiers at 1 / 50 / 100 units with prices EGP 5,600 / 5,380 / 5,210. If a new order is needed at 100 units, the applicable tier price is EGP 5,210/unit.
- The release date is overdue relative to the 22-Nov-2026 snapshot, so the buyer must refresh inventory and PO data before acting.

## Cross-table reconciliation

- Open_POs order quantity total = 30,071 units.
- Inventory_Status.on_order_units total = 30,071 units.
- Per-SKU difference = zero for all 116 SKUs.

## Limitations

These are selected arithmetic checks, not proof of all possible input combinations. The instructor hidden dataset has not been supplied. The 52-week back-test remains diagnostic because historical opening stock and dated open-PO pipeline are not reconstructed at the replay start.
