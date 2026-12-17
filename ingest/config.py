http_headers = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "}

# FRED API configuration
import os
from dotenv import load_dotenv
load_dotenv()
fred_api_key = os.getenv("fred_api_key")
fred_url = "https://api.stlouisfed.org/fred/series/observations"
fred_series = ["A33AVS", "A33ATI", "MPRIME", "A33CNO", "U33AVS", "A33DVS", "PCU333111333111P", "NOT_REAL"]
raw_dir = "data/raw"

# NASS API configuration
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

#ERS Data configuration
ers_url = "https://ers.usda.gov/media/30472/december-2-2026-release.zip"
ers_release_date = "2026-12-02"
raw_dir = "data/raw"
ers_archive_url = "https://ers.usda.gov/media/20807/ers-farm-income-and-wealth-statistics-data-archive.zip"

#Purdue Data configuration
purdue_url = "https://ag.purdue.edu/commercialag/ageconomybarometer/wp-content/uploads/2026/12/AgEconomyBarometer_SurveyHistory_November_2026.xlsx"
purdue_release_date = "2026-11"

