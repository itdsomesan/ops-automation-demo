-- Contract value next to the service each client gets. High value and low SLA is a retention risk.
SELECT c.Client_Name AS client,
       c.Contract_Value_Annual AS contract_value,
       COUNT(j.Job_ID) AS jobs,
       SUM(j.Status NOT IN ('Completed','Invoiced')) AS unfinished,
       ROUND(100.0 * SUM(j.SLA_Met = 'Yes') / SUM(j.SLA_Met IS NOT NULL)) AS sla_pct
FROM clients c JOIN jobs j USING (Client_ID)
GROUP BY c.Client_ID
ORDER BY contract_value DESC;
