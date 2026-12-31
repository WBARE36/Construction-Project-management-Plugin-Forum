# Cedar Quay Clinic

This project is fictional. The review date is 15 June 2026. Every figure below can be checked against [six small inputs](cedar-quay/).

## Reproduce the meeting

Run these commands from the project root. The second writes a new file and refuses to overwrite an existing one.

```sh
python icpp.py demo
python icpp.py demo --format html --out review.html
python icpp.py demo --format json
```

The [Markdown snapshot](report.md) and [HTML snapshot](report.html) are checked against the current code in the test suite. Download the HTML to use the review-only filter.

## Read the records together

1. DEC-04 in [decisions.csv](cedar-quay/decisions.csv) is due on 12 June. Ask the client PM who can decide the revised ceiling zone. Check the current drawing issue with the MEP lead.
2. [drawings.csv](cedar-quay/drawings.csv) shows C03 against C04. The [field register](cedar-quay/field.csv) shows an unanswered beam and duct query. The proximity suggests a coordination question. It does not prove a causal link.
3. The [cost register](cedar-quay/costs.csv) forecasts SAR 295,000 (USD 78,667) for fit-out and SAR 220,000 (USD 58,667) for mechanical. Together that is SAR 515,000 (USD 137,333). The approved total is SAR 500,000 (USD 133,333). Add the SAR 8,000 (USD 2,133) only for the pending scenario.
4. [The schedule](cedar-quay/activities.csv) runs A10 → A20 → A40 → A50. A30 can slip three days without changing the model finish. The model does not assign a cost or a delay claim.
5. Ask for evidence on NCR-03 and HO-03. A submitted functional test in [handover.csv](cedar-quay/handover.csv) still needs acceptance.

## Try a change

Copy the six CSV files into a new private folder. Change A10 from two days to four. Leave A30 unchanged. Run the following command with your copy.

```sh
python icpp.py report private/experiment --as-of 2026-06-15 --only controls
```

The finish boundary should move to 26 June, and A30 should now have five days of float. Restore the original duration before testing a different scenario.
