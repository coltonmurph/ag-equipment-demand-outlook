from ingest.config import ers_url, ers_archive_url, ers_release_date, raw_dir, http_headers
import requests, zipfile


def download_and_extract(session, url, zip_path, extract_dir, label):
    response = session.get(url, headers=http_headers, timeout=60)
    response.raise_for_status()

    if len(response.content) == 0:
        raise ValueError(f"No data found for {label}")

    with open(zip_path, "wb") as f:
        f.write(response.content)

    with zipfile.ZipFile(zip_path, "r") as zip_ref:
        print(f"{label} files:", zip_ref.namelist())
        zip_ref.extractall(extract_dir)

    print(f"{label} downloaded and extracted to {extract_dir}")


def main():
    ok = True
    with requests.Session() as session:
        # current release
        try:
            download_and_extract(
                session, ers_url,
                f"{raw_dir}/ers_release.zip", f"{raw_dir}/ers",
                f"ERS release {ers_release_date}",
            )
        except Exception as e:
            print(f"Failed to fetch ERS release: {e}")

        # archive of past forecasts
        try:
            download_and_extract(
                session, ers_archive_url,
                f"{raw_dir}/ers_archive.zip", f"{raw_dir}/ers_archive",
                "ERS archive",
            )
        except Exception as e:
            print(f"Failed to fetch ERS archive: {e}")
            ok = False
    return ok

if __name__ == "__main__":
    main()

