# Test report

Last run: 31 December 2026. This page separates what was measured from what was not.

## Real drawing set

A private residential project in two PDFs, 70 pages in total, with architectural and structural sheets. ICPP's author supplied the files for testing. The files, names, address and images are not published.

| Measure | Result | How it was checked |
| --- | --- | --- |
| Pages read | 70 of 70 processed, 2 without text | Page count |
| Sheet numbers read from title blocks | 53 of 53 correct, on 52 pages | Compared with a separate text extraction and the page images |
| Pages without a title block reported | 18 of 18 | Same comparison |
| Located findings | 26 | Each has a file, page and next step |
| Clear false alarms among the findings | 0 | Each quoted text exists on the cited page |
| Time | About 29 seconds | One ordinary cloud computer |

Found in the set: one page with two title blocks, a sheet series reused by two disciplines, six repeated sheet numbers, architectural sheets with a structural prefix, no revision field on any numbered page, 11 unfinished notes, one door tag with two sizes, and the codes cited on the sheets.

Not found by the audit, seen by a person: one sheet crossed out by hand, two different building layouts in one PDF, and spelling mistakes in titles. The [drawing set reference](../plugins/icpp-design/skills/sheet-index/references/drawing-set.md) asks a reviewer to check the first two.

The rules were adjusted while working on this set, so the result shows that the method works on a real project. It is not an accuracy rate for other projects.

## Contract screen

| Text | Expected risk cues found | Extra cues |
| --- | --- | --- |
| [Fictional subcontract](../examples/precon/Subcontract-draft.txt) with ten planted risks | 10 of 10 | 0 |
| Second fictional text with different wording and three planted risks | 3 of 3 | 0 |
| Ordinary site prose | None expected, none returned | 0 |

Both contracts were written for ICPP and the rules were developed with them. **The screen has not yet been measured on real signed contracts.**

## Schedule and rate checks

Tested with fictional files that contain planted problems.

| File | Planted problems found | Other issues reported |
| --- | --- | --- |
| [Schedule update](../examples/precon/Schedule-update.xer) against its [baseline](../examples/precon/Schedule-baseline.xer) | Missing successor, out of sequence work, negative float, long activity, added work, moved milestone, lost float | Date limit, high float, no holidays entered. All three are true of the file. |
| [Rate file](../examples/precon/Rates-sample.csv) with ten rates | Wrong total, wrong labour hours, price below cost, odd hourly cost, missing source, unknown unit | 0 |

Working days are calculated from the calendar inside the file. The tests confirm that each planned duration equals the working time between its dates.

## Behaviour cases

These cases run automatically on every change. The approach follows a simple rule from [harness-aware plugin evaluation](https://developers.openai.com/cookbook/examples/partners/harness_aware_plugin_evals/readme): grade what the tool actually did, case by case, and test each host separately.

| Case | Graded on |
| --- | --- |
| One-word request | Correct workflow selected, and nothing extra |
| Drawing PDF with no register | Findings with page and mark, and a register file |
| Contract text | Risk cues, located terms and a list of terms not found |
| Missing or damaged input | A gap is reported and no conclusion is given |
| Changed source or output | Verification fails |
| Unsupported draft statement | Rejected when the quotation or file fingerprint does not match |
| Network blocked | Full demo completes |
| Individual plugin ZIP | Installs its own files and runs alone |
| Python 3.10, 3.12 and 3.14 on Windows and Linux | Same expected results |

Run them yourself:

```sh
python -m pip install -r requirements.txt
python -B -m unittest discover -s tests -v
```

## Not tested

- Live answer quality and workflow selection by each AI model. Results depend on the host and model. Use the [review prompts](evaluation.md) in your own host.
- Scanned drawing sets, other languages and title blocks in unusual positions.
- Independent use by a project team. [Tell us what you find](https://github.com/WBARE36/Construction-Project-management-Plugins/issues).
