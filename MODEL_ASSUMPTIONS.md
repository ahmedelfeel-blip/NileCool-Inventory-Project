# Model assumptions and verification notes

1. Demand history spans 104 distinct weeks (2024-11-24 through 2026-11-15); annual usage is calculated as cleaned 104-week demand divided by 2.
2. Missing demand values are imputed as zero issues for the demand estimate, and the count is reported. This is an explicit assumption, not proof that demand was zero.
3. Negative issue records are clipped to zero for demand estimation and logged; source records remain unchanged in the input files.
4. Duplicate SKU-week records are aggregated by SKU and week; duplicates are not automatically deleted because they may represent split transactions.
5. ABC is based on annual EGP usage, with user-editable cumulative cutoffs. Critical items receive the critical P2 override.
6. Periodic review protection interval is supplier mean lead time plus review period. Lead-time variability is included in the approximate variance formula.
7. Slow movers below one unit/week use a Poisson quantile for lead-time demand.
8. EOQ and discount evaluation are approximations that require hand-checking. Price-break schedules are treated as all-units discounts.
9. Shelf-life cap, MOQ and pack-size feasibility can conflict; any infeasible cap requires explicit review rather than silent operational acceptance.
10. Seasonal lot-sizing cost and receipt/release timing need a separate verified test before final submission.
11. A full stochastic 52-week back-test is not yet implemented in this prototype.
