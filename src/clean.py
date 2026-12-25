"""Clean the raw gender pay gap file and load it into a SQLite database."""
import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "paygap_raw.csv.gz"
DB = ROOT / "data" / "paygap.db"

# UK SIC 2007: the first two digits (division) map to a section.
SECTIONS = [
    (1, 3, "Agriculture"), (5, 9, "Mining"), (10, 33, "Manufacturing"),
    (35, 35, "Energy"), (36, 39, "Water & waste"), (41, 43, "Construction"),
    (45, 47, "Retail & wholesale"), (49, 53, "Transport & storage"),
    (55, 56, "Hospitality"), (58, 63, "Information & tech"),
    (64, 66, "Finance & insurance"), (68, 68, "Real estate"),
    (69, 75, "Professional services"), (77, 82, "Admin & support"),
    (84, 84, "Public administration"), (85, 85, "Education"),
    (86, 88, "Health & social care"), (90, 93, "Arts & recreation"),
    (94, 96, "Other services"), (97, 99, "Other"),
]


def sector(codes):
    """Return the sector for the first real SIC code in a ':'-separated list.

    The code '1' is a flag for public bodies, not an industry, so skip it.
    Four-digit codes have lost a leading zero, so pad them back to five.
    """
    for code in str(codes).split(":"):
        code = code.strip()
        if not code.isdigit() or code == "1":
            continue
        division = int(code.zfill(5)[:2])
        for low, high, name in SECTIONS:
            if low <= division <= high:
                return name
    return "Unknown"


def clean(df):
    log = [("Raw rows", len(df))]
    df = df.copy()
    df["due_date"] = pd.to_datetime(df["due_date"], utc=True)
    df["date_submitted"] = pd.to_datetime(df["date_submitted"], utc=True)
    df["year"] = df["due_date"].dt.year  # year the report was due

    # The 2023 deadline had not passed when the data was taken (June 2022).
    df = df[df["year"] <= 2022]
    log.append(("After removing incomplete 2023 reports", len(df)))

    # Keep each employer's latest submission per year.
    df = df.sort_values("date_submitted").drop_duplicates(
        ["employer_id", "year"], keep="last")
    log.append(("After removing duplicate employer-years", len(df)))

    # Gap = (men - women) / men, so it can never be above 100%.
    # Large negative values are possible, so they stay.
    ok = (df["diff_median_hourly_percent"] <= 100) & (df["diff_mean_hourly_percent"] <= 100)
    df = df[ok].copy()
    log.append(("After removing impossible gaps above 100%", len(df)))

    codes = df["sic_codes"].fillna("").str.replace(r"\s", "", regex=True)
    df["sic_codes"] = codes
    df["sector"] = codes.map(sector)
    df["is_public_body"] = codes.str.split(":").map(lambda c: "1" in c).astype(int)
    df["late"] = df["submitted_after_the_deadline"].astype(int)
    df["due_date"] = df["due_date"].dt.date.astype(str)
    df["date_submitted"] = df["date_submitted"].dt.date.astype(str)
    return df.drop(columns="submitted_after_the_deadline"), log


def main():
    raw = pd.read_csv(RAW, dtype={"sic_codes": str})
    df, log = clean(raw)
    assert not df.duplicated(["employer_id", "year"]).any()
    with sqlite3.connect(DB) as con:
        df.to_sql("paygap", con, if_exists="replace", index=False)
    for step, n in log:
        print(f"{step:<45}{n:>8,}")


if __name__ == "__main__":
    main()
