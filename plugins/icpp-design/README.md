# Construction Drawing, Spec and BIM Review

Construction design review: drawing revisions, specifications, BIM models, services clashes, code sources and buildability checks. Every workflow confirms the governing standards first ([STANDARDS.md](STANDARDS.md)) and covers every CSI MasterFormat division ([TRADES.md](TRADES.md)).

> Compare the site drawing list with the authorised issue for each sheet.

For one-word requests, Excel reports and marked drawings, open the full ICPP Studio checkout. This individual plugin provides guided instructions and one register check.

For a local example, open [revision-check](skills/revision-check/SKILL.md). The script uses Python’s standard library. The remaining skills guide an agent through an evidence review. Use approved or fictional inputs and have the responsible professional verify the result.

| Skill | Use it to |
|---|---|
| [buildability-review](skills/buildability-review/SKILL.md) | Review a design package for construction access, sequence and interface risks. |
| [spec-outline](skills/spec-outline/SKILL.md) | Draft a specification outline from approved owner requirements and design evidence. |
| [access-review](skills/access-review/SKILL.md) | Prepare accessibility and code review questions for a design team. |
| [design-workshop](skills/design-workshop/SKILL.md) | Plan a multidisciplinary design review focused on unresolved decisions. |
| [exterior-view](skills/exterior-view/SKILL.md) | Prepare or render a realistic exterior view based on approved geometry and materials. |
| [interior-options](skills/interior-options/SKILL.md) | Explore interior design alternatives while keeping the approved room constraints fixed. |
| [visual-review](skills/visual-review/SKILL.md) | Review architectural visualisations before client presentation. |
| [structural-query](skills/structural-query/SKILL.md) | Prepare a structural coordination query about apparent load path discontinuities. |
| [services-clash](skills/services-clash/SKILL.md) | Triage mechanical, electrical and plumbing conflicts by system and location. |
| [revision-check](skills/revision-check/SKILL.md) | Compare drawings held on site with the authorised issue register. |
| [model-inventory](skills/model-inventory/SKILL.md) | Extract or plan an auditable IFC asset inventory using supplied model data. |
| [sheet-index](skills/sheet-index/SKILL.md) | Index or split a multi-sheet drawing PDF with revision traceability. |
| [spec-index](skills/spec-index/SKILL.md) | Index a project manual and separate sections while retaining source pages. |
| [schedule-extract](skills/schedule-extract/SKILL.md) | Extract door, room, finish or equipment schedules from drawing sheets. |
| [code-sources](skills/code-sources/SKILL.md) | Identify authoritative code sources and local amendments for a specific project question. |
| [package-review](skills/package-review/SKILL.md) | Perform a project engineer’s completeness review before a construction package is issued. |
| [tag-reconcile](skills/tag-reconcile/SKILL.md) | Reconcile tags between plans, schedules and quantity takeoffs. |
| [site-evidence](skills/site-evidence/SKILL.md) | Audit site investigation evidence before committing to design assumptions. |

## Work with Wahid Billah

This general-purpose plugin can be tailored to your team. To discuss a custom plugin, paid pilot or workshop for drawing control and design coordination, [email Wahid](mailto:wahidbillah.edu@gmail.com?subject=ICPP%20%7C%20Custom%20Design%20plugin) or [discuss a public idea on GitHub](https://github.com/WBARE36/Construction-Project-management-Plugin-Forum/issues/new?template=collaboration.yml). Use a fictional example.

[Collaboration options](https://github.com/WBARE36/Construction-Project-management-Plugin-Forum/blob/main/COLLABORATE.md) · [LinkedIn](https://sa.linkedin.com/in/wahid-billah-asif-76456b241) · [Google Scholar](https://scholar.google.com/citations?user=4LD5hnUAAAAJ&hl=en) · [License](LICENSE) · [Notice](NOTICE.md)

## Consistent Excel format

Use the [reporting rules](OUTPUT.md). Each finding includes a confidence score and reason, its source and any assumptions. The register check can write a workbook directly.

```sh
python skills/revision-check/scripts/check.py skills/revision-check/examples/drawings.csv --as-of 2026-06-15 --xlsx ICPP-Review.xlsx
```
