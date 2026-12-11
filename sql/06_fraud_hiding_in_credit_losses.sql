-- 06  Is some of what we call "credit loss" really fraud?
-- Synthetic identities "bust out": they pay on time for a few months to build
-- trust, max out the line, then disappear. In collections these look like
-- members who simply stopped paying. The pattern below is how you tell them apart.
SELECT
    CASE WHEN l.fraud_type = '' THEN 'not fraud (credit loss)' ELSE l.fraud_type END AS group_name,
    COUNT(*)                                                       AS bad_accounts,
    ROUND(AVG(p.months_paid), 1)                                   AS avg_months_paid_first,
    ROUND(AVG(CASE WHEN a.product = 'credit_card'
                   THEN p.max_utilization_pct END), 0)             AS avg_card_utilization_pct,
    ROUND(100.0 * AVG(p.first_payment_default), 1)                 AS first_payment_default_pct,
    SUM(p.chargeoff_amount)                                        AS chargeoff_dollars,
    ROUND(AVG(a.requested_amount), 0)                              AS avg_amount
FROM loan_performance p
JOIN applications a USING (app_id)
JOIN fraud_labels l USING (app_id)
WHERE p.status IN ('charged_off', 'delinquent', 'fraud_closed')
GROUP BY group_name
ORDER BY bad_accounts DESC;
