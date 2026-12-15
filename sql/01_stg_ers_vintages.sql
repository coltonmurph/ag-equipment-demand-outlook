create or replace table stg_ers_vintages as
select
    make_date(
        release_year,
        list_position(['jan','feb','mar','apr','may','jun',
                       'jul','aug','sep','oct','nov','dec'], release_month),
        1
    ) + interval 1 month              as known_from,   -- treat a release as known starting the month after it's published
    make_date(
        release_year,
        list_position(['jan','feb','mar','apr','may','jun',
                       'jul','aug','sep','oct','nov','dec'], release_month),
        1
    )                                  as release_date,
    year,
    cast(amount as double)             as value
from read_csv_auto('data/raw/ers_archive/Farm-income-data-archive/archive.csv', header = true)
where item = 'nfi'
  and amount is not null