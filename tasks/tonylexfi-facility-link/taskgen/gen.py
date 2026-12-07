"""Writes tonylexfi-facility-link's five cases: a facility master export and an incoming feed export with CCNs and
prepared match keys, the analyst's request in words, verifiers on the student's rules.expected, and checks every
plausible mistake changes some case: python3 gen.py <repo>"""

import csv
import json
import re
import shutil
import sys
from pathlib import Path

REPO = Path(sys.argv[1])
TASK = REPO / "tasks/tonylexfi-facility-link"
sys.path.insert(0, str(TASK / "verifiers"))
import link  # noqa: E402

HEAD = ["CCN", "Facility Name", "Street Address", "City", "ZIP", "Name Key", "Address Key"]


SHORT = {"street": "st", "avenue": "ave", "boulevard": "blvd", "drive": "dr", "road": "rd", "east": "e", "west": "w"}


def key(text):
    """The prepared match key, as the feed's key preparation writes it: lower case, no punctuation, short street words."""
    return " ".join(SHORT.get(word, word) for word in re.sub(r"[^a-z0-9 ]", "", text.lower()).split())


def reg(fid, ccn, name, street, city, zip_):
    return [fid, ccn, name, street, city, zip_, key(name), key(street)]


def inc(rid, ccn, name, street, city, zip_, keys=None):
    """keys: (name key, address key), the master's for a variant spelling; derived from the raw text when None."""
    name_key, address_key = keys if keys else (key(name), key(street))
    return [rid, ccn, name, street, city, zip_, name_key, address_key]


CASES = {
    "001": ("This quarter's hospital licensing feed from the state came in. Can you link each record to our facility "
            "master? Both exports are attached. Anything you can't link with confidence, just say so.",
            [reg("F0101", "100007", "AdventHealth Orlando", "601 E Rollins St", "Orlando", "32803"),
             reg("F0102", "100006", "Orlando Health Orlando Regional Medical Center", "52 W Underwood St", "Orlando", "32806"),
             reg("F0103", "100151", "Winter Park Memorial Hospital", "200 N Lakemont Ave", "Winter Park", "32792"),
             reg("F0104", "100151", "Winter Park Memorial East Campus", "1950 Aloma Ave", "Winter Park", "32792"),
             reg("F0105", "104022", "Lakeside Behavioral Health", "1800 Mercy Dr", "Orlando", "32808"),
             reg("F0106", "", "Central Florida Surgery Center", "3001 N Orange Ave", "Orlando", "32803")],
            [inc("R001", "100007", "ADVENTHEALTH ORLANDO", "601 EAST ROLLINS STREET", "ORLANDO", "32803"),
             inc("R002", "", "Orlando Regional Med. Ctr", "52 West Underwood Street", "Orlando", "32806",
                 ("orlando health orlando regional medical center", "52 w underwood st")),
             inc("R003", "100151", "Winter Park Memorial", "200 N Lakemont Ave", "Winter Park", "32792"),
             inc("R004", "104999", "Lakeside Behavioral Health", "1800 Mercy Dr", "Orlando", "32808"),
             inc("R005", "", "Central Florida Surgery Center", "3001 N Orange Ave", "Orlando", "32803"),
             inc("R006", "", "Winter Park Memorial Hospital", "", "Winter Park", "32792", ("winter park memorial hospital", "")),
             inc("R007", "104022", "AdventHealth Orlando", "601 E Rollins St", "Orlando", "32803")]),
    "002": ("Could you match the nursing home list the ombudsman's office sent us against our facility master? I've "
            "attached both. I only want links we can stand behind.",
            [reg("N2201", "105441", "Bayview Rehabilitation and Nursing", "4500 Gulf Blvd", "St Petersburg", "33706"),
             reg("N2202", "105512", "Palm Terrace Care Center", "711 Palm Ave", "Tampa", "33605"),
             reg("N2203", "105600", "Sunrise Gardens", "12 Citrus Way", "Clearwater", "33755"),
             reg("N2204", "105601", "Sunrise Gardens", "12 Citrus Way", "Clearwater", "33755"),
             reg("N2205", "105733", "Harbor Oaks Health Center", "900 Harbor Dr", "Tampa", "33602")],
            [inc("A101", "", "Bayview Rehab & Nursing", "4500 Gulf Boulevard", "St. Petersburg", "33706",
                 ("bayview rehabilitation and nursing", "4500 gulf blvd")),
             inc("A102", "105512", "Palm Terrace Care Ctr", "711 Palm Avenue", "Tampa", "33605"),
             inc("A103", "", "Sunrise Gardens", "12 Citrus Way", "Clearwater", "33755"),
             inc("A104", "105733", "Harbor Oaks Health Center", "900 Harbor Dr", "Tampa", "33602"),
             inc("A105", "", "Harbor Oaks Health Center", "900 Harbor Dr", "Tampa", "")]),
    "003": ("dialysis center feed is attached along with our master list. can you tell me which master facility each "
            "record is?",
            [reg("D0310", "102501", "Northside Kidney Center", "350 Main St", "Gainesville", "32601"),
             reg("D0311", "102502", "Northside Kidney Center West", "4100 Newberry Rd", "Gainesville", "32607"),
             reg("D0312", "102530", "Ocala Dialysis", "22 SW 17th St", "Ocala", "34471"),
             reg("D0313", "102530", "Ocala Dialysis Home Program", "24 SW 17th St", "Ocala", "34471"),
             reg("D0314", "", "Alachua Renal Care", "1500 NW 8th Ave", "Gainesville", "32603")],
            [inc("K01", "102502", "Northside Kidney Ctr - West", "4100 Newberry Road", "Gainesville", "32607"),
             inc("K02", "102530", "Ocala Dialysis", "22 SW 17th St", "Ocala", "34471"),
             inc("K03", "", "Alachua Renal Care", "1500 NW 8th Ave", "Gainesville", "32603"),
             inc("K04", "102599", "Northside Kidney Center", "350 Main St", "Gainesville", "32601"),
             inc("K05", "", "Ocala Dialysis", "22 S.W. 17th Street", "Ocala", "34471", ("ocala dialysis", "22 sw 17th st")),
             inc("K06", "", "Northside Kidney Center", "350 Main Street", "Gainesville", "32601")]),
    "004": ("We're merging the home health agency roster from the licensing board into our system. Before we load it, "
            "can you link each roster record to a facility in our master? Exports for both are attached.",
            [reg("H4001", "107301", "Coastal Home Health", "88 Ocean Ave", "Jacksonville", "32202"),
             reg("H4002", "107302", "Coastal Home Health", "1200 Beach Blvd", "Jacksonville", "32250"),
             reg("H4003", "107388", "First Coast Visiting Nurses", "410 Riverside Ave", "Jacksonville", "32204"),
             reg("H4004", "", "St Johns Home Care", "75 King St", "St Augustine", "32084"),
             reg("H4005", "", "St Johns Home Care", "75 King St", "St Augustine", "32084")],
            [inc("B01", "", "Coastal Home Health", "1200 Beach Blvd.", "Jacksonville", "32250", ("coastal home health", "1200 beach blvd")),
             inc("B02", "107388", "First Coast Visiting Nurse Assn", "410 Riverside Avenue", "Jacksonville", "32204"),
             inc("B03", "", "St. Johns Home Care", "75 King Street", "St. Augustine", "32084", ("st johns home care", "75 king st")),
             inc("B04", "107301", "Coastal Home Health", "1200 Beach Blvd", "Jacksonville", "32250"),
             inc("B05", "107390", "First Coast Visiting Nurses", "410 Riverside Ave", "Jacksonville", "32204")]),
    "005": ("Hospice providers from the state survey are in the attached feed, and our facility master is attached "
            "too. Which of our facilities is each one? Flag any you can't pin down.",
            [reg("P5101", "101520", "Big Bend Hospice", "1723 Mahan Center Blvd", "Tallahassee", "32308"),
             reg("P5102", "101544", "Covenant Care", "5041 N 12th Ave", "Pensacola", "32504"),
             reg("P5103", "101544", "Covenant Care Panama City", "107 W 19th St", "Panama City", "32405"),
             reg("P5104", "101590", "Emerald Coast Hospice", "4374 Lafayette St", "Marianna", "32446"),
             reg("P5105", "", "Gulf Breeze Hospice House", "300 Shoreline Dr", "Gulf Breeze", "32561")],
            [inc("S1", "101520", "Big Bend Hospice Inc", "1723 Mahan Center Boulevard", "Tallahassee", "32308"),
             inc("S2", "", "Covenant Care", "5041 N 12th Ave", "Pensacola", "32504"),
             inc("S3", "101544", "Covenant Care", "5041 N 12th Ave", "Pensacola", "32504"),
             inc("S4", "", "Emerald Coast Hospice", "4374 Lafayette St", "", "", ("emerald coast hospice", "4374 lafayette st")),
             inc("S5", "", "Gulf Breeze Hospice Hse", "300 Shoreline Drive", "Gulf Breeze", "32561",
                 ("gulf breeze hospice house", "300 shoreline dr")),
             inc("S6", "101599", "Emerald Coast Hospice", "4374 Lafayette St", "Marianna", "32446")]),
}

VERIFIER = '''"""Use case {n} of tonylexfi-facility-link."""

from link import check_links, link_lines

EXPECTED = link_lines("{n}")


def check(run):
    return check_links(run, EXPECTED)
'''


def misread(master, feed, *, fallback=False, keys_first=False, partial_keys=False, first_of_many=False, raw_text=False):
    lines = []
    for r in sorted(feed):
        rid, ccn, name, street, _, zip_, nk, ak = r
        if raw_text:
            nk, ak = name.lower(), street.lower()
        keys = (nk, ak, zip_)

        def composite():
            used = [i for i, k in enumerate(keys) if k] if partial_keys else ([0, 1, 2] if all(keys) else [])
            if not used:
                return []
            return [m for m in master if all((m[2].lower(), m[3].lower(), m[5])[i] == keys[i] if raw_text
                                             else (m[6], m[7], m[5])[i] == keys[i] for i in used)]
        found = composite() if keys_first and all(keys) else []
        if not found:
            found = [m for m in master if m[1] == ccn] if ccn else composite()
            if ccn and not found and fallback:
                found = composite()
        if len(found) == 1 or (found and first_of_many):
            lines.append(f"{rid} {found[0][0]}")
        else:
            lines.append(f"{rid} {'ambiguous' if found else 'unmatched'}")
    return lines


MISTAKES = {"an unknown CCN falls back to the keys": {"fallback": True},
            "the keys tried before the CCN": {"keys_first": True},
            "a blank key ignored, the rest matched": {"partial_keys": True},
            "the first of several matches taken": {"first_of_many": True},
            "raw names and addresses compared": {"raw_text": True}}
for folder in (TASK / "use-cases/files").glob("*"):
    shutil.rmtree(folder)
for n, (prompt, master, feed) in CASES.items():
    folder = TASK / "use-cases/files" / n
    folder.mkdir(parents=True)
    for name, first, rows in (("facility_master.csv", "Facility ID", master), ("incoming_feed.csv", "Record ID", feed)):
        with open(folder / name, "w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle, lineterminator="\n")
            writer.writerow([first, *HEAD])
            writer.writerows(rows)
    (TASK / f"verifiers/verifier_{n}.py").write_text(VERIFIER.format(n=n), encoding="utf-8")
    use = {"prompt": prompt, "verifier": f"verifiers/verifier_{n}.py",
           "files": {name: f"use-cases/files/{n}/{name}" for name in ("facility_master.csv", "incoming_feed.csv")}}
    (TASK / f"use-cases/{n}.json").write_text(json.dumps(use, indent=2) + "\n", encoding="utf-8")
    expected = link.link_lines(n)
    assert expected == misread(master, feed), (n, expected, misread(master, feed))
    print(n, expected)
bad = False
for mistake, kw in MISTAKES.items():
    changed = [n for n, (_, master, feed) in CASES.items() if misread(master, feed, **kw) != misread(master, feed)]
    print(f"{mistake:40} {' '.join(changed) or 'NONE'}")
    bad |= not changed
shutil.rmtree(TASK / "verifiers/__pycache__", ignore_errors=True)
sys.exit(1 if bad else 0)
