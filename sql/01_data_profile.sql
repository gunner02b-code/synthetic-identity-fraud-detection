-- 01  What does the data look like?
-- Applications and confirmed fraud by month. "Confirmed" means the fraud team
-- has labeled it. Recent months always look cleaner than they are, because
-- fraud gets confirmed weeks or months after the application.
SELECT
    substr(a.app_date, 1, 7)                          AS month,
    COUNT(*)                                          AS applications,
    SUM(l.is_fraud)                                   AS confirmed_fraud,
    ROUND(100.0 * SUM(l.is_fraud) / COUNT(*), 2)      AS confirmed_fraud_pct,
    SUM(CASE WHEN l.fraud_type = 'synthetic_identity' THEN 1 ELSE 0 END) AS synthetic_id,
    SUM(CASE WHEN l.fraud_type = 'identity_theft'     THEN 1 ELSE 0 END) AS identity_theft
FROM applications a
JOIN fraud_labels l USING (app_id)
GROUP BY month
ORDER BY month;
