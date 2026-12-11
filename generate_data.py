"""
Generate a fake (synthetic) loan application dataset with fraud planted in it.

Nothing here is real: every name, SSN, phone, address and email is made up
by a random number generator. The seed is fixed, so everyone who runs this
gets the exact same data.

What gets planted:
  - ~19,000 good applicants, including some honest "edge cases" that look
    risky on paper (young people with thin files, new-to-credit adults,
    families sharing a phone and address).
  - 8 synthetic identity rings (Jan-Sep 2026) that piggyback on authorized
    user tradelines and use brand-new emails.
  - 1 newer ring (Oct-Nov 2026) that changed tactics: aged emails, no
    piggybacking. It has NOT been labeled yet. Finding it is the point.
  - ~160 true-name identity theft applications.

Outputs (in ./data):
  applications.csv      what the lender saw at the time of application
  loan_performance.csv  how each funded loan has paid as of 2026-12-01
  fraud_labels.csv      what the fraud team has confirmed so far
  _answer_key.csv       the full truth (you never get this in real life)
"""

import csv
import datetime as dt
import os
import random

random.seed(42)

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
AS_OF = dt.date(2026, 12, 1)          # the day the data was "pulled"
YEAR_START = dt.date(2026, 1, 1)
YEAR_END = dt.date(2026, 11, 30)

FIRST = ["James", "Mary", "Robert", "Patricia", "John", "Jennifer", "Michael", "Linda",
         "David", "Elizabeth", "William", "Barbara", "Richard", "Susan", "Joseph", "Jessica",
         "Thomas", "Sarah", "Chris", "Karen", "Daniel", "Lisa", "Matthew", "Nancy", "Anthony",
         "Betty", "Mark", "Sandra", "Steven", "Ashley", "Andrew", "Emily", "Joshua", "Kim",
         "Kevin", "Amanda", "Brian", "Melissa", "Tyler", "Megan", "Jacob", "Rachel", "Aaron",
         "Laura", "Nathan", "Olivia", "Ethan", "Hannah", "Luis", "Sofia", "Andre", "Maya",
         "Jamal", "Aisha", "Wei", "Priya", "Diego", "Elena", "Omar", "Grace"]
LAST = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis",
        "Rodriguez", "Martinez", "Hernandez", "Lopez", "Wilson", "Anderson", "Thomas",
        "Taylor", "Moore", "Jackson", "Martin", "Lee", "Thompson", "White", "Harris",
        "Clark", "Lewis", "Robinson", "Walker", "Young", "Allen", "King", "Wright", "Scott",
        "Nguyen", "Hill", "Flores", "Green", "Adams", "Nelson", "Baker", "Hall", "Rivera",
        "Campbell", "Mitchell", "Carter", "Roberts", "Schmidt", "Mueller", "Kowalski",
        "Patel", "Kim", "Chen", "Olson", "Larson", "Peterson", "Hansen", "Becker"]
STATES = {
    "WI": (["Milwaukee", "Madison", "Green Bay", "Oshkosh", "Appleton"], "53", ["414", "608", "920"]),
    "IL": (["Chicago", "Naperville", "Rockford"], "60", ["312", "630", "815"]),
    "TX": (["Houston", "Dallas", "Austin"], "77", ["713", "214", "512"]),
    "FL": (["Miami", "Tampa", "Orlando"], "33", ["305", "813", "407"]),
    "GA": (["Atlanta", "Savannah"], "30", ["404", "912"]),
    "CA": (["Los Angeles", "Fresno", "San Diego"], "90", ["213", "559", "619"]),
    "NY": (["Buffalo", "Albany", "Queens"], "14", ["716", "518", "718"]),
    "AZ": (["Phoenix", "Tucson"], "85", ["602", "520"]),
    "MI": (["Detroit", "Lansing"], "48", ["313", "517"]),
    "OH": (["Columbus", "Cleveland"], "43", ["614", "216"]),
}
STATE_WEIGHTS = {"WI": 14, "IL": 12, "TX": 14, "FL": 13, "GA": 8, "CA": 14, "NY": 9, "AZ": 6, "MI": 5, "OH": 5}
STREETS = ["Oak St", "Maple Ave", "Cedar Ln", "Pine St", "Elm St", "Lakeview Dr", "Main St",
           "Washington Ave", "Park Pl", "Hillcrest Rd", "River Rd", "Sunset Blvd", "Highland Ave",
           "Jackson St", "Lincoln Way", "Meadow Ln", "Church St", "Spring St", "Forest Dr", "Mill Rd"]
LEGIT_DOMAINS = [("gmail.com", 55), ("yahoo.com", 15), ("outlook.com", 12), ("icloud.com", 10),
                 ("aol.com", 4), ("hotmail.com", 4)]

used_ssns, used_phones = set(), set()
device_counter = [0]
app_counter = [0]


# ---------- small helpers ----------
def wchoice(pairs):
    items, weights = zip(*pairs)
    return random.choices(items, weights=weights)[0]


def rand_date(start, end):
    return start + dt.timedelta(days=random.randint(0, (end - start).days))


def pick_state():
    return wchoice(list(STATE_WEIGHTS.items()))


def new_ssn():
    while True:
        area = random.randint(1, 899)
        if area == 666:
            continue
        ssn = f"{area:03d}-{random.randint(1, 99):02d}-{random.randint(1, 9999):04d}"
        if ssn not in used_ssns:
            used_ssns.add(ssn)
            return ssn


def new_phone(state):
    while True:
        ph = f"{random.choice(STATES[state][2])}-{random.randint(200, 999)}-{random.randint(0, 9999):04d}"
        if ph not in used_phones:
            used_phones.add(ph)
            return ph


def new_device():
    device_counter[0] += 1
    return f"dev_{device_counter[0]:06d}"


def new_address(state, apt_style=False):
    city = random.choice(STATES[state][0])
    street = f"{random.randint(10, 9899)} {random.choice(STREETS)}"
    if apt_style:
        street += f" #{random.randint(100, 499)}"
    zipc = STATES[state][1] + f"{random.randint(0, 999):03d}"
    return {"street": street, "city": city, "state": state, "zip": zipc}


def dob_for_age(age, on_date):
    birth_year = on_date.year - age
    d = dt.date(birth_year, 1, 1) + dt.timedelta(days=random.randint(0, 364))
    return d


def age_on(dob, on_date):
    return on_date.year - dob.year - ((on_date.month, on_date.day) < (dob.month, dob.day))


def make_email(first, last, domain):
    style = random.randint(0, 3)
    if style == 0:
        local = f"{first}.{last}"
    elif style == 1:
        local = f"{first[0]}{last}{random.randint(1, 99)}"
    elif style == 2:
        local = f"{first}{last}{random.randint(70, 2005)}"
    else:
        local = f"{last}.{first[0]}{random.randint(1, 9)}"
    return f"{local.lower()}@{domain}"


def product_and_amount(high=False):
    if random.random() < 0.6:
        lo, hi = (15000, 35000) if high else (2000, 25000)
        return "personal_loan", round(random.randint(lo, hi), -2)
    lo, hi = (8000, 20000) if high else (1000, 15000)
    return "credit_card", round(random.randint(lo, hi), -2)


def next_app_id():
    app_counter[0] += 1
    return app_counter[0]


# ---------- applicant builders ----------
def base_record(app_date, first, last, dob, ssn, phone, email_domain, addr, device):
    product, amount = product_and_amount()
    return {
        "app_date": app_date.isoformat(), "product": product, "requested_amount": amount,
        "first_name": first, "last_name": last, "dob": dob.isoformat(),
        "applicant_age": age_on(dob, app_date), "ssn": ssn, "phone": phone,
        "email": make_email(first, last, email_domain), "email_domain": email_domain,
        **addr, "device_id": device,
    }


def legit_app(kind="normal", household_of=None):
    app_date = rand_date(YEAR_START, YEAR_END)
    if kind == "young_thin":
        age = random.randint(18, 22)
    elif kind == "new_to_credit":
        age = random.randint(26, 55)
    else:
        age = random.randint(23, 78)
    dob = dob_for_age(age, app_date)
    if age_on(dob, app_date) < 18:  # nobody under 18 can sign for credit
        dob = dob - dt.timedelta(days=366)

    if household_of:  # family member: same address, maybe same phone/device
        h = household_of
        last = h["last_name"]
        addr = {k: h[k] for k in ("street", "city", "state", "zip")}
        phone = h["phone"] if random.random() < 0.6 else new_phone(addr["state"])
        device = h["device_id"] if random.random() < 0.3 else new_device()
    else:
        last = random.choice(LAST)
        addr = new_address(pick_state(), apt_style=random.random() < 0.25)
        phone = new_phone(addr["state"])
        device = new_device()
    first = random.choice(FIRST)
    r = base_record(app_date, first, last, dob, new_ssn(), phone, wchoice(LEGIT_DOMAINS), addr, device)

    max_file = max(6, (r["applicant_age"] - 18) * 12)
    if kind == "young_thin":
        r["credit_file_age_months"] = random.randint(4, min(40, max_file))
        r["primary_tradelines"] = random.randint(0, 2)
        r["au_tradelines"] = random.randint(1, 4)          # on a parent's card
    elif kind == "new_to_credit":
        r["credit_file_age_months"] = random.randint(2, 23)
        r["primary_tradelines"] = random.randint(1, 3)
        r["au_tradelines"] = random.randint(0, 1)
    else:
        r["credit_file_age_months"] = random.randint(min(36, max_file), max_file)
        r["primary_tradelines"] = random.randint(3, 25)
        r["au_tradelines"] = random.choice([0] * 9 + [1, 2])
    r["email_age_days"] = random.randint(1, 29) if random.random() < 0.06 else random.randint(200, 7000)
    r["ip_state"] = r["state"] if random.random() < 0.94 else pick_state()
    r["phone_matches_bureau"] = 1 if random.random() < 0.88 else 0
    r["address_matches_bureau"] = 1 if random.random() < 0.92 else 0
    r["stated_income"] = int(round(min(250000, max(18000, random.lognormvariate(11.0, 0.45))), -3))
    truth = {"legit": "legit", "young_thin": "legit_thin_file", "new_to_credit": "legit_new_to_credit"}.get(kind, "legit")
    if household_of:
        truth = "legit_household"
    return r, truth, ""


RINGS = [
    # name, start, span_days, size, phones, devices, addresses, state, domains, ssn_reuse, tactic
    ("ring_cedar",   "2026-01-12", 50, 34, 3, 2, 3, "TX", ["gmail.com", "mail.com"], 0.25, "piggyback"),
    ("ring_harbor",  "2026-02-20", 40, 22, 2, 2, 2, "FL", ["protonmail.com"], 0.20, "piggyback"),
    ("ring_summit",  "2026-03-15", 60, 40, 4, 3, 5, "CA", ["gmail.com", "outlook.com"], 0.30, "piggyback"),
    ("ring_prairie", "2026-04-05", 35, 18, 2, 1, 2, "IL", ["mail.com"], 0.15, "piggyback"),
    ("ring_delta",   "2026-05-10", 45, 28, 3, 2, 3, "GA", ["gmail.com"], 0.25, "piggyback"),
    ("ring_canyon",  "2026-06-18", 40, 25, 2, 2, 3, "AZ", ["yandex.com", "gmail.com"], 0.20, "piggyback"),
    ("ring_lakes",   "2026-07-22", 50, 30, 3, 2, 4, "WI", ["gmail.com", "mail.com"], 0.25, "piggyback"),
    ("ring_metro",   "2026-08-25", 35, 20, 2, 2, 2, "NY", ["outlook.com"], 0.20, "piggyback"),
    # the new one: changed tactics, not labeled yet
    ("ring_ember",   "2026-10-03", 55, 36, 3, 2, 3, "TX", ["gmail.com", "yahoo.com"], 0.0, "seasoned"),
]


def ring_apps(ring):
    name, start, span, size, n_ph, n_dev, n_addr, state, domains, reuse, tactic = ring
    start = dt.date.fromisoformat(start)
    end = min(start + dt.timedelta(days=span), YEAR_END)
    phones = [new_phone(state) for _ in range(n_ph)]
    devices = [new_device() for _ in range(n_dev)]
    addrs = [new_address(state, apt_style=True) for _ in range(n_addr)]
    issued_ssns = []
    out = []
    for _ in range(size):
        app_date = rand_date(start, end)
        dob = dob_for_age(random.randint(27, 44), app_date)
        first, last = random.choice(FIRST), random.choice(LAST)
        ssn = random.choice(issued_ssns) if (issued_ssns and random.random() < reuse) else new_ssn()
        issued_ssns.append(ssn)
        addr = random.choice(addrs) if random.random() < 0.85 else new_address(state)
        device = random.choice(devices) if random.random() < 0.8 else new_device()
        r = base_record(app_date, first, last, dob, ssn, random.choice(phones),
                        random.choice(domains), addr, device)
        r["product"], r["requested_amount"] = product_and_amount(high=True)
        if tactic == "piggyback":
            r["credit_file_age_months"] = random.randint(8, 30)
            r["primary_tradelines"] = random.randint(0, 2)
            r["au_tradelines"] = random.randint(3, 8)
            r["email_age_days"] = random.randint(1, 45)
        else:  # "seasoned": aged file, aged (bought) emails, no piggybacking
            r["credit_file_age_months"] = random.randint(20, 40)
            r["primary_tradelines"] = random.randint(2, 4)
            r["au_tradelines"] = random.randint(0, 1)
            r["email_age_days"] = random.randint(400, 2500)
        r["ip_state"] = state if random.random() < 0.7 else pick_state()
        r["phone_matches_bureau"] = 1 if random.random() < 0.85 else 0   # they built the file themselves
        r["address_matches_bureau"] = 1 if random.random() < 0.85 else 0
        r["stated_income"] = round(random.randint(70000, 150000), -3)
        out.append((r, "synthetic_ring", name))
    return out


def id_theft_app():
    app_date = rand_date(YEAR_START, YEAR_END)
    dob = dob_for_age(random.randint(35, 75), app_date)
    state = pick_state()
    first, last = random.choice(FIRST), random.choice(LAST)
    domain = wchoice(LEGIT_DOMAINS)
    r = base_record(app_date, first, last, dob, new_ssn(), new_phone(state), domain,
                    new_address(state), new_device())
    r["product"], r["requested_amount"] = product_and_amount(high=random.random() < 0.6)
    r["credit_file_age_months"] = random.randint(120, max(121, (r["applicant_age"] - 18) * 12))
    r["primary_tradelines"] = random.randint(8, 30)
    r["au_tradelines"] = random.randint(0, 2)
    r["email_age_days"] = random.randint(1, 14) if random.random() < 0.75 else random.randint(300, 5000)
    r["ip_state"] = pick_state() if random.random() < 0.55 else state
    r["phone_matches_bureau"] = 1 if random.random() < 0.2 else 0     # fraudster's phone, not victim's
    r["address_matches_bureau"] = 1 if random.random() < 0.45 else 0
    r["stated_income"] = round(random.randint(60000, 160000), -3)
    return r, "identity_theft", ""


# ---------- loan outcomes as of AS_OF ----------
def months_between(d1, d2):
    return max(0, (d2.year - d1.year) * 12 + (d2.month - d1.month) - (1 if d2.day < d1.day else 0))


def performance(r, truth, ring):
    app_date = dt.date.fromisoformat(r["app_date"])
    mob = months_between(app_date, AS_OF)
    amt = r["requested_amount"]
    status, paid, util = "current", mob, random.randint(5, 60)
    if truth == "synthetic_ring":
        bust = random.randint(3, 9)
        if mob > bust:  # the bust-out: max the line, stop paying
            paid, util = bust, random.randint(95, 110)
            status = "charged_off" if mob - bust >= 4 else "delinquent"
    elif truth == "identity_theft":
        paid, util = 0, random.randint(80, 100)
        status = "fraud_closed" if random.random() < 0.7 else ("charged_off" if mob >= 4 else "delinquent")
    else:
        p_default = 0.08 if truth in ("legit_thin_file", "legit_new_to_credit") else 0.045
        if mob >= 1 and random.random() < p_default:
            paid, util = random.randint(0, mob - 1), random.randint(70, 100)
            status = "charged_off" if mob - paid >= 4 else "delinquent"
        elif random.random() < 0.08 and mob >= 3:
            status = "paid_off"
    if r["product"] == "personal_loan":
        util = ""  # utilization only means something on a card
    fpd = 1 if (paid == 0 and mob >= 1 and status != "current") else 0
    co_amt = 0
    if status == "charged_off":
        co_amt = round(amt * (random.uniform(0.95, 1.1) if not truth.startswith("legit")
                              else max(0.1, 1 - paid / 36)))
    return {"app_id": r["app_id"], "months_on_book": mob, "months_paid": paid,
            "max_utilization_pct": util, "status": status, "first_payment_default": fpd,
            "chargeoff_amount": co_amt}


def label(r, truth, ring, perf):
    app_date = dt.date.fromisoformat(r["app_date"])
    if truth == "identity_theft":
        return {"is_fraud": 1, "fraud_type": "identity_theft", "label_source": "victim_dispute",
                "label_date": min(AS_OF, app_date + dt.timedelta(days=random.randint(20, 75))).isoformat()}
    if truth == "synthetic_ring" and ring != "ring_ember" and random.random() < 0.9:
        src = "chargeoff_review" if perf["status"] == "charged_off" else "ring_investigation"
        return {"is_fraud": 1, "fraud_type": "synthetic_identity", "label_source": src,
                "label_date": min(AS_OF, app_date + dt.timedelta(days=random.randint(60, 200))).isoformat()}
    return {"is_fraud": 0, "fraud_type": "", "label_source": "", "label_date": ""}


# ---------------------------------------------------------------- safe to publish
# The generator above makes realistic-looking values. Before writing, every SSN,
# phone and email is swapped for one that can't belong to a real person:
#   SSNs start with 9 (area numbers 900-999 are never issued as SSNs),
#   phones use the 555 exchange, emails use the reserved example.com domain.
# Each original value always maps to the same safe value, so shared SSNs and
# phones stay shared and every rule and result is unchanged. A separate random
# generator is used so the rest of the data comes out exactly the same.
_safe_rng = random.Random(2026)
_safe_maps = {"ssn": {}, "phone": {}, "email": {}}
_safe_used = set()


def safe_value(kind, value):
    m = _safe_maps[kind]
    if value in m:
        return m[value]
    while True:
        if kind == "ssn":
            new = f"{_safe_rng.randint(900, 999)}-{_safe_rng.randint(1, 99):02d}-{_safe_rng.randint(1, 9999):04d}"
        elif kind == "phone":
            new = f"{value[:3]}-555-{_safe_rng.randint(0, 9999):04d}"
        else:
            new = value.split("@")[0] + "@example.com"
            if new in _safe_used:
                new = value.split("@")[0] + f".{_safe_rng.randint(1, 99999)}@example.com"
        if new not in _safe_used:
            _safe_used.add(new)
            m[value] = new
            return new


def main():
    os.makedirs(DATA_DIR, exist_ok=True)
    rows = []
    legit = []
    for _ in range(19000):
        roll = random.random()
        if roll < 0.06:
            r = legit_app("young_thin")
        elif roll < 0.085:
            r = legit_app("new_to_credit")
        elif roll < 0.165 and legit:
            r = legit_app(household_of=random.choice(legit)[0])
        else:
            r = legit_app()
        legit.append(r)
        rows.append(r)
    for ring in RINGS:
        rows.extend(ring_apps(ring))
    rows.extend(id_theft_app() for _ in range(160))

    rows.sort(key=lambda x: x[0]["app_date"])
    for r, _, _ in rows:
        r["app_id"] = next_app_id()

    app_cols = ["app_id", "app_date", "product", "requested_amount", "first_name", "last_name", "dob",
                "applicant_age", "ssn", "phone", "email", "email_domain", "email_age_days", "street",
                "city", "state", "zip", "ip_state", "device_id", "stated_income",
                "credit_file_age_months", "primary_tradelines", "au_tradelines",
                "phone_matches_bureau", "address_matches_bureau"]
    perf_cols = ["app_id", "months_on_book", "months_paid", "max_utilization_pct", "status",
                 "first_payment_default", "chargeoff_amount"]
    label_cols = ["app_id", "is_fraud", "fraud_type", "label_source", "label_date"]

    with open(os.path.join(DATA_DIR, "applications.csv"), "w", newline="") as fa, \
         open(os.path.join(DATA_DIR, "loan_performance.csv"), "w", newline="") as fp, \
         open(os.path.join(DATA_DIR, "fraud_labels.csv"), "w", newline="") as fl, \
         open(os.path.join(DATA_DIR, "_answer_key.csv"), "w", newline="") as fk:
        wa = csv.DictWriter(fa, app_cols); wa.writeheader()
        wp = csv.DictWriter(fp, perf_cols); wp.writeheader()
        wl = csv.DictWriter(fl, label_cols); wl.writeheader()
        wk = csv.writer(fk); wk.writerow(["app_id", "true_type", "ring_name"])
        for r, truth, ring in rows:
            perf = performance(r, truth, ring)
            out = {c: r[c] for c in app_cols}
            for kind in ("ssn", "phone", "email"):
                out[kind] = safe_value(kind, r[kind])
            wa.writerow(out)
            wp.writerow(perf)
            wl.writerow({"app_id": r["app_id"], **label(r, truth, ring, perf)})
            wk.writerow([r["app_id"], truth, ring])
    print(f"Wrote {len(rows):,} applications to {DATA_DIR}")


if __name__ == "__main__":
    main()
