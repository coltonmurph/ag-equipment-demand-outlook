from ingest import fred, nass, ers, purdue


def main():
    print("--- FRED ---")
    fred.main()

    print("--- NASS ---")
    nass.main()

    print("--- ERS ---")
    ers.main()

    print("--- Purdue ---")
    purdue.main()

    print("Done.")


if __name__ == "__main__":
    main()