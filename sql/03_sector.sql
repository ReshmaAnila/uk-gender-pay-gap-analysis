-- Which sectors have the widest gap? 2022 reports, sectors with 50+ employers.
WITH ranked AS (
    SELECT sector, diff_median_hourly_percent AS gap,
           ROW_NUMBER() OVER (PARTITION BY sector ORDER BY diff_median_hourly_percent) AS rn,
           COUNT(*)     OVER (PARTITION BY sector) AS n
    FROM paygap
    WHERE year = 2022 AND sector <> 'Unknown'
)
SELECT sector, n AS employers, ROUND(AVG(gap), 1) AS median_gap
FROM ranked
WHERE rn IN ((n + 1) / 2, (n + 2) / 2) AND n >= 50
GROUP BY sector, n
ORDER BY median_gap DESC;
