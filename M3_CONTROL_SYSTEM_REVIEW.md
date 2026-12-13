# M3 control-system selection and revised periodic-review model

## Selected policy: weekly (R,s,S)
The case says buyers review inventory every Sunday. The appropriate listed policy is therefore periodic review, not continuous review. The application uses **(R,s,S)** with R = 1 week:
- At each weekly review, calculate inventory position IP = on-hand + on-order - backorders.
- If IP is below trigger level s, order enough to raise IP to order-up-to level S.
- Set S = s + Q, where Q is the practical M2 replenishment quantity after discount, MOQ and pack-size evaluation.
This combines weekly review with an economic replenishment lot and avoids ordering every week for every item as a pure (R,S) order-up-to policy would.

## P2 and protection interval
The protection interval is L + R. For the implemented (R,s,S) replenishment cycle, the normal-loss conversion uses:

`P2 = 1 - E[shortage over L+R] / Q`

`E[shortage] = sigma_(L+R) × [phi(k) - k(1-Phi(k))]`

Therefore:

`L(k) = (1-P2) × Q / sigma_(L+R)`

The trigger level is `s = ceil(mean demand over L+R + safety stock)` and the order-up-to level is `S = s + Q`.

## Slow movers
For mean weekly demand below 1 unit, protection-period demand is modelled as Poisson. The smallest integer trigger s is selected such that:

`E[(D_(L+R)-s)+] <= (1-P2) × Q`

This is an expected-shortage fill-rate condition, not a cycle-service quantile.

## Critical zero-demand item
MR-1210 is critical but has no cleaned demand in the history. A statistical distribution cannot be estimated. The application retains a one-unit contingency floor based on the existing ERP current_min and pack size and flags the item for manual review; no statistical P2 is claimed.

## Recalculated regular-item portfolio
- 104 regular SKUs, including 11 slow movers.
- Total modelled safety-stock value in the current app: **EGP 1,078,540**.
- Expected fill-rate estimates by class (analytical, before simulation):

| Class | SKUs | Safety-stock value (EGP) | Estimated weighted P2 |
|---|---:|---:|---:|
| A | 17 | 889,270 | 98.02% |
| B | 26 | 122,770 | 96.98% |
| C | 61 | 66,500 | 97.73% |

## Limitations
The analytical P2 is not the achieved fill rate from the 52-week simulation. The diagnostic replay reports a lower realized fill rate, so the service targets are not yet validated. The EOQ-based Q and service buffer require calibration against repeated simulation runs, the 500-line capacity, EGP 7.05m cycle-stock budget, and shelf-life constraints. The user completed a Windows GUI smoke test: the app launched, all seven tabs opened, and the supplied workbook uploaded successfully. The instructor hidden dataset has not yet been supplied.
