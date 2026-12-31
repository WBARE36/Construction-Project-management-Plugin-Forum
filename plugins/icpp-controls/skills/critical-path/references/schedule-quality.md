# Schedule quality review

Use this for a baseline or an update from any planning software. Start with meaning, then logic, then dates. A schedule can calculate without error and still describe the wrong job.

## Run the local check

For a Primavera P6 file run `python ../../programme.py "schedule.xer"` from this skill folder. Studio runs the same check for a schedule request and saves `Schedule-Activities.csv` with WBS names, dates and float. For other software, export activities, links and calendars and review them by hand with the table below. Never edit the native file.

## Understand it first

1. Name the project, data date, planned finish and calendar.
2. Read the WBS from the top by name. Say what the project delivers in three lines.
3. List the milestones. Mark which come from the contract.
4. Separate real work from summaries and support work.
5. Note units: hours or days, and how many hours make one day.

## Checks

| Check | Question | What it can mean |
| --- | --- | --- |
| Open ends | Which open work has nothing before or after it? | Delay cannot pass through it |
| Loose starts and finishes | Is each start and each finish held by a link? | Work can drift without effect |
| Links and lags | How much work overlaps, and who owns each lag? | Hidden approvals, curing or deliveries |
| Leads | Where does work start before its predecessor ends? | An activity needs to be divided |
| Fixed dates | Which dates override logic, and who imposed them? | False criticality or hidden delay |
| Float | Is any float negative or very large? | Missed date, or missing logic |
| Duration | Which bars are too long to measure? | Progress becomes opinion |
| Calendar | Are holidays, reduced hours and seasons entered? | Finish date too early |
| Status | Do dates, percentage and status agree? | Progress not verified |
| Out of sequence | Did work start before its link allowed? | The plan no longer matches the site |
| Resources | Can the crews and plant shown do the work? | Duration not supported |
| Names | Does each name say work, element and location? | Site cannot use it |
| Scope | Are design, approvals, procurement, access, testing and handover included? | The plan starts too late or ends too early |

Published guides use screening limits for many of these checks. A limit starts a question. It never passes or fails a schedule alone. Use the limits in the contract when it has them.

## Read the driving chain

Follow the chain backwards from the finish. For each step say the activity name, WBS name, link and reason. Stop where a date limit, the data date or missing logic begins, and report that point. Test it with the site team: would a lost day here really move the finish?

## Report

Meaning in three lines, data date, forecast finish, driving chain by name, the issues that affect the finish first, questions for the planner, and what the file could not show. Float and critical status do not show who caused a delay.
