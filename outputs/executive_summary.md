# Executive analysis | Jan–Jun 2026

All values are synthetic and denominated in fictional USD for demonstration.

## Quality and KPIs
- Raw rows: 3,637; accepted unique orders: 3,600; rejected: 37 (duplicates and invalid quantities).
- Completed orders: 3,174 (88.2%); refund rate: 6.1% of placed orders.
- Net sales: $787,460.00; simplified gross profit: $290,000.36; gross margin: 36.8%.
- Average realized order value: $248.10.
- Customer segments (completed orders only): {'Loyal': 286, 'Returning': 437, 'One-time': 67}.

## Findings and actions
1. **Web** leads net sales ($328,217.00). Review channel conversion efficiency with real traffic and acquisition-cost data before increasing budget.
2. **Marketplace** has the highest refund rate (12.67%). In a real deployment, inspect return reasons and fulfillment quality by category. The simulated generator deliberately gives Marketplace a higher refund propensity; this is not a discovery about actual customers.
3. **2026-04** has the highest total net sales. Validate day-normalized trends before claiming seasonality.
4. Test repeat-customer programs using the defined segments, but measure incrementality with an appropriately designed experiment.

## Limitations
Synthetic observations are not evidence of actual business performance. Refunds and cancellations contribute zero recognized sales and profit; shipping, return logistics, marketing spend, partial refunds and taxes are excluded. Gross profit is simplified item margin, not operating profit.
