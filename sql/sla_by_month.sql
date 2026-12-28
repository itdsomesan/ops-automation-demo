-- Finished jobs that met their SLA, by the month they were logged
SELECT substr(Date_Logged, 1, 7) AS month,
       COUNT(*) AS finished_jobs,
       ROUND(100.0 * SUM(SLA_Met = 'Yes') / COUNT(*)) AS sla_pct
FROM jobs
WHERE SLA_Met IS NOT NULL
GROUP BY month
ORDER BY month;
