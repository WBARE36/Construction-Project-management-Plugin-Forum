![Intelligent Construction Project Plugins (ICPP) and a four-storey structural frame](assets/cover.png)

# Intelligent Construction Project Plugins (ICPP)

**Six general-purpose AI plugins for construction project management.** ICPP helps construction teams review RFIs, drawing revisions, costs, schedules and handover records. Use 84 agent skills with Codex or Claude Code, or run six Python checks offline.

**Need a custom plugin?** [Email Wahid Billah](mailto:wahidbillah.edu@gmail.com?subject=ICPP%20%7C%20Custom%20plugin) to discuss a version tailored to your team’s workflows, templates or reports.

[**Project website**](https://icpp.wahidbillah-edu.chatgpt.site/) · [Sample report](examples/report.md) · [Install](docs/install.md) · [Browse skills](docs/skills.md) · [Project templates](templates/README.md) · [Collaboration options](COLLABORATE.md)

Maintained by **[Wahid Billah](https://github.com/WBARE36)**, Civil Engineer. MIT licensed.

## Upcoming releases

I’ve developed a **quantity takeoff plugin** and a **full project scheduling framework**. Both are awaiting publication. I’ll share the download links here when they’re available.

The six plugins available today include a [quantity review skill](plugins/icpp-commercial/skills/quantity-review/SKILL.md) and a [critical path check](plugins/icpp-controls/skills/critical-path/SKILL.md). The two upcoming tools are separate releases.

## Try a project review

Clone this repository or [download the source ZIP](https://github.com/WBARE36/Construction-Project-management-Plugin-Forum/archive/refs/heads/main.zip) and open the extracted folder.

```sh
git clone https://github.com/WBARE36/Construction-Project-management-Plugin-Forum.git
cd Construction-Project-management-Plugin-Forum
```

From a local checkout, run the fictional Cedar Quay Clinic project with Python 3.10 or newer. The checks use the standard library and need no account or API key.

```sh
python icpp.py demo
```

| Question at the weekly meeting | Evidence from the sample |
| --- | --- |
| What needs a client decision? | **DEC-04** is three days overdue. |
| Is the site using the current drawing? | **M-204** shows C03 on site and C04 in the authorised register. |
| How does the forecast compare with budget? | The forecast is **SAR 15,000** above budget. An additional SAR 8,000 is pending. |
| Which task has room to move? | **A30** has three days of float in a nine-day schedule. |
| Which field records need follow-up? | **RFI-17** is late. **NCR-03** lacks a closure reference. |
| Is the handover evidence complete? | **3 of 5** listed requirements have acceptance references. |

![Nine-day schedule showing the critical activities and three days of float on signage](examples/sequence.svg)

Follow a worked example with the original records. [Review overdue RFIs](https://icpp.wahidbillah-edu.chatgpt.site/construction-rfi-review.html) · [Calculate critical path and float](https://icpp.wahidbillah-edu.chatgpt.site/critical-path-scheduling.html) · [Check a cost forecast](https://icpp.wahidbillah-edu.chatgpt.site/construction-cost-forecast.html)

[Trace the figures to the six input files](examples/README.md), or generate a self-contained report and open it in your browser.

```sh
python icpp.py demo --format html --out review.html
```

## Choose a plugin

Each plugin contains focused instructions for AI agents and one Python check that runs independently. Start with the discipline you work in.

| Plugin | Skills | Typical work | Local check |
| --- | ---: | --- | --- |
| [Lead](plugins/icpp-lead/) | 16 | Scope, governance, owner decisions | Decision ageing |
| [Design](plugins/icpp-design/) | 18 | BIM, specifications, drawing control | Revision comparison |
| [Commercial](plugins/icpp-commercial/) | 15 | Quantity surveying, tenders, payment and change | Cost forecast |
| [Controls](plugins/icpp-controls/) | 10 | Construction scheduling, progress and risk | Critical path and float |
| [Field](plugins/icpp-field/) | 17 | RFIs, submittals, site diaries and quality | Field action queue |
| [Handover](plugins/icpp-handover/) | 8 | Commissioning, asset records and warranty | Evidence gaps |

### Install the Field plugin

Add the public marketplace and install Field for your host. [See all installation options](docs/install.md).

**Codex**

```sh
codex plugin marketplace add WBARE36/Construction-Project-management-Plugin-Forum
codex plugin add icpp-field@icpp
```

**Claude Code**

```sh
claude plugin marketplace add WBARE36/Construction-Project-management-Plugin-Forum
claude plugin install icpp-field@icpp
```

In a fresh session, try this request.

> Use field-queue on examples/cedar-quay/field.csv as of 2026-06-15. Prepare a short site meeting note. Separate late answers from missing closure evidence and cite the record IDs.

The local checkout and all six plugins were tested with Codex CLI. The commands above use the GitHub source. Claude Code installation and independent field evaluation remain open. A host may require separate permissions or subscriptions.

## Work with your own data

```sh
python icpp.py init private/site-a
python icpp.py find "payment"
```

Use the [input guide](docs/inputs.md) to populate a register. This example checks costs only.

```sh
python icpp.py report private/site-a --only commercial --as-of 2026-06-15 --format json
```

Keep project data out of version control. Check the host’s data policy before sharing records with an agent. The responsible professional retains authority over safety, approvals, payment and notices.

## Explore the project

| Looking for | Start here |
| --- | --- |
| Practical exercises | [Six review prompts](docs/playbook.md) · [Evaluation cases](docs/evaluation.md) |
| Project setup | [156 records](templates/records.csv) · [36 competency tests](templates/competencies.csv) · [22 blank logs](templates/README.md) |
| Research and licensing | [223 references](docs/sources.csv) · [Workflow origins](docs/origins.md) · [Attribution](NOTICE.md) |
| Development | [Architecture](docs/architecture.md) · [Contributing](CONTRIBUTING.md) · [Roadmap](ROADMAP.md) · [Releases](CHANGELOG.md) |

## Work with Wahid Billah

I’m available for custom plugin development, paid pilots, reporting integrations, team workshops and research collaboration. Tell me which project decision is difficult today, what your team works from and what a useful result would look like. Start with a fictional example.

[**Discuss a collaboration**](COLLABORATE.md) · [Example pilot](docs/pilot.md) · [GitHub](https://github.com/WBARE36) · [Email](mailto:wahidbillah.edu@gmail.com?subject=ICPP%20%7C%20Collaboration) · [LinkedIn](https://sa.linkedin.com/in/wahid-billah-asif-76456b241) · [Google Scholar](https://scholar.google.com/citations?user=4LD5hnUAAAAJ&hl=en)

[MIT license](LICENSE) · [Governance](GOVERNANCE.md) · [Security](SECURITY.md) · [Code of conduct](CODE_OF_CONDUCT.md)
