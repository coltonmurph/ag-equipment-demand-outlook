# Ag Equipment Demand Outlook
## Where is U.S. farm equipment demand heading over the next 6 months, and which signals call the turn?

An automated pipeline that tracks farm economy indicators, forecast U.S. farm machinery shipments 6 months ahead, and feeds a Power BI dashboard

### Work in Progress

## The Business Problem
Equipment manufactures like AGCO, John Deere and Caterpillar have to lock in prodcution and dealer inventory months before machines are sold. Build too much and machines sit on lots. Build too little and sales go to competitors.

This project looks to solve the problem: If youre setting next seasons production, what does the farm economy say demand will look like in 6 months.

(Independent Project)

### Approach
1. Ingest public data from FRED, USDA NASS, USDA ERS and the Purdue/CME Ag Economy Barometer with Python

2. Model it into clean monthly tables in DuckDB

3. Analyze which indicators leadshipments and by how many months

4. Forecast shipments 6 months ahead tested on a baseline of previous sales.

5. Automate monthly refreshes with GitHub Actions

6. Visualize results in Power BI

## Hypotheses
1. Net Farm income leads machinery shipments, by roughly 6 months.

2. Grain prices(corn,soybeans) lead shipments by a few months.

3. Rising interest rates lead shipments down by a few months.

4. Farmer sentiment leads shipment by about 3 months.

5. High factory inventories lead shipments down.

## Data Sources

FRED - https://fred.stlouisfed.org/

USDA NASS Quick Stats - https://quickstats.nass.usda.gov/

USDA ERS - https://ers.usda.gov/data-products/farm-income-and-wealth-statistics

Purdue/CME Ag Economy Barometer - https://ag.purdue.edu/commercialag/ageconomybarometer/

Tech Stack - Python(requests, pandas, statsmodels, sckit-learn), DuckDB, GitHub Actions, Power BI

## Key Findings 
coming soon!

