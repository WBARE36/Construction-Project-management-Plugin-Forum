# Construction Cost Control and Quantity Surveying

Construction cost control: estimates, BOQ and rate reviews, bid tabs, payment applications, change orders and forecasts. Every workflow confirms the governing standards first ([STANDARDS.md](STANDARDS.md)) and covers every CSI MasterFormat division ([TRADES.md](TRADES.md)).

> Reconcile the forecast and show pending changes separately.

For one-word requests, Excel reports and marked drawings, open the full ICPP Studio checkout. This individual plugin provides guided instructions and one register check.

For a local example, open [cost-forecast](skills/cost-forecast/SKILL.md). The script uses Python’s standard library. The remaining skills guide an agent through an evidence review. Use approved or fictional inputs and have the responsible professional verify the result.

| Skill | Use it to |
|---|---|
| [rate-review](skills/rate-review/SKILL.md) | Rebuild construction unit rates and identify implausible allowances. |
| [quantity-review](skills/quantity-review/SKILL.md) | Check a quantity takeoff before issue for pricing. |
| [change-price](skills/change-price/SKILL.md) | Prepare the pricing narrative and build-up for a proposed variation. |
| [contract-matrix](skills/contract-matrix/SKILL.md) | Review an executed agreement for operational duties and contract risks. |
| [event-notice](skills/event-notice/SKILL.md) | Draft a fact-based event notice for authorised contractual review. |
| [cost-forecast](skills/cost-forecast/SKILL.md) | Reconcile forecast final cost to approved budget by work package. |
| [payment-review](skills/payment-review/SKILL.md) | Check a payment application against measured progress and earlier certificates. |
| [trade-gaps](skills/trade-gaps/SKILL.md) | Compare subcontract scope coverage and identify unpriced interfaces. |
| [supplier-review](skills/supplier-review/SKILL.md) | Screen suppliers against stated prequalification criteria. |
| [job-cost-audit](skills/job-cost-audit/SKILL.md) | Audit an exported job-cost ledger with reproducible calculations. |
| [cash-bridge](skills/cash-bridge/SKILL.md) | Reconcile cost exposure, invoicing, certificates and project cash timing. |
| [bid-tab](skills/bid-tab/SKILL.md) | Tabulate competing construction bids on a like-for-like basis. |
| [award-review](skills/award-review/SKILL.md) | Evaluate a tender using the issued criteria and verified commercial comparison. |
| [subcontract-brief](skills/subcontract-brief/SKILL.md) | Prepare a subcontract drafting brief after a documented award decision. |
| [supply-tracker](skills/supply-tracker/SKILL.md) | Work backwards from installation to procurement, review and delivery deadlines. |

[See the cost forecast example](https://github.com/WBARE36/Construction-Project-management-Plugin-Forum/blob/main/docs/construction-cost-forecast.html)

## Work with Wahid Billah

This general-purpose plugin can be tailored to your team. To discuss a custom plugin, paid pilot or workshop for cost forecasts and change registers, [email Wahid](mailto:wahidbillah.edu@gmail.com?subject=ICPP%20%7C%20Custom%20Commercial%20plugin) or [discuss a public idea on GitHub](https://github.com/WBARE36/Construction-Project-management-Plugin-Forum/issues/new?template=collaboration.yml). Use a fictional example.

[Collaboration options](https://github.com/WBARE36/Construction-Project-management-Plugin-Forum/blob/main/COLLABORATE.md) · [LinkedIn](https://sa.linkedin.com/in/wahid-billah-asif-76456b241) · [Google Scholar](https://scholar.google.com/citations?user=4LD5hnUAAAAJ&hl=en) · [License](LICENSE) · [Notice](NOTICE.md)

## Consistent Excel format

Use the [reporting rules](OUTPUT.md). Each finding includes a confidence score and reason, its source and any assumptions. The register check can write a workbook directly.

```sh
python skills/cost-forecast/scripts/check.py skills/cost-forecast/examples/costs.csv --as-of 2026-06-15 --xlsx ICPP-Review.xlsx
```
