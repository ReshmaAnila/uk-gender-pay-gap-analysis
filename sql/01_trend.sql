-- Is the pay gap closing? Median employer, by year.
-- SQLite has no MEDIAN(), so rank the rows and average the middle one or two.
WITH ranked AS (
    SELECT year, diff_median_hourly_percent AS gap,
           ROW_NUMBER() OVER (PARTITION BY year ORDER BY diff_median_hourly_percent) AS rn,
           COUNT(*)     OVER (PARTITION BY year) AS n
    FROM paygap
)
SELECT year, n AS employers, ROUND(AVG(gap), 2) AS median_gap
FROM ranked
WHERE rn IN ((n + 1) / 2, (n + 2) / 2)
GROUP BY year, n
ORDER BY year;
