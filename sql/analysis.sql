-- Monthly trend: net sales, contribution, recognized orders
SELECT substr(order_date,1,7) AS month, COUNT(*) AS placed_orders,
       SUM(status='completed') AS completed_orders,
       ROUND(SUM(net_sales),2) AS net_sales, ROUND(SUM(gross_profit),2) AS gross_profit
FROM orders GROUP BY month ORDER BY month;

-- Channel performance
SELECT channel, COUNT(*) AS placed_orders, SUM(status='completed') AS completed_orders,
       ROUND(100.0*SUM(status='refunded')/COUNT(*),2) AS refund_rate_pct,
       ROUND(SUM(net_sales),2) AS net_sales, ROUND(SUM(gross_profit),2) AS gross_profit
FROM orders GROUP BY channel ORDER BY net_sales DESC;

-- Customer segmentation, based only on realized orders
SELECT customer_id, COUNT(*) AS frequency, ROUND(SUM(net_sales),2) AS monetary,
       MAX(order_date) AS last_order_date,
       CAST(julianday('2026-07-01')-julianday(MAX(order_date)) AS INTEGER) AS recency_days,
       CASE WHEN COUNT(*)>=5 THEN 'Loyal' WHEN COUNT(*)>=2 THEN 'Returning' ELSE 'One-time' END AS segment
FROM orders WHERE status='completed' GROUP BY customer_id ORDER BY monetary DESC;
