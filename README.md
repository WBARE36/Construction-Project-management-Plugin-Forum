![ICPP. Intelligent Construction Project Plugins](assets/cover.png)

# Intelligent Construction Project Plugins

**ICPP helps construction teams decide what needs attention before the next site meeting.** Check an overdue RFI, compare drawing revisions or explain a cost overrun using the project records you already keep.

[**Try the sample report**](examples/report.md) · [**Get started**](START-HERE.md) · [Choose a plugin](#choose-a-plugin) · [All 84 workflows](docs/skills.md) · [Project website](https://icpp.wahidbillah-edu.chatgpt.site/)

[![Windows and Linux tests](https://github.com/WBARE36/Construction-Project-management-Plugin-Forum/actions/workflows/checks.yml/badge.svg?branch=main)](https://github.com/WBARE36/Construction-Project-management-Plugin-Forum/actions/workflows/checks.yml) · [MIT license](LICENSE) · Python 3.10+ · Codex and Claude Code

## Try a two-minute review

**Would you close NCR-03?** Open the [four field records](examples/cedar-quay/field.csv) from the fictional Cedar Quay Clinic. The firestop issue is marked closed, but its evidence cell is empty. Compare it with **ITP-02**, which has a reference. [See what the report flags](examples/report.md).

With the Field plugin installed, open a fresh chat, attach [field.csv](https://github.com/WBARE36/Construction-Project-management-Plugin-Forum/raw/refs/heads/main/examples/cedar-quay/field.csv) and try this prompt.

> Review these field records as of 15 June 2026. Which answers are late, and which closed items still need evidence? Give me the record, owner and next action for each.

Expect two different actions. Ask the MEP lead for a response to **RFI-17**. Ask the quality lead for the closure record for **NCR-03**.

## Choose a plugin

Each download includes its own Python reader, one automated register check and instructions for related tasks. If you already use Codex or Claude Code, follow the [installation guide](docs/install.md). The ZIPs are for local use or inspection.

| I want to… | Start with | Workflows | Download |
| --- | --- | ---: | --- |
| Chase RFIs, inspections and quality actions | [Field](plugins/icpp-field/) | 17 | [Field ZIP](https://github.com/WBARE36/Construction-Project-management-Plugin-Forum/raw/refs/heads/main/docs/downloads/icpp-field-0.2.1.zip) |
| Check the site drawing against the issue register | [Design](plugins/icpp-design/) | 18 | [Design ZIP](https://github.com/WBARE36/Construction-Project-management-Plugin-Forum/raw/refs/heads/main/docs/downloads/icpp-design-0.2.1.zip) |
| Reconcile forecast costs and pending changes | [Commercial](plugins/icpp-commercial/) | 15 | [Commercial ZIP](https://github.com/WBARE36/Construction-Project-management-Plugin-Forum/raw/refs/heads/main/docs/downloads/icpp-commercial-0.2.1.zip) |
| Identify critical activities and available float | [Controls](plugins/icpp-controls/) | 10 | [Controls ZIP](https://github.com/WBARE36/Construction-Project-management-Plugin-Forum/raw/refs/heads/main/docs/downloads/icpp-controls-0.2.1.zip) |
| Prepare overdue decisions for the client | [Lead](plugins/icpp-lead/) | 16 | [Lead ZIP](https://github.com/WBARE36/Construction-Project-management-Plugin-Forum/raw/refs/heads/main/docs/downloads/icpp-lead-0.2.1.zip) |
| Find missing handover records | [Handover](plugins/icpp-handover/) | 8 | [Handover ZIP](https://github.com/WBARE36/Construction-Project-management-Plugin-Forum/raw/refs/heads/main/docs/downloads/icpp-handover-0.2.1.zip) |

**Want a plugin for your team?** These are general-purpose tools. [Email Wahid Billah, Civil Engineer](mailto:wahidbillah.edu@gmail.com?subject=ICPP%20custom%20plugin) about a personalised plugin, reporting template or pilot. [Discuss a public idea on GitHub](https://github.com/WBARE36/Construction-Project-management-Plugin-Forum/issues/new?template=collaboration.yml) using a fictional example.

## Follow a decision back to the evidence

The [clinic report](examples/report.md) uses six input registers. Follow the [drawing discrepancy](examples/cedar-quay/drawings.csv), [SAR 15,000 forecast variance](examples/cedar-quay/costs.csv) or [nine-day schedule](examples/cedar-quay/activities.csv).

![Nine-day schedule with three days of float on the signage activity](examples/sequence.svg)

**Every workflow requires Python.** Six checks calculate results locally. The other 78 workflows guide a compatible AI host through a review. For guided work, ask for the source, a confidence score from 0 to 3, the reason, any assumption and the next action. The score describes evidence strength. [See file support, required libraries and limits](plugins/icpp-field/TOOLS.md).

Use redacted copies approved for your host. Keep confidential material out of GitHub issues. Have the responsible professional review safety, payment, design and release decisions.

<details>
<summary><strong>Run all six checks offline with Python</strong></summary>

[Download the full project](https://github.com/WBARE36/Construction-Project-management-Plugin-Forum/archive/refs/heads/main.zip). Extract it and open a terminal in the folder containing `icpp.py`. The demo uses Python 3.10 or later and needs no API key.

```sh
python icpp.py demo --format html --out review.html
```

Open `review.html` in a browser. To try your own records, read the [input guide](docs/inputs.md) first.

</details>

## Project resources

[22 blank logs](templates/README.md) · [156 project records](templates/records.csv) · [36 competency tests](templates/competencies.csv) · [223 references](docs/sources.csv) · [Practice prompts](docs/playbook.md) · [Download checksums](docs/downloads/SHA256SUMS)

## Upcoming releases

I’ve developed a **quantity takeoff plugin** and a **full project scheduling framework**. Both are awaiting publication. The available [quantity review](plugins/icpp-commercial/skills/quantity-review/SKILL.md) and [critical path check](plugins/icpp-controls/skills/critical-path/SKILL.md) cover narrower tasks.

## Work with Wahid Billah

I’m a civil engineer and the maintainer of ICPP. I work with teams on custom plugins, paid pilots, workshops and research. Tell me what decision your team needs to make, what records you use and what a useful report should show.

[**Discuss a collaboration**](COLLABORATE.md) · [Email](mailto:wahidbillah.edu@gmail.com?subject=ICPP%20collaboration) · [GitHub](https://github.com/WBARE36) · [LinkedIn](https://sa.linkedin.com/in/wahid-billah-asif-76456b241) · [Google Scholar](https://scholar.google.com/citations?user=4LD5hnUAAAAJ&hl=en)

[Contribute](CONTRIBUTING.md) · [Roadmap](ROADMAP.md) · [Changes](CHANGELOG.md) · [Security](SECURITY.md) · [Attribution](NOTICE.md) · [License](LICENSE)
