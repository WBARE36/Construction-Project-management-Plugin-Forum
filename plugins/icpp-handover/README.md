# Construction Handover and Closeout

Construction handover and closeout: commissioning, punch lists, warranties, O&M records and final account. Every workflow confirms the governing standards first ([STANDARDS.md](STANDARDS.md)) and covers every CSI MasterFormat division ([TRADES.md](TRADES.md)).

> Show the handover evidence still missing for each system.

For one-word requests, Excel reports and marked drawings, open the full ICPP Studio checkout. This individual plugin provides guided instructions and one register check.

For a local example, open [handover-gaps](skills/handover-gaps/SKILL.md). The script uses Python’s standard library. The remaining skills guide an agent through an evidence review. Use approved or fictional inputs and have the responsible professional verify the result.

| Skill | Use it to |
|---|---|
| [punch-review](skills/punch-review/SKILL.md) | Convert a walkdown or labelled photo set into a reviewable punch list. |
| [handover-gaps](skills/handover-gaps/SKILL.md) | Identify missing handover evidence and incomplete operations and maintenance packages by system. |
| [warranty-triage](skills/warranty-triage/SKILL.md) | Prepare a response to a defect or warranty report after transfer. |
| [lessons-review](skills/lessons-review/SKILL.md) | Run a project retrospective and check whether promised benefits were measured. |
| [release-audit](skills/release-audit/SKILL.md) | Audit a final document transmittal or archive before controlled release. |
| [commissioning-review](skills/commissioning-review/SKILL.md) | Review commissioning readiness and trace test results to owner requirements. |
| [operations-transfer](skills/operations-transfer/SKILL.md) | Prepare an operational readiness review with facilities staff. |
| [final-account](skills/final-account/SKILL.md) | Reconcile final account and release obligations before closing a contract. |

## Work with Wahid Billah

This general-purpose plugin can be tailored to your team. To discuss a custom plugin, paid pilot or workshop for commissioning records and handover gaps, [email Wahid](mailto:wahidbillah.edu@gmail.com?subject=ICPP%20%7C%20Custom%20Handover%20plugin) or [discuss a public idea on GitHub](https://github.com/WBARE36/Construction-Project-management-Plugin-Forum/issues/new?template=collaboration.yml). Use a fictional example.

[Collaboration options](https://github.com/WBARE36/Construction-Project-management-Plugin-Forum/blob/main/COLLABORATE.md) · [LinkedIn](https://sa.linkedin.com/in/wahid-billah-asif-76456b241) · [Google Scholar](https://scholar.google.com/citations?user=4LD5hnUAAAAJ&hl=en) · [License](LICENSE) · [Notice](NOTICE.md)

## Consistent Excel format

Use the [reporting rules](OUTPUT.md). Each finding includes a confidence score and reason, its source and any assumptions. The register check can write a workbook directly.

```sh
python skills/handover-gaps/scripts/check.py skills/handover-gaps/examples/handover.csv --as-of 2026-06-15 --xlsx ICPP-Review.xlsx
```
