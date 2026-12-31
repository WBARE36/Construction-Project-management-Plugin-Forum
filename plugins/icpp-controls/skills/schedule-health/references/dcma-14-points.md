# The DCMA 14 points

The United States Defense Contract Management Agency uses 14 checks to start a schedule review. Many construction contracts and planners use the same checks. The limits are screening points, not contract terms.

Definitions follow DCMA-EA PAM 200.1, Earned Value Management System Program Analysis Pamphlet, October 2012, section 4. [Open the pamphlet](https://www.dcma.mil/Portals/31/Documents/Policy/DCMA-PAM-200-1.pdf). The GAO schedule guide also notes that [the limits are a starting point for analysis](https://gaoinnovations.gov/schedule-guide/dod-defense-contract-management-agency.html).

## What is counted

Completed work, milestones, level of effort and WBS summaries are left out of the activity counts. Links to and from milestones still count. Days are working days on each activity's own calendar.

| No. | Check | Limit | What a flag can mean | What to do |
| --- | --- | --- | --- | --- |
| 1 | Logic | 5% or less without a predecessor or successor | A delay cannot pass through the activity | Add the real link, or explain the open end |
| 2 | Leads | None | Overlap is hidden inside a link | Split the activity |
| 3 | Lags | 5% or less of links | Curing, approval or delivery time has no owner | Turn the wait into a named activity |
| 4 | Relationship types | 90% or more finish-to-start | Overlapping links make the path hard to follow | Ask why, by location or crew |
| 5 | Hard constraints | 5% or less | A date, not the work, sets the schedule | Keep only contract dates and record why |
| 6 | High float | 5% or less above 44 days | A successor is probably missing | Check the longest ones first |
| 7 | Negative float | None | An imposed date will be missed | Agree a recovery plan |
| 8 | High duration | 5% or less above 44 days | Progress becomes an opinion | Divide by area, system or quantity |
| 9 | Invalid dates | None | The schedule was not updated correctly | Correct the date and recalculate |
| 10 | Resources | None missing, when the schedule is resource loaded | Demand cannot be tested | Assign crews, or state where they are held |
| 11 | Missed activities | 5% or less finishing after baseline | Work is slipping against the plan | Trace the late ones to the driving chain |
| 12 | Critical path test | Completion moves by the same amount | Links are broken or a fixed date blocks the delay | Repair the logic, then test again |
| 13 | Critical path length index | 0.95 or more | Too little float for the time left | Test the recovery plan |
| 14 | Baseline execution index | 0.95 or more | Fewer activities are complete than planned | Compare with the site record |

## How this check reads the file

- **Hard constraints** are Start on, Finish on, Start on or before, Finish on or before, Mandatory start and Mandatory finish.
- **High duration** uses the baseline duration when a baseline is supplied, and the planned duration otherwise.
- **Critical path test** adds 600 working days to each lowest-float activity in turn and follows the stored links. It is a trace, not a new calculation. Repeat it in the planning software before relying on it.
- **Critical path length index** needs a target: a date limit on completion, the project deadline or the baseline finish. Without one the point stays untested, because the answer would always be 1.00.
- **Baseline execution index** counts activities missing from the baseline as well as activities due.
- Points without their evidence say Not tested. They are never counted as within the limit.

## Common construction explanations

A fast-track job can hold more overlapping links than point 4 expects. Long procurement can exceed 44 days for a good reason. Early finishing trades can show high float near completion. Ask for the reason, record it and move on. A flag without an explanation is the finding.
