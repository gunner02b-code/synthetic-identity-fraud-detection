-- 02  Build the fraud rules.
-- One row per application, one 0/1 column per rule, plus a weighted score.
--
-- Linkage rules only look BACKWARD in time (apps on or before this one, last
-- 180 days). In production you can't see applications that haven't happened
-- yet, so counting them would make the rules look better than they really are.

DROP TABLE IF EXISTS app_flags;

CREATE TABLE app_flags AS
WITH
-- Same SSN seen earlier with a different name or date of birth
ssn_conflict AS (
    SELECT a.app_id, COUNT(DISTINCT b.app_id) AS n
    FROM applications a
    JOIN applications b
      ON b.ssn = a.ssn
     AND b.app_id <> a.app_id
     AND b.app_date <= a.app_date
     AND (b.first_name <> a.first_name OR b.last_name <> a.last_name OR b.dob <> a.dob)
    GROUP BY a.app_id
),
-- How many OTHER SSNs used this phone recently
phone_link AS (
    SELECT a.app_id, COUNT(DISTINCT b.ssn) AS n
    FROM applications a
    JOIN applications b
      ON b.phone = a.phone AND b.ssn <> a.ssn
     AND b.app_date <= a.app_date AND b.app_date >= date(a.app_date, '-180 days')
    GROUP BY a.app_id
),
-- How many OTHER SSNs used this device recently
device_link AS (
    SELECT a.app_id, COUNT(DISTINCT b.ssn) AS n
    FROM applications a
    JOIN applications b
      ON b.device_id = a.device_id AND b.ssn <> a.ssn
     AND b.app_date <= a.app_date AND b.app_date >= date(a.app_date, '-180 days')
    GROUP BY a.app_id
),
-- How many OTHER SSNs used this street address recently
address_link AS (
    SELECT a.app_id, COUNT(DISTINCT b.ssn) AS n
    FROM applications a
    JOIN applications b
      ON b.street = a.street AND b.zip = a.zip AND b.ssn <> a.ssn
     AND b.app_date <= a.app_date AND b.app_date >= date(a.app_date, '-180 days')
    GROUP BY a.app_id
),
flags AS (
    SELECT
        a.app_id,
        CASE WHEN COALESCE(sc.n, 0) >= 1 THEN 1 ELSE 0 END                           AS r1_ssn_multi_identity,
        CASE WHEN a.applicant_age >= 25 AND a.credit_file_age_months < 24 THEN 1 ELSE 0 END AS r2_thin_file_for_age,
        CASE WHEN a.au_tradelines >= 3 AND a.au_tradelines > a.primary_tradelines THEN 1 ELSE 0 END AS r3_au_piggyback,
        CASE WHEN a.email_age_days < 30 THEN 1 ELSE 0 END                             AS r4_new_email,
        CASE WHEN COALESCE(pl.n, 0) >= 2 OR COALESCE(dl.n, 0) >= 2 THEN 1 ELSE 0 END  AS r5_shared_phone_or_device,
        CASE WHEN COALESCE(al.n, 0) >= 3 THEN 1 ELSE 0 END                            AS r6_shared_address,
        CASE WHEN a.ip_state <> a.state THEN 1 ELSE 0 END                             AS r7_ip_state_mismatch,
        CASE WHEN a.phone_matches_bureau = 0 AND a.address_matches_bureau = 0 THEN 1 ELSE 0 END AS r8_contact_not_on_file,
        COALESCE(pl.n, 0) AS other_ssns_on_phone,
        COALESCE(dl.n, 0) AS other_ssns_on_device,
        COALESCE(al.n, 0) AS other_ssns_at_address
    FROM applications a
    LEFT JOIN ssn_conflict sc ON sc.app_id = a.app_id
    LEFT JOIN phone_link   pl ON pl.app_id = a.app_id
    LEFT JOIN device_link  dl ON dl.app_id = a.app_id
    LEFT JOIN address_link al ON al.app_id = a.app_id
)
SELECT
    f.*,
    -- Weights are judgment calls: stronger evidence gets more points.
      40 * r1_ssn_multi_identity
    + 15 * r2_thin_file_for_age
    + 20 * r3_au_piggyback
    + 10 * r4_new_email
    + 30 * r5_shared_phone_or_device
    + 20 * r6_shared_address
    + 10 * r7_ip_state_mismatch
    + 25 * r8_contact_not_on_file          AS risk_score
FROM flags f;

SELECT COUNT(*) AS apps_scored, SUM(risk_score >= 40) AS apps_scoring_40_plus FROM app_flags;
