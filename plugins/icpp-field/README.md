# Construction Site Management: RFIs, Quality and Safety

Construction site management: RFIs, submittals, daily logs, inspections, defects and safety reviews. Every workflow confirms the governing standards first ([STANDARDS.md](STANDARDS.md)) and covers every CSI MasterFormat division ([TRADES.md](TRADES.md)).

> Which site actions are late or missing closure evidence?

For one-word requests, Excel reports and marked drawings, open the full ICPP Studio checkout. This individual plugin provides guided instructions and one register check.

For a local example, open [field-queue](skills/field-queue/SKILL.md). The script uses Python’s standard library. The remaining skills guide an agent through an evidence review. Use approved or fictional inputs and have the responsible professional verify the result.

| Skill | Use it to |
|---|---|
| [daily-log](skills/daily-log/SKILL.md) | Turn shift notes and photo references into a factual construction diary. |
| [rfi-draft](skills/rfi-draft/SKILL.md) | Draft a request for information when project documents conflict or lack an installation detail. |
| [inspection-plan](skills/inspection-plan/SKILL.md) | Build an inspection and test plan from agreed work steps and project specifications. |
| [submittal-extract](skills/submittal-extract/SKILL.md) | Find submission requirements in a specification or purchase package. |
| [submittal-review](skills/submittal-review/SKILL.md) | Review a product or shop drawing submission against the specified requirements. |
| [task-risk-review](skills/task-risk-review/SKILL.md) | Prepare a job hazard discussion for a competent supervisor and work crew. |
| [crew-brief](skills/crew-brief/SKILL.md) | Prepare a toolbox discussion following a reported observation or near miss. |
| [method-review](skills/method-review/SKILL.md) | Review a contractor’s method statement for missing prerequisites and interfaces. |
| [safety-observations](skills/safety-observations/SKILL.md) | Organise inspection observations into safety actions and verification follow-up. |
| [quality-portfolio](skills/quality-portfolio/SKILL.md) | Assess quality records for lot traceability, testing gaps and recurring issues. |
| [mobilisation-review](skills/mobilisation-review/SKILL.md) | Review construction mobilisation evidence before a work front is opened. |
| [field-queue](skills/field-queue/SKILL.md) | Triage overdue RFIs, inspections, nonconformances and submittals for a site meeting. |
| [defect-cause](skills/defect-cause/SKILL.md) | Investigate nonconformance and evaluate corrective action evidence. |
| [submittal-dates](skills/submittal-dates/SKILL.md) | Build a submission calendar from required-on-site dates and review allowances. |
| [rfi-answer-check](skills/rfi-answer-check/SKILL.md) | Review an RFI response before closing the query or briefing the crew. |
| [resubmission-check](skills/resubmission-check/SKILL.md) | Compare a revised submittal with earlier comments and delivered material. |
| [setting-out-review](skills/setting-out-review/SKILL.md) | Check setting-out records for consistency before requesting survey release. |

[See the field review example](https://github.com/WBARE36/Construction-Project-management-Plugin-Forum/blob/main/docs/construction-rfi-review.html)

## Work with Wahid Billah

This general-purpose plugin can be tailored to your team. To discuss a custom plugin, paid pilot or workshop for RFI triage and closure evidence, [email Wahid](mailto:wahidbillah.edu@gmail.com?subject=ICPP%20%7C%20Custom%20Field%20plugin) or [discuss a public idea on GitHub](https://github.com/WBARE36/Construction-Project-management-Plugin-Forum/issues/new?template=collaboration.yml). Use a fictional example.

[Collaboration options](https://github.com/WBARE36/Construction-Project-management-Plugin-Forum/blob/main/COLLABORATE.md) · [LinkedIn](https://sa.linkedin.com/in/wahid-billah-asif-76456b241) · [Google Scholar](https://scholar.google.com/citations?user=4LD5hnUAAAAJ&hl=en) · [License](LICENSE) · [Notice](NOTICE.md)

## Consistent Excel format

Use the [reporting rules](OUTPUT.md). Each finding includes a confidence score and reason, its source and any assumptions. The register check can write a workbook directly.

```sh
python skills/field-queue/scripts/check.py skills/field-queue/examples/field.csv --as-of 2026-06-15 --xlsx ICPP-Review.xlsx
```
