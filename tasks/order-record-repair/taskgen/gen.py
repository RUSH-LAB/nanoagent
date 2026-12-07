"""Build order-record-repair: the student's parser and normalizer (src/plugin/repair.py, its parse, normalize and
repair) copied into verifiers/repair.py, contract.py cut to FieldName, and per case a folder of orders as the
shop's support team saved them (admin JSON exports, pasted order pages, what customers emailed), each case a different
kind of folder. Every plausible shortcut changes some case's answer. Run from the worktree: <repo>/.venv/bin/python gen.py"""

import importlib
import json
import re
import shutil
import sys
from pathlib import Path

TASK = "order-record-repair"
SUB = Path.cwd() / "submissions" / TASK
OUT = Path.cwd() / "tasks" / TASK
for old in (OUT / "use-cases").glob("files/*"):
    shutil.rmtree(old)
(OUT / "verifiers").mkdir(parents=True, exist_ok=True)
text = (SUB / "src/plugin/repair.py").read_text(encoding="utf-8").split("\ndef fetch_record", 1)[0]
text = re.sub(r'\nRECORDS = .*\n', "\n", text)
text = text.replace("from pathlib import Path\n", "")
text = re.sub(r"from contract import \([^)]*\)", "from contract import FieldName", text)
text = text.replace('"""Reading and normalizing order records: the bundled records (data/records.json) and the fixed rules."""',
                    '"""Reading and normalizing order records by the fixed rules: the student\'s src/plugin/repair.py, its parse, normalize and repair."""')
(OUT / "verifiers/repair.py").write_text(text.rstrip() + "\n", encoding="utf-8")
enum = re.search(r"^class FieldName\(Enum\):\n(?:    .*\n)+", (SUB / "contract.py").read_text(encoding="utf-8"), re.M)[0]
(OUT / "verifiers/contract.py").write_text(f'"""The student\'s contract.py, cut to the one type the copied solver uses."""\n\nfrom enum import Enum\n\n\n{enum}', encoding="utf-8")
# Per case, the saved order files, each as the support team saved it: an "Export order" JSON from the old shop's admin,
# the order page's fields pasted as name: value lines, or what a customer emailed in.
cases = {
    # A typical folder: admin exports and pasted order pages, a few fields to chase.
    "001": {
        "ticket-4813.txt": '{"order_id": "ORD-10231", "customer": "Mara Kowalski", "email": "mara.kowalski@fernhill.co.uk", "quantity": 2, "unit_price": 18.5, "country": "United Kingdom", "ship_date": "2026-11-18", "express": false, "notes": "gift wrap"}',
        "ticket-4834.txt": "order_id: ORD#10238\ncustomer: Tobias Brandt\nemail: T.Brandt@Kiefer-Werkstatt.de\nquantity: 1\nunit_price: $1,250.00\ncountry: Deutschland\nship_date: 06/05/2027\nexpress: yes",
        "ticket-4851.txt": "{'order_id': 'ORD-1024', 'customer': 'Lin Chen', 'email': 'lin.chen@harbourlight.ca', 'quantity': '3', 'unit_price': '45.00', 'country': 'Canada', 'ship_date': 'Dec 9, 2026', 'express': 'no'}",
        "ticket-4867.txt": '{"order_id": "ord 10247", "customer": "Oscar Hughes", "email": "oscar@hughesbakery.co.uk", "quantity": "1", "unit_price": "USD 89", "country": "England", "ship_date": "2026-12-02", "express": ""}',
        "ticket-4896.txt": "order_id: 10258\ncustomer: Priya Nair\nemail: mailto:priya.n@lotusloom.com\nquantity: 4\nunit_price: 12.30\ncountry: U.S.A\nship_date: December 14, 2026\nexpress: Y",
    },
    # Every order repairs in full, in every format the old shop produced.
    "002": {
        "ticket-4945.txt": '{order_id: "ORD10302", email: "jules@marchand-fleurs.fr", quantity: 6, unit_price: 7.5, country: "France", ship_date: "2027-01-15", express: 0}',
        "ticket-4964.txt": "{'order_id': 'Ord-10309', 'email': ' Nadia.Haddad@Cedarline.com ', 'quantity': '2.00', 'unit_price': '$1,045.5', 'country': 'usa', 'ship_date': '11/04/2026', 'express': 'TRUE',}",
        "ticket-4972.txt": "order_id: ORD_10315\nemail: kenji.mori@hikari-tea.jp\nquantity: 12\nunit_price: usd 24\ncountry: JP\nship_date: Feb 29, 2028\nexpress: f",
        "ticket-4981.txt": '{"order_id": "ORD-10321", "email": "mailto:rosa.lima@tallerlima.mx", "quantity": 1, "unit_price": 0, "country": "México", "ship_date": "December 3, 2026", "express": true, "notes": "replacement part, no charge"}',
        "ticket-5016.txt": "order_id: ord-10326\nemail: felix@nordlicht-optik.de\nquantity: 99\nunit_price: 0.99\ncountry: germany\nship_date: 2026-12-30\nexpress: N",
    },
    # Orders customers emailed in or pasted from other exports: free text, XML and a CSV row are not readable.
    "003": {
        "ticket-5079.txt": "Hi, I'd like to order 2 of the linen aprons (ORD-10297) at $14.50 each, shipping to Canada. I need them by 2027-01-08 so express please.\nThanks, Kim Park (kim.park@mapleandthread.ca)",
        "ticket-5114.txt": "<order><id>ORD-10335</id><email>amara.okoye@baobab-living.com</email><qty>3</qty><country>US</country></order>",
        "ticket-5154.txt": "order_id,email,quantity,unit_price,country,ship_date,express\nORD-10341,ivan.petrov@severtools.com,1,$310.00,US,2026-12-12,no",
        "ticket-5161.txt": '{"order_id": "ORD-10344", "customer": "Wei-Ting Lin", "email": "weiting@bambooleaf.tw", "quantity": 5, "unit_price": "$22.00", "country": "Taiwan", "ship_date": "2027-02-03", "express": "t"}',
        "ticket-5194.txt": "order_id: ORD-10348\ncustomer: Chloe Martin\nemail: chloe.martin@atelier-claire.fr\nquantity: 2\ncountry: FR\nexpress: no",
    },
    # Prices and quantities: what the money rules reject.
    "004": {
        "ticket-5281.txt": '{"order_id": "ORD-10402", "email": "dev.sharma@pinecrest-labs.com", "quantity": "2.5", "unit_price": "18.00", "country": "US", "ship_date": "2026-12-04", "express": "no"}',
        "ticket-5321.txt": '{"order_id": "ORD-10409", "email": "amelie.roux@papeterie-roux.fr", "quantity": 3, "unit_price": "12.345", "country": "FR", "ship_date": "2026-12-07", "express": "yes"}',
        "ticket-5329.txt": "order_id: ORD-10411\nemail: jonas.weber@weber-holz.de\nquantity: 2\nunit_price: 3,99\ncountry: deutschland\nship_date: Dec 11, 2026\nexpress: no",
        "ticket-5356.txt": "{'order_id': 'ORD-10416', 'email': 'grace.obi@sunfield.ca', 'quantity': '1', 'unit_price': '-5.00', 'country': 'CA', 'ship_date': '2026-12-15', 'express': 'n', 'notes': 'refund for a dented tin'}",
        "ticket-5360.txt": "order_id: ORD-10420\nemail: tom.ashby@ashbyandsons.co.uk\nquantity: 0\nunit_price: 12,00\ncountry: UK\nship_date: 2026-12-18\nexpress: yes",
        "ticket-5398.txt": '{"order_id": "ORD-10425", "email": "luis.ortega@cafeortega.mx", "quantity": "100", "unit_price": "$2,400", "country": "Mexico", "ship_date": "2027-01-05", "express": false}',
    },
    # Ids, addresses, dates and flags: what the other rules reject.
    "005": {
        "ticket-5449.txt": '{"order_id": "ORD-102345", "email": "sana.qureshi(at)indigo-press.com", "quantity": 2, "unit_price": "36.00", "country": "US", "ship_date": "2027-02-29", "express": "no"}',
        "ticket-5487.txt": "order_id: ORD-10441\nemail: hugo@lamarque\nquantity: 1\nunit_price: $64.90\ncountry: Holland\nship_date: 31/12/2026\nexpress: maybe",
        "ticket-5501.txt": "{'order_id': 'ORD-10446', 'email': 'ines.duarte@duarteceramica.com', 'quantity': '3', 'unit_price': '19.99', 'country': 'United States', 'ship_date': '10/11/2026', 'express': 'y'}",
        "ticket-5538.txt": '{"order_id": "ord_10452", "email": "keiko.tanaka@kumo-design.jp", "quantity": 1, "unit_price": 240, "country": "Japan", "ship_date": "January 20, 2027", "express": true}',
        "ticket-5546.txt": "order_id: ORD 10457\nemail: Liam.Byrne@Byrne-Outdoor.com\nquantity: 2\nunit_price: USD 58.5\ncountry: great britain\nship_date: 2027-01-22",
    },
}

PROMPTS = {
    "001": "We're moving our order history from the old shop into the new system, and the support team saved these orders as text files over the years, in whatever shape they came in (they're in the orders folder). Can you clean them up into the import format? Leave anything you can't repair blank so we know what to chase.",
    "002": "can you turn the orders in this folder into the import file for the new shop?",
    "003": "Forwarding this from Dana in support: \"These are the last orders from the old shop, the ones customers emailed in or that got copied out of other exports. Can you get them into the new import format? Whatever can't be read, leave blank and I'll chase it.\"",
    "004": "Finance says some of the orders we saved from the old shop look off. They're in the orders folder. Could you repair them into the import format and leave blank anything that isn't valid?",
    "005": "Before Friday's migration I need these saved orders cleaned into the new store's import format. They're in the orders folder, one file each. Blank out anything that can't be repaired.",
}

VERIFIER = '''"""Use case {n} of order-record-repair: the saved order files in use-cases/files/{n}/orders, repaired."""

from pathlib import Path

from orders import check_orders, expected_lines

ORDERS = Path(__file__).resolve().parent.parent / "use-cases/files/{n}/orders"
EXPECTED = expected_lines(ORDERS)


def check(run):
    return check_orders(run, EXPECTED)
'''
for case, saved in cases.items():
    folder = OUT / "use-cases/files" / case / "orders"
    folder.mkdir(parents=True)
    files = {}
    for name, raw in saved.items():
        (folder / name).write_text(raw + "\n", encoding="utf-8")
        files[f"orders/{name}"] = f"use-cases/files/{case}/orders/{name}"
    spec = {"prompt": PROMPTS[case], "verifier": f"verifiers/verifier_{case}.py", "files": files}
    (OUT / f"use-cases/{case}.json").write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (OUT / f"verifiers/verifier_{case}.py").write_text(VERIFIER.format(n=case), encoding="utf-8")

sys.path.insert(0, str(OUT / "verifiers"))
orders = importlib.import_module("orders")
repair = importlib.import_module("repair")
expected = {case: orders.expected_lines(OUT / "use-cases/files" / case / "orders") for case in cases}
for case, lines in expected.items():
    print(case, *lines, sep="\n  ")

# Shortcuts: each a different normalize for some raw values (the student's otherwise); each must change some case.
original = repair.normalize


def variant(change):
    def normalize(field, raw):
        got = change(field.value, raw.strip())
        return (got, "shortcut") if got is not None else original(field, raw)
    return normalize


def day_first(field, raw):
    if field == "ship_date" and (m := re.fullmatch(r"(\d{1,2})/(\d{1,2})/(\d{4})", raw)) and int(m[2]) <= 12:
        return f"{m[3]}-{int(m[2]):02d}-{int(m[1]):02d}" if int(m[1]) <= 31 else None
    return None


SHORTCUTS = {
    "dates read day first": day_first,
    "short order ids padded": lambda f, r: f"ORD-{int(m[1]):05d}" if f == "order_id" and (m := re.fullmatch(r"ORD-(\d{4})", r)) else None,
    "long order ids cut": lambda f, r: f"ORD-{m[1][:5]}" if f == "order_id" and (m := re.fullmatch(r"ORD-(\d{6})", r)) else None,
    "prices rounded to cents": lambda f, r: str(round(float(r) * 100)) if f == "unit_price" and re.fullmatch(r"\d+\.\d{3,}", r) else None,
    "comma as decimal point": lambda f, r: r.replace(",", "") if f == "unit_price" and re.fullmatch(r"\d+,\d{2}", r) else None,
    "negative prices kept": lambda f, r: str(round(float(r) * 100)) if f == "unit_price" and r.startswith("-") else None,
    "fractional quantity rounded": lambda f, r: str(round(float(r))) if f == "quantity" and re.fullmatch(r"\d+\.\d*[1-9]", r) else None,
    "quantity range ignored": lambda f, r: str(int(r)) if f == "quantity" and r in ("0", "100") else None,
    "blank express as false": lambda f, r: "false" if f == "express" and r == "" else None,
    "England as GB": lambda f, r: "GB" if f == "country" and r == "England" else None,
    "(at) emails fixed": lambda f, r: r.replace("(at)", "@") if f == "email" and "(at)" in r else None,
    "impossible dates rolled over": lambda f, r: "2027-03-01" if f == "ship_date" and r == "2027-02-29" else None,
}
for name, change in SHORTCUTS.items():
    repair.normalize = variant(change)
    hits = [case for case in cases if orders.expected_lines(OUT / "use-cases/files" / case / "orders") != expected[case]]
    print(f"{name:32} caught by {', '.join(hits) or 'NONE'}")
    assert hits, name
repair.normalize = original
original_parse = repair.parse
repair.parse = lambda raw: original_parse(raw) if not raw.startswith("Hi, ") else ([("order_id", "ORD-10297"), ("email", "kim.park@mapleandthread.ca")], "")
assert orders.expected_lines(OUT / "use-cases/files/003/orders") != expected["003"]
print("reading the free-text order caught by 003")
for cache in (OUT / "verifiers").glob("__pycache__"):
    shutil.rmtree(cache)
