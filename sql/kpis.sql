-- The five headline numbers
SELECT
  (SELECT COUNT(*) FROM jobs)                                                        AS total_jobs,
  (SELECT COUNT(*) FROM jobs WHERE Status NOT IN ('Completed','Invoiced'))           AS unfinished_jobs,
  (SELECT ROUND(SUM(Invoice_Amount)) FROM jobs)                                      AS invoiced_total,
  (SELECT ROUND(100.0 * SUM(SLA_Met = 'Yes') / COUNT(*), 1) FROM jobs WHERE SLA_Met IS NOT NULL) AS sla_met_pct,
  (SELECT COUNT(*) FROM jobs WHERE Status = 'Completed' AND PO_Number IS NULL)       AS blocked_jobs,
  (SELECT ROUND(AVG(Invoice_Amount)) FROM jobs WHERE Invoice_Amount IS NOT NULL)     AS average_invoice;
