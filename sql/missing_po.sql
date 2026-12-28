-- Money stuck: finished jobs that can't be invoiced because the PO number is missing
SELECT Job_ID AS job, Client_Name AS client, Site_Address AS site, Date_Completed AS completed
FROM jobs
WHERE Status = 'Completed' AND PO_Number IS NULL
ORDER BY Date_Completed;
