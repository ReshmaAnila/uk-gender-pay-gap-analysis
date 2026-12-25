import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from clean import clean, sector


@pytest.mark.parametrize("codes, expected", [
    ("85310", "Education"),
    ("1:86210", "Health & social care"),  # '1' is the public body flag
    ("1110", "Agriculture"),              # lost leading zero: 01110
    ("1", "Unknown"),
    ("", "Unknown"),
])
def test_sector(codes, expected):
    assert sector(codes) == expected


def test_clean_keeps_latest_and_drops_impossible_gaps():
    row = {"employer_id": 1, "due_date": "2022-04-05T00:00:00Z",
           "date_submitted": "2022-03-01T00:00:00Z", "sic_codes": "85310",
           "diff_median_hourly_percent": 10.0, "diff_mean_hourly_percent": 10.0,
           "submitted_after_the_deadline": False}
    df = pd.DataFrame([
        row,
        {**row, "date_submitted": "2022-04-01T00:00:00Z", "diff_median_hourly_percent": 12.0},
        {**row, "employer_id": 2, "diff_median_hourly_percent": 121.2},
        {**row, "employer_id": 3, "due_date": "2023-04-05T00:00:00Z"},
    ])
    result, _ = clean(df)
    assert result["employer_id"].tolist() == [1]
    assert result["diff_median_hourly_percent"].tolist() == [12.0]
