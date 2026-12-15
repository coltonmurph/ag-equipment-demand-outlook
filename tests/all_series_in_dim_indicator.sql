SELECT DISTINCT f.series_id
FROM fact_indicator_monthly f
LEFT JOIN dim_indicator d ON f.series_id = d.series_id
WHERE d.series_id IS NULL