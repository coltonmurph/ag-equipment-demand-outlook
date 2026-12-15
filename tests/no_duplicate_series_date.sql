SELECT series_id, date, COUNT(*) AS copies
FROM fact_indicator_monthly
GROUP BY series_id, date
HAVING COUNT(*) > 1