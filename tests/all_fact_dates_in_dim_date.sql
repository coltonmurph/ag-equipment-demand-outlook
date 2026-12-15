SELECT DISTINCT f.date
FROM fact_indicator_monthly f
LEFT JOIN dim_date d ON f.date = d.date
WHERE d.date IS NULL