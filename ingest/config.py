
# FRED API configuration
import os
from dotenv import load_dotenv
load_dotenv()
fred_api_key = os.getenv("fred_api_key")
fred_url = "https://api.stlouisfed.org/fred/series/observations"
fred_series = ["A33AVS", "A33ATI", "MPRIME", "A33CNO", "U33AVS", "A33DVS", "PCU333111333111P"]
raw_dir = "data/raw"
