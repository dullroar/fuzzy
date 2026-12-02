#!/usr/bin/env python3
"""Check the teaching CSVs in data/ against the legacy SQL Server setup scripts.

Run me when: a file in data/ changes, or the legacy setup scripts change.

    python3 exercises/test_data.py           check the CSVs (the gate)
    python3 exercises/test_data.py --write   rebuild the CSVs from the legacy scripts

The legacy scripts stay in Setup/ and Course/ as the source of record. This file
replays what they do (seed inserts, the zero-padding, the country cycle, the
PotentialMatches "mess things up" updates) in plain Python. It then compares the
result with the CSVs: row counts, distinct keys, aggregates, and named examples.
CSV conventions: UTF-8, LF line ends, header row, an empty field is NULL and
"" is the empty string.
"""
import csv
import io
import os
import re
import subprocess
import sys
from collections import Counter

import baseline

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
DATA = os.path.join(REPO, "data")
EXTRA_FOLDERS = ("samples", "capstone")  # new teaching data; not part of the legacy comparison

CUSTOMER_COLS = ["id", "first_name", "last_name", "company_name", "address", "city", "county",
                 "state", "zip", "country", "phone1", "phone2", "email", "web_address"]
INCOMING_COLS = ["incoming_id", "first_name", "last_name", "company_name", "address", "city",
                 "county", "state", "zip", "country", "phone1", "phone2", "email", "web_address"]
POSTAL_COLS = ["StateOrProvince", "FIPS", "Abbreviation"]
COURSE_CUSTOMER_COLS = ["LastName", "FirstName", "Street", "City", "State", "ZIP", "Phone",
                        "TotalPurchases", "TotalSpent"]
COURSE_MARKETING_COLS = ["LastName", "FirstName", "Street", "City", "State", "ZIP", "Phone"]
IMPORT_COLS = ["LastName", "FirstName", "Address1", "PostalCode", "MobilePhone"]

FILES = {
    "customers.csv": CUSTOMER_COLS,
    "incoming_customers.csv": INCOMING_COLS,
    "postal_abbreviations.csv": POSTAL_COLS,
    "course_customers.csv": COURSE_CUSTOMER_COLS,
    "course_marketing_list.csv": COURSE_MARKETING_COLS,
    "import_customers.csv": IMPORT_COLS,
}

TOKEN = re.compile(r"'(?:[^']|'')*'|NULL|-?\d+(?:\.\d+)?")


# ---------------------------------------------------------------- legacy parsing

def read_text(*parts):
    with open(os.path.join(REPO, *parts), encoding="utf-8") as f:
        return f.read()




def read_baseline(path):
    """Read a legacy file as it was in the baseline (exercises/baseline/).

    The course labs now hold DuckDB SQL, so the working copy of the Course setup
    script has no seed INSERT rows. The baseline copy is the source of record.
    """
    return baseline.read(path).decode("utf-8-sig").replace("\r\n", "\n")


def parse_values(text):
    """Return the value tuples of every INSERT ... VALUES(...) statement, in order."""
    rows = []
    for m in re.finditer(r"INSERT INTO\s+([\w.]+)\s+VALUES\s*\((.*?)\)\s*;?\s*$", text,
                         re.S | re.M):
        vals = []
        for t in TOKEN.findall(m.group(2)):
            if t == "NULL":
                vals.append(None)
            elif t.startswith("'"):
                vals.append(t[1:-1].replace("''", "'"))
            else:
                vals.append(t)
        rows.append((m.group(1), vals))
    return rows


def legacy_fake_demo():
    """dbo.USFakeDemoData in file order: last, first, company, address, city, county,
    state, zip, phone1, phone2, email, web."""
    rows = [v for t, v in parse_values(read_text("Setup", "Insert_USFakeDemoData.sql"))
            if t == "dbo.USFakeDemoData"]
    return rows


def legacy_postal():
    rows = [v for t, v in parse_values(read_text("Setup", "Recreate_Environment.sql"))
            if t == "ref.PostalAbbreviations"]
    return [[r[0], str(r[1]), r[2]] for r in rows]


def sort_key(s):
    return ("" if s is None else s).lower()


def build_customers():
    """Replay Setup/Recreate_Environment.sql: INSERT ... SELECT ... ORDER BY last, first."""
    src = legacy_fake_demo()
    order = sorted(range(len(src)), key=lambda i: (sort_key(src[i][0]), sort_key(src[i][1]), i))
    countries = ["USA", "U.S.A.", "US", "U.S.", "United States"]
    out = []
    for n, i in enumerate(order, start=1):
        last, first, company, address, city, county, state, zip_, p1, p2, email, web = src[i]
        out.append([str(n), first, last, company, address, city, county, state,
                    zip_.rjust(5, "0")[-5:], countries[n % 5], p1, p2, email, web])
    return out


def build_incoming(customers):
    """Replay Setup/Populate_PotentialMatches.sql."""
    cols = {c: i for i, c in enumerate(CUSTOMER_COLS)}

    def pm(c):
        return [c[cols[k]] for k in CUSTOMER_COLS[1:]]  # drop id

    def ci(i, c):  # column index inside a pm row
        return CUSTOMER_COLS[1:].index(c)

    ln, fn, co = ci(0, "last_name"), ci(0, "first_name"), ci(0, "company_name")
    rows = []
    for c in customers:
        last, comp = c[cols["last_name"]], c[cols["company_name"]]
        if ((last or "").lower().startswith("snedley") or last == "O'Connor"
                or last == "Garcia Lopez" or "snedley" in (comp or "").lower()
                or comp is not None):
            rows.append(pm(c))
    rest = [c for c in customers
            if c[cols["last_name"]] is not None
            and not c[cols["last_name"]].lower().startswith("snedley")]
    rest.sort(key=lambda c: (sort_key(c[cols["last_name"]]), int(c[0])))
    rows += [pm(c) for n, c in enumerate(rest, start=1) if n % 25 == 0]
    rows += [pm(c) for c in customers if c[cols["last_name"]] == "O'Connor"]

    def upd(col, new, where_col, where_vals):
        w, t = ci(0, where_col), ci(0, col)
        for r in rows:
            if r[w] is not None and r[w].lower() in [v.lower() for v in where_vals]:
                r[t] = new

    upd("first_name", "Gerald", "first_name", ["Jerry"])
    upd("first_name", "Roz", "first_name", ["Roslyn"])
    upd("first_name", "G.", "first_name", ["Gary"])
    upd("last_name", "Degroot-Smith", "last_name", ["Degroot"])
    p1, p2, zi = ci(0, "phone1"), ci(0, "phone2"), ci(0, "zip")
    for r in rows:
        if r[p1] is not None and r[p1][:3] in ("323", "707"):
            r[p1] = r[p1][-8:]
    for r in rows:
        if r[p2] is not None and r[p2][:3] in ("323", "707", "410"):
            r[p2] = r[p2][-8:]
    upd("city", "L.A.", "city", ["Los Angeles"])
    upd("city", "St. Martins", "city", ["Jefferson City"])
    upd("zip", None, "zip", ["07306", "90006", "21061"])
    upd("state", None, "zip", ["95054"])
    upd("email", "dkines@examplecom", "email", ["dkines@example.com"])
    upd("company_name", "Husser Associates", "last_name", ["Husser"])
    ad = ci(0, "address")
    for r in rows:
        if r[ad] is not None:
            r[ad] = re.sub(" rd", " Road", r[ad], flags=re.I)
    rows.append(["Mortimer", "Snedley, Jr.", None, "443 Arroyo", "Raton", None, "NM", "87740", None,
                 "575-555-0957", "575-555-0956", "mortimer.snedley.jr@example.com", None])
    rows.append(["Mortimer", "Snedley, Jr.", "Snedley and Sons LLC", "443 Arroyo RD", "Raton", None,
                 "NM", "87740", "United States", "575-555-0957", "575-555-0956",
                 "mortimer.snedley.jr@snedley.test", "www.snedley.test"])
    rows.append(["Clive", "Snedley", "Pining Fjordlands Homeward, L.L.C.",
                 "945 Benedict Arnold Ln", "Renous", "Northumberland", "NB", "E9E 0B6", "Canada",
                 "200-555-6438", "200-555-9236", "clive.snedley@example.com", None])
    # "The following sets ZIP+4 in a crude but effective way."
    for r in rows:
        if r[zi] is not None:
            tail = r[p1] if r[p1] is not None else (r[p2] if r[p2] is not None else "0000")
            r[zi] = r[zi] + "-" + tail[-4:]
    return [[str(n)] + r for n, r in enumerate(rows, start=1)]


def build_course():
    text = read_baseline("Course/00-Setup-Scripts.sql")
    cust, mkt = [], []
    for t, v in parse_values(text):
        if t == "Customer":
            # The seed has one row with the first two names reversed on purpose: keep it.
            cust.append(v)
        elif t == "MarketingList":
            mkt.append(v)
    return cust, mkt


def build_course_postal():
    return [[r[0], str(r[1]), r[2]] for t, r in
            parse_values(read_baseline("Course/00-Setup-Scripts.sql")) if t == "PostalAbbreviations"]


# ---------------------------------------------------------------- CSV reading and writing

def csv_field(v):
    if v is None:
        return ""
    if v == "":
        return '""'
    if any(ch in v for ch in ',"\r\n') or v != v.strip():
        return '"' + v.replace('"', '""') + '"'
    return v


def write_csv(path, header, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(",".join(header) + "\n")
        for r in rows:
            f.write(",".join(csv_field(v) for v in r) + "\n")


def read_csv(path, nullstr=None):
    """Read a CSV. An empty unquoted field is NULL; a quoted empty field is ''.
    nullstr: also treat this unquoted token as NULL (the import file uses NULL)."""
    with open(path, encoding="utf-8", newline="") as f:
        raw = f.read()
    if raw.startswith("﻿"):
        raise AssertionError(f"{os.path.basename(path)} has a byte order mark")
    if "\r" in raw:
        raise AssertionError(f"{os.path.basename(path)} has CR characters; use LF")
    rows, row, field, quoted, in_q, i = [], [], [], False, False, 0
    while i < len(raw):
        ch = raw[i]
        if in_q:
            if ch == '"':
                if raw[i + 1:i + 2] == '"':
                    field.append('"')
                    i += 1
                else:
                    in_q = False
            else:
                field.append(ch)
        elif ch == '"' and not field:
            in_q, quoted = True, True
        elif ch == ",":
            row.append(("".join(field), quoted))
            field, quoted = [], False
        elif ch == "\n":
            row.append(("".join(field), quoted))
            rows.append(row)
            row, field, quoted = [], [], False
        else:
            field.append(ch)
        i += 1
    assert not in_q and not field and not row, f"{os.path.basename(path)}: unterminated record"
    out = []
    for r in rows:
        out.append([None if (not q and (s == "" or s == nullstr)) else s for s, q in r])
    return out[0], out[1:]


# ---------------------------------------------------------------- checks

FAILURES = []


def check(cond, msg):
    if not cond:
        FAILURES.append(msg)
        print("FAIL:", msg)


def table(rows, cols):
    return [dict(zip(cols, r)) for r in rows]


def run_checks():
    loaded = {}
    for name, cols in FILES.items():
        path = os.path.join(DATA, name)
        if not os.path.exists(path):
            check(False, f"missing data/{name}")
            continue
        header, rows = read_csv(path, nullstr="NULL" if name == "import_customers.csv" else None)
        check(header == cols, f"{name}: header {header} != {cols}")
        check(all(len(r) == len(cols) for r in rows), f"{name}: a record has the wrong field count")
        loaded[name] = rows
    if FAILURES:
        return

    # Round trip: write what we read and compare with the file bytes (canonical form).
    for name, cols in FILES.items():
        if name == "import_customers.csv":
            continue
        buf = io.StringIO()
        buf.write(",".join(cols) + "\n")
        for r in loaded[name]:
            buf.write(",".join(csv_field(v) for v in r) + "\n")
        with open(os.path.join(DATA, name), encoding="utf-8", newline="") as f:
            check(f.read() == buf.getvalue(), f"{name}: round trip changed the file")

    # --- customers vs legacy seed
    cust = loaded["customers.csv"]
    legacy = legacy_fake_demo()
    check(len(cust) == len(legacy), f"customers: {len(cust)} rows, legacy seed {len(legacy)}")
    # H04: the Docker copies of the seed insert the same 508 rows as Setup/Insert_USFakeDemoData.sql.
    for variant in ("sql/original", "sql/changed", "sqlserver", "postgres"):
        vpath = os.path.join("Setup", "Docker", variant, "Insert_USFakeDemoData.sql")
        if os.path.isfile(os.path.join(REPO, vpath)):
            variant_rows = [v for t, v in parse_values(read_text(*vpath.split(os.sep)))
                            if t == "dbo.USFakeDemoData"]
            check(variant_rows == legacy,
                  f"{vpath}: rows differ from Setup/Insert_USFakeDemoData.sql")
    ids = [r[0] for r in cust]
    check(ids == [str(n) for n in range(1, len(cust) + 1)], "customers: id is not 1..N")
    check(len(set(ids)) == len(cust), "customers: id not unique")
    # Same records as the seed, ignoring order, id, zero padding and the country cycle.
    csv_seed = Counter((r[2], r[1], r[3], r[4], r[5], r[6], r[7], r[8].lstrip("0"),
                        r[10], r[11], r[12], r[13]) for r in cust)
    seed_cmp = Counter((r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7].lstrip("0"),
                        r[8], r[9], r[10], r[11]) for r in legacy)
    check(csv_seed == seed_cmp, "customers: values differ from the legacy seed (multiset)")
    check(all(r[8] is not None and len(r[8]) == 5 and r[8].isdigit() for r in cust),
          "customers: zip is not five digits")
    check(sum(1 for r in cust if r[8].startswith("0")) > 0, "customers: no zip keeps a leading zero")
    check(Counter(r[7] for r in cust) == Counter(
        (r[6]) for r in legacy), "customers: state counts differ from the legacy seed")
    check(Counter(r[9] for r in cust) == Counter(
        ["USA", "U.S.A.", "US", "U.S.", "United States"][n % 5] for n in range(1, len(cust) + 1)),
        "customers: country cycle differs")
    exp = build_customers()
    check([list(r) for r in cust] == [list(r) for r in exp],
          "customers.csv differs from the replay of the legacy scripts")
    check(sum(1 for r in cust if r[1] is None and r[2] is None) == 3,
          "customers: expected 3 company-only rows")
    non_ascii = sum(1 for r in cust for v in r if v and not v.isascii())
    print(f"  customers: {len(cust)} rows, {len(set(r[7] for r in cust))} states, "
          f"{non_ascii} non-ASCII values")

    # --- postal
    post = loaded["postal_abbreviations.csv"]
    check(post == legacy_postal(), "postal: differs from Recreate_Environment.sql")
    check(post == build_course_postal(), "postal: differs from the Course setup list")
    check(len(post) == 51 and len({r[2] for r in post}) == 51, "postal: expected 51 distinct codes")
    check({r[7] for r in cust} <= {r[2] for r in post}, "customers: a state is not in the postal list")
    check(next(r for r in post if r[2] == "AL")[1] == "1", "postal: FIPS lost")

    # --- incoming
    inc = loaded["incoming_customers.csv"]
    exp_inc = build_incoming(cust)
    check([list(r) for r in inc] == exp_inc,
          "incoming_customers.csv differs from the replay of Populate_PotentialMatches.sql")
    check([r[0] for r in inc] == [str(n) for n in range(1, len(inc) + 1)],
          "incoming: incoming_id is not 1..N")
    check(len(inc) == 34, f"incoming: expected 34 records, found {len(inc)}")

    # The import file is the 5-column export of the incoming table.
    imp = loaded["import_customers.csv"]
    check(len(imp) == len(inc), f"import file has {len(imp)} rows, incoming has {len(inc)}")
    mapped = [[r[2], r[1], r[4], r[8], r[10]] for r in inc]
    check([list(r) for r in imp] == mapped,
          "import_customers.csv does not equal the incoming table (last, first, address, zip, phone1)")

    # --- examples that the lessons depend on
    oc = [r for r in inc if r[2] == "O'Connor"]
    check(len(oc) == 2 and oc[0][1:] == oc[1][1:], "duplicate: O'Connor should appear twice, equal")
    check(len([r for r in cust if r[2] == "O'Connor"]) == 1, "customers: one O'Connor expected")
    jr = [r for r in inc if r[2] == "Snedley, Jr."]
    check(len(jr) == 3, "ambiguous: expected three 'Snedley, Jr.' incoming records")
    master_mort = [r for r in cust if r[1] == "Mortimer" and r[2] in ("Snedley", "Snedley, Jr.")]
    check(len(master_mort) == 4, "ambiguous: expected 4 Mortimer Snedley master records")
    check(any(r[10] == "575-555-0957" for r in master_mort)
          and any(r[10] == "575-555-0956" for r in master_mort),
          "ambiguous: phones 0956 and 0957 both expected")
    clive = [r for r in inc if r[1] == "Clive"]
    check(len(clive) == 1 and clive[0][8] == "E9E 0B6-6438", "unmatched: Clive Snedley row changed")
    check(not any(r[1] == "Clive" for r in cust), "unmatched: Clive must not be in the master")
    check(not any(r[8] and r[8].startswith("E9E") for r in cust), "unmatched: no Canadian master zip")
    check(any(r[8] == "07009-3423" for r in inc), "leading zero: 07009-3423 lost in incoming")
    check(any(r[8] == "01602-8576" for r in inc), "leading zero: 01602-8576 lost in incoming")
    check(any(r[1] == "Kaitlyn" and r[12] is not None for r in inc), "incoming email lost")
    check(any(r[12] == "dkines@examplecom" for r in inc), "dirty email dkines@examplecom lost")

    # Legacy claim: the exact join on all eight columns finds zero absolute matches.
    def norm_phone(p):
        return None if p is None else p.replace("-", "").replace("(", "").replace(")", "").replace(" ", "")
    ckeys = {(r[1] or "", r[2] or "", r[3] or "", r[8] or "", norm_phone(r[10]) or "",
              norm_phone(r[11]) or "", r[12] or "", r[13] or "") for r in cust}
    exact = [r for r in inc if (r[1] or "", r[2] or "", r[3] or "", r[8] or "",
                                 r[10] or "", r[11] or "", r[12] or "", r[13] or "") in ckeys]
    check(not exact, f"legacy: expected zero absolute matches, found {len(exact)}")

    # --- course data
    ccust, cmkt = build_course()
    check(len(ccust) == 10 and loaded["course_customers.csv"] == [
        [None if v is None else v for v in r] for r in ccust], "course customers differ from the setup")
    check(loaded["course_marketing_list.csv"] == cmkt, "course marketing list differs from the setup")
    cc = loaded["course_customers.csv"]
    check(any(r[0] == "Jim" and r[1] == "Lehmer" and r[5] is None for r in cc),
          "course: names-reversed row with NULL ZIP changed")
    check(any(r[6] == "618-555-0148 use this # for Jane, too" for r in cc),
          "course: quoted comma/phone text lost")
    check(any(r[2] == "Box 11, Rural Route HH" for r in cc), "course: quoted comma lost")
    check(any(r[3] == "O'Fallon" for r in cc) and any(r[3] == "OFallon" for r in cc),
          "course: city spelling variants lost")

    # --- hygiene
    for name in FILES:
        with open(os.path.join(DATA, name), "rb") as f:
            b = f.read()
        try:
            b.decode("utf-8")
        except UnicodeDecodeError:
            check(False, f"{name}: not UTF-8")
        check(b.endswith(b"\n"), f"{name}: no final newline")
    # The folders data/samples/ and data/capstone/ are new teaching data. They are not part of the
    # legacy comparison above, and the six canonical files are still compared byte for byte.
    for entry in sorted(os.listdir(DATA)):
        known = entry in FILES or entry == "README.md" or (entry in EXTRA_FOLDERS
                                                           and os.path.isdir(os.path.join(DATA, entry)))
        check(known, f"data/{entry}: not a canonical file, README.md, or one of the folders "
                     + ", ".join(f"data/{d}/" for d in EXTRA_FOLDERS))
    readme = os.path.join(DATA, "README.md")
    check(os.path.exists(readme), "data/README.md missing")
    if os.path.exists(readme):
        with open(readme, encoding="utf-8") as f:
            text = f.read()
        for name in FILES:
            check(name in text, f"data/README.md does not describe {name}")
        for word in ("UTF-8", "NULL", "leading zero", "Provenance", "synthetic"):
            check(word.lower() in text.lower(), f"data/README.md does not mention '{word}'")


def write_all():
    os.makedirs(DATA, exist_ok=True)
    cust = build_customers()
    write_csv(os.path.join(DATA, "customers.csv"), CUSTOMER_COLS, cust)
    inc = build_incoming(cust)
    write_csv(os.path.join(DATA, "incoming_customers.csv"), INCOMING_COLS, inc)
    write_csv(os.path.join(DATA, "postal_abbreviations.csv"), POSTAL_COLS, legacy_postal())
    cc, cm = build_course()
    write_csv(os.path.join(DATA, "course_customers.csv"), COURSE_CUSTOMER_COLS, cc)
    write_csv(os.path.join(DATA, "course_marketing_list.csv"), COURSE_MARKETING_COLS, cm)
    # The import file is the 5-column export of the incoming table; NULL is the text NULL.
    with open(os.path.join(DATA, "import_customers.csv"), "w", encoding="utf-8", newline="") as f:
        f.write(",".join(IMPORT_COLS) + "\n")
        for r in inc:
            vals = [r[2], r[1], r[4], r[8], r[10]]
            f.write(",".join("NULL" if v is None else csv_field(v) for v in vals) + "\n")
    print("wrote", len(cust), "customers,", len(inc), "incoming records")


def main():
    if "--write" in sys.argv:
        write_all()
        return 0
    run_checks()
    if FAILURES:
        print(f"{len(FAILURES)} check(s) failed")
        return 1
    print("data checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
