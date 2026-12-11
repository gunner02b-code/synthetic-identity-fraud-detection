# Case memo: a new synthetic identity ring that the old rules missed

*Written the way a fraud intelligence analyst would brief a lending partner. All data is fake.*

**Date of data:** December 1, 2026
**Cluster:** C196 (36 applications, Oct 5 to Nov 27, 2026)
**Recommendation:** Treat as a synthetic identity ring. Stop further funding to these links and review the 36 accounts before they bust out.

## Summary

In October and November a group of 36 credit applications came in that none of our confirmed-fraud labels cover. They look clean one by one: the emails are years old, the credit files are two to three years old, and almost nobody is riding on someone else's card as an authorized user. That is exactly why our two most-used synthetic identity rules (authorized-user piggybacking and brand-new email) caught **0 of the 36**.

What gives them away is that they are connected. They use 36 different SSNs and 29 different last names, yet all 36 came in on just **3 phone numbers**, 28 came from **2 devices**, and 31 listed one of **3 apartment addresses** in Austin and Houston. Honest strangers don't share phones and laptops. Together they asked for **$737,500**.

## How it was found

1. **Monthly rule monitoring** (`sql/05`): alerts at a score of 50+ that nobody had confirmed as fraud jumped from 0 to 5 a month (Jan to Sep) to 9 in October and 19 in November. At the same time the piggyback rule's hits dropped. Rising alerts with no matching labels means something new or something broken.
2. **Link analysis** (`find_rings.py`, `sql/07`): grouping applications that share an SSN, phone, device or address produced one cluster of 36 with zero labels. Every earlier cluster that size was 86 to 100% confirmed fraud.
3. **Side-by-side profile** (`sql/08`):

| | New cluster | Confirmed rings | Ordinary applicants |
|---|---|---|---|
| Average age | 36 | 35 | 48 |
| Credit file age | 31 months | 19 months | 192 months |
| Authorized-user lines | 0.7 | 5.5 | 0.4 |
| Email age | 1,471 days | 23 days | 3,409 days |
| Stated income | $104,500 | $111,300 | $66,500 |
| Amount requested | $20,500 | $20,800 | $11,200 |

The new group borrows like the old rings (high stated income, large requests, credit files that are far too young for a 36-year-old) but has dropped the two habits our rules key on. It looks like the same playbook with **seasoned** identities and **bought, aged email accounts**.

4. **The links themselves** (`sql/09`): one device was used by 15 different SSNs, another by 13. One Austin apartment (#218) received 12 applications under 11 different last names.

## Why it isn't a family

Shared addresses alone aren't proof. Cluster C001 is seven people named Scott at one Tampa apartment, sharing home phones over ten months. Their credit files average 23 years, their emails are 2 to 17 years old, and they all share one last name. That is a household. The new cluster has 29 last names in 36 applications, all within eight weeks.

## Business impact

- **Exposure:** $737,500 requested across 36 accounts (24 loans, 12 credit cards).
- **Timing:** confirmed rings in this data paid for about 4.8 months on average, then maxed out (cards at 102% of limit) and stopped paying. These accounts are 0 to 2 months old, so the losses haven't happened yet. Acting now is the cheapest moment.
- **Rule gap:** the current score at a cutoff of 50 would flag 23 of the 36, mostly through the shared-device rule. The piggyback and new-email rules caught none.

## Recommendations

1. Freeze new credit on the two devices, three phones and three addresses, and route any new application touching them to manual review.
2. Review the 36 open accounts now; lower card limits where the terms allow.
3. Give link rules more weight than profile rules in the score, since fraudsters change their profile more easily than their infrastructure.
4. Add a monthly alert when "flagged but not confirmed" rises well above its normal range.

## Also found

- **19 applications inside already-confirmed rings were never labeled** ($386,100 requested, 9 still paying on time). They should be labeled and reviewed, because they are likely next to bust out.
- **The piggyback rule bothers a lot of honest young people:** it flags 590 of 1,171 applicants aged 18 to 22, who are authorized users on a parent's card. It should never be used to decline on its own.
