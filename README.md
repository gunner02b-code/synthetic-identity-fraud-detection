# Synthetic identity fraud detection (SQL + Python)

A lender's 2026 application data, with fraud rings planted in it. I built fraud rules in SQL,
measured how well each one works, linked applications into rings, and found a new ring that the
existing rules missed. Everything is fake data I generated, so it is safe to share.

**The headline:** a ring of 36 applications asking for $737,500 slipped past the two most common
synthetic identity rules (0 of 36 caught) because it switched to aged emails and stopped
piggybacking on authorized-user cards. Link analysis found it anyway: 36 SSNs on just 3 phone numbers,
mostly from 2 devices and 3 apartments. Full write-up: [case_study.md](case_study.md).

**Skills shown:** SQL (CTEs, window functions, point-in-time joins), Python, fraud rule design,
precision and recall, score cutoff tuning, link analysis, written investigation memos.

## Why this project

Synthetic identity fraud is when someone builds a fake person, usually a real-looking SSN paired
with a made-up name and birthday. They grow the fake person's credit for months, often by being
added as an authorized user on other people's cards ("piggybacking"), then take out loans and
cards, max them out and disappear ("bust-out"). There's no real victim to complain, so it often
gets written off as an ordinary credit loss. That's why lenders invest in identity verification
and link analysis to catch it.

## How to run it

You need Python 3. Nothing else to install.

```bash
python3 generate_data.py   # makes the fake data in ./data
python3 run_analysis.py    # builds fraud.db, runs every query, writes reports/results.md
```

To poke around yourself, open `fraud.db` in the free [DB Browser for SQLite](https://sqlitebrowser.org/)
and run any file from `sql/`.

## What's in here

| File | What it does |
|---|---|
| `generate_data.py` | Makes 19,413 fake applications: honest applicants (including tricky honest ones), 9 synthetic identity rings, and 160 identity theft cases |
| `sql/01_data_profile.sql` | Applications and confirmed fraud by month |
| `sql/02_build_rule_flags.sql` | 8 fraud rules plus a weighted risk score, using only data available at the time of each application |
| `sql/03_rule_performance.sql` | Precision, recall and false positives for each rule |
| `sql/04_score_thresholds.sql` | What each score cutoff catches and costs |
| `sql/05_monthly_rule_trend.sql` | Rule hits month by month, to spot rules breaking or new fraud |
| `sql/06_fraud_hiding_in_credit_losses.sql` | How bust-out fraud differs from honest people who fell behind |
| `find_rings.py` | Links applications that share an SSN, phone, device or address into clusters |
| `sql/07`, `08`, `09` | Cluster summary, profile of the suspicious cluster, and what ties it together |
| `case_study.md` | The investigation memo, written for a lending partner |
| `reports/results.md` | Every query's output from the last run |

## The data

| Table | One row per | Key columns |
|---|---|---|
| `applications` | application | SSN, name, DOB, phone, email and its age, address, IP state, device, credit file age, primary and authorized-user tradelines |
| `loan_performance` | funded account | months paid, card utilization, status, first payment default, charge-off amount |
| `fraud_labels` | application | confirmed fraud yes/no, fraud type, how it was confirmed |

`data/_answer_key.csv` holds the full truth. Real analysts never get one; I use it only at the very
end to check whether the method worked.

## The rules

| Rule | Logic | Points |
|---|---|---|
| r1 SSN with multiple identities | Same SSN seen earlier with a different name or DOB | 40 |
| r2 Thin file for age | 25 or older with a credit file under 2 years old | 15 |
| r3 Authorized-user piggyback | 3+ authorized-user lines and more of them than own accounts | 20 |
| r4 New email | Email created in the last 30 days | 10 |
| r5 Shared phone or device | Phone or device used by 2+ other SSNs in the last 180 days | 30 |
| r6 Shared address | Address used by 3+ other SSNs in the last 180 days | 20 |
| r7 IP state mismatch | Applying from a different state than the address | 10 |
| r8 Contact not on file | Neither phone nor address matches the credit bureau | 25 |

## What I found

1. **Link rules beat profile rules.** Shared phone/device and shared address were right 61 to 65%
   of the time. New-email and IP-mismatch rules were right only 11 to 18% of the time, because lots of
   honest people have new emails or travel.
2. **Cutoff of 40 to 50 is the sweet spot.** At 40 the score catches 62% of confirmed fraud ($4.47M
   requested) while flagging 1.5% of all applicants, and 74% of alerts are real fraud.
3. **A new ring changed tactics in October.** Monthly monitoring showed unconfirmed alerts jump from
   about 3 a month to 19 in November. Link analysis found a 36-application cluster with no labels.
   The answer key confirmed it was all fraud.
4. **Fraud hides in credit losses.** Synthetic identities paid for 4.8 months on average, then maxed
   their cards to 102% of the limit; none missed the first payment. Identity theft is the opposite:
   93% never made a first payment. Honest people who fell behind fall in between.
5. **Some rules hurt honest people.** The piggyback rule flags half of all 18 to 22-year-olds, who are
   often authorized users on a parent's card. Big households sharing one address were most of the
   honest people flagged at a cutoff of 50.

## Related projects

- [fraud-case-labeling](https://github.com/gunner02b-code/fraud-case-labeling): labels the cases this project flags and writes partner memos
- [fraud-monitoring-dashboard](https://github.com/gunner02b-code/fraud-monitoring-dashboard): monthly rule monitoring for applications and transactions

## A note on data

Everything here is generated by `generate_data.py`. No real people, and no data from any employer.
SSNs start with 9 (a range never issued as real SSNs), phone numbers use the 555 exchange, and
emails use the reserved example.com domain, so none of them belong to a real person. The `email_domain`
column keeps the provider the fake applicant claimed, which the rules use.
