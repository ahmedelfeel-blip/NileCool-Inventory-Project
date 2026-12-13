# (R,s,S) calibration study — 8 common-random-number replications

## Purpose
The weekly (R,s,S) policy was tested against the project's operating constraints:
- A-class P2 target: 98%
- B-class P2 target: 96%
- C-class P2 target: 93%
- Regular-item cycle-stock budget: EGP 7,050,000
- Annual PO-line capacity: 500

This is a calibration study, not a production recommendation. Eight seeded replications were run for each tested combination. Both policies in each replication share identical SKU/week lead-time draws, weekly demand, and opening stock at `current_min`.

## Search design
- Safety-stock multiplier: 1.00, 1.25, 1.50, 1.75, 2.00, 2.25, 2.50, and extended checks up to 4.00.
- Q multiplier: 1.00–2.00 in the broad grid, with finer values from 1.18 to 1.30 near the PO-capacity/cycle-stock frontier.
- All Q values are rounded to supplier pack size and MOQ.
- The cycle-stock budget is evaluated as sum(Q × effective unit price / 2), separate from simulated average on-hand inventory value.
- Actual PO lines are counted from weekly order events in the simulation.

## Best tested candidate satisfying the two cost/capacity constraints
The best fill-rate candidate found within both the EGP 7.05m cycle-stock budget and 500 PO-line limit was:
- Safety-stock multiplier: 4.00
- Q multiplier: 1.25
- Cycle-stock value: EGP 6,989,634
- Average PO lines across replications: 488.0
- Average simulated on-hand inventory value: EGP 10,737,576
- Overall fill rate: 99.07%
- A / B / C fill rates: 99.67% / 95.73% / 96.85%

## Conclusion
No tested candidate satisfied all three class service targets simultaneously while also satisfying both the cycle-stock budget and the 500-line capacity. The best feasible candidate was close, but B-class fill rate remained below the 96% target. Therefore the prototype must not claim that the current policy meets all management targets.

The result indicates a genuine trade-off among service, lot size, stock investment, and purchasing workload. The next step is a more granular SKU-level constrained optimization, with special attention to B-class suppliers and pack-size/lead-time variability, followed by a larger replication count and a hidden-data test. Do not automatically apply the tested multipliers as a blanket setting: they are a sensitivity search, not an approved policy.
