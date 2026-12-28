-- The headline numbers. The jobs with no order number are split, so 37 and 12 can be compared
SELECT
  (SELECT COUNT(*) FROM jobs)                                                        AS total_jobs,
  (SELECT COUNT(*) FROM jobs WHERE Status NOT IN ('Completed','Invoiced'))           AS unfinished_jobs,
  (SELECT ROUND(SUM(Invoice_Amount)) FROM jobs)                                      AS invoiced_total,
  (SELECT ROUND(100.0 * SUM(SLA_Met = 'Yes') / COUNT(*), 1) FROM jobs WHERE SLA_Met IS NOT NULL) AS sla_met_pct,
  (SELECT COUNT(*) FROM jobs WHERE Status = 'Completed' AND PO_Number IS NULL)       AS blocked_jobs,
  (SELECT COUNT(*) FROM jobs WHERE PO_Number IS NULL)                                AS no_po,
  (SELECT COUNT(*) FROM jobs WHERE PO_Number IS NULL AND Status NOT IN ('Completed','Invoiced')) AS no_po_unfinished,
  (SELECT COUNT(*) FROM jobs WHERE PO_Number IS NULL AND Status = 'Invoiced')        AS no_po_billed,
  (SELECT COUNT(Invoice_Amount) FROM jobs)                                           AS bills,
  (SELECT AVG(Invoice_Amount) FROM jobs WHERE Invoice_Amount IS NOT NULL)            AS average_invoice;
