# Roadmap

## Developed and awaiting publication

Wahid Billah has developed two additional tools. Neither is included in the current downloads. Release dates have yet to be announced.

| Upcoming tool | Related capability available today |
| --- | --- |
| Quantity takeoff plugin | [Review an existing quantity takeoff](plugins/icpp-commercial/skills/quantity-review/SKILL.md) |
| Full project scheduling framework | [Check critical path and float on a simplified network](plugins/icpp-controls/skills/critical-path/SKILL.md) |

## Next validation work

1. Have a site engineer and a quantity surveyor independently reproduce the clinic example. Record disagreements with the expected result.
2. Run live sessions in Claude Code, Codex, Gemini CLI and OpenCode. Record host versions, command discovery, permissions and how well the standards questions are answered.
3. Collect synthetic edge cases for supplier credits, shared calendars and phased handover.

## Candidate improvements

- Import a user-approved column map instead of requiring fixed CSV headers.
- Compare two reporting snapshots and show what changed.
- Extend the schedule model only with test cases for calendars, constraints and relationship types.
- Add Arabic examples after review by a bilingual construction practitioner.

## Under consideration

| Idea | Direction |
| --- | --- |
| Primavera XER import | Read activities, links and calendars into the critical-path check |
| IFC requirements checks | Check model data against an agreed information requirement, cite element IDs |
| Earned value and progress | Add planned, earned and actual value to the cost forecast |
| Embodied carbon and ESG | A sustainability plugin using BOQ quantities and a user-confirmed carbon factor source |
| Line-of-balance planning | Time-location view for repetitive work |
| Regional cost catalogues | Keep rates user-supplied and cited; never bundle licensed cost data |

## Scope

No autonomous site release, contractual notices, supplier awards, payment certification or professional sign-off. Integrations should preserve source IDs and give the user control over every external action.
