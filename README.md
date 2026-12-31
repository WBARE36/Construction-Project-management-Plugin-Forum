![Intelligent Construction Project Plugins (ICPP): 84 standards-based workflows for construction project management](assets/cover.svg)

# Intelligent Construction Project Plugins (ICPP)

**Review a construction project from the records you already have.** Start with a drawing, schedule, site photo or register. Find the row behind a cost variance, see which revision is on site or follow an overdue RFI to the affected activity. Review the evidence in Excel and inspect marked copies of drawings.

[Six plugins](#six-plugins-84-workflows) / [84 workflows](docs/WORKFLOWS.md) / [Reporting](OUTPUT.md) / [Privacy](SECURITY.md) / [MIT](LICENSE)

[**Download**](#download-for-your-platform) · [Sample Excel report](examples/review/ICPP-Review.xlsx) · [Marked PDF](examples/review/ICPP-Markups.pdf) · [Workflow map](docs/WORKFLOWS.md) · [Installation](docs/install.md)

![How ICPP works: attach files, confirm standards, run checks, trace evidence, you decide](docs/site/how-it-works.svg)

## Start in three steps

1. **See an example.** Open [the sample review](examples/report.md). Check **RFI-17** against [the original log](examples/cedar-quay/field.csv). No installation required.
2. **Run all six together.** [Download ICPP Studio](https://github.com/WBARE36/Construction-Project-management-Plugin-Forum/raw/refs/heads/main/docs/ICPP-Studio.zip) and extract it. Open `START-HERE.html` for the offline walkthrough. To create a new report, use the launcher below.
3. **Try one project.** Put approved copies in a separate folder. Choose a review date, tell your agent which standards apply. Try `rfi`, `cost` or `all`. Check **Gaps** and **Run** before acting.

## Download for your platform

| I want to… | What to use | First step |
| --- | --- | --- |
| Run locally without an AI account | [Studio](docs/ICPP-Studio.zip) | Extract it. Use `Run-ICPP.cmd` on Windows or `Run-ICPP.command` on macOS. On Linux, use `python3 start.py`. Press Enter for the demo. |
| Use one plugin with Codex CLI | [Install a single plugin](docs/install.md#install-from-github) | Use the two terminal commands below. |
| Use all workflows with Codex | [Studio](docs/ICPP-Studio.zip) | Run `Install-Codex.cmd` or `Install-Codex.command` from the extracted Studio folder. |
| Use Claude Code | [Marketplace instructions](docs/install.md#install-from-github) | In a Claude Code session enter `/plugin marketplace add WBARE36/Construction-Project-management-Plugin-Forum` then `/plugin install icpp-field@icpp`. |
| Try another host | [Claude package](docs/ICPP-Claude-Plugin.zip) · [ChatGPT package](docs/ICPP-ChatGPT-Plugin.zip) · [Gemini CLI or OpenCode](docs/install.md) | Check the host’s plugin support and permissions. These are distribution files, with no directory listing implied. |

**Codex CLI** · Example for the Field plugin

```sh
codex plugin marketplace add WBARE36/Construction-Project-management-Plugin-Forum
codex plugin add icpp-field@icpp
```

Start a new session and try [the four-row example](START-HERE.md). For ZIP links on GitHub, select **Download raw file**. The green **Code** button downloads the source repository. Python 3.10+ is required for local checks. Desktop setup asks before downloading missing packages. Scans also need English Tesseract OCR. [Setup and troubleshooting](docs/install.md)

## What can I ask?

| Type | What ICPP checks |
| --- | --- |
| `safety` | Visible warning text, hazards to verify on site, poor image detail |
| `drawing` | Drawing references, site copies and authorised revisions |
| `rfi` | Late questions, missing closure evidence, existing requests |
| `cost` | Budget, forecast, variance and pending changes |
| `delay` | Activity logic, critical path and float |
| `handover` | Missing records and acceptance evidence |
| `M-204` | One record, its sources and everything linked to it |
| `all` | Everything above in one review |

## Standards first

<img src="docs/site/icons/standards.svg" width="40" align="left" alt="">

Before any review, ICPP asks which standards bind your project, records the answers and cites them in every finding: building code and edition, **CSI MasterFormat** or Uniformat, measurement method, cost data such as **RSMeans** or local rates, **AACE** estimate class and schedule method, contract form (FIDIC, NEC and others), testing standards and safety regime. Read the [standards gate](STANDARDS.md). The [trade coverage](TRADES.md) lists every MasterFormat division, from masonry to HVAC to process equipment, with what to check and which workflow to use.

## Six plugins, 84 workflows

Every workflow is named with the practice term used on real construction projects. [WORKFLOWS.md](docs/WORKFLOWS.md) explains each one: what it is, why a project needs it and what ICPP does.

<img src="docs/site/icons/lead.svg" width="28" align="left" alt=""> **[Construction Project Management](plugins/icpp-lead/)** (16). Owner decisions, scope, governance and team.  
WBS request routing, Bid/no-bid decision, Value engineering study, Owner's project requirements, Minutes and decision log, Project case study, Proposal compliance review, Owner decision log review, Shift handover report, Lessons learned to SOP, Scope and interface matrix, Delegation of authority check, Project execution plan, Competency self-assessment, Stage-gate business case, Stakeholder impact management.

<img src="docs/site/icons/design.svg" width="28" align="left" alt=""> **[Drawing, Spec and BIM Review](plugins/icpp-design/)** (18). Design control before anything is built.  
Constructability review, Outline specification, Accessibility code review, Design review workshop, Exterior visualisation, Interior design options, Visualisation review, Structural coordination query, MEP clash coordination, Drawing revision control, BIM asset inventory, Drawing register, Specification index, Schedule extraction, Code compliance research, IFC package review, Tag reconciliation, Site investigation review.

<img src="docs/site/icons/commercial.svg" width="28" align="left" alt=""> **[Cost Control and Quantity Surveying](plugins/icpp-commercial/)** (15). Cost, contracts and payment.  
Unit rate analysis, QTO verification, Change order pricing, Contract obligations matrix, Contractual notice, EAC cost forecast, Payment application review, Scope gap analysis, Supplier prequalification, Job cost report audit, Cash flow reconciliation, Bid tabulation and levelling, Tender evaluation, Subcontract scope brief, Procurement schedule.

<img src="docs/site/icons/controls.svg" width="28" align="left" alt=""> **[Scheduling and Critical Path](plugins/icpp-controls/)** (10). Time, planning and reporting.  
Construction sequencing study, Productivity analysis, Schedule variance narrative, Lookahead planning, Delay analysis chronology, Weekly progress report, Risk register update, CPM and float analysis, Monthly owner report, Project controls reporting pack.

<img src="docs/site/icons/field.svg" width="28" align="left" alt=""> **[Site Management: RFIs, Quality and Safety](plugins/icpp-field/)** (17). Daily site delivery, quality and safety.  
Daily site report, Request for information, Inspection and test plan, Submittal register, Shop drawing review, Job hazard analysis, Toolbox talk, Method statement review, Safety observation close-out, Quality records audit, Mobilisation readiness, Open items log, NCR root cause analysis, Submittal schedule, RFI close-out review, Resubmittal review, Setting-out verification.

<img src="docs/site/icons/handover.svg" width="28" align="left" alt=""> **[Handover and Closeout](plugins/icpp-handover/)** (8). Commissioning, turnover and contract close.  
Punch list, Turnover documentation review, Warranty claim management, Lessons learned review, Records archive audit, Commissioning readiness, Operational readiness, Final account reconciliation.

<img src="docs/site/icons/studio.svg" width="28" align="left" alt=""> **[ICPP Studio](docs/ICPP-Studio.zip)** (84). All six plugins in one install.

![ICPP workflow breakdown structure: 84 workflows in 6 plugins](docs/site/workflow-breakdown.svg)

The [workflow breakdown](docs/WORKFLOWS.md) adds project stages for every practice. To search by project stage, download [the interactive map](docs/workflows.html) and open it locally.

## Every finding is traceable

Each row in the report has a source ID, an evidence score from 0 to 3, its basis, any assumption and its effect, the verification still needed, an owner and a next step ([ICPP-1 rules](OUTPUT.md)). ICPP keeps everything in draft. It cannot clear a site from a photo, sign drawings, issue a notice or approve payment. Escalate urgent hazards under your site procedure.

## Priorities and impact chains

ICPP treats the project as a network of linked records: drawings, RFIs, decisions, activities, cost codes and handover items. Every review also writes `ICPP-Brief.md`, which ranks open items by how far their effect travels and whether it reaches the critical path.

| Method | What it tells you |
| --- | --- |
| Graph reachability | Everything a late item affects, with the evidence for each link. In the example, decision **DEC-04** holds up **RFI-17**, then activity **A20**, the critical path to **A50**, and cost code **C-20**. |
| Critical Path Method (CPM) | Which of those effects move the finish date. |
| Connected components | Groups of linked records that form one work front, so one team reviews them together. |
| Strongly connected components | Records that depend on each other in a loop and need one joint decision. |

`python brief.py results/clinic --impact RFI-17` shows one record's chain in a few lines. The brief is about a tenth of the full review, so an AI host reads less and answers faster. The ranking orders your review. It never replaces it.

## Worked example

The fictional Cedar Quay Clinic, as of 15 June 2026:

| Question at the weekly meeting | Evidence from the sample |
| --- | --- |
| What needs a client decision? | **DEC-04** is three days overdue. |
| Is the site using the current drawing? | **M-204** shows C03 on site and C04 in the authorised register. |
| How does the forecast compare with budget? | The forecast is **SAR 15,000** above budget. An additional SAR 8,000 is pending. |
| Which task has room to move? | **A30** has three days of float in a nine-day schedule. |
| Which field records need follow-up? | **RFI-17** is late. **NCR-03** lacks a closure reference. |
| Is the handover evidence complete? | **3 of 5** listed requirements have acceptance references. |

![Nine-day schedule showing the critical activities and three days of float on signage](examples/sequence.svg)

[Trace the figures to the input files](examples/README.md). To run it from a terminal:

```sh
python start.py --prepare
python start.py all --demo --out results/clinic
python verify.py results/clinic --project examples/cedar-quay
```

Use your own registers with the [input guide](docs/inputs.md). Keep project data out of version control.

## Upcoming releases

I’ve developed a **quantity takeoff plugin** and a **full project scheduling framework**. Both are awaiting publication. Download links will appear here.

## Work with Wahid Billah

**Wahid Billah** · Creator and maintainer of ICPP.

I build custom plugins, run paid pilots, connect reporting systems and lead team workshops. [**Discuss a collaboration**](COLLABORATE.md) · [Email](mailto:wahidbillah.edu@gmail.com?subject=ICPP%20%7C%20Collaboration) · [LinkedIn](https://sa.linkedin.com/in/wahid-billah-asif-76456b241) · [Google Scholar](https://scholar.google.com/citations?user=4LD5hnUAAAAJ&hl=en) · [GitHub](https://github.com/WBARE36)

## Use it freely

MIT licensed: anyone may use, change and share ICPP, including commercially, keeping the copyright notice. [Contributing](CONTRIBUTING.md) · [Roadmap](ROADMAP.md) · [Releases](CHANGELOG.md) · [Security](SECURITY.md) · [Code of conduct](CODE_OF_CONDUCT.md) · [Governance](GOVERNANCE.md)
