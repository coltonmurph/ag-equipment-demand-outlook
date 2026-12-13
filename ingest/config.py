
# FRED API configuration
import os
from dotenv import load_dotenv
load_dotenv()
fred_api_key = os.getenv("fred_api_key")
fred_url = "https://api.stlouisfed.org/fred/series/observations"
fred_series = ["A33AVS", "A33ATI", "MPRIME", "A33CNO", "U33AVS", "A33DVS", "PCU333111333111P"]
raw_dir = "data/raw"


nass_api_key = os.getenv("nass_api_key")
nass_url = "https://quickstats.nass.usda.gov/api/api_GET"
nass_params = {
    "statisticcat_desc": "PRICE RECEIVED",
    "agg_level_desc": "NATIONAL",
    "unit_desc": "$ / BU",
    "freq_desc": "MONTHLY",
    "year__GE": "1992",
    "source_desc" : "SURVEY",
}
nass_crops = ["CORN", "SOYBEANS"]
raw_dir = "data/raw"