# Power BI model

The data model and measures for a Power BI report on this analysis. The report itself is in progress.

## Star schema

| Table | One row per | Joins to `fact_pay_gap` on |
|---|---|---|
| `fact_pay_gap` | Employer report | |
| `dim_employer` | Employer | `employer_id` |
| `dim_sector` | Sector | `sector_key` |
| `dim_size` | Size band | `size_key` |
| `dim_year` | Year | `year` |

Every relationship is one-to-many with a single filter direction, from the dimension to the fact table.

## Build steps

1. In Power BI Desktop, choose **Get data > Text/CSV** and load the five files in `data/`.
2. In **Model view**, create the four relationships in the table above. Remove any others Power BI adds.
3. Set `dim_size[employer_size]` to **Sort by column** `size_key`.
4. Add the measures in [`measures.dax`](measures.dax).
5. Choose **View > Themes > Browse for themes** and pick `theme.json`.
6. Put `year` and the measures in a table and compare it with [`check_values.csv`](check_values.csv). They should match before you design anything.

## Report pages

1. **Overview:** cards for 2022, and a line chart comparing all employers with the same employers each year.
2. **Sectors:** a ranked bar chart, with slicers for year and size. Drill through to employers.
3. **Career ladder:** women's share of the lowest and highest paid quarters, by sector.
4. **Employer lookup:** search for an employer and compare it with its sector.
