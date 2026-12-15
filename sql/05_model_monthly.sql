create or replace table model_monthly as
with wide as (
    pivot (
        select date, series_id, value
        from fact_indicator_monthly
        where date >= date '1992-01-01'
    )
    on series_id
    using first(value)
    group by date
)
select
    *,
    A33AVS / PCU333111333111P * 100 as A33AVS_real   -- shipments in Dec-1982 dollars
from wide
order by date