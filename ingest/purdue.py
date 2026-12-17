from ingest.config import purdue_url, purdue_release_date, raw_dir, http_headers
import requests
import pandas as pd


def convert_xlsx(xlsx_path, csv_path):
    df = pd.read_excel(xlsx_path)
    df.columns = [
        "month", "year", "barometer",
        "current_conditions", "future_expectations", "capital_investment_index",
    ]

    
    df = df.dropna(how="all").dropna(axis=1, how="all")

    if len(df) == 0:
        raise ValueError("No data rows found in Purdue spreadsheet")

    df.to_csv(csv_path, index=False)
    print(f"Purdue: {len(df)} rows, columns: {list(df.columns)}")
    print("First row:", df.iloc[0].tolist())
    print("Last row: ", df.iloc[-1].tolist())


def main():
    ok = True
    xlsx_path = f"{raw_dir}/purdue_survey_history.xlsx"
    csv_path = f"{raw_dir}/purdue_barometer.csv"

    with requests.Session() as session:
        try:
            response = session.get(purdue_url, headers=http_headers, timeout=30)
            response.raise_for_status()

            if len(response.content) == 0:
                raise ValueError(f"No data found for Purdue release {purdue_release_date}")

            with open(xlsx_path, "wb") as f:
                f.write(response.content)
            print(f"Purdue release {purdue_release_date} downloaded.")

            convert_xlsx(xlsx_path, csv_path)
        except Exception as e:
            print(f"Failed to fetch Purdue release {purdue_release_date}: {e}")
            ok = False
    return ok
if __name__ == "__main__":
    main()

