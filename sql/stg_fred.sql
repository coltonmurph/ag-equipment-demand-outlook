
create or replace table stg_fred as
with obs as (select unnest(observations, recursive := true), filename from read_json_auto('data/raw/fred_*.json', filename = True))

select cast(date AS DATE) as date, TRY_CAST(value as DOUBLE) as value, replace(split_part(filename, '_', 2), '.json', '') as series_id from obs


