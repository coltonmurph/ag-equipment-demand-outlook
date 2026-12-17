from ingest.config import fred_api_key, fred_url, fred_series, raw_dir
import json
import requests


def main():
    ok = True
    with requests.Session() as session:
        for series in fred_series:
            try:
                response = session.get(fred_url, params={"series_id": series, "api_key": fred_api_key, "file_type": "json"}, timeout=30)
                response.raise_for_status()
                data = response.json()
                if "observations" not in data or len(data["observations"]) == 0:
                    raise ValueError(f"No observations found for series {series}")  
                with open(f"{raw_dir}/fred_{series}.json", "w", encoding="utf-8") as f:
                    json.dump(data, f, indent=4)
                print(f"{series}: {len(data['observations'])} rows, {data['observations'][0]['date']} to {data['observations'][-1]['date']}")
            except Exception as e:
                print(f"Failed to fetch data for series {series}: {e}")
                ok = False
    return ok
if __name__ == "__main__":
    main()