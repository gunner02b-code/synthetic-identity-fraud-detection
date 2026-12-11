-- 07  Clusters of linked applications (built by find_rings.py).
-- A cluster is a group of apps tied together by a shared SSN, phone, device
-- or address. Big clusters with almost no labels are where to investigate next.
SELECT
    c.cluster_id,
    COUNT(*)                                                  AS apps,
    COUNT(DISTINCT a.ssn)                                     AS distinct_ssns,
    COUNT(DISTINCT a.phone)                                   AS phones,
    COUNT(DISTINCT a.device_id)                               AS devices,
    COUNT(DISTINCT a.street || a.zip)                         AS addresses,
    MIN(a.app_date)                                           AS first_app,
    MAX(a.app_date)                                           AS last_app,
    ROUND(AVG(a.au_tradelines), 1)                            AS avg_au_lines,
    ROUND(AVG(a.email_age_days), 0)                           AS avg_email_age_days,
    ROUND(AVG(a.credit_file_age_months), 0)                   AS avg_file_age_months,
    SUM(a.requested_amount)                                   AS dollars_requested,
    SUM(l.is_fraud)                                           AS confirmed_fraud,
    ROUND(100.0 * SUM(l.is_fraud) / COUNT(*), 0)              AS pct_confirmed
FROM clusters c
JOIN applications a USING (app_id)
JOIN fraud_labels l USING (app_id)
GROUP BY c.cluster_id
HAVING COUNT(*) >= 5
ORDER BY pct_confirmed ASC, apps DESC;
