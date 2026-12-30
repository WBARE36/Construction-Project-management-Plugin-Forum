# Pilot example · Weekly field review

**Decision** · Which site records need an answer, and which need proof of closure?

This is a proposed paid engagement illustrated with the fictional Cedar Quay Clinic project. You can run the example yourself. A pilot adapts the review to your team’s export and reporting process.

## What to bring

A brief description of the meeting, the person who makes the decision and a fictional export with the same column names as your register. Do not send client records, contracts or drawings in a public issue.

## What we would deliver

| Item | How your team could check it |
| --- | --- |
| Field map | Every required input has a source column or a documented gap. Revision labels and IDs survive the import. |
| Reusable check | Run the same file twice for the agreed date and compare the results. Invalid data should produce a useful error. |
| Meeting report | Trace each exception to a record ID, owner, date and reason. Late answers are separate from missing closure evidence. |
| Handover session | A nominated user runs the check on a second fictional export and explains the exceptions without assistance. |

## Try the acceptance test

Use the [four sample rows](../examples/cedar-quay/field.csv) with a cut-off of 15 June 2026. From the project root run the following command.

```sh
python pourframe.py report examples/cedar-quay --only field --as-of 2026-06-15
```

| Record | Expected result | Who checks it |
| --- | --- | --- |
| RFI-17 | Open and two days late | MEP lead |
| NCR-03 | Marked closed, with no evidence reference | Quality lead |
| SUB-12 | Upcoming, due 19 June | Architect |
| ITP-02 | Closed with reference INS-32 | Site engineer |

Two records should be flagged. In a private copy, add a fictional evidence reference to NCR-03 and rerun. Only RFI-17 should still be flagged. The team must inspect the evidence itself before accepting closure.

## Agree the scope

A first pilot covers one register, one agreed file format and one recurring decision. Confirm the fee, timing, data handling, review owner, acceptance criteria and ownership of custom deliverables before starting. Live integration, automated notices and changes to source systems require separate decisions.

[Discuss a field pilot with Wahid Billah](mailto:wahidbillah.edu@gmail.com?subject=Pourframe%20%7C%20Field%20review%20pilot) · [Explore other collaborations](../COLLABORATE.md)
