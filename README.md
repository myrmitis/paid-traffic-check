# Click Ledger · paid traffic check

**Would you raise the budget if your ads returned $1.50 per dollar?** The store below would lose $40. A team purchase inflated its receipts, but the processing fees still cost real money.

Check a campaign from a local CSV. No dependencies beyond Python 3.10+, no API keys, no trackers, no uploads. Prefer not to use a terminal? [Use the five-field worksheet](https://myrmitis.com/traffic-review) or [read the two-page review](https://myrmitis.com/click-ledger-sample.pdf).

## Try two synthetic cases

Download the repository and run these in its folder:

```sh
python3 check.py demo/internal.csv
python3 check.py demo/campaign.csv
```

| Metric | A team purchase | The worked review |
|---|---:|---:|
| Ad spend | $400 | $600 |
| Receipts after refunds, excluding tax | $600 | $900 |
| Less internal receipts | $100 | $0 |
| Less processing and direct costs | $140 | $390 |
| After ads, before overhead | **−$40** | **−$90** |
| Outside orders | 5 | 6 |
| Observed cost per outside order | $80 | $100 |
| Break-even ad cost per outside order | $72 | $85 |

Counting the internal payment would make the first result look like **+$60**. In the second case, the platform counted eight conversions. Six fulfilled orders matched. That difference is a reason to check dates and attribution, not proof of a tracking error.

## Check your own figures

Copy the header of [demo/campaign.csv](demo/campaign.csv) into a new file **outside the repository**. Use one USD campaign, a single time zone and a closed period. Include a row per day. Group refunds and costs with their original orders. Avoid mixing different attribution windows.

| Column | Meaning |
|---|---|
| `date` | YYYY-MM-DD, unique and consecutive. Row order does not matter. |
| `ad_spend` | Actual media cost. |
| `reported_conversions` | Platform credits, up to two decimals. Not used as orders. |
| `orders` | All matched fulfilled paid orders, including internal ones; exclude fully reversed orders. |
| `internal_orders` | Subset belonging to the team, tests or unresolved internal matches. |
| `receipts` | Total matched sales after refunds, excluding tax, before fees. |
| `internal_receipts` | Internal subset of those receipts. Do not subtract it in advance. |
| `fees`, `direct_costs` | Actual processing fees and other direct costs respectively, including unrecovered costs of refunds or internal activity. |

Use plain non-negative numbers. No currency signs or thousands separators. Money takes up to two decimal places; order counts are whole numbers. Unknown is not zero. Resolve incomplete data before deciding. Never include personal details or transaction IDs. The tool validates arithmetic, not ownership, attribution or completeness.

```sh
python3 check.py /path/to/your/daily-totals.csv
python3 -m unittest -v
```

The ceiling is outside receipts less fees and direct costs, divided by outside orders, rounded down to cents. The order threshold uses the unrounded ratio and rounds up to whole orders. Both assume the same mix and unit economics. Neither is a forecast or a measure of net profit.

## Making a real budget decision?

If the arithmetic answers the question, use it for free. If you need to decide whether to raise spend, change checkout or pause, [Myrmitis offers one US $650 written review](https://myrmitis.com/traffic-review#review). We walk through one campaign and checkout, compare the aggregate figures, and deliver replacement copy, three prioritised changes and a recheck. You keep account access and implementation.

[Ask about fit by email](mailto:hello@myrmitis.com?subject=Click%20Ledger%20review&body=Public%20page%3A%20%0D%0ASpending%20decision%3A%20%0D%0ADecision%20date%3A%20%0D%0ASource%3A%20GitHub%20paid-traffic-check) with a public page and the spending decision. No files, logins or customer data. No payment on enquiry. We confirm scope, timing and terms before any commitment.
