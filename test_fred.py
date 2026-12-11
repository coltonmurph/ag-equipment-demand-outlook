import os
import requests
from dotenv import load_dotenv

load_dotenv()
key = os.getenv("fred_api_key")
print(key)

url = "https://api.stlouisfed.org/fred/series/observations"
params = {"series_id": "A33AVS", "api_key":key, "file_type": "json"}

r = requests.get(url, params=params, timeout=30)
print(r.status_code)
data = r.json()
print(data)
print(len(data["observations"]), "rows")
print(data["observations"][:3])