"""Coherent rows for schema-mapper's exports: each row is one customer, so a row's names, email, phone, city, state,
postal code and country agree with each other, as in a real export. The columns (headers, what each holds and its
field) are the submission's case; only the values are made here, each in the style its column's samples showed.

    rows(number, count) -> list of rows, one value per column of generator.case(number), in its order
"""

import hashlib

import generator

US = [  # city, state code, state name, area code, ZIP prefix
    ("Louisville", "KY", "Kentucky", "502", "402"), ("Birmingham", "AL", "Alabama", "205", "352"),
    ("Wichita", "KS", "Kansas", "316", "672"), ("Baltimore", "MD", "Maryland", "410", "212"),
    ("Des Moines", "IA", "Iowa", "515", "503"), ("Nashville", "TN", "Tennessee", "615", "372"),
    ("Raleigh", "NC", "North Carolina", "919", "276"), ("Tampa", "FL", "Florida", "813", "336"),
    ("Phoenix", "AZ", "Arizona", "602", "850"), ("Pittsburgh", "PA", "Pennsylvania", "412", "152"),
    ("Salt Lake City", "UT", "Utah", "801", "841"), ("Denver", "CO", "Colorado", "720", "802"),
    ("Boston", "MA", "Massachusetts", "617", "021"), ("Portland", "OR", "Oregon", "503", "972"),
]
US_FIRST = ["Emily", "James", "Olivia", "Michael", "Sophia", "Daniel", "Grace", "Ethan", "Hannah", "Noah", "Chloe",
            "Ryan", "Maya", "Lucas", "Ava", "Nathan"]
US_LAST = ["Thompson", "Walker", "Nguyen", "Patel", "Johnson", "Martinez", "Kim", "Anderson", "Okafor", "Brooks",
           "Rivera", "Fischer", "Hughes", "Coleman", "Reyes", "Sullivan"]
EU = {  # country: (phone prefix, first names, last names)
    "FRA": ("+33", ["Camille", "Lucas", "Inès", "Hugo", "Margot"], ["Lefebvre", "Moreau", "Girard", "Dubois"]),
    "AUT": ("+43", ["Jonas", "Lena", "Felix", "Anna"], ["Hofer", "Gruber", "Wagner", "Bauer"]),
    "NLD": ("+31", ["Sanne", "Daan", "Femke", "Bram"], ["de Vries", "Jansen", "Bakker", "Visser"]),
    "USA": ("+1", ["Emily", "James", "Olivia", "Daniel"], ["Thompson", "Walker", "Nguyen", "Brooks"]),
}
ES_FIRST = ["Lucía", "Javier", "Carmen", "Pablo", "Elena", "Diego", "Marta", "Sergio", "Laura", "Andrés", "Irene", "Raúl"]
ES_LAST = ["García", "Martínez", "López", "Sánchez", "Romero", "Navarro", "Torres", "Ruiz", "Díaz", "Moreno", "Gil",
           "Ortega"]
ES_STREETS = ["Calle Mayor", "Calle de Alcalá", "Avenida de América", "Calle Serrano", "Paseo de Gracia",
              "Calle Colón", "Calle San Vicente", "Gran Vía"]
COMPANIES = ["Blue Harbor LLC", "Nordwind AG", "Atelier Lumière", "Van Dijk Logistics BV", "Alpenblick GmbH",
             "Maison Girard SARL", "Brightway Foods Inc.", "Kanal Media BV"]
REPS = ["Aisha Hoffmann", "Maria Moreau", "Tom Becker", "Priya Raman", "Jonas Fontaine", "Clara Weiss"]
ES_REPS = ["Camille Lefebvre", "Diego Schmidt", "Ana Belén Ruiz", "Marc Puig"]
STREETS_US = ["Maple Ave", "Oak St", "Elm St", "Main St", "Cedar Ln", "Park Blvd", "Lake Dr", "Hillcrest Rd"]
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


class Draw:
    """Deterministic choices from SHA-256 of a label, so the files are the same on every run."""

    def __init__(self, label):
        self.label, self.count = label, 0

    def int(self, low, high):
        self.count += 1
        digest = hashlib.sha256(f"{self.label}:{self.count}".encode()).digest()
        return low + int.from_bytes(digest[:8], "big") % (high - low + 1)

    def pick(self, items):
        return items[self.int(0, len(items) - 1)]


def day(draw, first_year, last_year):
    return draw.int(first_year, last_year), draw.int(1, 12), draw.int(1, 28)


def money(cents, style):
    if style == "dollar":
        return f"${cents / 100:,.2f}"
    if style == "usd":
        return f"{cents / 100:,.2f} USD"
    return f"{cents / 100:.2f}"


def ascii_name(text):
    return generator.ascii_fold(text).lower().replace(" ", "")


def person(case, index, draw):
    """One customer of the case: everything a row says about them."""
    if case == 117:
        country = ["FRA", "AUT", "USA", "NLD"][index % 4]
        prefix, firsts, lasts = EU[country]
        first, last = firsts[(index // 4) % len(firsts)], lasts[(index // 4 + index // 4 // len(firsts)) % len(lasts)]
        digits = (f"{draw.int(201, 989)} 555 0{draw.int(100, 199)}" if country == "USA"
                  else f"{draw.int(1, 9)} {draw.int(10, 99)} {draw.int(10, 99)} {draw.int(10, 99)} {draw.int(10, 99)}")
        place = {"country": country, "phone": f"{prefix} {digits}"}
    elif case == 903:
        first, last = ES_FIRST[index % len(ES_FIRST)], ES_LAST[(index * 5 + index // 12) % len(ES_LAST)]
        place = {"country": "ESP", "street": f"{draw.pick(ES_STREETS)} {draw.int(2, 180)}",
                 "postal": f"{draw.pick(['28', '08', '46', '41', '29'])}{draw.int(1, 999):03d}"}
    else:
        first, last = US_FIRST[index % len(US_FIRST)], US_LAST[(index * 7 + index // 16) % len(US_LAST)]
        city, code, state, area, zip3 = US[(index * 3 + case) % len(US)]
        place = {"country": "USA", "city": city, "state_code": code, "state": state,
                 "phone": f"{area}-555-0{draw.int(100, 199)}", "postal": f"{zip3}{draw.int(10, 99)}",
                 "street": f"{draw.int(12, 4800)} {draw.pick(STREETS_US)}"}
    middle = chr(ord("A") + draw.int(0, 25))
    return {"first": first, "last": last, "middle": middle, **place,
            "birth": day(draw, 1948, 2002), "signup": day(draw, 2018, 2025),
            "ltv": draw.int(25000, 2500000)}


def value(case, column, who, draw, index):
    """The column's value for this customer, in the style of the column's samples."""
    kind, header = column.kind, column.header
    y, m, d = who["birth"]
    sy, sm, sd = who["signup"]
    first, last = who["first"], who["last"]
    if kind == "customer_id":
        return {42: f"00{draw.int(10000, 99999)}", 117: f"{draw.int(20000000, 69999999)}",
                305: f"00{draw.int(10000, 99999)}", 588: f"000{draw.int(10000, 99999)}"}[case]
    if kind == "first_name":
        return first
    if kind == "last_name":
        return last
    if kind == "full_name":
        return f"{first} {who['middle']}. {last}" if case in (42, 903) else f"{first} {last}"
    if kind == "email":
        domain = draw.pick(["example.com", "mail.example.com", "example.net", "shop.example.net"])
        if case == 588:
            return f"{ascii_name(first)[0]}{ascii_name(last)}@{domain}"
        return f"{ascii_name(first)}.{ascii_name(last)}@{domain}"
    if kind == "phone":
        return who["phone"]
    if kind == "birth_date":
        return f"{m:02d}/{d:02d}/{y}" if case == 305 else f"{d:02d}/{m:02d}/{y}"
    if kind == "signup_date":
        if case == 305:
            return f"{sd:02d}/{sm:02d}/{sy}"
        if case == 588:
            return f"{sd:02d}-{MONTHS[sm - 1]}-{sy}"
        return f"{sy}-{sm:02d}-{sd:02d} {draw.int(0, 23):02d}:{draw.int(0, 59):02d}:{draw.int(0, 59):02d}"
    if kind == "state":
        return who["state"] if case == 42 else who["state_code"]
    if kind == "city":
        return who["city"]
    if kind == "country":
        return who["country"]
    if kind == "street":
        return who["street"]
    if kind == "postal_code":
        return who["postal"]
    if kind == "lifetime_value":
        return money(who["ltv"], {42: "dollar", 117: "dollar", 305: "usd"}.get(case, "plain"))
    if kind == "sales_rep":
        return draw.pick(ES_REPS if case == 903 else REPS)
    if kind == "company":
        return COMPANIES[(index * 3) % len(COMPANIES)]
    if kind == "credit_limit":
        return f"${draw.int(10, 40) * 500:,}.00"
    if kind == "ref_code":
        return f"{chr(65 + draw.int(0, 25))}{chr(65 + draw.int(0, 25))}-{draw.int(1000, 9999)}-{chr(65 + draw.int(0, 25))}"
    if kind == "promo_code":
        return draw.pick(["FREESHIP", "SUMMER15", "VIP25", "BLACKFRI", "WELCOME10"])
    if kind == "category":
        return draw.pick(["Basic", "Standard", "Premium"])
    raise ValueError(f"case {case}: no values for a {kind} column ({header!r})")


def rows(number, count):
    columns = generator.case(number).columns
    out = []
    for index in range(count):
        draw = Draw(f"schema-mapper-rows:{number}:{index}")
        who = person(number, index, draw)
        out.append([value(number, column, who, draw, index) for column in columns])
    return out
