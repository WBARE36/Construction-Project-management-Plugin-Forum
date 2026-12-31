![Intelligent Construction Project Plugins (ICPP): 85 standards-based workflows for construction project management](assets/cover.svg)

# Intelligent Construction Project Plugins (ICPP)

**Elevate AI models with six powerful construction plugins. Install them to enhance their construction literacy, technical expertise, and industry-specific reasoning.**

Review a construction project from the records you already have. Start with a drawing, schedule, site photo or register. Find the row behind a cost variance, see which revision is on site or follow an overdue RFI to the affected activity. Review the evidence in Excel and inspect marked copies of drawings.

[Project stages](#which-project-stage) / [Six plugins](#six-plugins-85-workflows) / [85 workflows](docs/WORKFLOWS.md) / [Reporting](OUTPUT.md) / [Privacy](PRIVACY.md) / [MIT](LICENSE)

[**Download**](#download-for-your-platform) · [Sample Excel report](examples/review/ICPP-Review.xlsx) · [Marked PDF](examples/review/ICPP-Markups.pdf) · [Workflow map](docs/WORKFLOWS.md) · [Installation](docs/install.md) · [Fork](https://github.com/WBARE36/Construction-Project-management-Plugins/fork) · [Feedback](https://github.com/WBARE36/Construction-Project-management-Plugins/issues/new?template=feedback.yml)

## Which project stage?

**From the first idea to final account, with the deepest support in Pre-Construction.** 56 of the 85 workflows serve the stages before site work starts. Many workflows serve more than one stage.

![ICPP across the project: 56 pre-construction, 43 construction and 12 handover workflows](docs/site/stages.svg)

| Stage | Questions ICPP helps you answer | Type |
| --- | --- | --- |
| **Pre-Construction** | Should we bid? Is the drawing set complete? What does the contract make us carry? Which scope has no owner? Are the bids comparable? | `pre-construction` |
| **Construction** | Is the site using the current drawing? Which RFI holds up the critical path? What will the change cost? | `drawing` `rfi` `cost` `delay` `safety` |
| **Handover and closeout** | Which system lacks acceptance evidence? What is still open in the final account? | `handover` |

The [pre-construction guide](docs/PRE-CONSTRUCTION.md) covers contract terms, notices, bidding, scope gaps, permits, ground risk and estimates. It works in any country: ICPP asks for your governing law and contract form, then builds the review around them.

![How ICPP works: attach files, confirm standards, run checks, trace evidence, you decide](docs/site/how-it-works.svg)

## Who is it for?

| I am a… | Start with | Type |
| --- | --- | --- |
| **Planner or scheduler** | A Primavera P6 file, or two versions to compare | `schedule` |
| **Estimator** | A rate file with crews, output and cost | `rates` |
| **Quantity surveyor** | The cost register, BOQ or payment application | `cost` |
| **Contracts or claims engineer** | The contract, subcontract or notice file | `contract` |
| **Site or project engineer** | The RFI log, daily records and drawings | `rfi` |
| **Design or BIM coordinator** | The drawing set in searchable PDF | `drawing` |
| **Safety or quality lead** | Redacted photos, inspections and NCRs | `safety` |
| **Owner or project manager** | All records for one project | `all` |

## Start in three steps

1. **See an example.** Open [the sample review](examples/report.md). Check **RFI-17** against [the original log](examples/cedar-quay/field.csv). No installation required.
2. **Run all six together.** [Download ICPP Studio](https://github.com/WBARE36/Construction-Project-management-Plugins/raw/refs/heads/main/docs/ICPP-Studio.zip) and extract it. Open `START-HERE.html` for the offline walkthrough. To create a new report, use the launcher below.
3. **Try one project.** Put approved copies in a separate folder. Choose a review date, tell your agent which standards apply. Try `rfi`, `cost` or `all`. Check **Gaps** and **Run** before acting.

## Download for your platform

| I want to… | What to use | First step |
| --- | --- | --- |
| Run locally without an AI account | [Studio](docs/ICPP-Studio.zip) | Extract it. Use `Run-ICPP.cmd` on Windows or `Run-ICPP.command` on macOS. On Linux, use `python3 start.py`. Press Enter for the demo. |
| Use one plugin with Codex CLI | [Install a single plugin](docs/install.md#install-from-github) | Use the two terminal commands below. |
| Use all workflows with Codex | [Studio](docs/ICPP-Studio.zip) | Run `Install-Codex.cmd` or `Install-Codex.command` from the extracted Studio folder. |
| Use Claude Code | [Marketplace instructions](docs/install.md#install-from-github) | In a Claude Code session enter `/plugin marketplace add WBARE36/Construction-Project-management-Plugins` then `/plugin install icpp-field@icpp`. |
| Use the Claude app | [Claude package](docs/ICPP-Claude-Plugin.zip) | Open **Plugins**, choose **Add**, then **Upload plugin** and select the ZIP. |
| Use ChatGPT | [ChatGPT package](docs/ICPP-ChatGPT-Plugin.zip) | Developers can upload the ZIP on the OpenAI Platform **Plugins** page. |
| Use Gemini CLI or OpenCode | [Studio](docs/ICPP-Studio.zip) | Extract it, open that folder in the tool and type `/icpp safety demo`. |

**Codex CLI** · Example for the Field plugin

```sh
codex plugin marketplace add WBARE36/Construction-Project-management-Plugins
codex plugin add icpp-field@icpp
```

Start a new session and try [the four-row example](START-HERE.md). For ZIP links on GitHub, select **Download raw file**. The green **Code** button downloads the source repository. Python 3.10+ is required for local checks. Desktop setup asks before downloading missing packages. Scans also need English Tesseract OCR. [Setup and troubleshooting](docs/install.md)

## What can I ask?

| Type | What ICPP checks |
| --- | --- |
| `safety` | Visible warning text, hazards to verify on site, poor image detail |
| `drawing` | Sheet register from the title blocks, repeated numbers, gaps, open notes, schedule tags defined twice, site copies and revisions |
| `contract` | Notice periods, payment, damages, indemnity, security, termination and terms that are missing |
| `pre-construction` | Bid decision, contract, drawing set, rates and risk workflows together |
| `rfi` | Late questions, missing closure evidence, existing requests |
| `cost` | Budget, forecast, variance and pending changes |
| `schedule` | Primavera P6 (XER): DCMA 14 points, WBS by name, driving chain, logic, calendars, status and changes between two versions. Or a simple activity list with critical path and float |
| `schedule health` | DCMA 14 points and a scored review rubric for a Primavera P6 file, in one workbook that updates as you answer |
| `rates` | Unit rates you supply: crew, output, labour hours, cost and price must agree. Adds labour hours and crew days when you give quantities |
| `handover` | Missing records and acceptance evidence |
| `M-204` | One record, its sources and everything linked to it |
| `all` | Everything above in one review |

## Every word is defined first

![One wall seen six ways: drawing, specification, WBS part, activity, cost item and BOQ line](docs/site/meaning.svg)

A WBS part, an activity and a cost item can all be called "Block Wall". Mixing them gives a confident wrong answer. Each of the 85 workflows starts by saying what it means, and the AI reads the [glossary](GLOSSARY.md) before it touches your data. Reports show the name of each WBS part, not only its code.

## Standards first

<img src="docs/site/icons/standards.svg" width="40" align="left" alt="">

Before any review, ICPP asks which standards bind your project, records the answers and cites them in every finding: building code and edition, **CSI MasterFormat** or Uniformat, measurement method, cost data such as **RSMeans** or local rates, **AACE** estimate class and schedule method, contract form (FIDIC, NEC and others), testing standards and safety regime. Read the [standards gate](STANDARDS.md). The [trade coverage](TRADES.md) lists every MasterFormat division, from masonry to HVAC to process equipment, with what to check and which workflow to use.

## Six plugins, 85 workflows

Select a plugin to see its workflows. Every workflow is named with the practice term used on real construction projects. [WORKFLOWS.md](docs/WORKFLOWS.md) explains each one: what it is, why a project needs it and what ICPP does.

<details>
<summary><img src="docs/site/icons/lead.svg" width="44" align="middle" alt=""> <b>Construction Project Management</b> (16). Owner decisions, scope, governance and team.</summary>

WBS request routing, Bid/no-bid decision, Value engineering study, Owner's project requirements, Minutes and decision log, Project case study, Proposal compliance review, Owner decision log review, Shift handover report, Lessons learned to SOP, Scope and interface matrix, Delegation of authority check, Project execution plan, Competency self-assessment, Stage-gate business case, Stakeholder impact management.

[Open the plugin](plugins/icpp-lead/)

</details>

<details>
<summary><img src="docs/site/icons/design.svg" width="44" align="middle" alt=""> <b>Drawing, Spec and BIM Review</b> (18). Design control before anything is built.</summary>

Constructability review, Outline specification, Accessibility code review, Design review workshop, Exterior visualisation, Interior design options, Visualisation review, Structural coordination query, MEP clash coordination, Drawing revision control, BIM asset inventory, Drawing register, Specification index, Schedule extraction, Code compliance research, IFC package review, Tag reconciliation, Site investigation review.

[Open the plugin](plugins/icpp-design/)

</details>

<details>
<summary><img src="docs/site/icons/commercial.svg" width="44" align="middle" alt=""> <b>Cost Control and Quantity Surveying</b> (15). Cost, contracts and payment.</summary>

Unit rate analysis, QTO verification, Change order pricing, Contract obligations matrix, Contractual notice, EAC cost forecast, Payment application review, Scope gap analysis, Supplier prequalification, Job cost report audit, Cash flow reconciliation, Bid tabulation and levelling, Tender evaluation, Subcontract scope brief, Procurement schedule.

[Open the plugin](plugins/icpp-commercial/)

</details>

<details>
<summary><img src="docs/site/icons/controls.svg" width="44" align="middle" alt=""> <b>Scheduling and Critical Path</b> (11). Time, planning and reporting.</summary>

Construction sequencing study, Productivity analysis, Schedule variance narrative, Lookahead planning, Delay analysis chronology, Weekly progress report, Risk register update, CPM and float analysis, DCMA 14-point health check, Monthly owner report, Project controls reporting pack.

[Open the plugin](plugins/icpp-controls/)

</details>

<details>
<summary><img src="docs/site/icons/field.svg" width="44" align="middle" alt=""> <b>Site Management: RFIs, Quality and Safety</b> (17). Daily site delivery, quality and safety.</summary>

Daily site report, Request for information, Inspection and test plan, Submittal register, Shop drawing review, Job hazard analysis, Toolbox talk, Method statement review, Safety observation close-out, Quality records audit, Mobilisation readiness, Open items log, NCR root cause analysis, Submittal schedule, RFI close-out review, Resubmittal review, Setting-out verification.

[Open the plugin](plugins/icpp-field/)

</details>

<details>
<summary><img src="docs/site/icons/handover.svg" width="44" align="middle" alt=""> <b>Handover and Closeout</b> (8). Commissioning, turnover and contract close.</summary>

Punch list, Turnover documentation review, Warranty claim management, Lessons learned review, Records archive audit, Commissioning readiness, Operational readiness, Final account reconciliation.

[Open the plugin](plugins/icpp-handover/)

</details>

<img src="docs/site/icons/studio.svg" width="44" align="middle" alt=""> **[ICPP Studio](docs/ICPP-Studio.zip)** (85). All six plugins in one install.

![ICPP workflow breakdown structure: 85 workflows in 6 plugins](docs/site/workflow-breakdown.svg)

The [workflow breakdown](docs/WORKFLOWS.md) adds project stages for every practice. To search by project stage, download [the interactive map](docs/workflows.html) and open it locally.

## Every finding is traceable

Each row in the report has a source ID, an evidence score from 0 to 3, its basis, any assumption and its effect, the verification still needed, an owner and a next step ([ICPP-1 rules](OUTPUT.md)). ICPP keeps everything in draft. It cannot clear a site from a photo, sign drawings, issue a notice or approve payment. Escalate urgent hazards under your site procedure.

## Priorities and impact chains

ICPP treats the project as a network of linked records: drawings, RFIs, decisions, activities, cost codes and handover items. Every review also writes `ICPP-Brief.md`, which ranks open items by how far their effect travels and whether it reaches the critical path.

![A late decision traced through an RFI and three activities to the finish date](docs/site/impact-chain.svg)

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
| How does the forecast compare with budget? | The forecast is **SAR 15,000 (USD 4,000)** above budget. An additional SAR 8,000 (USD 2,133) is pending. |
| Which task has room to move? | **A30** has three days of float in a nine-day schedule. |
| Which field records need follow-up? | **RFI-17** is late. **NCR-03** lacks a closure reference. |
| Is the handover evidence complete? | **3 of 5** listed requirements have acceptance references. |

![Nine-day schedule showing the critical activities and three days of float on signage](examples/sequence.svg)

US dollar values use the official fixed rate of 3.75 riyals. [Trace the figures to the input files](examples/README.md). To run it from a terminal:

```sh
python start.py --prepare
python start.py all --demo --out results/clinic
python verify.py results/clinic --project examples/cedar-quay
```

Use your own registers with the [input guide](docs/inputs.md). Keep project data out of version control.

## Test yourself

Read the fictional clinic records, then open each answer.

<details>
<summary><b>The site foreman holds drawing M-204 C03. Can work continue?</b></summary>

Hold it. The register authorises **C04**. Confirm release and receipt with document control. [See the row](examples/cedar-quay/drawings.csv)

</details>
<details>
<summary><b>One unanswered client decision reaches the finish date. Which one?</b></summary>

**DEC-04**. It holds up **RFI-17**, then activity **A20** on the critical path, and cost code **C-20**. [See the chain](examples/review/ICPP-Brief.md)

</details>
<details>
<summary><b>A subcontract pays "after receipt of payment from the Employer". What do you check first?</b></summary>

The governing law. Some places bar this kind of term by statute, others allow it. ICPP flags the clause and asks. [Read the fictional draft](examples/precon/Subcontract-draft.txt) and the [legal context](plugins/icpp-commercial/skills/contract-matrix/references/legal-context.md)

</details>

## Tested

![Drawing set audit on a fictional sheet](docs/site/drawing-audit.svg)

ICPP is tested on a real 70-page construction drawing set and by more than 90 automated checks on Windows and Linux. [See the test report](docs/TESTING.md)

## Use it, fork it, make it better

ICPP is open to everyone: engineers, quantity surveyors, planners, contractors, researchers and students.

- **Use it** on your next review. [Start here](START-HERE.md)
- **Fork it** and shape it around your own projects. [Create your fork](https://github.com/WBARE36/Construction-Project-management-Plugins/fork)
- **Tell me what you think.** Honest, constructive feedback makes the next version better, including what did not work. [Give feedback](https://github.com/WBARE36/Construction-Project-management-Plugins/issues/new?template=feedback.yml)

If ICPP helps you, a star helps other construction teams find it.

## Private by design

ICPP collects nothing. It has no account, analytics or tracking, and its Python code makes no network calls. If you use it inside an AI host, that provider handles your files under its own terms. Every result stays a draft for a responsible person. [Privacy and responsible use](PRIVACY.md)

## Upcoming releases

I’ve developed a **quantity takeoff plugin** and a **full project scheduling framework**. Both are awaiting publication. Download links will appear here.

## About the author

I'm **Wahid Billah**, a Civil Engineer and researcher at **King Fahd University of Petroleum & Minerals (KFUPM)**. I study how AI can help run construction projects: digital tools, automation and sustainable building. ICPP comes from two years of hands-on work and research with AI models in construction, and every answer it gives shows its evidence.

I build custom plugins, run paid pilots, connect reporting systems and lead team workshops. [**Discuss a collaboration**](COLLABORATE.md) · [Email](mailto:wahidbillah.edu@gmail.com?subject=ICPP%20%7C%20Collaboration) · [LinkedIn](https://sa.linkedin.com/in/wahid-billah-asif-76456b241) · [Google Scholar](https://scholar.google.com/citations?user=4LD5hnUAAAAJ&hl=en) · [GitHub](https://github.com/WBARE36)

## Use it freely

MIT licensed: anyone may use, change and share ICPP, including commercially, keeping the copyright notice. [Contributing](CONTRIBUTING.md) · [Roadmap](ROADMAP.md) · [Releases](CHANGELOG.md) · [Security](SECURITY.md) · [Code of conduct](CODE_OF_CONDUCT.md) · [Governance](GOVERNANCE.md)
