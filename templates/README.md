# Project templates

Start with the work you need to manage. Copy the files you plan to use into a private project folder. Add owners, permissions and contractual due dates before issuing them.

| Need | Files |
| --- | --- |
| Set up project controls | [156 project records](records.csv) · [36 competency assessments](competencies.csv) |
| Track decisions | [Decisions](logs/decisions.csv) · [Actions](logs/actions.csv) · [Risks](logs/risk.csv) · [Obligations](logs/obligations.csv) |
| Prepare the work | [Permits](logs/permits.csv) · [Drawings](logs/drawings.csv) · [Procurement](logs/procurement.csv) · [Lookahead](logs/lookahead.csv) |
| Run the site | [Daily reports](logs/daily_report.csv) · [RFIs](logs/rfi.csv) · [Submittals](logs/submittals.csv) · [Inspections](logs/inspections.csv) · [Nonconformance](logs/nonconformance.csv) |
| Manage cost and change | [Notices](logs/notices.csv) · [Changes](logs/changes.csv) · [Cost forecast](logs/cost_forecast.csv) · [Payment](logs/payment.csv) |
| Transfer the asset | [Tests](logs/test_results.csv) · [Outstanding work](logs/outstanding_work.csv) · [Assets](logs/assets.csv) · [Handover](logs/handover.csv) · [Defects](logs/defects.csv) |

The blank logs are working templates. To generate the six specific CSV headers expected by the Python checks, run `python pourframe.py init private/job`. See the [input contract](../docs/inputs.md) before mapping a working log.
