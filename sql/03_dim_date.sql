create or replace table dim_date as
with bounds as (
    select
        min(date)                                    as start_date,
        date_trunc('month', max(date)) + interval 24 month as end_date
    from fact_indicator_monthly
),
months as (
    select cast(unnest(generate_series(start_date, end_date, interval 1 month)) as date) as date
    from bounds
)
select
    date,
    year(date)                                as year,
    month(date)                               as month,
    strftime(date, '%b')                      as month_short,   -- Jan
    strftime(date, '%B')                      as month_name,    -- January
    quarter(date)                             as quarter,
    'Q' || quarter(date) || ' ' || year(date) as quarter_label, -- Q1 2026
    strftime(date, '%Y-%m')                   as year_month,    -- 2026-01
    date >= date '1992-01-01'                 as in_model_window
from months
order by date