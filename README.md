# Ag Equipment Demand Outlook
 
**Where is U.S. farm equipment demand heading over the next 6 months, and which signals call the turn?**
 
An automated pipeline that tracks farm-economy indicators, forecasts U.S. farm machinery shipments 6 months ahead, and feeds a 5-page Power BI dashboard. It refreshes itself every month with GitHub Actions.
 
▶️ **[60-second dashboard walkthrough](https://www.loom.com/share/81a6049e46904e28baeb03284afa808e)** · *Independent project*
 
![Market Pulse](docs/market-pulse.png)
 
---
 
## The business problem
Equipment makers like AGCO, John Deere and Caterpillar lock in production and dealer inventory months before machines sell. Build too much and machines sit on lots. Build too little and the sales go to competitors.
 
So the question this project answers: **if you're setting next season's production, what does the farm economy say demand will look like in 6 months?**
 
The audience is a hypothetical market-planning team at an equipment maker.
 
## Key findings
**1. Demand is deep in a downturn.** As of October 2026, real (inflation-adjusted) farm machinery shipments are **down 12.7% from a year ago** and **54% below the 2013–14 peak** (12-month average).
 
**2. Farmer sentiment moves first, but farm income is the signal that holds up.** Purdue's Farm Capital Investment Index leads shipments by about **15 months** (r = 0.56), but that series only goes back to 2015. Net farm income leads by about **8 months** (r = 0.37), and it stayed statistically significant in the forecasting model (p < 0.001).
 
**3. A simple forecast beat the complex ones.** Over 20 years of rolling backtests, a "recent level holds" baseline beat SARIMAX and gradient boosting at every horizon from 1 to 6 months. The indicators explain the *history* of shipments, but they didn't add accuracy on top of recent momentum.
 
**4. Farm income is a real but small lever.** Historically, a 5-point jump in farm income growth (say, +10% instead of +5%) went with about **+0.7%** higher shipments roughly 8 months later (95% range: 0.4–1.0%). Even a big swing moves shipments only a few percent, which is why it didn't improve the forecast.
 
**5. Ag is diverging from Caterpillar's core markets.** Since 2019, construction machinery orders are up about 55% and mining machinery shipments are back to 2019 levels, while farm machinery sits below 2019. Meanwhile farm income hit record highs in 2025–26 even as shipments fell, which breaks the usual pattern.
 
### Hypotheses: what held up
| # | Hypothesis | Result |
|---|---|---|
| 1 | Net farm income leads shipments by ~6 months | **Partly supported.** Leads by ~8 months (r = 0.37); significant in the model |
| 2 | Grain prices lead shipments by a few months | **Weak.** Soybeans 8 mo (r = 0.36), corn 13 mo (r = 0.29); neither significant once farm income is included |
| 3 | Rising interest rates lead shipments down | **Not supported.** Prime rate shows almost no relationship (r ≈ -0.08) |
| 4 | Farmer sentiment leads by ~3 months | **Supported, but much earlier:** 14–15 months (r ≈ 0.5–0.56); only 2015+ |
| 5 | High factory inventories lead shipments down | **Not supported.** Inventories move *with* shipments (lag 0), not ahead |
 
### Forecast accuracy (rolling backtest, 2006–2026)
| Model | MAPE, 1 mo ahead | MAPE, 6 mo ahead |
|---|---|---|
| **Naive (last value holds)** | **6.1%** | **12.7%** |
| SARIMAX + lagged indicators | 6.2% | 13.1% |
| Gradient boosting | 6.8% | 13.7% |
 
On the 6-month-average target, naive also won: 8.6% MAPE and 62% up/down accuracy, vs. ridge at 9.1% / 62% and gradient boosting at 9.5% / 59%. Adding Purdue sentiment improved ridge on 2019+ data (8.1% → 7.6%) but still trailed naive (6.7%).
 
**Current outlook:** about **$820M/month** (1982 dollars) over the next 6 months, with a typical miss of about ±13% at the 6-month mark.
 
## Dashboard
| Page | Question it answers |
|---|---|
| **Market Pulse** | Where is demand right now? |
| **Leading Indicators** | What moves before shipments, and by how much? |
| **Forecast** | What's the 6-month outlook, and how much can we trust it? |
| **What-If** | If farm income growth shifts, how much could shipments move? |
| **Cat View** | How do farm, construction and mining machinery compare? |
 
![Leading Indicators](docs/leading-indicators.png)
![Forecast](docs/forecast.png)
![What-If](docs/what-if.png)
![Cat View](docs/cat-view.png)
 
## How it works
```
FRED · USDA NASS · USDA ERS · Purdue/CME
        │  Python (ingest/)
        ▼
   data/raw/  ──►  DuckDB (sql/)  ──►  tests (tests/)
                        │
                        ▼
              models/train.py  ──►  export.py  ──►  data/outputs/*.csv  ──►  Power BI
```
1. **Ingest:** one Python script per source pulls the raw data and saves it as-is.
2. **Model:** SQL builds staging tables, a star schema (`fact_indicator_monthly`, `dim_indicator`, `dim_date`) and a monthly modeling table. Farm income is **point-in-time**: each month only sees the ERS estimate that had been published by then, so the model never peeks at revised numbers.
3. **Test:** SQL tests check for duplicates, missing dimensions and an empty target. Any failure stops the run.
4. **Forecast:** rolling-origin backtests (train through month T, forecast T+1…T+6, roll forward) for naive, SARIMAX, gradient boosting and ridge.
5. **Automate:** GitHub Actions runs everything on the 10th of each month and commits fresh outputs. If any source fails, the run turns red and nothing is committed.
6. **Visualize:** Power BI reads the output CSVs straight from GitHub, so a refresh picks up the latest month.
 
**Target:** FRED `A33AVS` (farm machinery shipments, seasonally adjusted), deflated by the farm machinery producer price index (`PCU333111333111P`, Dec 1982 = 100).
 
## Data sources
- [FRED](https://fred.stlouisfed.org/): machinery shipments, inventories, orders, PPI, prime rate
- [USDA NASS Quick Stats](https://quickstats.nass.usda.gov/): monthly corn and soybean prices received
- [USDA ERS](https://ers.usda.gov/data-products/farm-income-and-wealth-statistics): net farm income, including the forecast archive for point-in-time values
- [Purdue/CME Ag Economy Barometer](https://ag.purdue.edu/commercialag/ageconomybarometer/): farmer sentiment and the Farm Capital Investment Index
 
## Tech stack
Python (requests, pandas, statsmodels, scikit-learn) · DuckDB · SQL · GitHub Actions · Power BI (DAX)
 
## Run it yourself
```bash
git clone https://github.com/coltonmurph/ag-equipment-demand-outlook.git
cd ag-equipment-demand-outlook
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```
Create a `.env` file with free API keys from [FRED](https://fred.stlouisfed.org/docs/api/api_key.html) and [NASS](https://quickstats.nass.usda.gov/api):
```
fred_api_key=YOUR_KEY
nass_api_key=YOUR_KEY
```
Then run the pipeline:
```bash
python -m ingest.run_all   # pull raw data
python build_db.py         # build DuckDB + run tests
python models/train.py     # backtests, outlook, scenario grid
python export.py           # tables for Power BI
```
The report is in `powerbi/` (Power BI Desktop, Windows).
 
## Repo structure
```
ingest/            one script per data source + run_all.py
sql/               staging → intermediate → fact/dims → model table
tests/             SQL data tests (return rows only on failure)
models/train.py    backtests, final model, outlook, scenario grid
notebooks/         EDA and modeling research
data/raw/          raw pulls, saved as received
data/outputs/      CSVs that feed Power BI
powerbi/           the report
.github/workflows/ monthly refresh
```
 
## Limitations
- **Shipments ≠ U.S. demand.** The Census M3 data counts what U.S. factories ship: exports are in, imports are out.
- **Only farm income is point-in-time.** Other FRED series use today's revised values, not what was known at the time.
- **Purdue data starts in 2015,** so its strong lead comes from a short history.
- **The What-If page is illustrative.** It shows a historical relationship, not a forecast.
 
## What's next
- A **2027 recovery-probability model**: will the next 6 months beat the last 6? Logistic regression vs. a momentum baseline, scored with the Brier score
- Equipment unit data by horsepower class (AEM) and dealer sentiment
- Point-in-time versions of every indicator
 
See [decisions.md](decisions.md) for why each choice was made.