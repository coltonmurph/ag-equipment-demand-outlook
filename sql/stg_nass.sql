create or replace table stg_nass as
with obs as (select unnest(data, recursive := true), filename from read_json_auto('data/raw/nass_*.json', filename = True))

select make_date(year, list_position(['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC'], reference_period_desc),1) as date, TRY_CAST(replace(value, ',', '') as DOUBLE) as value, replace(split_part(filename, '_', 2), '.json', '') as series_id from obs




