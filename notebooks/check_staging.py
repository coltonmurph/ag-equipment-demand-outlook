import duckdb

con = duckdb.connect("data/warehouse.duckdb")

for table in ["stg_fred", "stg_nass", "stg_purdue", "stg_ers"]:
    print(f"--- {table} ---")
    con.sql(f"""
        SELECT series_id,
               COUNT(*)                AS rows,
               MIN(date)               AS start_date,
               MAX(date)               AS end_date,
               COUNT(*) - COUNT(value) AS missing_values,
               COUNT(*) - COUNT(date)  AS missing_dates
        FROM {table}
        GROUP BY series_id
        ORDER BY series_id
    """).show(max_width=250)


print("--- duplicate check: fact_indicator_monthly ---")
con.sql("""
    SELECT series_id, date, COUNT(*) AS copies
    FROM fact_indicator_monthly
    GROUP BY series_id, date
    HAVING COUNT(*) > 1
""").show(max_width=250)

con.sql("""
    SELECT DISTINCT f.series_id
    FROM fact_indicator_monthly f
    LEFT JOIN dim_indicator d ON f.series_id = d.series_id
    WHERE d.series_id IS NULL
""").show()

con.sql("""
    SELECT DISTINCT f.date
    FROM fact_indicator_monthly f
    LEFT JOIN dim_date d ON f.date = d.date
    WHERE d.date IS NULL
""").show()
con.close()