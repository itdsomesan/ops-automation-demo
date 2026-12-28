-- Jobs at each stage
SELECT Status AS status, COUNT(*) AS jobs
FROM jobs
GROUP BY Status
ORDER BY CASE Status WHEN 'Logged' THEN 1 WHEN 'Scheduled' THEN 2 WHEN 'In Progress' THEN 3
                     WHEN 'Awaiting Parts' THEN 4 WHEN 'Completed' THEN 5 ELSE 6 END;
