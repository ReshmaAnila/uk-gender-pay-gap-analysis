-- Where do women sit in the pay range? 2022 reports, average across employers.
SELECT ROUND(AVG(female_lower_quartile), 1)        AS lowest_paid_quarter,
       ROUND(AVG(female_lower_middle_quartile), 1) AS lower_middle_quarter,
       ROUND(AVG(female_upper_middle_quartile), 1) AS upper_middle_quarter,
       ROUND(AVG(female_top_quartile), 1)          AS highest_paid_quarter
FROM paygap
WHERE year = 2022;
