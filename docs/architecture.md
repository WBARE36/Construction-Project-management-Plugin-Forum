# Repository guide

A project team can run the six local checks without an agent. An agent user can install a single plugin with its own instructions and examples. Both paths use the same underlying review scripts.

| Area | Start here | Responsibility |
| --- | --- | --- |
| Command line | [pourframe.py](../pourframe.py) | Dispatch selected checks and render JSON, HTML, Markdown or plain text |
| Plugin source | [plugins](../plugins/) | One self-contained folder per professional discipline |
| Discovery | [Codex catalogue](../.agents/plugins/marketplace.json) and [Claude Code catalogue](../.claude-plugin/marketplace.json) | Point each host to the six plugin folders |
| Field library | [templates](../templates/) | Working registers and a competency assessment |
| Sample project | [Cedar Quay Clinic](../examples/) | Fictional source rows, a walkthrough and expected results |
| Documentation | [docs](./) | Installation, inputs, evaluation prompts, skills and reference metadata |
| Website | [index.html](index.html) and [site assets](site/) | GitHub Pages site and static demonstration |
| Packaging | [tools](../tools/) | Plugin archives, checksums, schedule chart and consistency checks |
| Verification | [tests](../tests/) and [CI](../.github/workflows/checks.yml) | Reject unsupported data and detect stale distributions |
| Public project | [Governance](../GOVERNANCE.md) and [collaboration](../COLLABORATE.md) | Review decisions, commercial boundaries and contact routes |

## Follow a field record

The Field plugin reads [field.csv](../examples/cedar-quay/field.csv) at the requested cut-off. Its [check](../plugins/pourframe-field/skills/field-queue/scripts/check.py) flags overdue queries, actions due today and closed records without an evidence reference. The CLI renders those rows with the original identifiers and owners. The [sample report](../examples/report.md) captures the expected output. A qualified person still verifies the underlying records.

## Source of truth

Edit a skill in its own directory. Keep the [catalogue](workflows.csv), [human directory](skills.md), [record associations](../templates/records.csv) and relevant plugin README in sync. Each plugin must work after extraction without imports from a sibling folder.

The website mirrors the current demo, diagram, cover and versioned plugin ZIPs. Use the [release checklist](releases.md) after changing source. Never store private inputs under docs. The site publishes that entire tree.
