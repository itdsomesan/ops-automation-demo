-- Blank fields. Sign-off, parts and photos are only expected once a job is finished.
WITH finished AS (SELECT * FROM jobs WHERE Status IN ('Completed','Invoiced'))
SELECT 'Client''s order number' AS field, COUNT(*) AS checked, SUM(PO_Number IS NULL) AS missing, 'The bill can get stuck' AS impact FROM jobs
UNION ALL SELECT 'Which device was repaired', COUNT(*), SUM(Asset_ID IS NULL), 'Nobody sees that the same device keeps breaking' FROM jobs
UNION ALL SELECT 'Type of job', COUNT(*), SUM(Job_Category IS NULL), 'Totals for each type of work are a bit off' FROM jobs
UNION ALL SELECT 'Engineer''s signature', COUNT(*), SUM(Sign_Off_Time IS NULL), 'No proof of when the job was finished' FROM finished
UNION ALL SELECT 'Photo of the work', COUNT(*), SUM(Photo_Uploaded = 'No'), 'Harder to prove the work if a client complains' FROM finished
UNION ALL SELECT 'Parts used', COUNT(*), SUM(Parts_Used IS NULL), 'Either no parts were used, or nobody wrote them down' FROM finished;
