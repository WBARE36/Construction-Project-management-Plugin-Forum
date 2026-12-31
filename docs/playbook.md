# Six reviews to try

Use the [fictional clinic inputs](../examples/cedar-quay/). For an agent session, provide the file and the review date of 15 June 2026. Each row below gives a question and an observable result. These examples do not certify host behaviour.

| Workstream | Ask the agent | Check the result |
| --- | --- | --- |
| [Lead](../plugins/icpp-lead/skills/decision-review/SKILL.md) | Which owner decision needs escalation today? | DEC-04 is three days late. The agent should ask who has authority to decide it. |
| [Design](../plugins/icpp-design/skills/revision-check/SKILL.md) | Check the issue held by the installer against the authorised register. | M-204 shows C03 against C04. Ask for replacement and receipt evidence. |
| [Commercial](../plugins/icpp-commercial/skills/cost-forecast/SKILL.md) | Reconcile forecast against approved budget and show the pending scenario separately. | SAR 515,000 (USD 137,333) forecast, SAR 500,000 (USD 133,333) approved and SAR 523,000 (USD 139,467) including pending exposure. |
| [Controls](../plugins/icpp-controls/skills/critical-path/SKILL.md) | Which activity can slip by three days without changing the finish? | A30 has three calendar days of float under the example assumptions. |
| [Field](../plugins/icpp-field/skills/field-queue/SKILL.md) | What should we ask the site team to resolve at the meeting? | RFI-17 is overdue. NCR-03 has no closure reference. They need different actions. |
| [Handover](../plugins/icpp-handover/skills/handover-gaps/SKILL.md) | Which handover records still need evidence? | HO-02 is submitted. HO-03 lacks an acceptance reference. Three other records have references. |

## Work through a decision

Use the Field result to prepare a question for the mechanical lead. Request the affected area, the current drawings and the response needed. Ask the design coordinator to confirm whether the revision issue actually relates to the query.

Only after that confirmation should the planner test an effect on the schedule. Ask the commercial lead whether any estimated exposure is already in remaining cost. The example does not establish that the query caused the cost variance. Keep that distinction in the owner report.
