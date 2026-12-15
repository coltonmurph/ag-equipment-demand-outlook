create or replace table dim_indicator as
select * from (values
    -- FRED: target
    ('A33AVS',          'Farm machinery shipments (SA)',                 'fred',   'Millions of dollars', 'monthly', true,  'target'),
    -- FRED: farm machinery indicators
    ('U33AVS',          'Farm machinery shipments (not SA)',             'fred',   'Millions of dollars', 'monthly', false, 'indicator'),
    ('A33ATI',          'Farm machinery inventories',                    'fred',   'Millions of dollars', 'monthly', true,  'indicator'),
    ('PCU333111333111P', 'Producer price index: farm machinery',          'fred',   'Index',               'monthly', false, 'deflator'),
    ('MPRIME',          'Bank prime loan rate',                          'fred',   'Percent',             'monthly', false, 'indicator'),
    -- FRED: Caterpillar view
    ('A33CNO',          'Construction machinery new orders',             'fred',   'Millions of dollars', 'monthly', true,  'cat'),
    ('A33DVS',          'Mining, oil & gas machinery shipments',         'fred',   'Millions of dollars', 'monthly', true,  'cat'),
    -- NASS: crop prices
    ('CORN',            'Corn price received',                           'nass',   'Dollars per bushel',  'monthly', false, 'indicator'),
    ('SOYBEANS',        'Soybean price received',                        'nass',   'Dollars per bushel',  'monthly', false, 'indicator'),
    -- Purdue: farmer sentiment
    ('barometer',                'Ag Economy Barometer',                 'purdue', 'Index',               'monthly', false, 'indicator'),
    ('current_conditions',       'Index of Current Conditions',          'purdue', 'Index',               'monthly', false, 'indicator'),
    ('future_expectations',      'Index of Future Expectations',         'purdue', 'Index',               'monthly', false, 'indicator'),
    ('capital_investment_index', 'Farm Capital Investment Index',        'purdue', 'Index',               'monthly', false, 'indicator'),
    -- ERS: farm income
    ('net_farm_income',          'U.S. net farm income',                 'ers',    'Thousands of dollars','annual',  false, 'indicator')
) as t(series_id, indicator_name, source, units, frequency, seasonally_adjusted, role)