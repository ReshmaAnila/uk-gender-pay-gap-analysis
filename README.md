# UK Gender Pay Gap Analysis

[![Tests](https://github.com/ReshmaAnila/uk-gender-pay-gap-analysis/actions/workflows/tests.yml/badge.svg)](https://github.com/ReshmaAnila/uk-gender-pay-gap-analysis/actions/workflows/tests.yml)

**Is the gender pay gap at UK employers closing, and where is it widest?**

An analysis of 48,580 pay gap reports that UK employers submitted to the government between 2018 and 2022, using **Python, SQL and matplotlib**.

## The question behind the question

"Is the gap closing?" sounds simple, but the list of employers changes every year. The average can move even if nobody's pay does. The real work was separating a change in pay from a change in who reported.

This is relevant to HR, policy and council teams, and to any business that tracks an average while its customers or staff change underneath it.

**Skills shown:** SQL (CTEs, self-joins, window functions), Python, data cleaning, data modelling and DAX

## Key findings

1. **Like for like, the gap narrowed from 11.2% to 10.0%.** The figure for all employers rose slightly instead, from 9.4% to 9.7%. The mix of employers changes each year, so the comparison using the same 5,579 employers is more reliable.
2. **Sector matters most.** The typical gap in 2022 was 24.3% in construction and 23.0% in finance, but 0.3% in hospitality.
3. **Women are under-represented in the best-paid jobs.** On average they hold 54.7% of the lowest paid quarter of jobs and 40.5% of the highest paid quarter.
4. **Men were paid more at 78% of employers** in 2022. Women were paid more at 13.5%, and 8.5% had no gap.

![Line chart: the median pay gap at employers reporting every year fell from 11.2% in 2018 to 10.0% in 2022, while the figure for all employers rose from 9.4% to 9.7%](charts/trend.png)

![Bar chart: construction at 24.3% and finance at 23.0% have the widest gaps; hospitality at 0.3% has the narrowest](charts/sector.png)

![Bar chart: women's share of jobs falls from 54.7% in the lowest paid quarter to 40.5% in the highest](charts/quartiles.png)

## Recommendations

- **Report like-for-like trends** next to the headline figure, which can point the wrong way.
- **Focus on progression into senior roles**, because women's share falls at each step up the pay range.
- **Compare employers within their sector**, not with the national figure.

## Data cleaning

| Problem | Fix |
|---|---|
| 125 reports for 2023, before the deadline had passed | Removed, as the year was incomplete |
| 4 repeat submissions for the same employer and year | Kept the latest |
| 2 reports with a gap above 100%, which is impossible | Removed |
| Sector code `1` marks a public body, not an industry | Skipped it and used the next code |
| Some sector codes had lost their leading zero | Padded back to five digits |
| Extreme but possible values | Kept them and used medians, which they barely affect |

## SQL techniques

The queries in [`sql/`](sql) use CTEs, self-joins, `CASE`, `HAVING` and window functions (`ROW_NUMBER`, `RANK`, `COUNT` and `SUM OVER`). SQLite has no median function, so it is calculated with `ROW_NUMBER`.

## Power BI model

[`powerbi/`](powerbi) holds a star schema, DAX measures and values to check the report against. The report itself is in progress.

## Run it yourself

```bash
pip install -r requirements.txt
python src/clean.py        # clean the data and build the database
python src/run_queries.py  # run the SQL and save the results
python src/make_charts.py  # draw the charts
python src/export_powerbi.py  # export the Power BI tables
```

To run the tests: `pip install pytest`, then `pytest`.

## Limitations

- A pay gap is not the same as unequal pay for the same job. It also reflects which jobs men and women do.
- Figures are per employer, so a firm of 250 people counts the same as one of 20,000.
- Reporting was suspended in 2020 because of Covid-19, so fewer employers reported that year.
- Employers that reported in all five years may differ from those that didn't.
- An employer with several sector codes is placed in the first one listed.
- The data ends in June 2022.

## Data source

[GOV.UK Gender Pay Gap Service](https://gender-pay-gap.service.gov.uk/viewing/download), collected by [TidyTuesday](https://github.com/rfordatascience/tidytuesday/tree/main/data/2022/2022-06-28). Contains public sector information licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). Names of responsible people and employer addresses were removed from the copy here.
