# Optional Power BI build guide
Import data/orders_clean.csv as Orders. Convert order_date to Date, quantity to Whole Number, and monetary fields to Decimal Number. Use the following DAX measures:

```dax
Placed Orders = COUNTROWS(Orders)
Completed Orders = CALCULATE([Placed Orders], Orders[status] = "completed")
Refunded Orders = CALCULATE([Placed Orders], Orders[status] = "refunded")
Net Sales = SUM(Orders[net_sales])
Gross Profit = SUM(Orders[gross_profit])
Gross Margin = DIVIDE([Gross Profit], [Net Sales])
Refund Rate = DIVIDE([Refunded Orders], [Placed Orders])
Average Order Value = DIVIDE([Net Sales], [Completed Orders])
```

Cards: Net Sales, Gross Profit, Completed Orders, Refund Rate. Line chart: order_date month and Net Sales. Channel bar chart: channel and Net Sales. Category table: category, Placed Orders, Refund Rate, Net Sales, Gross Profit. Slicers: order_date, category, channel. Cross-check totals against outputs/executive_summary.md. For refund rate, leave the status filter off or define a separate fixed-status denominator according to the intended policy.

No PBIX file is included; the offline HTML dashboard is runnable as delivered. DAX import/build steps are provided for Power BI Desktop and have not been executed there.
