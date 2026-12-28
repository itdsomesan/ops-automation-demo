-- Jobs given to each engineer against six months of capacity
SELECT e.Engineer_Name AS engineer, e.Region AS region,
       COUNT(j.Job_ID) AS jobs,
       e.Monthly_Capacity * 6 AS capacity,
       ROUND(100.0 * COUNT(j.Job_ID) / (e.Monthly_Capacity * 6)) AS utilisation_pct
FROM engineers e JOIN jobs j USING (Engineer_ID)
GROUP BY e.Engineer_ID
ORDER BY jobs DESC;
