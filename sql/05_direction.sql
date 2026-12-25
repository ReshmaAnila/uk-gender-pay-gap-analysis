-- Who is paid more at each employer? 2022 reports.
SELECT CASE WHEN diff_median_hourly_percent > 0 THEN 'Men paid more'
            WHEN diff_median_hourly_percent < 0 THEN 'Women paid more'
            ELSE 'No gap' END AS result,
       COUNT(*) AS employers,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS percent
FROM paygap
WHERE year = 2022
GROUP BY result
ORDER BY employers DESC;
