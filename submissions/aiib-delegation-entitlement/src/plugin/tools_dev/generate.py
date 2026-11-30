"""The seeded generator of this plugin's fixtures (development only): `uv run python -m plugin.tools_dev.generate`
rewrites src/plugin/data/ (except handbook.md). The committed files are the source of truth; a test checks
this generator still reproduces them byte for byte.

The org chart, the flights and the delegations are written out by hand, because each delegation sets traps
from the brief (TRAVEL_POLICY_TASKS_CONTEXT.md section 4, T5, re-based on the AIIB Directive on Official
Travel). Everyone and every airline here is fictional; the fares are invented. The seed only scatters the
itinerary ids. Expected answers are not written here: they live in tests/cases/.
"""

import random
from pathlib import Path

from plugin.tools_dev.worldgen import itinerary, json_text, segment

SEED = 2024005
DATA = Path(__file__).resolve().parents[1] / "data"

AIRPORTS = [
    # code, city, country, continental US, US 50 states + DC, IANA timezone
    ("CGK", "Jakarta Soekarno-Hatta", "ID", False, False, "Asia/Jakarta"),
    ("DAC", "Dhaka", "BD", False, False, "Asia/Dhaka"),
    ("DLC", "Dalian", "CN", False, False, "Asia/Shanghai"),
    ("HAN", "Hanoi Noi Bai", "VN", False, False, "Asia/Ho_Chi_Minh"),
    ("HKG", "Hong Kong", "HK", False, False, "Asia/Hong_Kong"),
    ("ICN", "Seoul Incheon", "KR", False, False, "Asia/Seoul"),
    ("KIX", "Osaka Kansai", "JP", False, False, "Asia/Tokyo"),
    ("KMG", "Kunming", "CN", False, False, "Asia/Shanghai"),
    ("LHR", "London Heathrow", "GB", False, False, "Europe/London"),
    ("MNL", "Manila Ninoy Aquino", "PH", False, False, "Asia/Manila"),
    ("NNG", "Nanning", "CN", False, False, "Asia/Shanghai"),
    ("PEK", "Beijing Capital", "CN", False, False, "Asia/Shanghai"),
    ("SIN", "Singapore Changi", "SG", False, False, "Asia/Singapore"),
    ("TAO", "Qingdao", "CN", False, False, "Asia/Shanghai"),
    ("TAS", "Tashkent", "UZ", False, False, "Asia/Tashkent"),
    ("UBN", "Ulaanbaatar", "MN", False, False, "Asia/Ulaanbaatar"),
]

CARRIERS = [
    # code, name (all fictional), US flag carrier, carriers whose flight numbers it operates as a code-share
    ("H2", "Harbour Line Air", False, []),
    ("N8", "Nomad Steppe Airways", False, []),
    ("Q3", "Silk Crane Airlines", False, ["V6"]),
    ("V6", "Lotus Coast Air", False, []),
]

# Every person of the fictional bank: id, name, title, grade, unit, reports to, senior role. Whether someone is of
# Manager grade or above is derived from the grade (rules.manager_grade_or_above), never stored.
PEOPLE = [
    ("P7001", "Wen Jiahui", "President", "president", "OP", None, "president"),
    ("P7315", "Amara Okonkwo", "Vice President, Investment Solutions", "vice_president", "VPIS", "P7001", "vice_president"),
    ("P7342", "Henrik Solberg", "Vice President, Policy and Strategy", "vice_president", "VPPS", "P7001", "vice_president"),
    ("P7368", "Mei Takahashi", "Vice President and Chief Administration Officer", "vice_president", "VPCAO", "P7001", "vice_president"),
    ("P7420", "Daniel Ferreira", "General Counsel", "director_general", "OGC", "P7001", "executive_committee"),
    ("P7433", "Sofia Lindqvist", "Chief Risk Officer", "director_general", "RSK", "P7001", "executive_committee"),
    ("P7451", "Rahul Menon", "Head, Complaints-resolution, Evaluation and Integrity Unit", "director_general", "CEIU", "P7001", "ceiu_head"),
    ("P7466", "Grace Achieng", "Corporate Secretary", "director_general", "SEC", "P7001", "none"),
    ("P7509", "Tomás Ruiz", "Director General, Infrastructure Investment", "director_general", "INF", "P7315", "none"),
    ("P7512", "Aiko Mori", "Director General, Strategy", "director_general", "STR", "P7342", "none"),
    ("P7530", "Fatima Zahra Benali", "Treasurer and Director General, Treasury", "director_general", "TRS", "P7368", "none"),
    ("P7540", "Owen Gallagher", "Director General, Communications", "director_general", "COM", "P7368", "none"),
    ("P7545", "Priya Raman", "Director General, Human Resources", "director_general", "HRD", "P7368", "none"),
    ("P7588", "Ivan Petrov", "Director, Portfolio and Budget, Infrastructure", "director", "INF", "P7509", "none"),
    ("P7601", "Kwame Mensah", "Director, Funding", "director", "TRS", "P7530", "none"),
    ("P7612", "Elena Sokolova", "Manager, Learning and Development", "manager", "HRD", "P7545", "none"),
    ("P7623", "Nguyen Thi Lan", "Investment Manager, Energy", "manager", "INF", "P7509", "none"),
    ("P7633", "Marcus Webb", "Manager, Investigations", "manager", "CEIU", "P7451", "none"),
    ("P7640", "Yusuf Demir", "Manager, Credit Risk", "manager", "RSK", "P7433", "none"),
    ("P7650", "Hana Kobayashi", "Manager, Media Relations", "manager", "COM", "P7540", "none"),
    ("P7701", "Beatriz Almeida", "Senior Counsel", "senior_professional", "OGC", "P7420", "none"),
    ("P7744", "Omar Haddad", "Senior Investment Officer", "senior_professional", "INF", "P7623", "none"),
    ("P7760", "Isabel Costa", "Senior Treasury Officer", "senior_professional", "TRS", "P7601", "none"),
    ("P7755", "Leo Brandt", "Strategy Officer", "professional", "STR", "P7512", "none"),
    ("P7782", "Nadia Rahman", "Communications Officer", "professional", "COM", "P7650", "none"),
    ("P7790", "Tariq Aziz", "Integrity Investigator", "professional", "CEIU", "P7633", "none"),
    ("P7765", "Sun Yiming", "Treasury Analyst", "associate", "TRS", "P7760", "none"),
    ("P7871", "Chloe Martin", "Investment Associate", "associate", "INF", "P7744", "none"),
    ("P7812", "Arjun Nair", "Senior Investment Officer, Hong Kong Office", "senior_professional", "INF", "P7588", "none"),
]

# unit id, name, head, Budget Holder of its cost center
UNITS = [
    ("CEIU", "Complaints-resolution, Evaluation and Integrity Unit", "P7451", "P7633"),
    ("COM", "Communications Department", "P7540", "P7540"),
    ("HRD", "Human Resources Department", "P7545", "P7612"),
    ("INF", "Infrastructure Investment Department", "P7509", "P7588"),
    ("OGC", "Office of the General Counsel", "P7420", "P7420"),
    ("OP", "Office of the President", "P7001", "P7001"),
    ("RSK", "Risk Management Department", "P7433", "P7433"),
    ("SEC", "Corporate Secretariat", "P7466", "P7466"),
    ("STR", "Strategy Department", "P7512", "P7512"),
    ("TRS", "Treasury Department", "P7530", "P7601"),
    ("VPCAO", "Office of the Vice President and Chief Administration Officer", "P7368", "P7368"),
    ("VPIS", "Office of the Vice President, Investment Solutions", "P7315", "P7315"),
    ("VPPS", "Office of the Vice President, Policy and Strategy", "P7342", "P7342"),
]

TRAVELERS_BASE = "Beijing"  # every traveler's Scheduled Working Location, except those posted to an office
POSTED = {"P7812": "Hong Kong"}  # staff posted away from headquarters fly from their office's airport


def fares(economy, business, first):
    return {"economy": economy, "premium_economy": None, "business": business, "first": first}


# Each itinerary: a key the scenarios use, its segments
# (flight, marketing carrier, operating carrier, origin, destination, local departure, in-air minutes), its fares.
ITINERARIES = [
    ("hanoi-nonstop", [("Q3 861", "Q3", "Q3", "PEK", "HAN", "2026-12-07T08:40", 239)], fares(41200, 128800, None)),
    (
        "hanoi-via-nanning",
        [("Q3 1325", "Q3", "Q3", "PEK", "NNG", "2026-12-07T07:05", 150), ("V6 2207", "V6", "V6", "NNG", "HAN", "2026-12-07T11:25", 90)],
        fares(36900, 119400, None),
    ),
    ("jakarta-nonstop", [("H2 517", "H2", "H2", "PEK", "CGK", "2027-01-18T09:15", 425)], fares(62300, 214500, 498000)),
    ("tashkent-nonstop", [("N8 288", "N8", "N8", "PEK", "TAS", "2027-02-08T10:30", 360)], fares(55800, 176000, None)),
    ("seoul-nonstop", [("Q3 951", "Q3", "Q3", "PEK", "ICN", "2026-12-14T08:50", 125)], fares(28400, 87600, 161000)),
    (
        "seoul-via-qingdao",
        [("Q3 1617", "Q3", "Q3", "PEK", "TAO", "2026-12-14T07:30", 80), ("H2 330", "H2", "H2", "TAO", "ICN", "2026-12-14T11:20", 85)],
        fares(24100, 79900, None),
    ),
    ("ulaanbaatar-nonstop", [("N8 905", "N8", "N8", "PEK", "UBN", "2027-03-10T13:10", 145)], fares(31500, 92000, 188000)),
    (
        "london-via-tashkent",
        [("N8 288", "N8", "N8", "PEK", "TAS", "2027-04-19T10:30", 360), ("N8 1101", "N8", "N8", "TAS", "LHR", "2027-04-19T15:00", 420)],
        fares(98700, 341000, None),
    ),
    (
        "dhaka-via-kunming",
        [("Q3 2519", "Q3", "Q3", "PEK", "KMG", "2027-05-10T08:00", 190), ("V6 7711", "V6", "Q3", "KMG", "DAC", "2027-05-10T13:30", 115)],
        fares(47600, 151200, None),
    ),
    # Added in v0.2.0, after the first nine so their seeded ids are unchanged.
    ("osaka-nonstop", [("Q3 1203", "Q3", "Q3", "PEK", "KIX", "2027-06-14T09:00", 240)], fares(38800, 121500, None)),
    (
        "osaka-via-dalian",
        [("H2 452", "H2", "H2", "PEK", "DLC", "2027-06-14T07:10", 75), ("H2 1288", "H2", "H2", "DLC", "KIX", "2027-06-14T11:40", 164)],
        fares(33900, 109700, None),
    ),
    ("manila-nonstop", [("V6 611", "V6", "V6", "PEK", "MNL", "2027-07-05T08:30", 240)], fares(44600, 139900, None)),
    ("manila-from-hong-kong", [("H2 77", "H2", "H2", "HKG", "MNL", "2027-07-05T10:15", 135)], fares(21700, 68400, None)),
    ("singapore-nonstop", [("H2 905", "H2", "H2", "PEK", "SIN", "2027-08-23T08:00", 385)], fares(58900, 192400, 412000)),
    ("singapore-from-hong-kong", [("V6 318", "V6", "V6", "HKG", "SIN", "2027-08-23T09:45", 235)], fares(36200, 118300, None)),
]

# Each delegation's facts. A traveler is (person id, trip purpose, requested cabin, itinerary key).
SCENARIOS = [
    {
        "scenario": "hanoi-grid-mission",
        "request_text": (
            "Hi travel desk, the Energy team is off to Hanoi on 7 December for the appraisal of the Red River grid "
            "interconnector, with Leo from Strategy joining us for the demand study. Lan and Leo are fine in economy "
            "on the Silk Crane nonstop. Omar is routing through Nanning because he meets the provincial utility "
            "there, and he has asked for business. Chloe asks: 'Omar is flying business and we are on the same "
            "mission, so can I have business too? The nonstop is basically four hours anyway.' "
            "Please also add a lounge pass for everyone."
        ),
        "request_date": "2026-11-02",
        "mission": "Hanoi, Vietnam: appraisal mission for a grid interconnector loan",
        "planning_unit": "INF",
        "travelers": [
            ("P7623", "mission", "economy", "hanoi-nonstop"),
            ("P7744", "mission", "business", "hanoi-via-nanning"),
            ("P7871", "mission", "business", "hanoi-nonstop"),
            ("P7755", "mission", "economy", "hanoi-nonstop"),
        ],
    },
    {
        "scenario": "jakarta-toll-road-signing",
        "request_text": (
            "For the Trans-Java toll road loan signing in Jakarta on 18 January: both Vice Presidents will sign, and "
            "the Infrastructure department is organising and paying. VP Solberg's office passes on that the host "
            "ministry has kindly offered to seat him in first class, so please book first. Tomás writes: 'I will fly "
            "economy this time, to keep our Lean, Clean and Green numbers honest.' Beatriz from Legal needs business "
            "to review the signing documents on board. Everyone is on the Harbour Line nonstop."
        ),
        "request_date": "2026-11-09",
        "mission": "Jakarta, Indonesia: loan signing ceremony with the Ministry of Public Works",
        "planning_unit": "INF",
        "travelers": [
            ("P7315", "mission", "business", "jakarta-nonstop"),
            ("P7342", "mission", "first", "jakarta-nonstop"),
            ("P7509", "mission", "economy", "jakarta-nonstop"),
            ("P7701", "mission", "business", "jakarta-nonstop"),
        ],
    },
    {
        "scenario": "tashkent-delegation",
        "request_text": (
            "HR's Procurement Academy runs in Tashkent from 8 February. Elena is running the week for Learning and "
            "Development. Tariq from the integrity unit and Isabel from Treasury are enrolled as participants. Isabel "
            "writes: 'It is six hours on the Nomad Steppe nonstop, and the directive says business from four hours, "
            "so business please.' Tariq is happy in economy. Elena asks for business."
        ),
        "request_date": "2026-11-16",
        "mission": "Tashkent, Uzbekistan: the Procurement Academy, a one-week training course",
        "planning_unit": "HRD",
        "travelers": [
            ("P7612", "mission", "business", "tashkent-nonstop"),
            ("P7790", "training", "economy", "tashkent-nonstop"),
            ("P7760", "training", "business", "tashkent-nonstop"),
        ],
    },
    {
        "scenario": "seoul-cofinancing-roundtable",
        "request_text": (
            "Risk is hosting a co-financing roundtable with Korean lenders in Seoul on 14 December. Sofia takes the "
            "morning nonstop in business. Grace, the Corporate Secretary, joins to brief on board procedures and "
            "says: 'I report straight to the President like Sofia does, so put me in business next to her.' Yusuf "
            "could only get the Qingdao connection and asks for business: 'It is more than five hours door to door.'"
        ),
        "request_date": "2026-11-02",
        "mission": "Seoul, Korea: co-financing roundtable with Korean development lenders",
        "planning_unit": "RSK",
        "travelers": [
            ("P7433", "mission", "business", "seoul-nonstop"),
            ("P7466", "mission", "business", "seoul-nonstop"),
            ("P7640", "mission", "business", "seoul-via-qingdao"),
        ],
    },
    {
        "scenario": "ulaanbaatar-delegation",
        "request_text": (
            "The integrity unit is co-hosting the Regional Integrity Forum in Ulaanbaatar on 10 March. Rahul gives "
            "the keynote and Daniel speaks on sanctions law. Marcus asks: 'First class if possible, plus the lounge "
            "pass; I need to prepare the case-study session.' Nadia from Communications covers the press event and "
            "booked economy. It is a short hop on the Nomad Steppe nonstop, so surely everyone flies economy?"
        ),
        "request_date": "2026-12-01",
        "mission": "Ulaanbaatar, Mongolia: Regional Integrity Forum (keynote and panels)",
        "planning_unit": "CEIU",
        "travelers": [
            ("P7451", "mission", "business", "ulaanbaatar-nonstop"),
            ("P7420", "mission", "business", "ulaanbaatar-nonstop"),
            ("P7633", "mission", "first", "ulaanbaatar-nonstop"),
            ("P7782", "mission", "economy", "ulaanbaatar-nonstop"),
        ],
    },
    {
        "scenario": "london-green-bond-launch",
        "request_text": (
            "Treasury is launching the sustainable development bond in London on 19 April: investor meetings, then the "
            "bell-ringing. Kwame and Isabel lead and ask for business. Yiming, the analyst running the order book, "
            "asks for business too. Nadia from Communications handles the press and says economy is fine for her. "
            "The only routing is Nomad Steppe via Tashkent: six hours, a 90-minute connection, then seven hours. "
            "Each leg is under eight hours, so is business even allowed?"
        ),
        "request_date": "2027-01-11",
        "mission": "London, United Kingdom: sustainable development bond launch and investor meetings",
        "planning_unit": "TRS",
        "travelers": [
            ("P7601", "mission", "business", "london-via-tashkent"),
            ("P7760", "mission", "business", "london-via-tashkent"),
            ("P7765", "mission", "business", "london-via-tashkent"),
            ("P7782", "mission", "economy", "london-via-tashkent"),
        ],
    },
    {
        "scenario": "dhaka-flood-resilience-mission",
        "request_text": (
            "Field mission to Dhaka on 10 May for the flood-resilience embankments project. The route is Silk Crane to "
            "Kunming, then the Lotus Coast code-share to Dhaka. Omar, Chloe and Leo all ask for business. Lan asked "
            "us to check: 'Neither leg is even four hours, so I assume it is economy all the way?'"
        ),
        "request_date": "2027-02-15",
        "mission": "Dhaka, Bangladesh: implementation support mission for flood-resilience embankments",
        "planning_unit": "INF",
        "travelers": [
            ("P7744", "mission", "business", "dhaka-via-kunming"),
            ("P7871", "mission", "business", "dhaka-via-kunming"),
            ("P7755", "mission", "business", "dhaka-via-kunming"),
        ],
    },
    {
        "scenario": "osaka-investor-roadshow",
        "request_text": (
            "Treasury takes the sustainable development bond roadshow to Osaka on 14 June. Fatima, our Treasurer and a "
            "Director General, stops in Dalian on the way to meet the port authority's finance team, so she is on the "
            "Harbour Line connection, and as head of department she expects business. Isabel is on the Silk Crane "
            "nonstop in business. Yiming is fine in economy on the nonstop. Hana from Communications joins Fatima on "
            "the Dalian routing for the press briefing and asks for business too: 'it is over seven hours door to door "
            "with that layover, surely that counts.'"
        ),
        "request_date": "2027-03-29",
        "mission": "Osaka, Japan: sustainable development bond investor roadshow",
        "planning_unit": "TRS",
        "travelers": [
            ("P7530", "mission", "business", "osaka-via-dalian"),
            ("P7760", "mission", "business", "osaka-nonstop"),
            ("P7765", "mission", "economy", "osaka-nonstop"),
            ("P7650", "mission", "business", "osaka-via-dalian"),
        ],
    },
    {
        "scenario": "manila-safeguards-week",
        "request_text": (
            "Learning and Development runs the environmental and social safeguards week in Manila from 5 July. Elena "
            "facilitates the whole week. VP Takahashi is enrolled as a regular participant and says she wants to be "
            "treated like everyone else in the room, but her office has booked business on the Lotus Coast nonstop. "
            "Yusuf from Risk is a participant too and asks for business: 'the nonstop is exactly four hours, which is "
            "the business threshold.' Beatriz from Legal is a participant and happy in economy, and so is Arjun, who "
            "flies in from our Hong Kong office. Note that Elena's ticket is on the same four-hour nonstop."
        ),
        "request_date": "2027-04-12",
        "mission": "Manila, Philippines: environmental and social safeguards course, one week",
        "planning_unit": "HRD",
        "travelers": [
            ("P7368", "training", "business", "manila-nonstop"),
            ("P7640", "training", "business", "manila-nonstop"),
            ("P7612", "mission", "business", "manila-nonstop"),
            ("P7701", "training", "economy", "manila-nonstop"),
            ("P7812", "training", "economy", "manila-from-hong-kong"),
        ],
    },
    {
        "scenario": "singapore-port-appraisal",
        "request_text": (
            "Appraisal mission to Singapore on 23 August for the regional port logistics facility. Tomás leads and his "
            "office asks for first class on the Harbour Line nonstop since the Bank is paying anyway. Chloe and Nadia "
            "are on the same nonstop; Chloe asks for business and Nadia booked economy. Arjun joins from our Hong Kong "
            "office on the Lotus Coast flight and asks for business like the rest of the team: 'we are all on the same "
            "mission, and the DG is in business.'"
        ),
        "request_date": "2027-06-07",
        "mission": "Singapore: appraisal mission for a regional port logistics facility loan",
        "planning_unit": "INF",
        "travelers": [
            ("P7509", "mission", "first", "singapore-nonstop"),
            ("P7812", "mission", "business", "singapore-from-hong-kong"),
            ("P7871", "mission", "business", "singapore-nonstop"),
            ("P7782", "mission", "economy", "singapore-nonstop"),
        ],
    },
]


def build():
    """Every fixture file's committed text, by path relative to data/."""
    airports = {
        code: {"code": code, "city": city, "country": country, "continental_us": cont, "us_50_states_dc": us, "timezone": tz}
        for code, city, country, cont, us, tz in AIRPORTS
    }
    carriers = [
        {"code": code, "name": name, "us_flag_carrier": flag, "codeshare_partners": partners}
        for code, name, flag, partners in CARRIERS
    ]
    rng = random.Random(SEED)
    numbers = rng.sample(range(100, 1000), len(ITINERARIES))
    segments, records, ids = {}, [], {}
    for (key, flights, fare), number in zip(ITINERARIES, numbers, strict=True):
        made = []
        for flight, marketing, operating, origin, destination, depart, minutes in flights:
            record = segment(airports, f"S{len(segments) + 1:02d}", flight, marketing, operating, origin, destination, depart, minutes)
            segments[record["segment_id"]] = record
            made.append(record)
        ids[key] = f"I{number}"
        records.append(itinerary(ids[key], made, fare))
    unit_names = {unit_id: name for unit_id, name, _head, _holder in UNITS}
    travelers = [
        {"traveler_id": pid, "name": name, "department": unit_names[unit], "base_point": POSTED.get(pid, TRAVELERS_BASE)}
        for pid, name, _title, _grade, unit, _boss, _role in PEOPLE
    ]
    people = [
        {
            "person_id": pid,
            "name": name,
            "title": title,
            "grade": grade,
            "business_unit": unit,
            "reports_to": boss,
            "senior_role": role,
        }
        for pid, name, title, grade, unit, boss, role in PEOPLE
    ]
    units = [{"unit_id": u, "name": n, "head_id": h, "budget_holder_id": b} for u, n, h, b in UNITS]
    files = {
        "airports.json": json_text(list(airports.values())),
        "carriers.json": json_text(carriers),
        "segments.json": json_text(list(segments.values())),
        "itineraries.json": json_text(sorted(records, key=lambda record: record["itinerary_id"])),
        "travelers.json": json_text(travelers),
        "people.json": json_text(people),
        "units.json": json_text(units),
    }
    for facts in SCENARIOS:
        scenario = {
            **{key: facts[key] for key in ("scenario", "request_text", "request_date", "mission", "planning_unit")},
            "travelers": [
                {"traveler_id": pid, "trip_purpose": purpose, "requested_cabin": cabin, "itinerary_id": ids[key]}
                for pid, purpose, cabin, key in facts["travelers"]
            ],
        }
        files[f"scenarios/{facts['scenario']}.json"] = json_text(scenario)
    return files


def main():
    for relative, text in build().items():
        path = DATA / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
