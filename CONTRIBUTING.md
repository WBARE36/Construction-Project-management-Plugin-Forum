# Contributing

Start with a construction decision and an example that someone else can check. A clear issue with a small synthetic dataset is a useful contribution.

## Local checks

Use Python 3.10 or newer. No runtime packages are needed.

```sh
python tools/site.py --refresh
python tools/site.py
python -B -m unittest discover -s tests -v
python pourframe.py demo
python tools/package.py
```

The refresh step replaces generated files in docs, including the plugin ZIPs. Inspect the diff before staging. Packaging creates a new `dist` directory. To build again, supply a different new destination such as `python tools/package.py build/recheck`.

## Changes

- Keep a change focused on one review question. Include a normal case, a missing-input case and the expected result. Use the [evaluation prompts](docs/evaluation.md) for agent work.
- A skill lives at `plugins/pourframe-<area>/skills/<name>/SKILL.md`. Match the directory and frontmatter names. Include a narrow trigger, evidence sources, ordered steps, output and a stop condition. Keep references inside the skill.
- Update [the workflow table](docs/workflows.csv), [directory](docs/skills.md), plugin README, [router](plugins/pourframe-lead/skills/route-work/references/workflows.md) and [record mapping](templates/records.csv) together. The historical [crosswalk](docs/crosswalk.csv) covers the original 76 entries only.
- The six identical `runner.py` adapters keep each distribution self-contained. Apply shared input changes to all six. Never import code outside a plugin from a bundled check.
- Keep original documents, model files, real employee names, confidential clauses and client data out of the repository. Use a public reference and summarise the point in your own words.
- Update the changelog. If adding a skill, update count assertions and visible inventory counts. Keep the three manifest versions aligned.

## Review and release

Maintainers review evidence quality, compatibility and tests. Changes to a commercial formula, field assurance rule or contract workflow should include a review by a practitioner familiar with the use case. Document disagreements and any project-specific assumptions.

Version releases with semantic versioning. Build from a clean checkout, test the ZIPs, check both host manifests and attach the six archives and their checksum list to the matching release. State which host versions were actually used.

By contributing you agree that original contributions are available under the repository's MIT license.
