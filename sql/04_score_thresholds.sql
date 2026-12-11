-- 04  Where should we set the cutoff?
-- Every cutoff is a trade-off: catch more fraud, or decline fewer good members.
-- fraud_dollars_stopped = money requested on confirmed-fraud apps we'd have stopped.
WITH t(cutoff) AS (VALUES (20), (30), (40), (50), (60), (70), (80)),
totals AS (SELECT SUM(is_fraud) AS all_fraud, COUNT(*) AS all_apps FROM fraud_labels)
SELECT
    t.cutoff,
    SUM(f.risk_score >= t.cutoff)                                          AS alerts,
    ROUND(100.0 * SUM(f.risk_score >= t.cutoff) / (SELECT all_apps FROM totals), 2) AS alert_rate_pct,
    SUM((f.risk_score >= t.cutoff) * l.is_fraud)                           AS fraud_caught,
    SUM((f.risk_score >= t.cutoff) * (1 - l.is_fraud))                     AS good_flagged,
    ROUND(100.0 * SUM((f.risk_score >= t.cutoff) * l.is_fraud)
          / NULLIF(SUM(f.risk_score >= t.cutoff), 0), 1)                   AS precision_pct,
    ROUND(100.0 * SUM((f.risk_score >= t.cutoff) * l.is_fraud)
          / (SELECT all_fraud FROM totals), 1)                             AS recall_pct,
    SUM((f.risk_score >= t.cutoff) * l.is_fraud * a.requested_amount)      AS fraud_dollars_stopped
FROM t
CROSS JOIN app_flags f
JOIN fraud_labels l USING (app_id)
JOIN applications a USING (app_id)
GROUP BY t.cutoff
ORDER BY t.cutoff;
