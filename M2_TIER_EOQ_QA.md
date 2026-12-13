# M2 quantity-discount candidate QA — latest revision

## Change
The candidate set now evaluates an EOQ quantity under every available all-units price tier, in addition to the base-price EOQ and each price-break quantity. This matters because a lower unit price changes the annual holding-cost rate and therefore changes EOQ.

All candidate quantities are rounded to pack size, raised to the MOQ if needed, and then repriced using the applicable all-units tier. Shelf-life feasibility is checked after quantity rounding.

## Supplied dataset cross-check
- SKUs with a changed selected quantity after the enhancement: 1
- Aggregate annual relevant cost before: EGP 94,720,285.78
- Aggregate annual relevant cost after: EGP 94,720,260.94
- SKUs with MOQ/pack exceeding estimated shelf-life consumption: 0

The improvement is small in this dataset, but the candidate evaluation is more complete and avoids relying only on the base-price EOQ when discounts are available.

## Limitations
The model uses the supplied discount tiers as all-units prices. The buyer must confirm that supplier commercial terms truly apply the selected price to all units in the order. The model also uses expected consumption over shelf life as a feasibility screen; it is not a detailed expiry-by-lot simulation.
