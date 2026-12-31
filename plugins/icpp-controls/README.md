# Construction Scheduling and Critical Path

Construction scheduling: critical path (CPM), float, lookahead, delay chronology, risk review and progress reports. Every workflow confirms the governing standards first ([STANDARDS.md](STANDARDS.md)) and covers every CSI MasterFormat division ([TRADES.md](TRADES.md)).

> Find zero-float tasks and the earliest remaining finish from these activities.

For one-word requests, Excel reports and marked drawings, open the full ICPP Studio checkout. This individual plugin provides guided instructions and one register check.

For a local example, open [critical-path](skills/critical-path/SKILL.md). The script uses Python’s standard library. The remaining skills guide an agent through an evidence review. Use approved or fictional inputs and have the responsible professional verify the result.

| Skill | Use it to |
|---|---|
| [sequence-options](skills/sequence-options/SKILL.md) | Compare viable construction sequences against a target date. |
| [production-test](skills/production-test/SKILL.md) | Stress-test a productivity assumption and required crew plan. |
| [owner-programme](skills/owner-programme/SKILL.md) | Explain schedule movement to an owner using two programme versions. |
| [make-ready](skills/make-ready/SKILL.md) | Prepare a practical lookahead by testing near-term work readiness. |
| [delay-chronology](skills/delay-chronology/SKILL.md) | Develop a delay event chronology and test claimed programme impact. |
| [weekly-review](skills/weekly-review/SKILL.md) | Prepare a weekly construction report from field records and commitments. |
| [risk-review](skills/risk-review/SKILL.md) | Update a project risk and opportunity register using current evidence. |
| [critical-path](skills/critical-path/SKILL.md) | Compute a remaining-work critical path and float for a simple finish-to-start network. |
| [schedule-health](skills/schedule-health/SKILL.md) | Check a Primavera P6 schedule against the DCMA 14 points and score its quality with a review rubric. |
| [monthly-review](skills/monthly-review/SKILL.md) | Compile an owner’s monthly review across programme, costs, risk and assurance. |
| [report-export](skills/report-export/SKILL.md) | Prepare a controlled reporting pack in requested document or spreadsheet formats. |

[See the critical path example](https://github.com/WBARE36/Construction-Project-management-Plugins/blob/main/docs/critical-path-scheduling.html)

## Work with Wahid Billah

This general-purpose plugin can be tailored to your team. To discuss a custom plugin, paid pilot or workshop for programme updates and critical path reporting, [email Wahid](mailto:wahidbillah.edu@gmail.com?subject=ICPP%20%7C%20Custom%20Controls%20plugin) or [discuss a public idea on GitHub](https://github.com/WBARE36/Construction-Project-management-Plugins/issues/new?template=collaboration.yml). Use a fictional example.

[Collaboration options](https://github.com/WBARE36/Construction-Project-management-Plugins/blob/main/COLLABORATE.md) · [LinkedIn](https://sa.linkedin.com/in/wahid-billah-asif-76456b241) · [Google Scholar](https://scholar.google.com/citations?user=4LD5hnUAAAAJ&hl=en) · [License](LICENSE) · [Notice](NOTICE.md)

## Consistent Excel format

Use the [reporting rules](OUTPUT.md). Each finding includes a confidence score and reason, its source and any assumptions. The register check can write a workbook directly.

```sh
python skills/critical-path/scripts/check.py skills/critical-path/examples/activities.csv --as-of 2026-06-15 --xlsx ICPP-Review.xlsx
```
