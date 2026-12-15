create or replace table fact_indicator_monthly as
select date,value,series_id, 'fred' as source from stg_fred
union all
select date,value,series_id, 'nass' as source from stg_nass
union all
select date,value,series_id, 'purdue' as source from stg_purdue
union all
select date,value,series_id, 'ers' as source from int_ers_asof
