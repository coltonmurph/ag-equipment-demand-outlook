from ingest.config import nass_api_key, nass_url, nass_params, nass_crops, raw_dir
import json
import requests

def main():
    ok = True
    with requests.Session() as session:
        for crop in nass_crops:
            try:
                params = {**nass_params , "commodity_desc" : crop, "key": nass_api_key, "format": "JSON"}
                response = session.get(nass_url, params=params, timeout=30)
                response.raise_for_status()
                data = response.json()
                if "data" not in data or len(data["data"]) == 0:
                    raise ValueError(f"No data found for crop {crop}")
                with open(f"{raw_dir}/nass_{crop}.json", "w", encoding="utf-8") as f:
                    json.dump(data, f, indent=4)
                print(f"{crop}: {len(data['data'])} rows, {data['data'][0]['year']} to {data['data'][-1]['year']}")
            except Exception as e:
                print(f"Failed to fetch data for crop {crop}: {e}")
                ok = False
    return ok            
if __name__ == "__main__":
    main()