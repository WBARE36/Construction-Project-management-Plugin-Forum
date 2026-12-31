# Preconstruction guide

Use this guide from the first feasibility question to the day the site team takes over. It applies to any country, building type and contract form. ICPP asks for the governing law, code, contract and measurement rules first and records them once for the project.

**Start here:** attach your files and type `preconstruction`. Try it with the [fictional subcontract](../examples/precon/Subcontract-draft.txt).

```mermaid
%%{init: {'theme': 'neutral'}}%%
flowchart LR
  A["Need and<br/>feasibility"] --> B["Site, codes<br/>and permits"] --> C["Design and<br/>drawing set"] --> D["Scope, quantity<br/>and estimate"] --> E["Tender and<br/>levelling"] --> F["Contract and<br/>award"] --> G["Ready<br/>for site"]
```

## 1. Need and feasibility

| Decide | Workflow | Evidence |
| --- | --- | --- |
| Is the project worth starting? | [investment-gate](../plugins/icpp-lead/skills/investment-gate/SKILL.md) | Need, options, cost range, funding, main risks |
| What must the building do? | [owner-brief](../plugins/icpp-lead/skills/owner-brief/SKILL.md) | Measurable requirements with an owner for each |
| Who may decide? | [authority-check](../plugins/icpp-lead/skills/authority-check/SKILL.md) | Delegation limits and approval route |
| Who is affected? | [neighbour-impact](../plugins/icpp-lead/skills/neighbour-impact/SKILL.md) | Traffic, noise, access and contact plan |

## 2. Site, codes and permits

| Decide | Workflow | Deep reference |
| --- | --- | --- |
| Can the site evidence support design? | [site-evidence](../plugins/icpp-design/skills/site-evidence/SKILL.md) | [Site and ground due diligence](../plugins/icpp-design/skills/site-evidence/references/site-due-diligence.md) |
| Which codes and consents apply? | [code-sources](../plugins/icpp-design/skills/code-sources/SKILL.md) | [Codes, permits and approvals](../plugins/icpp-design/skills/code-sources/references/permits.md) |
| Can everyone use the building? | [access-review](../plugins/icpp-design/skills/access-review/SKILL.md) | The adopted accessibility standard |

## 3. Design and drawing set

| Decide | Workflow | Deep reference |
| --- | --- | --- |
| Is the set complete and identifiable? | [sheet-index](../plugins/icpp-design/skills/sheet-index/SKILL.md) | [Drawing set audit](../plugins/icpp-design/skills/sheet-index/references/drawing-set.md) |
| Can it be built safely and in sequence? | [buildability-review](../plugins/icpp-design/skills/buildability-review/SKILL.md) | Access, temporary works, tolerance and interfaces |
| Do tags match schedules? | [tag-reconcile](../plugins/icpp-design/skills/tag-reconcile/SKILL.md) | Plans, sections and schedules |
| Do services and structure fit? | [services-clash](../plugins/icpp-design/skills/services-clash/SKILL.md) | Models or coordinated sections |
| Does the specification agree? | [spec-index](../plugins/icpp-design/skills/spec-index/SKILL.md) | Section index and submittal needs |

## 4. Scope, quantity and estimate

| Decide | Workflow | Deep reference |
| --- | --- | --- |
| Does every interface have an owner? | [scope-boundary](../plugins/icpp-lead/skills/scope-boundary/SKILL.md) | [Scope and interface matrix](../plugins/icpp-lead/skills/scope-boundary/references/interfaces.md) |
| Which work is missing between trades? | [trade-gaps](../plugins/icpp-commercial/skills/trade-gaps/SKILL.md) | [Trade coverage](../TRADES.md) |
| Are the quantities reliable? | [quantity-review](../plugins/icpp-commercial/skills/quantity-review/SKILL.md) | [Estimate basis](../plugins/icpp-commercial/skills/quantity-review/references/estimate-basis.md) |
| Are the rates supported? | [rate-review](../plugins/icpp-commercial/skills/rate-review/SKILL.md) | Licensed cost data or dated quotations |
| Is there a better way to meet the need? | [value-options](../plugins/icpp-lead/skills/value-options/SKILL.md) | Function, life-cycle cost and risk |
| Is the sequence realistic? | [sequence-options](../plugins/icpp-controls/skills/sequence-options/SKILL.md) | Access, output, seasons and long-lead items |

## 5. Tender and levelling

| Decide | Workflow | Deep reference |
| --- | --- | --- |
| Should we bid? | [bid-screen](../plugins/icpp-lead/skills/bid-screen/SKILL.md) | [Bid or no-bid decision](../plugins/icpp-lead/skills/bid-screen/references/bid-decision.md) |
| Is the proposal compliant? | [proposal-review](../plugins/icpp-lead/skills/proposal-review/SKILL.md) | Requirement-by-requirement check |
| Are the bidders suitable? | [supplier-review](../plugins/icpp-commercial/skills/supplier-review/SKILL.md) | Capacity, finance, safety and references |
| Are the bids comparable? | [bid-tab](../plugins/icpp-commercial/skills/bid-tab/SKILL.md) | [Bid levelling](../plugins/icpp-commercial/skills/bid-tab/references/levelling.md) |
| Which offer meets the criteria? | [award-review](../plugins/icpp-commercial/skills/award-review/SKILL.md) | [Tender evaluation](../plugins/icpp-commercial/skills/award-review/references/evaluation.md) |

## 6. Contract and award

| Decide | Workflow | Deep reference |
| --- | --- | --- |
| What does the contract make us carry? | [contract-matrix](../plugins/icpp-commercial/skills/contract-matrix/SKILL.md) | [Contract review](../plugins/icpp-commercial/skills/contract-matrix/references/contract-review.md) and [legal context](../plugins/icpp-commercial/skills/contract-matrix/references/legal-context.md) |
| Which notices can lose a right? | [event-notice](../plugins/icpp-commercial/skills/event-notice/SKILL.md) | [Notice regimes](../plugins/icpp-commercial/skills/event-notice/references/notice-regimes.md) |
| Which terms pass to the subcontract? | [subcontract-brief](../plugins/icpp-commercial/skills/subcontract-brief/SKILL.md) | [Flow-down](../plugins/icpp-commercial/skills/subcontract-brief/references/flow-down.md) |
| Which risks stay open, and who owns them? | [risk-review](../plugins/icpp-controls/skills/risk-review/SKILL.md) | Cause, event, effect, response and date |

## 7. Ready for site

| Decide | Workflow | Evidence |
| --- | --- | --- |
| Are roles, controls and reporting agreed? | [project-kickoff](../plugins/icpp-lead/skills/project-kickoff/SKILL.md) | Execution plan and responsibility matrix |
| Will long-lead items arrive in time? | [supply-tracker](../plugins/icpp-commercial/skills/supply-tracker/SKILL.md) | Required date, lead time and approvals |
| Can the first crew start safely? | [mobilisation-review](../plugins/icpp-field/skills/mobilisation-review/SKILL.md) | Permits, insurance, access, welfare, emergency plan |

## What runs in Python and what is guided

| Runs as a repeatable local check | Guided review with cited evidence |
| --- | --- |
| Sheet register and drawing set audit from searchable PDFs | Design adequacy, buildability and code interpretation |
| Contract wording screen across 27 topics | Meaning, enforceability and negotiation |
| Decision log, revision register, cost forecast and critical path | Bid strategy, scoring reasons and award advice |

## Limits

ICPP is not a law firm, engineer or cost consultant. It does not state that a clause is enforceable, calculate a legal deadline, confirm code compliance or supply licensed cost data. It gives a qualified person a faster and better organised review. Terms are located by wording, so an unusual clause can be missed. Read the full contract.
