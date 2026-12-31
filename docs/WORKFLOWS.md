# ICPP workflow breakdown

All 85 workflows, named with the terms construction and project management teams use on real projects. Each entry says what the practice is, why a project needs it and what ICPP does. Generated from `docs/terms.csv` and `docs/workflows.csv` by `tools/workflow_map.py`. Download the [interactive map](workflows.html) and open it in a browser to search and filter.

![ICPP workflow breakdown structure](site/workflow-breakdown.svg)

## Construction Project Management (16)

```mermaid
%%{init: {'theme': 'neutral'}}%%
flowchart LR
  lead["Construction Project Management"]
  lead --> lead0["WBS request routing"]
  lead --> lead1["Bid/no-bid decision"]
  lead --> lead2["Value engineering study"]
  lead --> lead3["Owner's project requirements"]
  lead --> lead4["Minutes and decision log"]
  lead --> lead5["Project case study"]
  lead --> lead6["Proposal compliance review"]
  lead --> lead7["Owner decision log review"]
  lead --> lead8["Shift handover report"]
  lead --> lead9["Lessons learned to SOP"]
  lead --> lead10["Scope and interface matrix"]
  lead --> lead11["Delegation of authority check"]
  lead --> lead12["Project execution plan"]
  lead --> lead13["Competency self-assessment"]
  lead --> lead14["Stage-gate business case"]
  lead --> lead15["Stakeholder impact management"]
```

| Practice | What it is | Why it matters | What ICPP does | Stages | Skill ID |
| --- | --- | --- | --- | --- | --- |
| **Work Breakdown Structure (WBS) routing** | Placing a request in the project WBS so the right discipline and workflow handle it. | Mixed requests get lost between disciplines. Routing them first gives one owner and one evidence set. | Find the right construction workflow when a request spans several trades or project stages. | 02 | `route-work` |
| **Bid/No-Bid (Go/No-Go) decision** | A structured decision on whether a tender is worth pursuing before estimating effort is spent. | Estimating is expensive. A disciplined go/no-go protects margin and team capacity. | Decide whether a tender is worth pursuing before committing estimating time. | 01, 06 | `bid-screen` |
| **Value Engineering (VE) study** | Comparing alternatives that keep the required function and performance at lower whole-life cost. | VE proposals often trade away performance by accident. A fixed requirement keeps the comparison honest. | Compare value engineering alternatives against an unchanged performance requirement. | 01, 03, 05 | `value-options` |
| **Owner's Project Requirements (OPR)** | The owner's written goals and measurable acceptance criteria that design and commissioning are tested against. | Without an OPR there is nothing objective to design to or commission against. | Turn interviews into a measurable owner brief and traceable acceptance criteria. | 01, 03 | `owner-brief` |
| **Meeting minutes and decision log** | A record of what was decided and who owns each open action after a project meeting. | Decisions that live only in memory become disputes. A log makes them traceable. | Convert project meeting notes into decisions, unresolved actions and a review agenda. | 02, 08 | `meeting-decisions` |
| **Project case study** | A public account of the project built only from approved evidence. | Marketing claims must be supportable. Evidence-based case studies protect reputation. | Prepare a public construction case study from approved evidence. | 12 | `project-story` |
| **Technical proposal compliance review** | Checking a proposal answers every client requirement with documented capability. | Non-compliant proposals are rejected regardless of price. | Align a technical proposal with client questions and documented capability. | 06 | `proposal-review` |
| **Owner decision log review** | Prioritising overdue owner decisions by their effect on work fronts. | Late owner decisions are a leading cause of delay and claims. | Prioritise overdue owner decisions and coordinate the people needed to resolve them. | 02 | `decision-review` |
| **Shift handover report** | A handover that lets the next person continue work without loss of status or risk information. | Information lost at shift change causes rework and safety incidents. | Prepare a project or shift handoff that another person can resume. | 02, 08 | `shift-handoff` |
| **Lessons learned to Standard Operating Procedure (SOP)** | Turning a recurring lesson into a tested team procedure. | Lessons only help when they change how the next job is done. | Turn a recurring project lesson into a reusable team procedure and test. | 02, 12 | `practice-improvement` |
| **Scope definition and interface matrix** | Defining inclusions exclusions and interfaces between packages before an offer or change. | Most commercial disputes start at undefined scope boundaries. | Clarify scope, interfaces and exclusions before an offer or change. | 05, 06 | `scope-boundary` |
| **Delegation of Authority (DoA) check** | Confirming a consequential instruction has the evidence and the authorised signatory it needs. | Instructions issued without authority are invalid or costly to reverse. | Review whether a consequential instruction is ready for human sign-off. | 02 | `authority-check` |
| **Project kickoff and Project Execution Plan (PEP)** | Setting roles reporting routines and controls at project start. | A weak start embeds confusion for the whole project. | Set up a construction project with clear management duties and reporting routines. | 02 | `project-kickoff` |
| **Competency self-assessment and training needs analysis** | People rating their own task competence and teams planning training from anonymous totals. | Competence gaps show up later as quality and safety failures. Training plans close them without rating named people. | Plan your own skills development, or a team's training needs without rating named people. | 02, 07 | `team-assessment` |
| **Stage-gate investment decision** | Framing the business case before authorising the next project phase. | Gates stop poor investments before cost becomes sunk. | Frame an investment decision before authorising a construction phase. | 01 | `investment-gate` |
| **Stakeholder and community impact management** | Tracking complaints environmental commitments and community impacts. | Community issues can stop work and damage permits. | Manage community impacts, environmental commitments and project complaints. | 01, 03, 07 | `neighbour-impact` |

## Drawing, Spec and BIM Review (18)

```mermaid
%%{init: {'theme': 'neutral'}}%%
flowchart LR
  design["Drawing, Spec and BIM Review"]
  design --> design0["Constructability review"]
  design --> design1["Outline specification"]
  design --> design2["Accessibility code review"]
  design --> design3["Design review workshop"]
  design --> design4["Exterior visualisation"]
  design --> design5["Interior design options"]
  design --> design6["Visualisation review"]
  design --> design7["Structural coordination query"]
  design --> design8["MEP clash coordination"]
  design --> design9["Drawing revision control"]
  design --> design10["BIM asset inventory"]
  design --> design11["Drawing register"]
  design --> design12["Specification index"]
  design --> design13["Schedule extraction"]
  design --> design14["Code compliance research"]
  design --> design15["IFC package review"]
  design --> design16["Tag reconciliation"]
  design --> design17["Site investigation review"]
```

| Practice | What it is | Why it matters | What ICPP does | Stages | Skill ID |
| --- | --- | --- | --- | --- | --- |
| **Constructability review** | Reviewing a design for access sequence and interface risk before issue. | Problems found on paper cost a fraction of problems found on site. | Review a design package for construction access, sequence and interface risks. | 03, 04, 07 | `buildability-review` |
| **Outline specification** | A first specification structure drawn from owner requirements and design evidence. | An early outline aligns design and cost before details are fixed. | Draft a specification outline from approved owner requirements and design evidence. | 03, 04 | `spec-outline` |
| **Accessibility code review** | Preparing code and accessibility questions for the design team. | Accessibility failures cause rejected permits and costly rework. | Prepare accessibility and code review questions for a design team. | 03, 04 | `access-review` |
| **Design review workshop** | A multidisciplinary review focused on open decisions. | Workshops close coordination gaps faster than long email chains. | Plan a multidisciplinary design review focused on unresolved decisions. | 04 | `design-workshop` |
| **Architectural visualisation (exterior)** | Preparing an exterior view from approved geometry and materials. | Clients approve what they can see. Views must match the real design. | Prepare or render a realistic exterior view based on approved geometry and materials. | 03, 04 | `exterior-view` |
| **Interior design options study** | Exploring interior alternatives inside fixed room constraints. | Options are only useful when they respect approved constraints. | Explore interior design alternatives while keeping the approved room constraints fixed. | 03, 04 | `interior-options` |
| **Visualisation review** | Checking renders against the design before client presentation. | Misleading renders create expectations the project cannot meet. | Review architectural visualisations before client presentation. | 04 | `visual-review` |
| **Structural coordination query (load path review)** | Raising a query about an apparent load path discontinuity. | Unresolved structural questions are life-safety risks. | Prepare a structural coordination query about apparent load path discontinuities. | 03, 04 | `structural-query` |
| **MEP clash detection and coordination** | Triaging mechanical electrical and plumbing conflicts by system and location. | Clashes found in the model avoid ceiling demolition later. | Triage mechanical, electrical and plumbing conflicts by system and location. | 04, 08 | `services-clash` |
| **Drawing revision control** | Comparing site drawings with the authorised issue register. | Building to a superseded drawing is one of the most common sources of rework. | Compare drawings held on site with the authorised issue register. | 04 | `revision-check` |
| **BIM model asset inventory (IFC)** | Extracting an auditable asset list from IFC model data. | Asset data drives handover and facility management. | Extract or plan an auditable IFC asset inventory using supplied model data. | 04, 11 | `model-inventory` |
| **Drawing register and sheet index** | Indexing a multi-sheet drawing set with revision traceability. | A reliable register is the base of document control. | Index or split a multi-sheet drawing PDF with revision traceability. | 04 | `sheet-index` |
| **Specification index (project manual breakdown)** | Splitting the project manual into sections with source pages kept. | Teams need fast access to the exact governing clause. | Index a project manual and separate sections while retaining source pages. | 04, 08 | `spec-index` |
| **Door room and finish schedule extraction** | Pulling door room finish or equipment schedules from drawings. | Schedules feed procurement and quantity takeoff. | Extract door, room, finish or equipment schedules from drawing sheets. | 04, 05 | `schedule-extract` |
| **Code compliance research (authority having jurisdiction)** | Identifying the governing code edition and local amendments for a question. | Compliance depends on the exact edition the authority enforces. | Identify authoritative code sources and local amendments for a specific project question. | 03 | `code-sources` |
| **Issued for Construction (IFC) package review** | A completeness check before a construction package is issued. | Incomplete packages generate RFIs and delay. | Perform a project engineer’s completeness review before a construction package is issued. | 03, 04 | `package-review` |
| **Tag and quantity reconciliation** | Matching tags across plans schedules and takeoffs. | Mismatched tags lead to wrong orders and missing items. | Reconcile tags between plans, schedules and quantity takeoffs. | 04, 05 | `tag-reconcile` |
| **Site investigation review (geotechnical and survey)** | Auditing ground and survey evidence before design assumptions are fixed. | Ground conditions drive foundation cost and risk. | Audit site investigation evidence before committing to design assumptions. | 03 | `site-evidence` |

## Cost Control and Quantity Surveying (15)

```mermaid
%%{init: {'theme': 'neutral'}}%%
flowchart LR
  commercial["Cost Control and Quantity Surveying"]
  commercial --> commercial0["Unit rate analysis"]
  commercial --> commercial1["QTO verification"]
  commercial --> commercial2["Change order pricing"]
  commercial --> commercial3["Contract obligations matrix"]
  commercial --> commercial4["Contractual notice"]
  commercial --> commercial5["EAC cost forecast"]
  commercial --> commercial6["Payment application review"]
  commercial --> commercial7["Scope gap analysis"]
  commercial --> commercial8["Supplier prequalification"]
  commercial --> commercial9["Job cost report audit"]
  commercial --> commercial10["Cash flow reconciliation"]
  commercial --> commercial11["Bid tabulation and levelling"]
  commercial --> commercial12["Tender evaluation"]
  commercial --> commercial13["Subcontract scope brief"]
  commercial --> commercial14["Procurement schedule"]
```

| Practice | What it is | Why it matters | What ICPP does | Stages | Skill ID |
| --- | --- | --- | --- | --- | --- |
| **Unit rate analysis (rate build-up)** | Rebuilding unit rates from labour plant material and overheads. | Implausible rates hide risk and distort comparisons. | Rebuild construction unit rates and identify implausible allowances. | 05 | `rate-review` |
| **Quantity Take-Off (QTO) verification** | Independently checking a takeoff before it is priced. | Quantity errors flow straight into the contract sum. | Check a quantity takeoff before issue for pricing. | 05 | `quantity-review` |
| **Variation and change order pricing** | Preparing the build-up and narrative for a proposed change. | Well-supported changes are agreed faster and disputed less. | Prepare the pricing narrative and build-up for a proposed variation. | 10 | `change-price` |
| **Contract obligations matrix** | Listing duties time bars and risks from an executed contract. | Missed obligations and time bars lose entitlement. | Review an executed agreement for operational duties and contract risks. | 02, 06 | `contract-matrix` |
| **Contractual notice (claim or compensation event)** | Drafting a fact-based notice for authorised contractual review. | Late or vague notices can remove the right to time and money. | Draft a fact-based event notice for authorised contractual review. | 10 | `event-notice` |
| **Estimate at Completion (EAC) cost forecast** | Reconciling forecast final cost to the approved budget by package. | An honest EAC is the main early warning of overrun. | Reconcile forecast final cost to approved budget by work package. | 05, 10 | `cost-forecast` |
| **Interim payment application review** | Checking a payment application against measured progress and prior certificates. | Overpayment and underpayment both create risk. | Check a payment application against measured progress and earlier certificates. | 10 | `payment-review` |
| **Scope gap analysis (trade package levelling)** | Comparing subcontract scopes to find unpriced interfaces. | Gaps between trades become extras later. | Compare subcontract scope coverage and identify unpriced interfaces. | 06 | `trade-gaps` |
| **Supplier prequalification** | Screening suppliers against stated criteria. | Weak suppliers cause delays and quality failures. | Screen suppliers against stated prequalification criteria. | 06, 07 | `supplier-review` |
| **Job cost report audit** | Auditing a job cost ledger with reproducible calculations. | Coding errors hide true cost and margin. | Audit an exported job-cost ledger with reproducible calculations. | 05, 10 | `job-cost-audit` |
| **Cash flow forecast and reconciliation** | Reconciling exposure invoicing certificates and cash timing. | Projects fail from cash shortfall even when profitable. | Reconcile cost exposure, invoicing, certificates and project cash timing. | 05, 10 | `cash-bridge` |
| **Bid tabulation and bid levelling** | Placing competing bids on a like-for-like basis. | Unlevelled bids hide exclusions and lead to wrong awards. | Tabulate competing construction bids on a like-for-like basis. | 06 | `bid-tab` |
| **Tender evaluation and award recommendation** | Evaluating a tender against the issued criteria. | Awards must be defensible and match the published criteria. | Evaluate a tender using the issued criteria and verified commercial comparison. | 06 | `award-review` |
| **Subcontract scope brief** | A drafting brief prepared after a documented award. | Clear briefs produce subcontracts that match the agreed scope. | Prepare a subcontract drafting brief after a documented award decision. | 06 | `subcontract-brief` |
| **Procurement schedule (long-lead tracking)** | Working back from installation to order review and delivery dates. | Late long-lead items are a common driver of critical delay. | Work backwards from installation to procurement, review and delivery deadlines. | 06, 08 | `supply-tracker` |

## Scheduling and Critical Path (11)

```mermaid
%%{init: {'theme': 'neutral'}}%%
flowchart LR
  controls["Scheduling and Critical Path"]
  controls --> controls0["Construction sequencing study"]
  controls --> controls1["Productivity analysis"]
  controls --> controls2["Schedule variance narrative"]
  controls --> controls3["Lookahead planning"]
  controls --> controls4["Delay analysis chronology"]
  controls --> controls5["Weekly progress report"]
  controls --> controls6["Risk register update"]
  controls --> controls7["CPM and float analysis"]
  controls --> controls8["DCMA 14-point health check"]
  controls --> controls9["Monthly owner report"]
  controls --> controls10["Project controls reporting pack"]
```

| Practice | What it is | Why it matters | What ICPP does | Stages | Skill ID |
| --- | --- | --- | --- | --- | --- |
| **Construction sequencing study** | Comparing feasible sequences against a target date. | Sequence choice decides cost duration and safety. | Compare viable construction sequences against a target date. | 01, 05, 08 | `sequence-options` |
| **Productivity and crew loading analysis** | Testing a productivity assumption and the crew plan it needs. | Unrealistic productivity makes every downstream date wrong. | Stress-test a productivity assumption and required crew plan. | 05, 08, 10 | `production-test` |
| **Schedule narrative and variance report** | Explaining schedule movement between two programme versions. | Owners need the reasons behind date changes not only the dates. | Explain schedule movement to an owner using two programme versions. | 05, 10 | `owner-programme` |
| **Lookahead planning and constraint analysis (make-ready)** | Testing near-term work for readiness and removing constraints before work starts. | Work released with open constraints stops on site. A clean lookahead protects reliable flow. | Prepare a practical lookahead by testing near-term work readiness. | 08 | `make-ready` |
| **Delay analysis and time impact chronology** | Building a dated chronology and testing claimed schedule impact. | Time claims succeed or fail on the quality of the chronology. | Develop a delay event chronology and test claimed programme impact. | 10 | `delay-chronology` |
| **Weekly progress report** | A weekly report from field records and commitments. | Regular reporting keeps issues visible while they are still cheap. | Prepare a weekly construction report from field records and commitments. | 08, 10 | `weekly-review` |
| **Risk register update (qualitative risk analysis)** | Updating risks and opportunities from current evidence. | A stale register gives false comfort. | Update a project risk and opportunity register using current evidence. | 01, 02, 05 | `risk-review` |
| **Critical Path Method (CPM) and float analysis** | Calculating the critical path and float of the remaining work. | The critical path shows which delays move the finish date. | Compute a remaining-work critical path and float for a simple finish-to-start network. | 05, 10 | `critical-path` |
| **DCMA 14-point schedule assessment** | Fourteen measured checks and a scored rubric for schedule quality. | A weak schedule gives a confident wrong finish date. | Check a Primavera P6 schedule against the DCMA 14 points and score its quality with a review rubric. | 05, 10 | `schedule-health` |
| **Monthly progress report (owner report)** | Combining programme cost risk and assurance for the owner. | The monthly report is the owner's main control view. | Compile an owner’s monthly review across programme, costs, risk and assurance. | 05, 10 | `monthly-review` |
| **Project controls reporting pack** | A controlled pack in the requested formats. | Consistent packs make reports comparable month to month. | Prepare a controlled reporting pack in requested document or spreadsheet formats. | 04, 10, 12 | `report-export` |

## Site Management, RFIs, Quality and Safety (17)

```mermaid
%%{init: {'theme': 'neutral'}}%%
flowchart LR
  field["Site Management, RFIs, Quality and Safety"]
  field --> field0["Daily site report"]
  field --> field1["Request for information"]
  field --> field2["Inspection and test plan"]
  field --> field3["Submittal register"]
  field --> field4["Shop drawing review"]
  field --> field5["Job hazard analysis"]
  field --> field6["Toolbox talk"]
  field --> field7["Method statement review"]
  field --> field8["Safety observation close-out"]
  field --> field9["Quality records audit"]
  field --> field10["Mobilisation readiness"]
  field --> field11["Open items log"]
  field --> field12["NCR root cause analysis"]
  field --> field13["Submittal schedule"]
  field --> field14["RFI close-out review"]
  field --> field15["Resubmittal review"]
  field --> field16["Setting-out verification"]
```

| Practice | What it is | Why it matters | What ICPP does | Stages | Skill ID |
| --- | --- | --- | --- | --- | --- |
| **Daily site report (site diary)** | A factual daily record of work resources weather and events. | The diary is primary evidence in claims and disputes. | Turn shift notes and photo references into a factual construction diary. | 08 | `daily-log` |
| **Request for Information (RFI)** | A formal question when documents conflict or lack a detail. | Clear RFIs get faster answers and protect entitlement. | Draft a request for information when project documents conflict or lack an installation detail. | 08 | `rfi-draft` |
| **Inspection and Test Plan (ITP)** | The planned inspections tests and hold points for each work step. | The ITP is the backbone of quality assurance on site. | Build an inspection and test plan from agreed work steps and project specifications. | 09 | `inspection-plan` |
| **Submittal register development** | Finding every submittal the specification requires. | Missed submittals delay approvals and procurement. | Find submission requirements in a specification or purchase package. | 08, 09 | `submittal-extract` |
| **Submittal and shop drawing review** | Reviewing a product or shop drawing against requirements. | Approving a wrong submittal builds the error in. | Review a product or shop drawing submission against the specified requirements. | 08, 09 | `submittal-review` |
| **Job Hazard Analysis (JHA)** | Breaking a task into steps to identify hazards and controls. | A JHA prevents incidents before work starts. | Prepare a job hazard discussion for a competent supervisor and work crew. | 07 | `task-risk-review` |
| **Toolbox talk** | A short safety briefing after an observation or near miss. | Fast feedback prevents a near miss becoming an injury. | Prepare a toolbox discussion following a reported observation or near miss. | 07, 08 | `crew-brief` |
| **Method statement review** | Checking a contractor method for missing prerequisites and interfaces. | A weak method statement is a safety and quality risk. | Review a contractor’s method statement for missing prerequisites and interfaces. | 07, 08 | `method-review` |
| **Safety inspection and observation close-out** | Turning observations into actions with verification. | Observations without close-out evidence repeat. | Organise inspection observations into safety actions and verification follow-up. | 07, 08 | `safety-observations` |
| **Quality records audit (traceability)** | Checking lot traceability testing gaps and repeat issues. | Untraceable materials cannot be accepted at handover. | Assess quality records for lot traceability, testing gaps and recurring issues. | 09 | `quality-portfolio` |
| **Mobilization readiness review** | Checking evidence before a work front opens. | Opening a front early wastes crews and creates hazards. | Review construction mobilisation evidence before a work front is opened. | 07 | `mobilisation-review` |
| **Open items log (RFI NCR and inspection tracking)** | Sorting overdue RFIs inspections NCRs and submittals for a site meeting. | Open items drive the site meeting agenda. | Triage overdue RFIs, inspections, nonconformances and submittals for a site meeting. | 08, 09 | `field-queue` |
| **Non-Conformance Report (NCR) and root cause analysis** | Investigating a nonconformance and checking corrective action evidence. | Fixing the cause stops the defect recurring. | Investigate nonconformance and evaluate corrective action evidence. | 09 | `defect-cause` |
| **Submittal schedule** | A submission calendar from required-on-site dates and review periods. | Late submittals push procurement onto the critical path. | Build a submission calendar from required-on-site dates and review allowances. | 06, 08 | `submittal-dates` |
| **RFI response review and close-out** | Checking an RFI answer before closing it or briefing the crew. | Incomplete answers cause rework. | Review an RFI response before closing the query or briefing the crew. | 08, 10 | `rfi-answer-check` |
| **Submittal resubmittal review** | Comparing a revised submittal with earlier comments. | Repeated comments waste review cycles. | Compare a revised submittal with earlier comments and delivered material. | 08, 09 | `resubmission-check` |
| **Setting out and survey verification** | Checking setting-out records before survey release. | Setting-out errors are among the costliest to correct. | Check setting-out records for consistency before requesting survey release. | 03, 08, 09 | `setting-out-review` |

## Handover and Closeout (8)

```mermaid
%%{init: {'theme': 'neutral'}}%%
flowchart LR
  handover["Handover and Closeout"]
  handover --> handover0["Punch list"]
  handover --> handover1["Turnover documentation review"]
  handover --> handover2["Warranty claim management"]
  handover --> handover3["Lessons learned review"]
  handover --> handover4["Records archive audit"]
  handover --> handover5["Commissioning readiness"]
  handover --> handover6["Operational readiness"]
  handover --> handover7["Final account reconciliation"]
```

| Practice | What it is | Why it matters | What ICPP does | Stages | Skill ID |
| --- | --- | --- | --- | --- | --- |
| **Punch list (snagging)** | Turning a walkdown into a reviewable list of defects. | A clear punch list speeds completion and acceptance. | Convert a walkdown or labelled photo set into a reviewable punch list. | 09, 11 | `punch-review` |
| **Turnover documentation gap analysis (O&M)** | Finding missing handover evidence and O&M content by system. | Missing O&M records delay acceptance and payment. | Identify missing handover evidence and incomplete operations and maintenance packages by system. | 11 | `handover-gaps` |
| **Warranty claim management (defects liability period)** | Responding to a defect report after handover. | Fast triage limits damage and cost in the defects period. | Prepare a response to a defect or warranty report after transfer. | 11, 12 | `warranty-triage` |
| **Lessons learned and post-occupancy evaluation** | Reviewing the project and whether benefits were measured. | Benefits not measured cannot be proven. | Run a project retrospective and check whether promised benefits were measured. | 12 | `lessons-review` |
| **Project records archive and final transmittal audit** | Auditing a final transmittal or archive before release. | The archive is the owner's legal and technical record. | Audit a final document transmittal or archive before controlled release. | 04, 11, 12 | `release-audit` |
| **Commissioning readiness review** | Checking readiness and tracing tests to owner requirements. | Commissioning proves the building works as intended. | Review commissioning readiness and trace test results to owner requirements. | 11, 12 | `commissioning-review` |
| **Operational readiness and transition (ORAT)** | Preparing facilities staff to run the asset. | A building is only complete when it can be operated. | Prepare an operational readiness review with facilities staff. | 11 | `operations-transfer` |
| **Final account reconciliation** | Reconciling the final account and release obligations. | Closing the account releases retention and ends exposure. | Reconcile final account and release obligations before closing a contract. | 12 | `final-account` |

## By project stage

| Stage | Workflows |
| --- | --- |
| 01 Mandate and feasibility | Bid/no-bid decision; Construction sequencing study; Owner's project requirements; Risk register update; Stage-gate business case; Stakeholder impact management; Value engineering study |
| 02 Governance and project setup | Competency self-assessment; Contract obligations matrix; Delegation of authority check; Lessons learned to SOP; Minutes and decision log; Owner decision log review; Project execution plan; Risk register update; Shift handover report; WBS request routing |
| 03 Site, requirements and approvals | Accessibility code review; Code compliance research; Constructability review; Exterior visualisation; IFC package review; Interior design options; Outline specification; Owner's project requirements; Setting-out verification; Site investigation review; Stakeholder impact management; Structural coordination query; Value engineering study |
| 04 Design and information management | Accessibility code review; BIM asset inventory; Constructability review; Design review workshop; Drawing register; Drawing revision control; Exterior visualisation; IFC package review; Interior design options; MEP clash coordination; Outline specification; Project controls reporting pack; Records archive audit; Schedule extraction; Specification index; Structural coordination query; Tag reconciliation; Visualisation review |
| 05 Scope, programme and budget | CPM and float analysis; Cash flow reconciliation; Construction sequencing study; DCMA 14-point health check; EAC cost forecast; Job cost report audit; Monthly owner report; Productivity analysis; QTO verification; Risk register update; Schedule extraction; Schedule variance narrative; Scope and interface matrix; Tag reconciliation; Unit rate analysis; Value engineering study |
| 06 Tendering and procurement | Bid tabulation and levelling; Bid/no-bid decision; Contract obligations matrix; Procurement schedule; Proposal compliance review; Scope and interface matrix; Scope gap analysis; Subcontract scope brief; Submittal schedule; Supplier prequalification; Tender evaluation |
| 07 Mobilisation, safety and environment | Competency self-assessment; Constructability review; Job hazard analysis; Method statement review; Mobilisation readiness; Safety observation close-out; Stakeholder impact management; Supplier prequalification; Toolbox talk |
| 08 Field delivery and coordination | Construction sequencing study; Daily site report; Lookahead planning; MEP clash coordination; Method statement review; Minutes and decision log; Open items log; Procurement schedule; Productivity analysis; RFI close-out review; Request for information; Resubmittal review; Safety observation close-out; Setting-out verification; Shift handover report; Shop drawing review; Specification index; Submittal register; Submittal schedule; Toolbox talk; Weekly progress report |
| 09 Quality assurance and testing | Inspection and test plan; NCR root cause analysis; Open items log; Punch list; Quality records audit; Resubmittal review; Setting-out verification; Shop drawing review; Submittal register |
| 10 Reporting, payment and changes | CPM and float analysis; Cash flow reconciliation; Change order pricing; Contractual notice; DCMA 14-point health check; Delay analysis chronology; EAC cost forecast; Job cost report audit; Monthly owner report; Payment application review; Productivity analysis; Project controls reporting pack; RFI close-out review; Schedule variance narrative; Weekly progress report |
| 11 Commissioning and handover | BIM asset inventory; Commissioning readiness; Operational readiness; Punch list; Records archive audit; Turnover documentation review; Warranty claim management |
| 12 Closeout, warranty and benefits | Commissioning readiness; Final account reconciliation; Lessons learned review; Lessons learned to SOP; Project case study; Project controls reporting pack; Records archive audit; Warranty claim management |
