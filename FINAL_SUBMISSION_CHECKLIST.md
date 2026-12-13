# Final submission checklist — NileCool IDSS

## Prepared in this package
- [x] Streamlit source application and Windows launcher.
- [x] Requirements file and README with launch instructions.
- [x] Supplied data workbook and eight CSV source tables.
- [x] M1–M5 modules and validation tab.
- [x] Technical report draft (4 pages before appendices; within 12-page limit).
- [x] Management memo draft (2 pages; addressed to Eng. Hany Mansour).
- [x] User guide (2 pages; within 3-page limit).
- [x] Milestone 1 design review PDF (5 pages).
- [x] Per-SKU policy output CSV and representative hand-check cases.
- [x] AI-use declaration and team contribution table placeholder in the technical report.
- [x] QA records, synthetic ZIP upload-path test and Windows user smoke-test record.

## Must be completed by the team before final submission
- [ ] Replace team contribution placeholders with the actual team members and verified contributions.
- [ ] Ensure each team member understands the code and models they will be asked about.
- [ ] Relaunch the latest date-safety patch in the Windows browser and verify M5 warning, missed seasonal releases, future-release preview and disabled export with the stale supplied snapshot.
- [ ] Run the actual instructor hidden dataset when it is supplied; do not substitute the synthetic test fixture.
- [ ] Refresh Inventory_Status and Open_POs from a current snapshot before enabling/exporting actionable Sunday orders. With the supplied 22-Nov-2026 snapshot, M5 is historical-preview-only and Excel purchase-order export is disabled.
- [ ] Review overdue seasonal releases and all manual-review flags with the buyer.
- [ ] Decide whether to use the unapproved class-specific calibration candidate or present the baseline trade-off transparently.
- [ ] Complete the 5-minute screen-recorded demo video.
- [ ] Create/push the team's Git repository with genuine member commits and tag v1.0; do not fabricate commit history.
- [ ] Submit the required peer-evaluation form.

## Current known constraints
- Baseline practical plan: cycle stock EGP 5,357,093 (within EGP 7.05m), estimated PO lines 658.6/year (above 500).
- Tested class-specific candidate: estimated A/B/C fill 99.52% / 96.19% / 96.62%, cycle stock EGP 6,997,523, and 499.5 PO lines/year across eight replications. It is a narrow simulation candidate, not the default live policy.
- Historical replay is diagnostic, not a fully reconstructed ERP back-test; historical starting stock and open-PO pipeline are not available at the replay start.
- The supplied inventory snapshot is dated 22-Nov-2026. The app warns when the snapshot is stale.
