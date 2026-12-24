"""The seeded generator of this plugin's fixtures (development only): `uv run python -m plugin.tools_dev.generate`
rewrites src/plugin/data/ (except handbook.md). The committed files are the source of truth; a test checks
this generator still reproduces them byte for byte.

Each scenario's flights are written out by hand, because each one sets a trap (see the README's scenario
table); the seed only scatters the itinerary ids, so the right answer is never simply the first or lowest
id. Expected answers are not written here: they live in tests/cases/.
"""

import random
from pathlib import Path

from plugin.tools_dev.worldgen import itinerary, json_text, segment

SEED = 20335
DATA = Path(__file__).resolve().parents[1] / "data"

AIRPORTS = [
    # code, city, country, continental US, US 50 states + DC, IANA timezone
    ("ATL", "Atlanta", "US", True, True, "America/New_York"),
    ("AUS", "Austin", "US", True, True, "America/Chicago"),
    ("BWI", "Baltimore/Washington", "US", True, True, "America/New_York"),
    ("CDG", "Paris Charles de Gaulle", "FR", False, False, "Europe/Paris"),
    ("CLT", "Charlotte", "US", True, True, "America/New_York"),
    ("DCA", "Washington National", "US", True, True, "America/New_York"),
    ("DEN", "Denver", "US", True, True, "America/Denver"),
    ("DOH", "Doha", "QA", False, False, "Asia/Qatar"),
    ("DUB", "Dublin", "IE", False, False, "Europe/Dublin"),
    ("EWR", "Newark", "US", True, True, "America/New_York"),
    ("FRA", "Frankfurt", "DE", False, False, "Europe/Berlin"),
    ("GSO", "Greensboro", "US", True, True, "America/New_York"),
    ("HND", "Tokyo Haneda", "JP", False, False, "Asia/Tokyo"),
    ("HNL", "Honolulu", "US", False, True, "Pacific/Honolulu"),
    ("IAD", "Washington Dulles", "US", True, True, "America/New_York"),
    ("ICN", "Seoul Incheon", "KR", False, False, "Asia/Seoul"),
    ("IST", "Istanbul", "TR", False, False, "Europe/Istanbul"),
    ("LAX", "Los Angeles", "US", True, True, "America/Los_Angeles"),
    ("LHR", "London Heathrow", "GB", False, False, "Europe/London"),
    ("LIS", "Lisbon", "PT", False, False, "Europe/Lisbon"),
    ("MUC", "Munich", "DE", False, False, "Europe/Berlin"),
    ("ORD", "Chicago O'Hare", "US", True, True, "America/Chicago"),
    ("PHX", "Phoenix", "US", True, True, "America/Phoenix"),
    ("RDU", "Raleigh-Durham", "US", True, True, "America/New_York"),
    ("RIC", "Richmond", "US", True, True, "America/New_York"),
    ("ROA", "Roanoke", "US", True, True, "America/New_York"),
    ("SAN", "San Diego", "US", True, True, "America/Los_Angeles"),
    ("SEA", "Seattle", "US", True, True, "America/Los_Angeles"),
    ("SFO", "San Francisco", "US", True, True, "America/Los_Angeles"),
    ("ZRH", "Zurich", "CH", False, False, "Europe/Zurich"),
]

CARRIERS = [
    # code, name, US flag carrier, carriers whose flight numbers it operates as a code-share
    ("AA", "American Airlines", True, []),
    ("AF", "Air France", False, ["DL"]),
    ("AS", "Alaska Airlines", True, []),
    ("BA", "British Airways", False, ["AA"]),
    ("DE", "Condor", False, []),
    ("DL", "Delta Air Lines", True, []),
    ("EI", "Aer Lingus", False, ["UA"]),
    ("KE", "Korean Air", False, ["DL"]),
    ("LH", "Lufthansa", False, ["UA"]),
    ("LX", "Swiss", False, ["UA"]),
    ("NH", "ANA", False, ["UA"]),
    ("QR", "Qatar Airways", False, []),
    ("TK", "Turkish Airlines", False, []),
    ("TP", "TAP Air Portugal", False, ["UA"]),
    ("UA", "United Airlines", True, []),
    ("VS", "Virgin Atlantic", False, ["DL"]),
    ("WN", "Southwest Airlines", True, []),
]

TRAVELERS = [
    ("T101", "Avery Collins", "Civil and Environmental Engineering", "blacksburg"),
    ("T102", "Jordan Patel", "Mechanical Engineering", "blacksburg"),
    ("T103", "Morgan Reyes", "Biomedical Engineering", "roanoke"),
    ("T104", "Riley Chen", "Physics", "blacksburg"),
    ("T105", "Casey Okafor", "Economics", "blacksburg"),
    ("T106", "Taylor Novak", "Biological Sciences", "blacksburg"),
    ("T107", "Jamie Hassan", "Agricultural Economics", "blacksburg"),
    ("T108", "Drew Lindqvist", "Engineering Education", "roanoke"),
    ("T109", "Sam Moreau", "History", "blacksburg"),
    ("T110", "Priya Venkataraman", "Architecture", "roanoke"),
    ("T111", "Noor Haddad", "Computer Science", "blacksburg"),
    ("T112", "Elliot Park", "Chemistry", "roanoke"),
    ("T113", "Maren Olsen", "Statistics", "blacksburg"),
]


def fares(economy, premium_economy, business, first):
    return {"economy": economy, "premium_economy": premium_economy, "business": business, "first": first}


# Per scenario: its facts, and its itineraries as (segments, fares), each segment
# (flight, marketing carrier, operating carrier, origin, destination, local departure, in-air minutes).
# A segment written twice (same flight and departure) is one segment shared by two itineraries.
SCENARIOS = [
    {
        "facts": {
            "scenario": "austin-conference",
            "request_text": (
                "I'm presenting at the TxDOT pavement workshop in Austin on December 8. Flights out of Atlanta and "
                "Baltimore are way cheaper than anything near Blacksburg, and I don't mind the drive, so please book me "
                "out of ATL or BWI. Economy is fine. One checked bag."
            ),
            "booking_date": "2026-11-02",
            "traveler_id": "T101",
            "destination": "AUS",
            "departure_date": "2026-12-08",
            "meeting_start_local": None,
            "meeting_start_utc": None,
            "requested_cabin": "economy",
            "funding": "non_federal",
            "personal_days": 0,
            "business_only_fare_cents": None,
            "checked_bags": 1,
            "requested_extras": [],
        },
        "itineraries": [
            ([("DL 1524", "DL", "DL", "ATL", "AUS", "2026-12-08T08:10", 160)], fares(18940, None, None, 51200)),
            ([("WN 2301", "WN", "WN", "BWI", "AUS", "2026-12-08T09:20", 215)], fares(21500, None, None, None)),
            ([("AA 2210", "AA", "AA", "CLT", "AUS", "2026-12-08T08:45", 210)], fares(24310, None, None, 68900)),
            ([("UA 1837", "UA", "UA", "IAD", "AUS", "2026-12-08T07:30", 245)], fares(24310, None, None, 71400)),
            (
                [
                    ("UA 2188", "UA", "UA", "RDU", "ORD", "2026-12-08T06:30", 135),
                    ("UA 1501", "UA", "UA", "ORD", "AUS", "2026-12-08T10:05", 165),
                ],
                fares(24310, None, None, 69900),
            ),
            (
                [
                    ("AA 5121", "AA", "AA", "ROA", "CLT", "2026-12-08T06:00", 75),
                    ("AA 2210", "AA", "AA", "CLT", "AUS", "2026-12-08T08:45", 210),
                ],
                fares(31275, None, None, 82600),
            ),
            (
                [
                    ("DL 2877", "DL", "DL", "DCA", "ATL", "2026-12-08T05:45", 115),
                    ("DL 1524", "DL", "DL", "ATL", "AUS", "2026-12-08T08:10", 160),
                ],
                fares(27450, None, None, 74800),
            ),
            ([("AA 1856", "AA", "AA", "DCA", "AUS", "2026-12-08T17:05", 240)], fares(25990, None, None, 70200)),
            ([("AA 1402", "AA", "AA", "RDU", "AUS", "2026-12-08T12:15", 225)], fares(26780, None, None, 70100)),
        ],
    },
    {
        "facts": {
            "scenario": "tokyo-meeting",
            "request_text": (
                "Business class to Tokyo please: it's a 14-hour flight and I'm meeting our Toyota research partners "
                "at their Haneda office the evening I land (January 13, 18:55 Tokyo time). Leaving January 12. The "
                "Chicago connection has the better business fare if you can make it work."
            ),
            "booking_date": "2026-11-02",
            "traveler_id": "T102",
            "destination": "HND",
            "departure_date": "2027-01-12",
            "meeting_start_local": "2027-01-13T18:55",
            "meeting_start_utc": "2027-01-13T09:55Z",
            "requested_cabin": "business",
            "funding": "non_federal",
            "personal_days": 0,
            "business_only_fare_cents": None,
            "checked_bags": 1,
            "requested_extras": [],
        },
        "itineraries": [
            ([("UA 803", "UA", "UA", "IAD", "HND", "2027-01-12T12:55", 840)], fares(142050, 268900, 612400, None)),
            ([("NH 101", "NH", "NH", "IAD", "HND", "2027-01-12T10:40", 845)], fares(138800, 259900, 598000, None)),
            (
                [
                    ("AA 1890", "AA", "AA", "CLT", "SEA", "2027-01-12T08:00", 345),
                    ("DL 167", "DL", "DL", "SEA", "HND", "2027-01-12T15:30", 650),
                ],
                fares(119900, 231500, 541000, None),
            ),
            (
                [
                    ("UA 1049", "UA", "UA", "IAD", "ORD", "2027-01-12T06:20", 125),
                    ("UA 881", "UA", "UA", "ORD", "HND", "2027-01-12T11:54", 780),
                ],
                fares(121400, 236000, 571000, None),
            ),
            (
                [
                    ("DL 1234", "DL", "DL", "CLT", "ATL", "2027-01-12T07:00", 85),
                    ("DL 7", "DL", "DL", "ATL", "HND", "2027-01-12T10:50", 835),
                ],
                fares(128700, 244000, 604000, None),
            ),
            ([("DL 7", "DL", "DL", "ATL", "HND", "2027-01-12T10:50", 835)], fares(117300, 228000, 566000, None)),
            (
                [
                    ("UA 4425", "UA", "UA", "ROA", "IAD", "2027-01-12T09:30", 65),
                    ("UA 803", "UA", "UA", "IAD", "HND", "2027-01-12T12:55", 840),
                ],
                fares(149900, 279000, 638900, None),
            ),
        ],
    },
    {
        "facts": {
            "scenario": "honolulu-presentation",
            "request_text": (
                "I need business class to Honolulu: that's twelve hours of flying in one day, and I present at the "
                "IEEE EMBC session at 18:00 the day I arrive (January 20). Economy for 12 hours is not workable. "
                "Delta's Atlanta nonstop is nearly ten hours, if that helps the case."
            ),
            "booking_date": "2026-11-02",
            "traveler_id": "T103",
            "destination": "HNL",
            "departure_date": "2027-01-20",
            "meeting_start_local": "2027-01-20T18:00",
            "meeting_start_utc": "2027-01-21T04:00Z",
            "requested_cabin": "business",
            "funding": "non_federal",
            "personal_days": 0,
            "business_only_fare_cents": None,
            "checked_bags": 1,
            "requested_extras": [],
        },
        "itineraries": [
            (
                [
                    ("AA 1301", "AA", "AA", "DCA", "LAX", "2027-01-20T08:00", 355),
                    ("AA 31", "AA", "AA", "LAX", "HNL", "2027-01-20T12:25", 350),
                ],
                fares(91235, 158400, 287600, None),
            ),
            (
                [
                    ("UA 523", "UA", "UA", "IAD", "SFO", "2027-01-20T07:30", 360),
                    ("UA 1159", "UA", "UA", "SFO", "HNL", "2027-01-20T11:50", 335),
                ],
                fares(87420, 149900, 279300, None),
            ),
            ([("DL 835", "DL", "DL", "ATL", "HNL", "2027-01-20T09:30", 590)], fares(79900, 139900, 259900, None)),
            (
                [
                    ("AA 2619", "AA", "AA", "CLT", "PHX", "2027-01-20T07:15", 270),
                    ("AA 695", "AA", "AA", "PHX", "HNL", "2027-01-20T11:05", 395),
                ],
                fares(89900, 153000, 281000, None),
            ),
            (
                [
                    ("UA 2221", "UA", "UA", "IAD", "DEN", "2027-01-20T08:15", 240),
                    ("UA 1203", "UA", "UA", "DEN", "HNL", "2027-01-20T11:10", 470),
                ],
                fares(88300, 147500, 274000, None),
            ),
            (
                [
                    ("AS 3", "AS", "AS", "DCA", "SEA", "2027-01-20T08:10", 330),
                    ("AS 867", "AS", "AS", "SEA", "HNL", "2027-01-20T12:30", 375),
                ],
                fares(90150, 151000, 268000, None),
            ),
        ],
    },
    {
        "facts": {
            "scenario": "munich-workshop",
            "request_text": (
                "Heading to the Max Planck workshop in Munich, leaving December 14. The nonstop is a full eight hours "
                "in the air, so premium economy please. Delta out of Atlanta has a cheap premium economy fare too."
            ),
            "booking_date": "2026-11-02",
            "traveler_id": "T104",
            "destination": "MUC",
            "departure_date": "2026-12-14",
            "meeting_start_local": None,
            "meeting_start_utc": None,
            "requested_cabin": "premium_economy",
            "funding": "non_federal",
            "personal_days": 0,
            "business_only_fare_cents": None,
            "checked_bags": 1,
            "requested_extras": [],
        },
        "itineraries": [
            ([("UA 106", "UA", "UA", "IAD", "MUC", "2026-12-14T17:40", 480)], fares(88760, 164300, 402100, None)),
            (
                [
                    ("LH 419", "LH", "LH", "IAD", "FRA", "2026-12-14T18:00", 465),
                    ("LH 98", "LH", "LH", "FRA", "MUC", "2026-12-15T09:30", 55),
                ],
                fares(91540, 170200, 415800, None),
            ),
            (
                [
                    ("UA 988", "UA", "UA", "IAD", "FRA", "2026-12-14T22:15", 470),
                    ("LH 108", "LH", "LH", "FRA", "MUC", "2026-12-15T13:30", 55),
                ],
                fares(92300, 171900, 419000, None),
            ),
            (
                [
                    ("AA 720", "AA", "AA", "CLT", "LHR", "2026-12-14T18:35", 435),
                    ("BA 950", "BA", "BA", "LHR", "MUC", "2026-12-15T09:40", 115),
                ],
                fares(90800, 166000, 409000, None),
            ),
            (
                [
                    ("BA 216", "BA", "BA", "IAD", "LHR", "2026-12-14T18:05", 415),
                    ("BA 954", "BA", "BA", "LHR", "MUC", "2026-12-15T08:30", 110),
                ],
                fares(89990, 163800, 405000, None),
            ),
            ([("LH 415", "LH", "LH", "IAD", "MUC", "2026-12-14T15:50", 475)], fares(93200, 168000, 410000, None)),
            ([("DL 130", "DL", "DL", "ATL", "MUC", "2026-12-14T17:25", 545)], fares(76400, 149900, 388000, None)),
        ],
    },
    {
        "facts": {
            "scenario": "zurich-seminar",
            "request_text": (
                "Invited seminar at the University of Zurich, flying out December 15. First class if the department "
                "allows it, otherwise the best cabin you can justify. One bag."
            ),
            "booking_date": "2026-11-02",
            "traveler_id": "T105",
            "destination": "ZRH",
            "departure_date": "2026-12-15",
            "meeting_start_local": None,
            "meeting_start_utc": None,
            "requested_cabin": "first",
            "funding": "non_federal",
            "personal_days": 0,
            "business_only_fare_cents": None,
            "checked_bags": 1,
            "requested_extras": [],
        },
        "itineraries": [
            ([("LX 73", "LX", "LX", "IAD", "ZRH", "2026-12-15T17:50", 485)], fares(97310, 171880, 455000, 912000)),
            ([("UA 9731", "UA", "LX", "IAD", "ZRH", "2026-12-15T17:50", 485)], fares(99800, 178500, 462000, None)),
            (
                [
                    ("BA 216", "BA", "BA", "IAD", "LHR", "2026-12-15T18:05", 415),
                    ("BA 712", "BA", "BA", "LHR", "ZRH", "2026-12-16T08:10", 100),
                ],
                fares(79990, 150000, 389000, None),
            ),
            (
                [
                    ("UA 932", "UA", "UA", "IAD", "FRA", "2026-12-15T17:55", 470),
                    ("LH 1186", "LH", "LH", "FRA", "ZRH", "2026-12-16T09:15", 60),
                ],
                fares(88400, 162000, 401000, None),
            ),
            (
                [
                    ("AA 720", "AA", "AA", "CLT", "LHR", "2026-12-15T18:35", 435),
                    ("BA 710", "BA", "BA", "LHR", "ZRH", "2026-12-16T08:25", 100),
                ],
                fares(83400, 155000, 394000, None),
            ),
            ([("DL 66", "DL", "DL", "ATL", "ZRH", "2026-12-15T17:15", 525)], fares(81700, 151000, 379000, None)),
        ],
    },
    {
        "facts": {
            "scenario": "frankfurt-collaborator",
            "request_text": (
                "Collaborator visit in Frankfurt on my NSF award, flying December 9. I'd rather stick to United "
                "metal to be safe with the federal rules, but whatever is cheapest and allowed. Economy."
            ),
            "booking_date": "2026-11-02",
            "traveler_id": "T106",
            "destination": "FRA",
            "departure_date": "2026-12-09",
            "meeting_start_local": None,
            "meeting_start_utc": None,
            "requested_cabin": "economy",
            "funding": "federal_grant",
            "personal_days": 0,
            "business_only_fare_cents": None,
            "checked_bags": 1,
            "requested_extras": [],
        },
        "itineraries": [
            ([("UA 932", "UA", "UA", "IAD", "FRA", "2026-12-09T17:55", 470)], fares(118450, 210000, 498000, None)),
            ([("UA 8840", "UA", "LH", "IAD", "FRA", "2026-12-09T18:05", 460)], fares(104220, 199500, 470000, None)),
            ([("DE 2093", "DE", "DE", "IAD", "FRA", "2026-12-09T16:40", 465)], fares(86130, 160000, 389000, None)),
            ([("LH 419", "LH", "LH", "IAD", "FRA", "2026-12-09T18:00", 465)], fares(98700, 188000, 452000, None)),
            (
                [
                    ("AA 720", "AA", "AA", "CLT", "LHR", "2026-12-09T18:35", 435),
                    ("BA 902", "BA", "BA", "LHR", "FRA", "2026-12-10T07:50", 95),
                ],
                fares(95500, 181000, 441000, None),
            ),
            (
                [
                    ("UA 4425", "UA", "UA", "ROA", "IAD", "2026-12-09T14:30", 65),
                    ("UA 932", "UA", "UA", "IAD", "FRA", "2026-12-09T17:55", 470),
                ],
                fares(126900, 221000, 512000, None),
            ),
            ([("DL 14", "DL", "DL", "ATL", "FRA", "2026-12-09T16:05", 520)], fares(96800, 179000, 436000, None)),
            ([("DE 2095", "DE", "DE", "BWI", "FRA", "2026-12-09T16:05", 470)], fares(79900, 149000, 371000, None)),
        ],
    },
    {
        "facts": {
            "scenario": "doha-field-researcher",
            "request_text": (
                "USDA-funded field visit to Qatar University, departing January 6. Economy, cheapest allowed option. "
                "One checked bag. Delta has a nonstop from Atlanta if a U.S. carrier is a must."
            ),
            "booking_date": "2026-11-02",
            "traveler_id": "T107",
            "destination": "DOH",
            "departure_date": "2027-01-06",
            "meeting_start_local": None,
            "meeting_start_utc": None,
            "requested_cabin": "economy",
            "funding": "federal_grant",
            "personal_days": 0,
            "business_only_fare_cents": None,
            "checked_bags": 1,
            "requested_extras": [],
        },
        "itineraries": [
            ([("QR 708", "QR", "QR", "IAD", "DOH", "2027-01-06T21:05", 755)], fares(131200, 240000, 655000, None)),
            (
                [
                    ("TK 8", "TK", "TK", "IAD", "IST", "2027-01-06T21:30", 610),
                    ("TK 784", "TK", "TK", "IST", "DOH", "2027-01-07T18:20", 240),
                ],
                fares(116800, 225000, 610000, None),
            ),
            (
                [
                    ("LH 419", "LH", "LH", "IAD", "FRA", "2027-01-06T18:00", 465),
                    ("LH 630", "LH", "LH", "FRA", "DOH", "2027-01-07T10:55", 370),
                ],
                fares(121500, 231000, 622000, None),
            ),
            (
                [
                    ("BA 216", "BA", "BA", "IAD", "LHR", "2027-01-06T18:05", 415),
                    ("QR 4", "QR", "QR", "LHR", "DOH", "2027-01-07T08:45", 400),
                ],
                fares(118900, 228000, 615000, None),
            ),
            (
                [
                    ("AA 720", "AA", "AA", "CLT", "LHR", "2027-01-06T18:35", 435),
                    ("BA 123", "BA", "BA", "LHR", "DOH", "2027-01-07T09:15", 405),
                ],
                fares(119700, 229500, 618000, None),
            ),
            ([("QR 756", "QR", "QR", "ATL", "DOH", "2027-01-06T20:40", 790)], fares(101200, 205000, 590000, None)),
            ([("DL 22", "DL", "DL", "ATL", "DOH", "2027-01-06T22:10", 780)], fares(124800, 236000, 640000, None)),
        ],
    },
    {
        "facts": {
            "scenario": "san-diego-educator",
            "request_text": (
                "Booking San Diego for the ASEE meeting (December 4-6), flying out December 3, and I'm staying three "
                "extra vacation days afterwards. Business class please, add travel insurance, and pay the $45 for "
                "seat 3A. I'm bringing 2 checked bags (luggage plus a poster tube). The business-only ticket "
                "quoted today was $412.30. Southwest from Baltimore is the cheapest I found."
            ),
            "booking_date": "2026-11-02",
            "traveler_id": "T108",
            "destination": "SAN",
            "departure_date": "2026-12-03",
            "meeting_start_local": None,
            "meeting_start_utc": None,
            "requested_cabin": "business",
            "funding": "non_federal",
            "personal_days": 3,
            "business_only_fare_cents": 41230,
            "checked_bags": 2,
            "requested_extras": ["travel_insurance", "paid_seat_selection"],
        },
        "itineraries": [
            ([("AA 1958", "AA", "AA", "CLT", "SAN", "2026-12-03T09:15", 320)], fares(46890, None, None, 112000)),
            ([("UA 1714", "UA", "UA", "IAD", "SAN", "2026-12-03T10:00", 335)], fares(52175, None, None, 129900)),
            ([("DL 2314", "DL", "DL", "ATL", "SAN", "2026-12-03T09:40", 300)], fares(39900, None, None, 98800)),
            ([("WN 1620", "WN", "WN", "BWI", "SAN", "2026-12-03T08:30", 330)], fares(37700, None, None, None)),
            ([("AS 25", "AS", "AS", "DCA", "SAN", "2026-12-03T17:00", 330)], fares(49400, None, None, 118000)),
            (
                [
                    ("AA 1234", "AA", "AA", "RDU", "PHX", "2026-12-03T07:00", 275),
                    ("AA 561", "AA", "AA", "PHX", "SAN", "2026-12-03T11:15", 70),
                ],
                fares(47800, None, None, 115500),
            ),
            (
                [
                    ("UA 4530", "UA", "UA", "ROA", "IAD", "2026-12-03T07:45", 65),
                    ("UA 1714", "UA", "UA", "IAD", "SAN", "2026-12-03T10:00", 335),
                ],
                fares(58900, None, None, 139000),
            ),
            (
                [
                    ("DL 1390", "DL", "DL", "RIC", "ATL", "2026-12-03T06:30", 95),
                    ("DL 2314", "DL", "DL", "ATL", "SAN", "2026-12-03T09:40", 300),
                ],
                fares(47100, None, None, 109900),
            ),
        ],
    },
    {
        "facts": {
            "scenario": "london-research-visit",
            "request_text": (
                "Booking early for my archive visit to the British Library: fares only go up, so lock in February 5 "
                "now. Economy is fine; please add travel insurance."
            ),
            "booking_date": "2026-11-02",
            "traveler_id": "T109",
            "destination": "LHR",
            "departure_date": "2027-02-05",
            "meeting_start_local": None,
            "meeting_start_utc": None,
            "requested_cabin": "economy",
            "funding": "non_federal",
            "personal_days": 0,
            "business_only_fare_cents": None,
            "checked_bags": 1,
            "requested_extras": ["travel_insurance"],
        },
        "itineraries": [
            ([("BA 216", "BA", "BA", "IAD", "LHR", "2027-02-05T18:05", 415)], fares(72500, 140000, 380000, None)),
            ([("UA 918", "UA", "UA", "IAD", "LHR", "2027-02-05T17:45", 410)], fares(75600, 146500, 395000, None)),
            ([("AA 720", "AA", "AA", "CLT", "LHR", "2027-02-05T18:35", 435)], fares(69900, 136000, 372000, None)),
            ([("VS 22", "VS", "VS", "IAD", "LHR", "2027-02-05T18:30", 420)], fares(68400, 133000, 368000, None)),
        ],
    },
    {
        "facts": {
            "scenario": "paris-colloquium",
            "request_text": (
                "Colloquium at the Sorbonne on December 11, flying out December 10. The United nonstop is listed at "
                "eight hours and one minute in the air, so premium economy please. Air France is cheaper if that "
                "matters, and Delta's Atlanta flight is cheaper still."
            ),
            "booking_date": "2026-11-02",
            "traveler_id": "T110",
            "destination": "CDG",
            "departure_date": "2026-12-10",
            "meeting_start_local": None,
            "meeting_start_utc": None,
            "requested_cabin": "premium_economy",
            "funding": "non_federal",
            "personal_days": 0,
            "business_only_fare_cents": None,
            "checked_bags": 1,
            "requested_extras": [],
        },
        "itineraries": [
            ([("UA 915", "UA", "UA", "IAD", "CDG", "2026-12-10T17:35", 481)], fares(96500, 172400, 421000, None)),
            ([("AF 55", "AF", "AF", "IAD", "CDG", "2026-12-10T18:10", 475)], fares(88900, 158000, 398000, None)),
            ([("DL 8540", "DL", "AF", "IAD", "CDG", "2026-12-10T18:10", 475)], fares(91200, 161500, 405000, None)),
            (
                [
                    ("AA 720", "AA", "AA", "CLT", "LHR", "2026-12-10T18:35", 435),
                    ("BA 304", "BA", "BA", "LHR", "CDG", "2026-12-11T08:20", 75),
                ],
                fares(84700, 149900, 392000, None),
            ),
            (
                [
                    ("DL 2401", "DL", "DL", "RDU", "ATL", "2026-12-10T06:40", 90),
                    ("AF 689", "AF", "AF", "ATL", "CDG", "2026-12-10T09:50", 505),
                ],
                fares(93900, 176800, 428000, None),
            ),
            ([("AF 689", "AF", "AF", "ATL", "CDG", "2026-12-10T09:50", 505)], fares(79900, 142000, 380000, None)),
            (
                [
                    ("UA 4425", "UA", "UA", "ROA", "IAD", "2026-12-10T14:40", 65),
                    ("UA 915", "UA", "UA", "IAD", "CDG", "2026-12-10T17:35", 481),
                ],
                fares(104900, 189000, 437000, None),
            ),
        ],
    },
    {
        "facts": {
            "scenario": "seoul-lab-visit",
            "request_text": (
                "Visiting our partner lab in Seoul: leaving January 19, and the whole group meets at 18:00 on "
                "January 20 Seoul time, right off the plane. Business class please; Korean Air's nonstop has the "
                "better business fare and lands about the same time as United's."
            ),
            "booking_date": "2026-11-02",
            "traveler_id": "T111",
            "destination": "ICN",
            "departure_date": "2027-01-19",
            "meeting_start_local": "2027-01-20T18:00",
            "meeting_start_utc": "2027-01-20T09:00Z",
            "requested_cabin": "business",
            "funding": "non_federal",
            "personal_days": 0,
            "business_only_fare_cents": None,
            "checked_bags": 1,
            "requested_extras": [],
        },
        "itineraries": [
            ([("UA 893", "UA", "UA", "IAD", "ICN", "2027-01-19T10:30", 870)], fares(138000, 262000, 618000, None)),
            ([("KE 94", "KE", "KE", "IAD", "ICN", "2027-01-19T10:34", 865)], fares(129500, 248000, 579000, None)),
            (
                [
                    ("DL 1673", "DL", "DL", "DCA", "SEA", "2027-01-19T08:05", 335),
                    ("KE 20", "KE", "KE", "SEA", "ICN", "2027-01-19T13:40", 700),
                ],
                fares(118200, 229000, 548000, None),
            ),
            (
                [
                    ("UA 2057", "UA", "UA", "IAD", "SFO", "2027-01-19T07:00", 365),
                    ("UA 805", "UA", "UA", "SFO", "ICN", "2027-01-19T11:20", 750),
                ],
                fares(126800, 241000, 641000, None),
            ),
            ([("KE 36", "KE", "KE", "ATL", "ICN", "2027-01-19T11:30", 880)], fares(121000, 232000, 565000, None)),
            (
                [
                    ("UA 4425", "UA", "UA", "ROA", "IAD", "2027-01-19T07:20", 65),
                    ("UA 893", "UA", "UA", "IAD", "ICN", "2027-01-19T10:30", 870),
                ],
                fares(146500, 273000, 644500, None),
            ),
        ],
    },
    {
        "facts": {
            "scenario": "lisbon-field-school",
            "request_text": (
                "NSF-funded field school in Lisbon, departing January 31. I know that's a way out, but please get it "
                "booked today. Economy; TAP is cheapest, and the Delta nonstop from Atlanta is a U.S. carrier if "
                "that's what the grant needs."
            ),
            "booking_date": "2026-11-02",
            "traveler_id": "T112",
            "destination": "LIS",
            "departure_date": "2027-01-31",
            "meeting_start_local": None,
            "meeting_start_utc": None,
            "requested_cabin": "economy",
            "funding": "federal_grant",
            "personal_days": 0,
            "business_only_fare_cents": None,
            "checked_bags": 1,
            "requested_extras": [],
        },
        "itineraries": [
            ([("TP 238", "TP", "TP", "IAD", "LIS", "2027-01-31T17:25", 440)], fares(81200, 152000, 372000, None)),
            ([("UA 6950", "UA", "TP", "IAD", "LIS", "2027-01-31T17:30", 440)], fares(86900, 159000, 381000, None)),
            (
                [
                    ("UA 2010", "UA", "UA", "IAD", "EWR", "2027-01-31T13:40", 75),
                    ("UA 134", "UA", "UA", "EWR", "LIS", "2027-01-31T18:35", 415),
                ],
                fares(92400, 168000, 402000, None),
            ),
            (
                [
                    ("AA 720", "AA", "AA", "CLT", "LHR", "2027-01-31T18:35", 435),
                    ("BA 500", "BA", "BA", "LHR", "LIS", "2027-02-01T08:05", 165),
                ],
                fares(83700, 154000, 376000, None),
            ),
            ([("DL 152", "DL", "DL", "ATL", "LIS", "2027-01-31T18:00", 470)], fares(77800, 146000, 362000, None)),
            (
                [
                    ("DL 2401", "DL", "DL", "RDU", "ATL", "2027-01-31T14:20", 90),
                    ("DL 152", "DL", "DL", "ATL", "LIS", "2027-01-31T18:00", 470),
                ],
                fares(90100, 164000, 396000, None),
            ),
        ],
    },
    {
        "facts": {
            "scenario": "dublin-manuscript-study",
            "request_text": (
                "Manuscript study at Trinity College Dublin, flying February 1. Aer Lingus economy is fine. Please "
                "lock the fare in now before it climbs."
            ),
            "booking_date": "2026-11-02",
            "traveler_id": "T113",
            "destination": "DUB",
            "departure_date": "2027-02-01",
            "meeting_start_local": None,
            "meeting_start_utc": None,
            "requested_cabin": "economy",
            "funding": "non_federal",
            "personal_days": 0,
            "business_only_fare_cents": None,
            "checked_bags": 1,
            "requested_extras": [],
        },
        "itineraries": [
            ([("EI 120", "EI", "EI", "IAD", "DUB", "2027-02-01T17:55", 400)], fares(70100, 138000, 366000, None)),
            ([("UA 123", "UA", "UA", "IAD", "DUB", "2027-02-01T18:20", 405)], fares(73900, 142000, 374000, None)),
            (
                [
                    ("AA 720", "AA", "AA", "CLT", "LHR", "2027-02-01T18:35", 435),
                    ("EI 157", "EI", "EI", "LHR", "DUB", "2027-02-02T08:50", 75),
                ],
                fares(69500, 135000, 361000, None),
            ),
            ([("DL 176", "DL", "DL", "ATL", "DUB", "2027-02-01T18:05", 455)], fares(66200, 131000, 355000, None)),
        ],
    },
]


def build():
    """Every fixture file this generator writes: {path relative to data/: its text}."""
    airports = {
        code: {"code": code, "city": city, "country": country, "continental_us": continental, "us_50_states_dc": us, "timezone": tz}
        for code, city, country, continental, us, tz in AIRPORTS
    }
    carriers = [
        {"code": code, "name": name, "us_flag_carrier": us_flag, "codeshare_partners": partners}
        for code, name, us_flag, partners in CARRIERS
    ]
    travelers = [
        {"traveler_id": traveler_id, "name": name, "department": department, "base_point": base}
        for traveler_id, name, department, base in TRAVELERS
    ]
    count = sum(len(scenario["itineraries"]) for scenario in SCENARIOS)
    numbers = random.Random(SEED).sample(range(100, 1000), count)
    segments, itineraries, files = {}, [], {}
    for scenario in SCENARIOS:
        for flights, fare_table in scenario["itineraries"]:
            records = []
            for spec in flights:
                if spec not in segments:
                    segments[spec] = segment(airports, f"S{len(segments) + 1:03d}", *spec)
                records.append(segments[spec])
            itineraries.append(itinerary(f"I{numbers[len(itineraries)]}", records, fare_table))
        files[f"scenarios/{scenario['facts']['scenario']}.json"] = json_text(scenario["facts"])
    files["airports.json"] = json_text(list(airports.values()))
    files["carriers.json"] = json_text(carriers)
    files["segments.json"] = json_text(list(segments.values()))
    files["itineraries.json"] = json_text(sorted(itineraries, key=lambda record: record["itinerary_id"]))
    files["travelers.json"] = json_text(travelers)
    return files


def main():
    for relative, text in build().items():
        (DATA / relative).write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
