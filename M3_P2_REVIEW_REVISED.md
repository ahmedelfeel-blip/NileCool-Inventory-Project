# M3 mathematical review — weekly periodic-review (R,s,S)

## Requirement basis
The project brief states that purchasing reviews inventory every Sunday (R = 1 week), requires lead-time variability in the L + R protection interval, class-based P2 targets, a control-system choice, safety stock and reorder points, and a suitable non-normal treatment for slow movers.

## Policy implemented in the current app
The application uses a weekly periodic-review **(R,s,S)** policy:
- Review interval: R = 1 week by default.
- Inventory position: on-hand + open-PO quantity - backorders.
- If inventory position is below trigger s, order up to S = s + Q, where Q is the practical M2 lot after discount, MOQ and pack-size evaluation.
- Protection interval: L + R.

For the normal-loss approximation, the unit fill-rate relationship is:

`P2 = 1 - E[shortage over L+R] / Q`

`E[shortage] = sigma_(L+R) × [phi(k) - k(1-Phi(k))]`

Therefore:

`L(k) = (1-P2) × Q / sigma_(L+R)`

The trigger is `s = ceil(mean demand over L+R + safety stock)` and the order-up-to level is `S = s + Q`.

## Slow movers
For mean weekly demand below 1 unit, protection-period demand is approximated by a Poisson distribution with `lambda = mean weekly demand × (L+R)`. The smallest integer trigger s is selected so that:

`E[(D_(L+R)-s)+] <= (1-P2) × Q`

This is an expected-shortage fill-rate condition, not a cycle-service quantile.

## Critical zero-demand item
The supplied data contain one critical regular SKU with zero cleaned demand history. A statistical distribution cannot be estimated from zero observations. The app retains the existing ERP current_min/pack contingency floor and flags the item for manual review; no statistical P2 is claimed for this item.

## Current app outputs on the supplied workbook
- 104 regular SKUs, including 11 slow movers.
- Modelled regular-item safety-stock value: **EGP 1,078,540**.
- Class-level analytical expected P2 (annual-demand weighted): A **98.02%**, B **96.98%**, C **97.73%**.
- Safety-stock value by class: A EGP 889,270; B EGP 122,770; C EGP 66,500.

These are analytical estimates implied by integer reorder points, not realized service performance. The critical zero-demand SKU is excluded from statistical P2 estimation.

## Limitations
- The normal-loss model assumes an approximately normal protection-period demand distribution; the sigma formula is an approximation.
- The Poisson fallback is a discrete approximation for slow movers, not a full empirical lead-time-demand model.
- The 52-week simulation is diagnostic because the current inventory snapshot is not aligned to the replay start and historical open-PO pipelines are not reconstructed.
- A class-specific calibration candidate was identified in eight replications, but it is not automatically applied to live Sunday recommendations. More replications and hidden-dataset testing are required.
