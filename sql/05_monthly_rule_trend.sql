-- 05  Are the rules still working? Watch them month by month.
-- If alerts rise but confirmed fraud doesn't, either the rule is misfiring
-- or something new is happening that nobody has labeled yet. Both need a look.
SELECT
    substr(a.app_date, 1, 7)                                   AS month,
    COUNT(*)                                                   AS apps,
    SUM(f.r3_au_piggyback)                                     AS r3_piggyback_hits,
    SUM(f.r4_new_email)                                        AS r4_new_email_hits,
    SUM(f.r5_shared_phone_or_device)                           AS r5_shared_link_hits,
    SUM(f.r6_shared_address)                                   AS r6_address_hits,
    SUM(f.risk_score >= 50)                                    AS alerts_50_plus,
    SUM((f.risk_score >= 50) * l.is_fraud)                     AS alerts_confirmed_fraud,
    SUM((f.risk_score >= 50) * (1 - l.is_fraud))               AS alerts_not_confirmed
FROM applications a
JOIN app_flags f USING (app_id)
JOIN fraud_labels l USING (app_id)
GROUP BY month
ORDER BY month;
