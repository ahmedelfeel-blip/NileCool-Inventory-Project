# B-Class-Specific Calibration (8 Replications)

## Purpose
The prior uniform calibration left B-class fill rate slightly below its 96% target. This follow-up varies the order-quantity multiplier by ABC class while testing B-specific safety stock, using the same eight common-random-number lead-time replications.

## Best tested feasible candidate
- Safety-stock multipliers: A = 3.0, B = 8.0, C = 3.0.
- Practical order-quantity multipliers: A/C = 1.13, B = 1.60.
- Estimated fill rate: overall 98.97%; A 99.52%; B 96.19%; C 96.62%.
- Cycle-stock investment estimate: EGP 6,997,523, below the EGP 7,050,000 budget by EGP 52,477.
- Average PO lines: 499.5/year across the eight replications, just below the 500-line capacity.
- Average simulated on-hand inventory value: EGP 10,120,304.

## Near alternative
A/C Q multiplier = 1.14 and B Q multiplier = 1.60 produced A 99.56%, B 96.19%, C 96.50%, 497.5 average PO lines and EGP 7,035,268 cycle stock. This provides more PO-line headroom but only EGP 14,732 of cycle-stock budget headroom.

## Interpretation and limitations
This is a feasible candidate within the tested grid, unlike the earlier uniform calibration. It is not yet a proven optimum or a production-approved policy. The B-specific safety-stock multiplier is large (8x), and both the cycle-stock budget and PO-line capacity are close to their limits. Results are averages over eight simulated replications using common random numbers; they are not a formal confidence interval or a guarantee of future realized service. The back-test still uses the documented opening-inventory proxy and does not reconstruct historical open purchase orders. The app should expose the class-specific multipliers as configurable parameters and the team should rerun validation on the hidden same-schema dataset before claiming robust performance.

## Recommendation
Keep this candidate as a calibration scenario, not an automatic live-policy replacement. Present the near alternative as a trade-off: slightly more PO-line capacity at the cost of materially less budget headroom. Recheck with additional replications and the hidden dataset before final submission.
