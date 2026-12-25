-- Employers reporting in both 2018 and 2022: what share narrowed their gap?
-- ABS() is used so that moving closer to zero counts, whoever is paid more.
WITH paired AS (
    SELECT b.sector,
           ABS(a.diff_median_hourly_percent) AS gap_2018,
           ABS(b.diff_median_hourly_percent) AS gap_2022
    FROM paygap a
    JOIN paygap b ON b.employer_id = a.employer_id
    WHERE a.year = 2018 AND b.year = 2022 AND b.sector <> 'Unknown'
)
SELECT sector, COUNT(*) AS employers,
       ROUND(100.0 * AVG(gap_2022 < gap_2018), 1) AS percent_narrowed,
       RANK() OVER (ORDER BY AVG(gap_2022 < gap_2018) DESC) AS sector_rank
FROM paired
GROUP BY sector
HAVING COUNT(*) >= 50
ORDER BY sector_rank;
