-- 09  What ties the new cluster together?
-- Each phone, device and address it uses, and how many different people used it.
WITH cluster_size AS (
    SELECT c.cluster_id, COUNT(*) AS n, SUM(l.is_fraud) AS labeled
    FROM clusters c JOIN fraud_labels l USING (app_id)
    GROUP BY c.cluster_id
),
target_apps AS (
    SELECT a.* FROM applications a JOIN clusters c USING (app_id)
    WHERE c.cluster_id = (SELECT cluster_id FROM cluster_size WHERE labeled = 0 ORDER BY n DESC LIMIT 1)
),
links AS (
              SELECT 'phone'   AS link_type, phone             AS value, app_id, last_name, ssn, app_date FROM target_apps
    UNION ALL SELECT 'device',               device_id,                  app_id, last_name, ssn, app_date FROM target_apps
    UNION ALL SELECT 'address',              street || ', ' || city,     app_id, last_name, ssn, app_date FROM target_apps
)
SELECT link_type, value,
       COUNT(DISTINCT app_id)    AS apps,
       COUNT(DISTINCT ssn)       AS different_ssns,
       COUNT(DISTINCT last_name) AS different_last_names,
       MIN(app_date)             AS first_seen,
       MAX(app_date)             AS last_seen
FROM links
GROUP BY link_type, value
HAVING COUNT(DISTINCT app_id) >= 2
ORDER BY apps DESC;
