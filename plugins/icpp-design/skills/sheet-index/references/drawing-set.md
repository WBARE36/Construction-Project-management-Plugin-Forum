# Drawing set audit

Check that the set is complete and identifiable before anyone prices, coordinates or builds from it.

## Run the local audit

In a standalone plugin, run `python ../../sheets.py "drawings.pdf"` from this skill folder. Studio runs the same audit for a drawing request and saves `Sheet-Register.csv`. The audit reads searchable text. It does not read scans, measure geometry or judge the design.

| Check | What the audit reports | Why it matters |
| --- | --- | --- |
| Repeated number | Same sheet number on more than one page, with titles | Two crews can work from different sheets with one reference |
| Overlapping series | One prefix used by two files or disciplines | A reference such as S-05 no longer identifies one sheet |
| Numbering gap | Missing numbers inside a series | Sheets may be withdrawn, unissued or left out of the PDF |
| No sheet number | Pages without a readable title block | Loose details cannot be controlled or superseded |
| No revision | Numbered pages with no revision field | Nobody can prove which copy is current |
| Discipline prefix | Prefix that disagrees with the title | Filing and transmittals fail |
| Open notes | Text such as please provide, to be confirmed or hold | Design is unfinished at that point |
| Schedule tag | One tag with two sizes | Quantities and orders will be wrong |
| Standards cited | Codes and editions printed on sheets | Old or mixed editions need a decision |

## Then read the drawings

1. Compare the register with the issued drawing list and transmittal.
2. Confirm scale, units, north point, grid, level datum and issue purpose on each sheet.
3. Match grids and column positions between architecture and structure.
4. Follow each section mark and detail reference to its sheet. Record broken references.
5. Check that plans, sections, elevations and schedules agree on levels, openings and tags.
6. Look for sheets crossed out by hand. The text audit cannot see a drawn cross.
7. Separate two buildings or options that share one PDF.
8. List missing disciplines and packages against the scope.

## Report

Register, exceptions with page references, broken references, missing sheets, questions for the design lead and a clear statement of what the PDF could not show. Keep the original set unchanged.
