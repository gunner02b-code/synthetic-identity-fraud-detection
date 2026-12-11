-- 08  Does the biggest unlabeled cluster look like fraud or like a family?
-- Compares it with the rings we already confirmed and with ordinary applicants.
WITH cluster_size AS (
    SELECT c.cluster_id, COUNT(*) AS n, SUM(l.is_fraud) AS labeled
    FROM clusters c JOIN fraud_labels l USING (app_id)
    GROUP BY c.cluster_id
),
target AS (SELECT cluster_id FROM cluster_size WHERE labeled = 0 ORDER BY n DESC LIMIT 1),
known_rings AS (SELECT cluster_id FROM cluster_size WHERE n >= 10 AND 1.0 * labeled / n >= 0.5),
tagged AS (
    SELECT a.*, p.status, p.months_paid,
        CASE
            WHEN c.cluster_id IN (SELECT cluster_id FROM target)      THEN '1 new unlabeled cluster'
            WHEN c.cluster_id IN (SELECT cluster_id FROM known_rings) THEN '2 confirmed rings'
            WHEN c.cluster_id IS NULL AND l.is_fraud = 0              THEN '3 ordinary applicants'
        END AS grp
    FROM applications a
    JOIN fraud_labels l USING (app_id)
    JOIN loan_performance p USING (app_id)
    LEFT JOIN clusters c USING (app_id)
)
SELECT
    grp                                                   AS group_name,
    COUNT(*)                                              AS apps,
    COUNT(DISTINCT last_name)                             AS distinct_last_names,
    ROUND(AVG(applicant_age), 0)                          AS avg_age,
    ROUND(AVG(credit_file_age_months), 0)                 AS avg_file_age_months,
    ROUND(AVG(primary_tradelines), 1)                     AS avg_primary_lines,
    ROUND(AVG(au_tradelines), 1)                          AS avg_au_lines,
    ROUND(AVG(email_age_days), 0)                         AS avg_email_age_days,
    ROUND(AVG(stated_income), 0)                          AS avg_stated_income,
    ROUND(AVG(requested_amount), 0)                       AS avg_requested,
    ROUND(AVG(months_paid), 1)                            AS avg_months_paid
FROM tagged
WHERE grp IS NOT NULL
GROUP BY grp
ORDER BY grp;
