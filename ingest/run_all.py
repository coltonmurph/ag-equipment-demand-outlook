import sys
from ingest import fred, nass, ers, purdue

def main():
    results = {
        "fred": fred.main(),
        "nass": nass.main(),
        "ers": ers.main(),
        "purdue": purdue.main(),
    }
    failed = [name for name, ok in results.items() if not ok]
    if failed:
        print(f"\nIngest FAILED for: {', '.join(failed)}")
        sys.exit(1)
    print("\nAll sources ingested.")

if __name__ == "__main__":
    main()