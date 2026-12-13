# 52-week common-random-number back-test — diagnostic

## Results (opening inventory = legacy current_min for both policies)

| Policy | Fill rate | Average on-hand inventory value (EGP) | PO lines |
|---|---:|---:|---:|
| Legacy MIN/MAX | 98.15% | 7,457,401 | 580 |
| New weekly (R,s,S) | 96.25% | 6,559,665 | 584 |

The new policy reduced average on-hand inventory value by EGP 897,736 (12.0%) but its simulated fill rate was lower by 1.89 percentage points. It generated 4 more PO lines than legacy and remains above the 500-line capacity target.

## Fill rate by ABC class

| Policy | Class | Fill rate | Average on-hand value (EGP) | PO lines |
|---|---|---:|---:|---:|
| Legacy MIN/MAX | A | 99.65% | 6,188,664 | 110 |\n| Legacy MIN/MAX | B | 87.76% | 818,095 | 165 |\n| Legacy MIN/MAX | C | 94.66% | 450,642 | 305 |\n| New weekly (R,s,S) | A | 96.49% | 4,258,812 | 240 |\n| New weekly (R,s,S) | B | 93.41% | 1,509,100 | 150 |\n| New weekly (R,s,S) | C | 96.88% | 791,753 | 194 |\n
## Sensitivity: identical opening stock for both policies

| Opening stock assumption | Policy | Fill rate | Average inventory value (EGP) | PO lines |
|---|---|---:|---:|---:|
| current_min | Legacy MIN/MAX | 98.15% | 7,457,401 | 580 |\n| current_min | New weekly (R,s,S) | 96.25% | 6,559,665 | 584 |\n| current_max | Legacy MIN/MAX | 98.48% | 8,130,439 | 498 |\n| current_max | New weekly (R,s,S) | 97.35% | 7,361,660 | 489 |\n
## Simulation method

- Replay window: the last 52 observed weeks of cleaned weekly demand.
- Population: 104 non-seasonal SKUs.
- Demand cleaning: missing observations treated as zero; negative issues clipped to zero; duplicate SKU-week rows aggregated.
- Opening stock: both policies start each SKU at the legacy `current_min` level. This is a common, transparent proxy because the supplied on-hand snapshot is dated at the end of the historical period, not the replay start. No opening pipeline is assumed because the supplied open-PO file is a current snapshot and cannot be reliably backdated.
- Lead time: one random draw per SKU and week from a normal distribution using the supplier mean and standard deviation, truncated at one day. The exact same SKU-week draw is shared by both policies (common random numbers). Receipts are bucketed to the next whole week using `ceil(lead_days/7)`, with a minimum one-week delay.
- Demand is aggregated by week. At the weekly review, each policy checks inventory position (on-hand + pipeline). Legacy orders from below MIN to MAX. The new policy is weekly (R,s,S): if inventory position is below trigger `s`, order up to `S=s+Q`, where Q is the M2 practical quantity. MOQ and pack size are applied to both.
- Unfilled demand is treated as lost sales (not backordered). Average inventory value is calculated from end-of-week on-hand units and excludes pipeline value.
- The simulation uses one fixed seed for reproducibility. This is one common-random-number path, not a multi-replication confidence interval.

## Interpretation and limits

This is a fair *diagnostic policy comparison* because both policies use the same opening stock, weekly demand, and SKU-week lead-time draws. It is not a fully reconstructed historical ERP back-test: historical opening stock and open POs at the replay start are unavailable, the weekly lead-time bucket is coarse, and no backorders are carried. The result does not support claiming the new policy already meets the target P2. In this run, service and purchasing capacity both need further calibration. The next improvement is multiple replications and a constrained policy search that balances class P2, the 500-line capacity, the EGP 7.05m cycle-stock budget, and shelf-life constraints.
