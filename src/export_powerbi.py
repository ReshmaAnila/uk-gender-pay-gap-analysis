"""Export a star schema for Power BI, plus values to check the report against."""
import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "powerbi" / "data"
SIZES = ["Less than 250", "250 to 499", "500 to 999", "1000 to 4999", "5000 to 19,999",
         "20,000 or more", "Not Provided"]


def star_schema(df):
    sector = pd.DataFrame({"sector": sorted(df["sector"].unique())})
    sector.insert(0, "sector_key", range(1, len(sector) + 1))
    size = pd.DataFrame({"size_key": range(1, len(SIZES) + 1), "employer_size": SIZES})
    # Use each employer's latest name. Sector and size can change, so they are linked per report.
    employer = (df.sort_values("year").drop_duplicates("employer_id", keep="last")
                [["employer_id", "current_name"]].rename(columns={"current_name": "employer"}))
    years = df.groupby("employer_id")["year"].nunique()
    employer["reported_every_year"] = employer["employer_id"].map(years == df["year"].nunique())
    employer = employer.sort_values("employer_id")
    year = pd.DataFrame({"year": sorted(df["year"].unique())})
    year["reporting_note"] = year["year"].map(
        lambda y: "Reporting suspended (Covid-19)" if y == 2020 else "Normal")
    fact = (df.merge(sector, on="sector", validate="many_to_one")
            .merge(size, on="employer_size", validate="many_to_one"))
    fact = fact[["employer_id", "year", "sector_key", "size_key", "diff_median_hourly_percent",
                 "diff_mean_hourly_percent", "female_lower_quartile", "female_lower_middle_quartile",
                 "female_upper_middle_quartile", "female_top_quartile", "is_public_body", "late"]]
    fact = fact.sort_values(["year", "employer_id"])
    return {"fact_pay_gap": fact, "dim_employer": employer, "dim_sector": sector,
            "dim_size": size, "dim_year": year}


def check_values(df):
    n_years = df["year"].nunique()
    same = df[df.groupby("employer_id")["year"].transform("nunique") == n_years]
    gap = "diff_median_hourly_percent"
    return pd.DataFrame({
        "Reports": df.groupby("year").size(),
        "Median Gap %": df.groupby("year")[gap].median().round(2),
        "Median Gap % (Same Employers)": same.groupby("year")[gap].median().round(2),
        "Men Paid More %": df.groupby("year")[gap].apply(lambda s: 100 * (s > 0).mean()).round(1),
        "Women in Top Quarter %": df.groupby("year")["female_top_quartile"].mean().round(1),
        "Late Reports %": (100 * df.groupby("year")["late"].mean()).round(1),
    }).reset_index()


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(ROOT / "data" / "paygap.db") as con:
        df = pd.read_sql("SELECT * FROM paygap", con)
    tables = star_schema(df)
    assert len(tables["fact_pay_gap"]) == len(df)
    for name, table in tables.items():
        table.to_csv(OUT / f"{name}.csv", index=False)
        print(f"{name:<15}{len(table):>7,} rows")
    checks = check_values(df)
    checks.to_csv(ROOT / "powerbi" / "check_values.csv", index=False)
    print(checks.to_string(index=False))


if __name__ == "__main__":
    main()
