-- 03  How good is each rule on its own?
-- precision  = of the apps the rule flagged, how many were confirmed fraud
-- recall     = of all confirmed fraud, how much the rule caught
-- good_flagged = honest customers the rule would have bothered (false positives)
WITH long AS (
              SELECT app_id, 'r1_ssn_multi_identity'     AS rule, r1_ssn_multi_identity     AS hit FROM app_flags
    UNION ALL SELECT app_id, 'r2_thin_file_for_age',              r2_thin_file_for_age             FROM app_flags
    UNION ALL SELECT app_id, 'r3_au_piggyback',                   r3_au_piggyback                  FROM app_flags
    UNION ALL SELECT app_id, 'r4_new_email',                      r4_new_email                     FROM app_flags
    UNION ALL SELECT app_id, 'r5_shared_phone_or_device',         r5_shared_phone_or_device        FROM app_flags
    UNION ALL SELECT app_id, 'r6_shared_address',                 r6_shared_address                FROM app_flags
    UNION ALL SELECT app_id, 'r7_ip_state_mismatch',              r7_ip_state_mismatch             FROM app_flags
    UNION ALL SELECT app_id, 'r8_contact_not_on_file',            r8_contact_not_on_file           FROM app_flags
),
totals AS (SELECT SUM(is_fraud) AS all_fraud FROM fraud_labels)
SELECT
    rule,
    SUM(hit)                                                        AS flagged,
    SUM(hit * l.is_fraud)                                           AS fraud_caught,
    SUM(hit * (1 - l.is_fraud))                                     AS good_flagged,
    ROUND(100.0 * SUM(hit * l.is_fraud) / NULLIF(SUM(hit), 0), 1)   AS precision_pct,
    ROUND(100.0 * SUM(hit * l.is_fraud) / (SELECT all_fraud FROM totals), 1) AS recall_pct
FROM long
JOIN fraud_labels l USING (app_id)
GROUP BY rule
ORDER BY precision_pct DESC;
