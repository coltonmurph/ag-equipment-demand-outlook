create or replace table stg_ers as
select
    make_date(cast(Year as integer), 1, 1) as date,
    try_cast(Amount as double)             as value,
    'net_farm_income'                      as series_id
from read_csv_auto('data/raw/ers/December-2-2026-release.csv',
                   encoding = 'latin-1', header = true)
where VariableDescriptionTotal = 'Net farm income'
  and State = 'US'