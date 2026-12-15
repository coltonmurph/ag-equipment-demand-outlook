SELECT 'A33AVS has no values' AS problem
WHERE (SELECT COUNT(value) FROM fact_indicator_monthly WHERE series_id = 'A33AVS') = 0