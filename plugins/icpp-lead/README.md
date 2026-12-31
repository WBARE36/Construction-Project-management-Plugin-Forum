# Construction Project Management

Construction project management: decision logs, owner briefs, project kickoff, bid screening, scope and team reviews. Every workflow confirms the governing standards first ([STANDARDS.md](STANDARDS.md)) and covers every CSI MasterFormat division ([TRADES.md](TRADES.md)).

> Which owner decisions are overdue, and which work fronts do they affect?

For one-word requests, Excel reports and marked drawings, open the full ICPP Studio checkout. This individual plugin provides guided instructions and one register check.

For a local example, open [decision-review](skills/decision-review/SKILL.md). The script uses Python’s standard library. The remaining skills guide an agent through an evidence review. Use approved or fictional inputs and have the responsible professional verify the result.

| Skill | Use it to |
|---|---|
| [route-work](skills/route-work/SKILL.md) | Find the right construction workflow when a request spans several trades or project stages. |
| [bid-screen](skills/bid-screen/SKILL.md) | Decide whether a tender is worth pursuing before committing estimating time. |
| [value-options](skills/value-options/SKILL.md) | Compare value engineering alternatives against an unchanged performance requirement. |
| [owner-brief](skills/owner-brief/SKILL.md) | Turn interviews into a measurable owner brief and traceable acceptance criteria. |
| [meeting-decisions](skills/meeting-decisions/SKILL.md) | Convert project meeting notes into decisions, unresolved actions and a review agenda. |
| [project-story](skills/project-story/SKILL.md) | Prepare a public construction case study from approved evidence. |
| [proposal-review](skills/proposal-review/SKILL.md) | Align a technical proposal with client questions and documented capability. |
| [decision-review](skills/decision-review/SKILL.md) | Prioritise overdue owner decisions and coordinate the people needed to resolve them. |
| [shift-handoff](skills/shift-handoff/SKILL.md) | Prepare a project or shift handoff that another person can resume. |
| [practice-improvement](skills/practice-improvement/SKILL.md) | Turn a recurring project lesson into a reusable team procedure and test. |
| [scope-boundary](skills/scope-boundary/SKILL.md) | Clarify scope, interfaces and exclusions before an offer or change. |
| [authority-check](skills/authority-check/SKILL.md) | Review whether a consequential instruction is ready for human sign-off. |
| [project-kickoff](skills/project-kickoff/SKILL.md) | Set up a construction project with clear management duties and reporting routines. |
| [team-assessment](skills/team-assessment/SKILL.md) | Plan your own skills development, or a team's training needs without rating named people. |
| [investment-gate](skills/investment-gate/SKILL.md) | Frame an investment decision before authorising a construction phase. |
| [neighbour-impact](skills/neighbour-impact/SKILL.md) | Manage community impacts, environmental commitments and project complaints. |

## Work with Wahid Billah

This general-purpose plugin can be tailored to your team. To discuss a custom plugin, paid pilot or workshop for decision registers and approval routes, [email Wahid](mailto:wahidbillah.edu@gmail.com?subject=ICPP%20%7C%20Custom%20Lead%20plugin) or [discuss a public idea on GitHub](https://github.com/WBARE36/Construction-Project-management-Plugin-Forum/issues/new?template=collaboration.yml). Use a fictional example.

[Collaboration options](https://github.com/WBARE36/Construction-Project-management-Plugin-Forum/blob/main/COLLABORATE.md) · [LinkedIn](https://sa.linkedin.com/in/wahid-billah-asif-76456b241) · [Google Scholar](https://scholar.google.com/citations?user=4LD5hnUAAAAJ&hl=en) · [License](LICENSE) · [Notice](NOTICE.md)

## Consistent Excel format

Use the [reporting rules](OUTPUT.md). Each finding includes a confidence score and reason, its source and any assumptions. The register check can write a workbook directly.

```sh
python skills/decision-review/scripts/check.py skills/decision-review/examples/decisions.csv --as-of 2026-06-15 --xlsx ICPP-Review.xlsx
```
