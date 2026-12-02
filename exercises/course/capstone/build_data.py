#!/usr/bin/env python3
"""Write data/capstone/incoming.csv and data/capstone/truth.csv from rows of data/customers.csv.

Run me when: you change the dirt, the true matches or the other rows of the capstone list.

    python3 exercises/course/capstone/build_data.py          # write both files
    python3 exercises/course/capstone/build_data.py --check  # fail if the files on disk differ

The list has 40 rows: 28 true matches (a master row with dirt added), 8 rows that match nobody and
4 rows that look like a customer but are another person. Every value that is not copied from
data/customers.csv is invented (example.com or .test addresses, 555 phone numbers).
The order of the rows is fixed by a seeded shuffle, so the files are the same on each run.
"""
import csv
import io
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
DATA = os.path.join(REPO, "data")
OUT = os.path.join(DATA, "capstone")

COLS = ["first_name", "last_name", "company_name", "address", "city", "county", "state", "zip",
        "country", "phone1", "phone2", "email", "web_address"]
ZWSP = "​"   # zero-width space: invisible
NBSP = " "   # no-break space: looks like a space

LONG = {"St": "Street", "Ave": "Avenue", "Rd": "Road", "Dr": "Drive", "Ln": "Lane", "Trl": "Trail",
        "N": "North", "S": "South", "E": "East", "W": "West", "Nw": "NW"}


def read_master():
    with open(os.path.join(DATA, "customers.csv"), encoding="utf-8", newline="") as f:
        return {int(r["id"]): r for r in csv.DictReader(f)}


# ---------------------------------------------------------------- dirt
def long_street(r):
    r["address"] = " ".join(LONG.get(w, w) for w in r["address"].split(" "))


def zip4(r):
    tail = (r["phone1"] or r["phone2"] or "0000")[-4:]
    r["zip"] = r["zip"] + "-" + tail


def phone(r, col, style):
    d = r[col].replace("-", "")
    r[col] = {
        "paren": f"({d[:3]}) {d[3:6]}-{d[6:]}",
        "dots": f"{d[:3]}.{d[3:6]}.{d[6:]}",
        "plain": d,
        "spaces": f"{d[:3]} {d[3:6]} {d[6:]}",
        "plus1": f"+1 {d[:3]}-{d[3:6]}-{d[6:]}",
        "tight": f"({d[:3]}){d[3:6]}-{d[6:]}",
    }[style]


def swap(r):
    r["first_name"], r["last_name"] = r["last_name"], r["first_name"]


def set_(r, **kw):
    r.update(kw)


# (master id, short reason, list of dirt functions)
MATCHES = [
    (60, "nickname; long street words", [lambda r: set_(r, first_name="Jim"), long_street]),
    (98, "nickname; ZIP+4; phone with brackets", [lambda r: set_(r, first_name="Joe"), zip4,
                                                  lambda r: phone(r, "phone1", "paren")]),
    (125, "nickname; email in other case", [lambda r: set_(r, first_name="Steve",
                                                          email="Stephen_Emigh@Example.COM")]),
    (6, "first and last name swapped", [swap]),
    (8, "first and last name swapped; phone with dots", [swap, lambda r: phone(r, "phone1", "dots")]),
    (5, "nickname; period after the last name; long street type",
     [lambda r: set_(r, first_name="Geoff", last_name="Acey."), long_street]),
    (7, "last name in capitals; ZIP+4; phone with spaces",
     [lambda r: set_(r, last_name="ADKIN"), zip4, lambda r: phone(r, "phone1", "spaces")]),
    (9, "spaces around the email; long street words; ZIP+4",
     [lambda r: set_(r, email=" delmy.ahle@example.com  "), long_street, zip4]),
    (10, "zero-width space in the last name; phone with +1",
     [lambda r: set_(r, last_name="Alba" + ZWSP + "res"), lambda r: phone(r, "phone1", "plus1")]),
    (11, "long street type; email in capitals",
     [long_street, lambda r: set_(r, email=r["email"].upper())]),
    (12, "first phone empty; second phone with brackets; ZIP+4",
     [lambda r: phone(r, "phone2", "paren"), lambda r: set_(r, phone1=None), zip4]),
    (13, "comma after the last name", [lambda r: set_(r, last_name="Andreason,")]),
    (14, "email in capitals; phone with dots; ZIP+4",
     [lambda r: set_(r, email=r["email"].upper()), lambda r: phone(r, "phone2", "dots"), zip4]),
    (15, "nickname; long street type", [lambda r: set_(r, first_name="Thad"), long_street]),
    (16, "no-break space after the first name; long street words",
     [lambda r: set_(r, first_name="Judy" + NBSP), long_street]),
    (18, "last name in lower case; phone without a space; ZIP+4",
     [lambda r: set_(r, last_name="aredondo"), lambda r: phone(r, "phone1", "tight"), zip4]),
    (19, "email in mixed case; long street words",
     [lambda r: set_(r, email="Alyce@Arias.test"), long_street]),
    (20, "first name in capitals; long street type; phone with spaces",
     [lambda r: set_(r, first_name="LOREN"), long_street, lambda r: phone(r, "phone1", "spaces")]),
    (21, "first and last name swapped; ZIP+4", [swap, zip4]),
    (22, "spaces and a no-break space after the last name; phone with dots",
     [lambda r: set_(r, last_name="Auffrey " + NBSP), lambda r: phone(r, "phone1", "dots")]),
    (23, "nickname; long street word", [lambda r: set_(r, first_name="Jackie"), long_street]),
    (24, "accent in the city; email in mixed case",
     [lambda r: set_(r, city="San José", email="Aliza@Example.com")]),
    (26, "zero-width space at the start of the last name; phone with brackets; ZIP+4",
     [lambda r: set_(r, last_name=ZWSP + "Bartolet"), lambda r: phone(r, "phone1", "paren"), zip4]),
    (27, "last name in capitals; long street words",
     [lambda r: set_(r, last_name="BATMAN"), long_street]),
    (29, "spaces before the email; phone without punctuation; ZIP+4",
     [lambda r: set_(r, email="  Louvenia.Beech@Beech.test"), lambda r: phone(r, "phone1", "plain"),
      zip4]),
    (34, "long street words; phone with brackets",
     [long_street, lambda r: phone(r, "phone1", "paren")]),
    (35, "first name spelled with one n; email in capitals; ZIP+4",
     [lambda r: set_(r, first_name="Glen", email=r["email"].upper()), zip4]),
    (37, "first and last name swapped; phone with dots",
     [swap, lambda r: phone(r, "phone2", "dots")]),
    (4, "short first name; long street type",
     [lambda r: set_(r, first_name="Jo"), long_street]),
]

# Rows that match nobody. Every value is invented. Some share a last name, a street name or a city
# with a customer, so that a loose match can go wrong.
NONES = [
    ("Marisol", "Quintero", "118 Orchard Ln", "Springfield", "Sangamon", "IL", "62704",
     "217-555-0142", "217-555-0177", "mquintero@example.com", "no customer has this name or address"),
    ("Thomas", "Butt", "41 Alder Ct", "Metairie", "Jefferson", "LA", "70001",
     "504-555-0163", None, "tbutt@example.com", "same last name as customer 60, other first name and address"),
    ("Oleksandr", "Petrenko", "902 Maple Ave", "Dayton", "Montgomery", "OH", "45402",
     "937-555-0120", "937-555-0121", "opetrenko@example.com", "no customer has this name or address"),
    ("Priya", "Raman", "27 Birch Way", "Fremont", "Alameda", "CA", "94538",
     "510-555-0188", None, "priya.raman@raman.test", "no customer has this name or address"),
    ("Joseph", "Cryor", "77 Mill Rd", "Tucson", "Pima", "AZ", "85701",
     "520-555-0134", None, "jcryor@example.com", "name like customer 98, other state and address"),
    ("Brenda", "Callan", "10 Benton Dr", "Reno", "Washoe", "NV", "89501",
     "775-555-0199", None, "bcallan@example.com", "name and street like customer 66, other city"),
    ("Ellis", "Dewar", "9 W Scyene Rd #3", "Baltimore", "Baltimore City", "MD", "21217",
     "410-555-0155", None, "ellis@dewar.test", "last name, street name and ZIP like customer 109, other first name and number"),
    (None, None, "55 Harbor Rd", "Duluth", "St. Louis", "MN", "55802",
     "218-555-0171", None, None, "a company with no customer record"),
]

# Rows that look like a customer but are another person.
TRAPS = [
    (79, "Raymond", "Chesterfield", "469 Outwater Ln", "San Diego", "CA", "92126",
     "858-555-7834", None, "raymond.chesterfield@example.com",
     "same address and phone as customer 79, another person in the same home"),
    (41, "Karl", "Blackwood", "701 S Harrison Rd", "San Francisco", "CA", "94104",
     "415-555-2761", None, "karl.blackwood@example.com",
     "same address and phone as customer 41, another person in the same home"),
    (68, "Roxane", "Campain Jr", "1048 Main St", "Fairbanks", "AK", "99708",
     "907-555-0164", None, "roxane.campain.jr@example.com",
     "child with the name of the parent (customer 68): same address, other phone and email"),
    (86, "Daniel", "Comnick", "7 Flowers Rd #403", "Trenton", "NJ", "08611",
     "609-555-8577", None, "dan.comnick@example.com",
     "name like customer 86 (Daniela), same address and phone, other email"),
]


def build():
    master = read_master()
    rows = []   # (incoming row dict, customer_id, kind, why)
    for cid, why, dirt in MATCHES:
        r = {k: master[cid][k] or None for k in COLS}
        for fn in dirt:
            fn(r)
        rows.append((r, cid, "match", why))
    for first, last, addr, city, county, state, zip5, p1, p2, email, why in NONES:
        company = "Harbor Supply Co" if first is None else None
        r = dict(first_name=first, last_name=last, company_name=company, address=addr, city=city,
                 county=county, state=state, zip=zip5, country="USA", phone1=p1, phone2=p2,
                 email=email, web_address=None)
        rows.append((r, None, "none", why))
    for cid, first, last, addr, city, state, zip5, p1, p2, email, why in TRAPS:
        m = master[cid]
        r = dict(first_name=first, last_name=last, company_name=None, address=addr, city=city,
                 county=m["county"], state=state, zip=zip5, country=m["country"], phone1=p1,
                 phone2=p2, email=email, web_address=None)
        rows.append((r, None, "trap", why))
    random.Random(50).shuffle(rows)
    return rows


def field(v):
    return "" if v is None else v


def render(rows):
    inc, truth = io.StringIO(), io.StringIO()
    w = csv.writer(inc, lineterminator="\n")
    w.writerow(["incoming_id"] + COLS)
    t = csv.writer(truth, lineterminator="\n")
    t.writerow(["incoming_id", "customer_id", "kind", "why"])
    for n, (r, cid, kind, why) in enumerate(rows, start=1):
        w.writerow([n] + [field(r[c]) for c in COLS])
        t.writerow([n, "" if cid is None else cid, kind, why])
    return inc.getvalue(), truth.getvalue()


def main():
    inc, truth = render(build())
    paths = {"incoming.csv": inc, "truth.csv": truth}
    if "--check" in sys.argv:
        bad = []
        for name, text in paths.items():
            with open(os.path.join(OUT, name), encoding="utf-8", newline="") as f:
                if f.read() != text:
                    bad.append(name)
        if bad:
            print("differs from the generator:", ", ".join(bad))
            return 1
        print("capstone data agrees with the generator")
        return 0
    os.makedirs(OUT, exist_ok=True)
    for name, text in paths.items():
        with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="") as f:
            f.write(text)
    print(f"wrote {len(paths)} files to {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
