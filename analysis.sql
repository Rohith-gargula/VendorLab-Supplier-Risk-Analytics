-- Count each delivery once. Preserve all line values in integer cents.
CREATE VIEW deliveries AS
WITH grouped AS (
 SELECT shipment,vendor,country,COUNT(*) AS lines,SUM(cents) AS cents,
 min(due) AS due,max(due) AS last_due,actual,
 CASE WHEN vendor='SCMS from RDC' THEN 'Distribution centre' ELSE 'Vendor' END AS channel
 FROM items GROUP BY shipment,vendor,country,actual
)
SELECT *,CASE WHEN due=last_due THEN CAST(julianday(actual)-julianday(due) AS INTEGER) END AS days_delta
FROM grouped;
CREATE VIEW scorecard AS
SELECT vendor,channel,count(*) AS shipments,count(days_delta) AS assessed,
 sum(days_delta>0) AS late,sum(days_delta>14) AS severe,
 round(sum(cents)/100.0,2) AS usd,
 round(sum(CASE WHEN days_delta>0 THEN cents ELSE 0 END)/100.0,2) AS late_usd,
 round(100.0*sum(days_delta<=0)/count(days_delta),2) AS on_time_pct
FROM deliveries GROUP BY vendor,channel ORDER BY late_usd DESC;
