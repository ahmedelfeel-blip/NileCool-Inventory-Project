# M3 — Safety stock and service-level validation

## Model reviewed
- Weekly periodic-review (R,s,S) policy; R = 1 week by default.
- Protection interval = mean supplier lead time (weeks) + review interval.
- Protection-period demand mean = weekly mean × protection period.
- Approximate standard deviation combines weekly demand variation and supplier lead-time variation: `sigma = sqrt(protection_weeks × weekly_sd² + weekly_mean² × lead_time_sd_weeks²)`.
- For normal-demand items, the app maps unit fill-rate target P2 to a safety factor using the normal-loss function and replenishment quantity Q.
- For slow movers (mean below one unit/week), a Poisson expected-shortage condition is used.
- Trigger s = expected protection-period demand + safety stock; order-up-to S = s + practical Q.

## Current portfolio output
- Demand history: 104 distinct weeks.
- Regular items: 104.
- Modelled safety-stock value: EGP 1,078,540.
- Analytical expected P2: A 98.02%, B 96.98%, C 97.73% (annual-demand weighted; critical zero-demand SKU excluded).

## Sensitivity
The app includes a sensitivity check for a uniform P2 target of 98% under mean supplier lead-time scenarios of -20%, base, and +20%. This is a planning diagnostic, not a simulated service-level result.

## Limitations
1. Supplier lead-time distribution is represented through mean and standard deviation; empirical receipt-history distributions are not available.
2. The sigma formula is an approximation; demand/lead-time dependence and intermittent demand may require empirical simulation.
3. Analytical P2 is not achieved fill rate. The 52-week replay remains diagnostic because initial inventory and open-PO pipeline are not historically aligned.
4. A Windows smoke test confirmed launch, all seven tabs, and successful upload of the supplied workbook. The instructor's hidden dataset has not yet been supplied.
5. Final operational adoption requires repeated back-test replications and buyer validation of the 500-line and EGP 7.05m constraints.
