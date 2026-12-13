from ingest.config import ers_url, ers_release_date, raw_dir, http_headers
import requests, zipfile

def main():
    zip_path = f"{raw_dir}/ers_release.zip"
    extract_dir = f"{raw_dir}/ers"

    with requests.Session() as session:
        try:
            response = session.get(ers_url, headers=http_headers, timeout=30)
            response.raise_for_status()

            if len(response.content) == 0:
                raise ValueError(f"No data found for ERS release {ers_release_date}")
            with open(zip_path, "wb") as f:
                f.write(response.content)
            with zipfile.ZipFile(zip_path, "r") as zip_ref:
                print("Files in zip:", zip_ref.namelist())
                zip_ref.extractall(extract_dir)
            print(f"ERS release {ers_release_date} downloaded and extracted successfully.")
        except Exception as e:
            print(f"Failed to fetch ERS release {ers_release_date}: {e}")


if __name__ == "__main__":
    main()

