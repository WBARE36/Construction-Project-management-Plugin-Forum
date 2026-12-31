# Repository guide

A project team can run the six local checks without an agent. An agent user can install a single plugin with its own instructions and examples. Both paths use the same underlying review scripts.

| Area | Start here | Responsibility |
| --- | --- | --- |
| Command line | [icpp.py](../icpp.py) | Dispatch selected checks and render JSON, HTML, Markdown or plain text |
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

The Field plugin reads [field.csv](../examples/cedar-quay/field.csv) at the requested cut-off. Its [check](../plugins/icpp-field/skills/field-queue/scripts/check.py) flags overdue queries, actions due today and closed records without an evidence reference. The CLI renders those rows with the original identifiers and owners. The [sample report](../examples/report.md) captures the expected output. A qualified person still verifies the underlying records.

## Source of truth

Edit a skill in its own directory. Keep the [catalogue](workflows.csv), [human directory](skills.md), [record associations](../templates/records.csv) and relevant plugin README in sync. Each plugin must work after extraction without imports from a sibling folder.

The website mirrors the current demo, diagram, cover and versioned plugin ZIPs. Use the [release checklist](releases.md) after changing source. Never store private inputs under docs. The site publishes that entire tree.

## Studio

The combined plugin is assembled by [studio_bundle.py](../tools/studio_bundle.py). Its skills and register scripts come from the same six directories. The root launcher handles selected files. [Intake](../studio/intake.py) maps complete CSV or Excel layouts and keeps the source location. [Project review](../studio/project.py) records facts, issues and direct relationships within a single run. [Retrieval](../studio/retrieve.py) ranks matching evidence without sending it to a service.

The workbook writer populates a packaged Excel template. The PDF writer places boxes on a rendered review copy. The original documents stay unchanged. [Verification](../verify.py) checks source keys, outputs and file hashes before delivery. [Studio guidance](studio.md) covers limitations, supported inputs and guided work.

## Common outputs

The [report contract](../OUTPUT.md) and the shared Python module in studio/standard.py define the evidence ratings. All six register runners can write the same Excel format with the --xlsx option. After a change to the template, scoring rules or reference data, run python tools/sync_reporting.py before refreshing the site and building Studio. The test suite extracts all six archives and compares the shared report files.
