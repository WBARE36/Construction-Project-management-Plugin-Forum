# Roadmap

## Developed and awaiting publication

Wahid Billah has developed two additional tools. Neither is included in the current downloads. Release dates have yet to be announced.

| Upcoming tool | Related capability available today |
| --- | --- |
| Quantity takeoff plugin | [Review an existing quantity takeoff](plugins/icpp-commercial/skills/quantity-review/SKILL.md) |
| Full project scheduling framework | [Check critical path and float on a simplified network](plugins/icpp-controls/skills/critical-path/SKILL.md) |

## Next validation work

1. Have a site engineer and a quantity surveyor independently reproduce the clinic example. Record disagreements with the expected result.
2. Validate the marketplace and all six installs in Claude Code. Document host versions, command discovery and permissions.
3. Collect synthetic edge cases for supplier credits, shared calendars and phased handover.

## Candidate improvements

- Import a user-approved column map instead of requiring fixed CSV headers.
- Compare two reporting snapshots and show what changed.
- Extend the schedule model only with test cases for calendars, constraints and relationship types.
- Add Arabic examples after review by a bilingual construction practitioner.

## Scope

No autonomous site release, contractual notices, supplier awards, payment certification or professional sign-off. Integrations should preserve source IDs and give the user control over every external action.
