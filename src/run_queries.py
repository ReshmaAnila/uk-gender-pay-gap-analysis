"""Run every query in sql/ and save each result as a CSV in results/."""
import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent


def main():
    (ROOT / "results").mkdir(exist_ok=True)
    with sqlite3.connect(ROOT / "data" / "paygap.db") as con:
        for path in sorted((ROOT / "sql").glob("*.sql")):
            result = pd.read_sql(path.read_text(encoding="utf-8"), con)
            result.to_csv(ROOT / "results" / f"{path.stem}.csv", index=False)
            print(f"\n{path.stem}\n{result.to_string(index=False)}")


if __name__ == "__main__":
    main()
