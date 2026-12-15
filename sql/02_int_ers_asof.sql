create or replace table int_ers_asof as
with latest_year_per_release as (
    -- for each release, the most recent year it reported on
    select release_date, known_from, max(year) as year
    from stg_ers_vintages
    group by release_date, known_from
),
release_values as (
    -- that release's number for that year
    select l.release_date, l.known_from, l.year, v.value
    from latest_year_per_release l
    join stg_ers_vintages v
      on v.release_date = l.release_date and v.year = l.year
),
months as (
    select cast(unnest(generate_series(date '1978-01-01',
                                       date_trunc('month', current_date),
                                       interval 1 month)) as date) as date
)
select
    m.date,
    r.value,
    'net_farm_income' as series_id,
    r.release_date,          -- which release this came from
    r.year as income_year    -- which year the number is about
from months m
asof join release_values r
  on m.date >= r.known_from