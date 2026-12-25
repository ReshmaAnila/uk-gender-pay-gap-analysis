-- Same question, using only employers that reported in all five years.
-- This removes changes caused by different employers reporting each year.
WITH every_year AS (
    SELECT employer_id FROM paygap
    GROUP BY employer_id
    HAVING COUNT(DISTINCT year) = 5
),
ranked AS (
    SELECT p.year, p.diff_median_hourly_percent AS gap,
           ROW_NUMBER() OVER (PARTITION BY p.year ORDER BY p.diff_median_hourly_percent) AS rn,
           COUNT(*)     OVER (PARTITION BY p.year) AS n
    FROM paygap p
    JOIN every_year e ON e.employer_id = p.employer_id
)
SELECT year, n AS employers, ROUND(AVG(gap), 2) AS median_gap
FROM ranked
WHERE rn IN ((n + 1) / 2, (n + 2) / 2)
GROUP BY year, n
ORDER BY year;
