# Input contract

Use a contemporaneous snapshot. The review date is the start of the remaining schedule and the cut-off for overdue items. It does not reconstruct earlier register states. Project data stays in local files when running the command line tools. An agent host may transmit context under its own settings.

## Common rules

- Copy the [examples](../examples/cedar-quay/) or run `python icpp.py init private/job`. Populate at least one row in every register you intend to review.
- Provide UTF-8 CSV, optionally with a byte order mark. Use a comma delimiter and the exact headers below. Header order may vary. Quote text containing commas. Blank lines are skipped. Surrounding cell whitespace is trimmed.
- The first character of an ID must be an ASCII letter or digit. Subsequent characters can also include dots, underscores, slashes and hyphens. Use at most 80 characters. IDs are unique within each file, ignoring case. Preserve revision labels and leading zeroes as text.
- Use YYYY-MM-DD dates, lowercase status values and role names in the owner column. A reference is an identifier or file location supplied by the team. Checks do not fetch or verify referenced files.
- Invalid input stops a combined review. Use `--only` for a single prepared register. Output formats are `text`, `md`, `json` and `html`. With `--out` the parent directory must exist and the destination must be new. JSON includes the complete calculated values, while the other formats summarise them.

## Decisions

`decisions.csv`: `id,decision,owner,due,affected,status,evidence`

Use `open` or `decided`. Decisions made require evidence. Open items are late after the due date. The queue excludes decided items and sorts open items by due date.

## Drawings

`drawings.csv`: `id,area,authorised,held,purpose,owner`

Supply one row per copy checked. Include the zone in the ID if needed. A missing revision, a case-sensitive mismatch or a purpose other than `construction` creates an exception. Other permitted purposes are `review` and `withdrawn`. Check revision authority and matching transmittals separately.

## Costs

`costs.csv`: `id,package,owner,currency,budget,changes,incurred,remaining,pending`

Studio also reads two inputs that are not registers. A **Primavera P6 file** (`.xer`) needs no preparation. Add an earlier version to see what changed. A **rate file** (CSV or XLSX) needs headings for unit, output or labour hours, and cost. Useful extra headings are id, item, crew, persons, hours, material, equipment, total, price, currency, base date, location, source and quantity. Use only cost data that you may use.

Use a single three-letter uppercase currency per file. Amounts in SAR also show US dollars at the official fixed rate of 3.75. Other currencies appear as entered, because their rates move. Enter plain decimal values with at most 16 integer digits and two decimal places. No currency signs, thousands separators, exponents or empty amounts. Confirm currency precision and tax treatment before use. Original and approved budgets and remaining work must be nonnegative. Credits and omissions may be signed.

| Measure | Calculation |
| --- | --- |
| Approved budget | Original budget plus approved changes |
| Forecast | Incurred cost including accruals plus remaining cost including open commitments |
| Variance | Forecast minus approved budget. Positive means over budget. |
| Scenario | Forecast plus pending exposure excluded from the forecast |

Never add the full order book to a remaining cost that already includes those orders. Review a row when over budget or carrying any pending exposure. The check cannot identify duplicate scope across different cost codes.

## Activities

`activities.csv`: `id,task,owner,days,after`

Include remaining work only. Use zero to 99,999 whole calendar days, zero for a milestone. In `after`, separate exact predecessor IDs with spaces. Leave it empty for an activity ready at the start. Duplicate links, missing activities and cycles are errors.

The forward pass uses the maximum predecessor finish. The backward pass uses the minimum successor latest start. All terminal activities share one project finish. Total float is latest start minus earliest start. The finish date is an exclusive boundary. A one-day task starting 15 June finishes at the start of 16 June.

This check handles finish-to-start dependencies with zero lag. It omits working calendars, external constraints, resource levelling, actual progress, other relationship types and imposed milestones. Zero float calls attention to a driving activity. It does not establish delay or entitlement.

## Field

`field.csv`: `id,subject,owner,due,status,evidence`

Use `open` or `closed`. Late, due today and closed without evidence each trigger a review. Other items are shown for context. Escalate urgent concerns through site procedures irrespective of these dates.

## Handover

`handover.csv`: `id,system,document,owner,status,evidence`

Use one row per required record. Allowed statuses are `missing`, `submitted`, `returned` and `accepted`. Only accepted entries with a reference count toward completeness. System names group exactly. An omitted requirement is invisible to the check. Validate the denominator against the contract first.

## Separate templates

[Project records](../templates/records.csv), [team assessments](../templates/competencies.csv) and [blank logs](../templates/logs/) are editable working aids. Their columns differ from the six CLI input schemas. Map them deliberately before import.

## Draw the remaining-work chart

Save a JSON review containing the controls section. The chart generator writes a new SVG. It uses D0 for the start, orange bars for zero float, green bars for positive float and a dashed extension for available float. Milestones appear as diamonds. Labels are shortened to fit. Use the JSON for full identifiers, exact dates and calculated float.

```sh
python icpp.py demo --format json --out sample.json
python tools/schedule_chart.py sample.json sample.svg
```

[See the example chart](../examples/sequence.svg).
