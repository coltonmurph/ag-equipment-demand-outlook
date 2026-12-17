

DECISIONS
 · MD
# Decisions
 
What I chose at each step, and why.
 
## Framing
| Decision | Choice | Why |
|---|---|---|
| Target | FRED `A33AVS` (farm machinery shipments), seasonally adjusted, deflated | Longest free monthly series. Deflating removes price inflation; seasonal adjustment removes planting/harvest spikes |
| Horizon | 6 months | Roughly how far ahead factories plan production and dealers place big orders |
| Baseline | Naive: the latest value held flat | A model has to beat this to count |
| Audience | Hypothetical market-planning team at an equipment maker | Gives the forecast a real decision to answer |
| Deflator | `PCU333111333111P` (farm machinery PPI, primary products, Dec 1982 = 100) | Closest price match to the machinery itself |
| Interest rate | `MPRIME` (monthly bank prime loan rate) | Many farm loans are priced off prime, and it's monthly like the other data |
 
## Data ingestion
| Decision | Choice | Why |
|---|---|---|
| FRED pulls | Full history every run, one file per series, overwritten | The data is small and past months get revised. Full pulls catch revisions and keep runs repeatable |
| NASS pull | Corn + soybeans, national, monthly, `$ / BU`, 1992 on | Matches the target's 1992 start, about 400 rows per crop. The unit filter drops "percent of parity" rows |
| ERS file | Latest full-release zip committed; the extracted 106 MB CSV is gitignored | The CSV is over GitHub's 100 MB limit, so it's re-downloaded each run |
| Purdue source | Survey History xlsx, not the PDF | The PDF's newest page is an image that can't be read as text |
| Raw data | Committed to the repo, with a source prefix in each file name (`fred_`, `nass_`, ...) | Visitors can see exactly what the pipeline pulls, and git history tracks revisions |
| Release URLs | ERS and Purdue links updated by hand for now | Each release gets a new link. Auto-finding the newest one is a future upgrade |
| API keys | In `.env` locally (gitignored), GitHub secrets in Actions | Keys never touch the public repo |
 
## Data model
| Decision | Choice | Why |
|---|---|---|
| Database | DuckDB | Free, no server, real SQL, and it runs inside GitHub Actions |
| Structure | Staging → intermediate → star schema (`fact_indicator_monthly`, `dim_indicator`, `dim_date`) → `model_monthly` | Clean layers, easy to test, and the star schema maps straight into Power BI |
| Farm income | Point-in-time ERS archive with an as-of join; each release counts as known the month after it's published | Avoids leakage: the model only sees the estimate that existed at the time |
| Tests | SQL tests that return rows only on failure; any failure stops the build | Bad data never reaches the model or the dashboard |
 
## Modeling
| Decision | Choice | Why |
|---|---|---|
| Backtest | Rolling origin from 2006: train through month T, forecast T+1 to T+6, roll forward | Mimics real forecasting. No shuffled rows and no peeking at the future |
| Models tested | Naive, SARIMAX(1,1,1) with lagged indicators, gradient boosting, ridge | A range from simple to flexible, all judged against the same baseline |
| Monthly results | Naive 6.1% → 12.7% MAPE (1 to 6 months); SARIMAX 6.2% → 13.1%; gradient boosting 6.8% → 13.7% | Reported as is. Month-to-month noise dominates, and naive is hard to beat |
| 6-month-average target | Next 6-month average vs. naive (last 3-month average held flat), plus up/down accuracy | Production is planned by season, not single months. Naive still won (8.6% MAPE, 62% direction) |
| SARIMAX coefficients | Net farm income (lead 8) significant and positive (p < 0.001); soybeans (p = 0.23) and corn (p = 0.61) not | Crop prices seem to work mostly *through* farm income |
| Purdue sentiment | Tested on 2019+ only: improved ridge (8.1% → 7.6%) but still behind naive (6.7%) | Kept out of the main model because of the short history; reported as a finding |
| Final forecast | Naive 6-month outlook, with an error band from backtest MAPE | Nothing beat it out of sample |
| What-If page | SARIMAX farm income effect shown as an illustrative sensitivity, with its 95% range | A real, significant historical relationship, but it didn't improve accuracy, so it's labeled "not a forecast" |
 
## Automation
| Decision | Choice | Why |
|---|---|---|
| Scheduler | GitHub Actions, the 10th of each month, plus a manual "Run workflow" button | By the 10th, FRED and NASS have posted the prior month |
| Failure handling | Each source logs its errors and keeps going; `run_all` and `build_db.py` exit with an error if anything failed | One bad series doesn't skip the others, but the run still turns red and commits nothing |
| Modeling in automation | Notebook logic moved into `models/train.py`, with paths relative to the repo root | Notebooks are for research; scripts run reliably anywhere |
| Exports | `export.py` writes sorted CSVs to `data/outputs/` | A fixed sort order means git only shows real changes |
| Dependencies | Slim pinned `requirements.txt` for the pipeline; full environment in `requirements-dev.txt` | Faster, more reliable installs in Actions |
 
## Dashboard
| Decision | Choice | Why |
|---|---|---|
| Tool | Power BI Desktop | Matches the Microsoft BI stack common at equipment makers |
| Data source | CSVs loaded from raw GitHub URLs | A refresh picks up the bot's monthly update with no manual steps |
| Calendar | Daily `DimCalendar` table built in DAX | Power BI's time functions need a continuous daily date table; `dim_date` is monthly |
| "vs. peak" card | Compared to the best 12-month average (2013–14), not a single month | One spike month overstated the drop |
| Pages | Market Pulse, Leading Indicators, Forecast, What-If, Cat View | Each page answers one question |
| Sharing | Screenshots + walkthrough video in the README; report file in `powerbi/` | The university account blocks Power BI's public "Publish to web" |