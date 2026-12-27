E-Commerce Sales & Customer Analytics

A reproducible analytics case study using 3,600 simulated unique orders over six months. Includes deliberate duplicates and invalid quantities, data cleaning, SQL aggregation, customer segmentation and an offline interactive dashboard.

Business questions
Which channels drive recognized sales? Where are refunds concentrated? How do customers differ by frequency? What should a business investigate next?

Run
Python 3.11+, standard library only.
```bash
python analyze.py
python -m unittest discover -s tests -v
```
Open [outputs/dashboard.html](outputs/dashboard.html) directly in a browser. Filter by month, channel and category. [Executive summary](outputs/executive_summary.md) includes quantitative findings, limitations and suggested next steps.

- data/orders_raw.csv / orders_clean.csv — source and validated data
- sql/analysis.sql — monthly, channel and customer-level SQL
- outputs/ — dashboard, CSV summaries, rejected records and decision memo
- [Power BI build guide and DAX](docs/power_bi.md) — optional recreation

Data definitions
One row per order, simulated customer ID, order date, channel, category, quantity, unit price, unit cost and status. Net sales = quantity × unit price for completed orders only. Gross profit = quantity × (unit price − unit cost) for completed orders only. Refund rate = refunded orders / every placed order. All money is fictional USD. Frequency is completed orders per customer; segment thresholds are analyst assumptions (1, 2–4, 5+).

All data is generated locally from a fixed seed. No claim about real retailers, causal effects or actual working experience is made.

Optional pandas exploration
Install `pip install -r requirements.txt` and run `python pandas_review.py` to reconcile SQL totals independently and regenerate the chart.

![Pandas exploratory results](outputs/eda_summary.png)

Portfolio provenance
AI-assisted educational case study. Review the code, assumptions, and results before presenting it. No claim of client work or real deployment is made.

Optional dashboard logic test (Node.js): `node tests/dashboard_check.cjs`. Tests run against a mocked DOM, not a rendered browser.
