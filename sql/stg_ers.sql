create or replace table stg_purdue as
with obs as (
    select
        make_date(cast(year as integer), list_position(['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'], month), 1) as date,
        barometer, current_conditions, future_expectations, capital_investment_index
    from read_csv_auto('data/raw/purdue_barometer.csv')
)
select *
from obs
unpivot (value for series_id in (barometer, current_conditions, future_expectations, capital_investment_index))





