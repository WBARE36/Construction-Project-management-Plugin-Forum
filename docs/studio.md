# ICPP Studio

**Intelligent Construction Project Plugins by Wahid Billah.** One plugin brings together six disciplines, eight roles and 85 skills. The tools are general purpose. [Contact Wahid](mailto:wahidbillah.edu@gmail.com?subject=ICPP%20custom%20plugin) for custom templates, workflows or private deployments.

## Start with one word

Add the complete Studio plugin to a supported host with Python file execution. Attach only the files you want reviewed. Type **safety**, **drawing**, **rfi**, **cost**, **delay**, **handover** or **all**. Use **all demo** to see the fictional clinic. Keep the same project in one conversation. Supply a review date once for deadlines, decisions or schedules.

The assistant selects the workflow, runs available checks and returns Excel with marked PDF copies where applicable. It may need permission to run Python or install libraries. It asks for missing facts that change the answer. A plain chat window without file execution cannot run the package.

| Request | Expected input | What comes back |
| --- | --- | --- |
| safety | Redacted JPG or PNG, inspection notes if available | Located warning text, colour cues and questions for a site reviewer |
| drawing | Searchable PDF set, with a revision register if available | Sheet register, repeated numbers, gaps, open notes and schedule tags. With a register, authorised and held revisions are compared. |
| contract | Contract as PDF, DOCX or text | Located terms, risk cues and terms not found, for a contract professional |
| pre-construction | Tender, contract and drawing files | Drawing audit and contract screen, plus guided bid and risk workflows |
| rfi | Action register | Late replies, missing closure records and existing queries to follow up |
| cost | Cost register | Approved amount, forecast, variance and separate pending exposure |
| delay | Remaining activities and predecessors | Calendar-day critical path and float. A delay claim requires a separate assessment. |
| schedule | One Primavera P6 XER file, or two versions | DCMA 14 points, quality checks, driving chain, changes, `Schedule-Health.xlsx` with a scored rubric and `Schedule-Activities.csv` with WBS names |
| rates | Unit rates in CSV or XLSX, supplied by you | Arithmetic, crew and price checks, labour hours and crew days |
| handover | Deliverables and acceptance evidence | Missing references and acceptance status |
| all | One project folder | All available checks in a single review |
| M-204 | Project records, with any supporting documents | Exact matches, mentions and related records |
| rfi-draft | A defined issue and verified sources | Guided drafting with evidence checked before inclusion |

## Read the pack

Open **ICPP-Review.xlsx** first. It holds only the sheets and records your request used. The Overview links to them. In Findings, follow a blue evidence ID to the original row or page. Follow a mark ID to the page number in **ICPP-Markups.pdf**. Keep both files together. Never scale, sign or issue the rendered copy. Use a working copy for annotations.

The Network sheet shows the basis of each link. An activity predecessor establishes sequence. A mention in a PDF only shows that a record was named. A manually supplied link states the relationship entered. None proves delay causation. The Sources sheet records each file fingerprint. Run IDs identify the inputs, request, version and date. Keep the manifest in a trusted location if you need to detect later edits.

## Confidence and assumptions

Use ICPP-1 in OUTPUT.md. A 3 means the stated check can be repeated from the supplied register. A 2 covers a cited interpretation, a location or a calculation subject to stated conditions. A 1 marks a provisional scenario or unverified visual observation. A 0 flags an unresolved evidence gap. Each score has a reason. The separate OCR reading concerns text recognition only.

For the clinic, M-204 scores 3 for the register discrepancy. Calendar assumptions hold the schedule result at 2. The photographed sign scores 1 for visual review. A missing issue register leaves approval unresolved at 0. The Guidance sheet maps selected workflows to background sources and their access conditions. Check the controlled project documents first.

A guided planning draft may use the optional assumption, impact and verify_with columns together. The runner accepts conditional planning scenarios only for sequence-options, owner-programme, make-ready, critical-path, weekly-review, production-test, supply-tracker and monthly-review. Other tasks keep uncertain inputs in Gaps. No assumption changes the source register or certified totals.

## What is automated

Six register checks, routing, input validation, evidence search, visual cues, file matching and reporting run locally. The remaining work uses guided instructions for your host and the responsible professional. The eight roles describe responsibilities. A single model can handle several. An OpenCode configuration is included for separate roles. No subscription, model weights or third-party credentials are embedded.

Retrieval uses exact IDs, BM25 text ranking, construction synonyms, TF-IDF vectors and latent semantic analysis on suitable collections. It combines the rankings and expands through one recorded graph link. Search results carry an excerpt and a source ID. A connected model can draft from these results. No external model is called by the local runner. A host may send files to its provider. Check the project policy first.

## Input rules

Use approved copies of records from one project. PDFs, PNGs, JPEGs, DOCX body paragraphs and tables, UTF-8 TXT, Markdown, CSV and visible XLSX sheets are supported. Use native CAD and BIM exports as PDFs. The tool cannot infer dimensions or certify geometry. Scanned or mixed pages, stamps, handwritten notes, hidden content and OCR may require manual inspection.

- Put files directly in the selected folder. Subfolders and dot files are outside the intake. Up to 120 files of 50 MiB each, 50 pages per PDF, 28 megapixels per image and 12,000 indexed passages per review.
- Supply one register per discipline. A worksheet or CSV can have any filename. Use the example headers and one unique record ID per project. Common alternatives such as RFI No, Assigned to and Due Date are recognised when the match is unambiguous. Use ISO dates and values in place of Excel formulas. Keep original units and a single currency per cost register.
- Unmatched data can be searched. Missing or ambiguous registers stay open in Gaps. Some checks require the precise columns and states shown in the six example CSVs. The header is record 1 in a standard CSV. Evidence text for recognised registers uses normalised field names.
- Optional links.csv, observations.csv and drafts.csv layouts are under templates/studio. The host can prepare these in an isolated working copy. No manual preparation is needed for the example.

## Image limits

The local vision pipeline checks edges, contrast and connected red regions. Optional English Tesseract OCR locates warning words. OCR scores concern text only. The tool cannot decide whether a worker is wearing appropriate PPE, whether a barrier is adequate or whether an area is safe. A vision-capable host can contribute visible observations with locations. Record left, top, right and bottom from 0 to 1 after orientation, with page numbers starting at 1. Use origin human or model. Observations always require verification. Escalate suspected immediate danger through the site's emergency procedure without waiting for any report.

## Guided results and checking

After adding any visual observations, generate the first workbook. For a guided result use drafts.csv. Every row needs the exact workflow name, E ID, SHA-256 of the cited file, a verbatim substring of the indexed text, origin, statement and next step. Include the actual owner when known. Run the same prompt again. The checker verifies the source match. A reviewer must still assess whether the statement follows from it. Never add a model interpretation as a project fact.

The package uses a public software identifier and file hashes for provenance. These are editable metadata. They cannot establish exclusive ownership or stop copying. The MIT notice, Git history and retained release copies help document origin. There is no tracking, secret key, expiry or compulsory contact.

[GitHub](https://github.com/WBARE36) · [LinkedIn](https://sa.linkedin.com/in/wahid-billah-asif-76456b241) · [Google Scholar](https://scholar.google.com/citations?user=4LD5hnUAAAAJ&hl=en)

## Required processing

Run Python for every workflow. Use the local register checks, direct file parsers, computer vision for images and the combined search for document questions. The Run sheet lists Python and the libraries used. Check Gaps before using the results. Never claim a tool ran unless it executed. A missing required tool blocks the affected conclusion. For an urgent hazard follow site procedures immediately.

A standalone plugin also includes `evidence.py` for individual guided sources. Its image measurement checks detail only. For full retrieval and annotated review copies use Studio. For each standalone register run, supply `--xlsx review.xlsx` to generate a new workbook.
