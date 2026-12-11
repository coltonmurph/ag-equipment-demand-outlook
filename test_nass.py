import os
import requests
from dotenv import load_dotenv

load_dotenv()
key = os.getenv("nass_api_key")
print(key)

url = "https://quickstats.nass.usda.gov/api/api_GET"
params = {"commodity_desc": "CORN", "statisticcat_desc" : "PRICE RECEIVED", "agg_level_desc" : "NATIONAL", "freq_desc": "MONTHLY","year": "2025","key":key, "format": "JSON"}

r = requests.get(url, params=params, timeout=30)
print(r.status_code)
data = r.json()
print(data)
#print(len(data["observations"]), "rows")
#print(data["observations"][:3])