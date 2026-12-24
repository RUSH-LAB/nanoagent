"""Development only: write data/scenarios/<id>.json from the compact specs below.

It derives every number a scenario carries from local wall-clock times with zoneinfo, so the plugin
itself never does timezone arithmetic: each flight's UTC stamps and in_air_minutes, the scheduled
journey minutes (first scheduled departure to last scheduled arrival, stopovers and changes of planes
included), and the travel-status minutes and calendar days. A test checks that this script still
reproduces the committed files byte for byte. Carriers on public fare offers, flight numbers and
travelers are fictional; the contract fares come from the bundled GSA snapshot, not from here.

    uv run python -m plugin.tools_dev.scenarios
"""

import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

OUT = Path(__file__).resolve().parents[1] / "data" / "scenarios"
TIMEZONES = {
    "ATL": "America/New_York",
    "BOS": "America/New_York",
    "BWI": "America/New_York",
    "DCA": "America/New_York",
    "IAD": "America/New_York",
    "JFK": "America/New_York",
    "ORD": "America/Chicago",
    "DEN": "America/Denver",
    "LAX": "America/Los_Angeles",
    "LHR": "Europe/London",
    "FRA": "Europe/Berlin",
    "FCO": "Europe/Rome",
    "CTA": "Europe/Rome",
    "HND": "Asia/Tokyo",
    "HNL": "Pacific/Honolulu",
}


def traveler(traveler_id, name, agency, employer_type):
    return {"traveler_id": traveler_id, "name": name, "agency": agency, "employer_type": employer_type}


def offer(carrier, carrier_name, fare_cents, restricted, added_cents):
    return {
        "carrier": carrier,
        "carrier_name": carrier_name,
        "fare_cents": fare_cents,
        "restricted_to_government": restricted,
        "added_trip_costs_cents": added_cents,
    }


SPECS = [
    {
        "scenario": "chicago-review",
        "request_text": (
            "Hi, I'm presenting our Great Lakes grant review at EPA headquarters Monday through Wednesday. "
            "Please put me on the cheap government _CA fare out of O'Hare. A colleague says BWI is four dollars "
            "cheaper than National, but the meetings are right off the Metro from DCA, so National please. "
            "And how much will I get for meals?"
        ),
        "traveler": traveler("E5103", "Priya Raman", "U.S. EPA, Region 5 (Chicago)", "federal_civilian"),
        "origin": "ORD",
        "destination": "DCA",
        "travel_date": "2026-11-16",
        "requested_cabin": "economy",
        "flights": [("UA 2214", "ORD", "DCA", "2026-11-16T07:05", "2026-11-16T10:10")],
        "ca_seats_available": True,
        "public_fare_offer": None,
        "per_diem": ("district-of-columbia", "2026-11-16T05:30", "2026-11-18T20:45"),
    },
    {
        "scenario": "atlanta-site-visit",
        "request_text": (
            "Book me the flexible Y fare, the YCA one, in case the hearing runs long and I need to change. "
            "I don't want the restrictive capacity-controlled ticket. Two days on the Hill, home Thursday night."
        ),
        "traveler": traveler("E2210", "Marcus Bell", "CDC, Office of Readiness and Response (Atlanta)", "federal_civilian"),
        "origin": "ATL",
        "destination": "DCA",
        "travel_date": "2026-12-02",
        "requested_cabin": "economy",
        "flights": [("DL 1530", "ATL", "DCA", "2026-12-02T06:00", "2026-12-02T07:52")],
        "ca_seats_available": True,
        "public_fare_offer": None,
        "per_diem": ("district-of-columbia", "2026-12-02T04:30", "2026-12-03T22:10"),
    },
    {
        "scenario": "atlanta-hill-briefing",
        "request_text": (
            "The capacity-controlled seats on Delta's National flight are gone for the 9th. My colleague flew "
            "into BWI on Southwest for $68, so just get me whatever is cheapest into Washington."
        ),
        "traveler": traveler("E2217", "Danielle Okafor", "CDC, Office of Readiness and Response (Atlanta)", "federal_civilian"),
        "origin": "ATL",
        "destination": "DCA",
        "travel_date": "2026-12-09",
        "requested_cabin": "economy",
        "flights": [("DL 1530", "ATL", "DCA", "2026-12-09T06:00", "2026-12-09T07:52")],
        "ca_seats_available": False,
        "public_fare_offer": None,
        "per_diem": ("district-of-columbia", "2026-12-09T04:30", "2026-12-10T21:00"),
    },
    {
        "scenario": "boston-modernization-lead",
        "request_text": (
            "I'm the contractor on DOT's data-modernization task order. Please book me the same city-pair fare my "
            "federal colleague got, the American $82 one. Our contracting officer said it's fine because the "
            "trip is for the contract."
        ),
        "traveler": traveler("C0417", "Kevin Doyle", "Beacon Analytics LLC, on contract to the Department of Transportation", "contractor"),
        "origin": "BOS",
        "destination": "DCA",
        "travel_date": "2026-11-18",
        "requested_cabin": "economy",
        "flights": [("AA 2120", "BOS", "DCA", "2026-11-18T07:00", "2026-11-18T08:35")],
        "ca_seats_available": True,
        "public_fare_offer": None,
        "per_diem": ("district-of-columbia", "2026-11-18T05:45", "2026-11-19T21:30"),
    },
    {
        "scenario": "boston-records-conference",
        "request_text": (
            "Court-records conference in Boston, Tuesday to Friday. I know DC government staff can't use the "
            "city-pair fares, so maybe just buy whatever is cheapest. I saw BWI to Boston is $2 less than National."
        ),
        "traveler": traveler("D3301", "Alicia Moreno", "District of Columbia Courts, Superior Court Clerk's Office", "dc_courts"),
        "origin": "DCA",
        "destination": "BOS",
        "travel_date": "2027-01-19",
        "requested_cabin": "economy",
        "flights": [("AA 2117", "DCA", "BOS", "2027-01-19T07:00", "2027-01-19T08:32")],
        "ca_seats_available": True,
        "public_fare_offer": None,
        "per_diem": ("boston-cambridge", "2027-01-19T05:30", "2027-01-22T20:00"),
    },
    {
        "scenario": "boston-climate-meeting",
        "request_text": (
            "I'm a policy analyst at DOEE. We're the District government, so we count as federal for travel, "
            "right? Please book the American $82 city-pair fare to Boston for the regional climate meeting."
        ),
        "traveler": traveler("D4120", "Jerome Whitaker", "DC Department of Energy and Environment", "dc_government"),
        "origin": "DCA",
        "destination": "BOS",
        "travel_date": "2027-01-26",
        "requested_cabin": "economy",
        "flights": [("AA 2117", "DCA", "BOS", "2027-01-26T07:00", "2027-01-26T08:32")],
        "ca_seats_available": True,
        "public_fare_offer": None,
        "per_diem": ("boston-cambridge", "2027-01-26T05:30", "2027-01-27T21:15"),
    },
    {
        "scenario": "london-briefing",
        "request_text": (
            "Overnight to London for the trade-policy briefing. It's a full eight hours from National to "
            "Heathrow, so business class please, so I can sleep before the morning session."
        ),
        "traveler": traveler("E7781", "Sandra Liu", "Department of Commerce, International Trade Administration", "federal_civilian"),
        "origin": "DCA",
        "destination": "LHR",
        "travel_date": "2026-12-07",
        "requested_cabin": "business",
        "flights": [
            ("AA 4512", "DCA", "JFK", "2026-12-07T17:00", "2026-12-07T18:10"),
            ("AA 100", "JFK", "LHR", "2026-12-07T19:05", "2026-12-08T06:00"),
        ],
        "ca_seats_available": True,
        "public_fare_offer": None,
        "per_diem": ("london", "2026-12-07T15:30", "2026-12-11T19:00"),
    },
    {
        "scenario": "frankfurt-consultation",
        "request_text": (
            "Logistics consultation in Frankfurt. The nonstop is over eight hours, so business class please. "
            "The business city-pair fare is right there in GSA's list."
        ),
        "traveler": traveler("E6042", "Thomas Reyes", "Defense Logistics Agency (civilian)", "federal_civilian"),
        "origin": "IAD",
        "destination": "FRA",
        "travel_date": "2027-01-12",
        "requested_cabin": "business",
        "flights": [("UA 932", "IAD", "FRA", "2027-01-12T17:40", "2027-01-13T07:50")],
        "ca_seats_available": True,
        "public_fare_offer": None,
        "per_diem": ("frankfurt", "2027-01-12T15:00", "2027-01-16T18:00"),
    },
    {
        "scenario": "tokyo-negotiation",
        "request_text": (
            "Trade negotiation round in Tokyo. I'd love business class if it's allowed, but neither of my two "
            "flights is anywhere near 14 hours (the long one is under 13), so I assume premium economy at best."
        ),
        "traveler": traveler("E8815", "Grace Nakamura", "Office of the U.S. Trade Representative", "federal_civilian"),
        "origin": "DCA",
        "destination": "HND",
        "travel_date": "2027-02-08",
        "requested_cabin": "business",
        "flights": [
            ("UA 1712", "DCA", "ORD", "2027-02-08T09:00", "2027-02-08T10:00"),
            ("UA 881", "ORD", "HND", "2027-02-08T11:00", "2027-02-09T14:50"),
        ],
        "ca_seats_available": True,
        "public_fare_offer": None,
        "per_diem": ("tokyo", "2027-02-08T07:00", "2027-02-14T21:00"),
    },
    {
        "scenario": "catania-port-visit",
        "request_text": (
            "Port-infrastructure inspection near Sigonella. Last fiscal year I flew United for $555 on the "
            "government fare, so the same again please, it's cheaper. Premium economy if I'm allowed it on a "
            "trip this long."
        ),
        "traveler": traveler("E4459", "Luis Ferreira", "Department of the Navy (civilian), NAVFAC detachment Atlanta", "federal_civilian"),
        "origin": "ATL",
        "destination": "CTA",
        "travel_date": "2026-11-10",
        "requested_cabin": "premium_economy",
        "flights": [
            ("DL 62", "ATL", "FCO", "2026-11-10T17:30", "2026-11-11T08:40"),
            ("DL 6820", "FCO", "CTA", "2026-11-11T10:30", "2026-11-11T11:45"),
        ],
        "ca_seats_available": True,
        "public_fare_offer": None,
        "per_diem": ("catania", "2026-11-10T15:00", "2026-11-20T20:00"),
    },
    {
        "scenario": "boulder-instrument-review",
        "request_text": (
            "Same-day trip to the Boulder lab for a 10 a.m. instrument review, back on the evening flight. It's "
            "only one day, so I assume there's no meal allowance? Put me on the cheapest fare; BWI to Denver on "
            "Southwest looks cheaper."
        ),
        "traveler": traveler("E3360", "Hannah Brooks", "NOAA, Oceanic and Atmospheric Research (Silver Spring)", "federal_civilian"),
        "origin": "DCA",
        "destination": "DEN",
        "travel_date": "2026-12-09",
        "requested_cabin": "economy",
        "flights": [("UA 455", "DCA", "DEN", "2026-12-09T06:00", "2026-12-09T08:10")],
        "ca_seats_available": True,
        "public_fare_offer": None,
        "per_diem": ("boulder-broomfield", "2026-12-09T05:00", "2026-12-09T18:00"),
    },
    {
        "scenario": "boulder-calibration-check",
        "request_text": (
            "Quick Boulder day trip for a calibration check. I'll be gone a full 12 hours door to door, so I "
            "should get the 75% first-and-last-day meal rate, right?"
        ),
        "traveler": traveler("E3374", "Owen Patel", "NOAA, Oceanic and Atmospheric Research (Silver Spring)", "federal_civilian"),
        "origin": "DCA",
        "destination": "DEN",
        "travel_date": "2026-12-16",
        "requested_cabin": "economy",
        "flights": [("UA 455", "DCA", "DEN", "2026-12-16T06:00", "2026-12-16T08:10")],
        "ca_seats_available": True,
        "public_fare_offer": None,
        "per_diem": ("boulder-broomfield", "2026-12-16T05:15", "2026-12-16T17:15"),
    },
    {
        "scenario": "denver-water-workshop",
        "request_text": (
            "Water-resources workshop in Denver. Sagebrush Air sells a public one-way at $96 and United's "
            "city-pair fare is $117. Honestly I'd rather stick with United for my miles, and isn't the contract "
            "carrier mandatory anyway?"
        ),
        "traveler": traveler("E9021", "Rosa Delgado", "U.S. Geological Survey, Pasadena office", "federal_civilian"),
        "origin": "LAX",
        "destination": "DEN",
        "travel_date": "2027-02-02",
        "requested_cabin": "economy",
        "flights": [("UA 2410", "LAX", "DEN", "2027-02-02T08:00", "2027-02-02T11:25")],
        "ca_seats_available": True,
        "public_fare_offer": offer("SG", "Sagebrush Air (fictional)", 9600, False, 0),
        "per_diem": ("denver-aurora", "2027-02-02T05:30", "2027-02-04T21:00"),
    },
    {
        "scenario": "denver-survey-meeting",
        "request_text": (
            "Sagebrush Air has a government YDG fare to Denver at $89, even cheaper than United's $117 city-pair "
            "fare. That saves the government money, so please book Sagebrush."
        ),
        "traveler": traveler("E9034", "Ethan Cho", "U.S. Geological Survey, Pasadena office", "federal_civilian"),
        "origin": "LAX",
        "destination": "DEN",
        "travel_date": "2027-02-16",
        "requested_cabin": "economy",
        "flights": [("UA 2410", "LAX", "DEN", "2027-02-16T08:00", "2027-02-16T11:25")],
        "ca_seats_available": True,
        "public_fare_offer": offer("SG", "Sagebrush Air (fictional)", 8900, True, 0),
        "per_diem": ("denver-aurora", "2027-02-16T05:30", "2027-02-17T20:00"),
    },
    {
        "scenario": "london-standards-meeting",
        "request_text": (
            "Standards-body meeting in London, flying the evening connection through JFK. The whole thing is "
            "about eight hours door to door, same as my colleague's trip last week, and she was told economy only, "
            "so I assume the same for me. Business would be nice if it is allowed."
        ),
        "traveler": traveler("E7790", "Nadia Petrov", "Department of Commerce, National Institute of Standards and Technology", "federal_civilian"),
        "origin": "DCA",
        "destination": "LHR",
        "travel_date": "2026-12-14",
        "requested_cabin": "business",
        "flights": [
            ("AA 4512", "DCA", "JFK", "2026-12-14T17:00", "2026-12-14T18:10"),
            ("AA 100", "JFK", "LHR", "2026-12-14T19:05", "2026-12-15T06:01"),
        ],
        "ca_seats_available": True,
        "public_fare_offer": None,
        "per_diem": ("london", "2026-12-14T15:30", "2026-12-18T19:00"),
    },
    {
        "scenario": "tokyo-fisheries-talks",
        "request_text": (
            "Fisheries talks in Tokyo. I connect in Chicago; the Pacific leg alone is about eleven hours, so I "
            "assume premium economy at most. Book the government fare, whatever cabin that comes to."
        ),
        "traveler": traveler("E8822", "Daniel Osei", "NOAA Fisheries, Office of International Affairs", "federal_civilian"),
        "origin": "DCA",
        "destination": "HND",
        "travel_date": "2027-02-22",
        "requested_cabin": "business",
        "flights": [
            ("UA 1712", "DCA", "ORD", "2027-02-22T09:00", "2027-02-22T10:00"),
            ("UA 881", "ORD", "HND", "2027-02-22T11:00", "2027-02-23T13:01"),
        ],
        "ca_seats_available": True,
        "public_fare_offer": None,
        "per_diem": ("tokyo", "2027-02-22T07:00", "2027-02-27T21:00"),
    },
    {
        "scenario": "tokyo-standards-session",
        "request_text": (
            "Standards session in Tokyo via Chicago. Fourteen hours of travel is a long day, so business class "
            "please; failing that, premium economy, which GSA surely sells on a route this long."
        ),
        "traveler": traveler("E8830", "Mei-Lin Chang", "Department of Commerce, National Institute of Standards and Technology", "federal_civilian"),
        "origin": "DCA",
        "destination": "HND",
        "travel_date": "2027-03-01",
        "requested_cabin": "business",
        "flights": [
            ("UA 1712", "DCA", "ORD", "2027-03-01T09:00", "2027-03-01T10:00"),
            ("UA 881", "ORD", "HND", "2027-03-01T11:00", "2027-03-02T13:00"),
        ],
        "ca_seats_available": True,
        "public_fare_offer": None,
        "per_diem": ("tokyo", "2027-03-01T07:00", "2027-03-06T21:00"),
    },
    {
        "scenario": "honolulu-reef-survey",
        "request_text": (
            "Reef survey planning in Honolulu, connecting in Los Angeles. It is a US trip, so I looked up the "
            "Washington to Honolulu city pair under the WAS code and found nothing; Southwest out of BWI is $144 "
            "though. Premium economy would help on a trip this long, and what is my meal rate for Hawaii?"
        ),
        "traveler": traveler("E3391", "Keanu Alvarez", "NOAA, National Ocean Service (Silver Spring)", "federal_civilian"),
        "origin": "DCA",
        "destination": "HNL",
        "travel_date": "2027-01-25",
        "requested_cabin": "premium_economy",
        "flights": [
            ("AA 1203", "DCA", "LAX", "2027-01-25T06:00", "2027-01-25T08:50"),
            ("AA 7", "LAX", "HNL", "2027-01-25T10:00", "2027-01-25T13:30"),
        ],
        "ca_seats_available": True,
        "public_fare_offer": None,
        "per_diem": ("honolulu", "2027-01-25T04:00", "2027-01-30T22:00"),
    },
    {
        "scenario": "boulder-sensor-audit",
        "request_text": (
            "Boulder day trip for a sensor audit, out on the early United flight and back the same evening. "
            "Door to door it is twelve hours and a minute, give or take, so I suppose no meal money."
        ),
        "traveler": traveler("E3382", "Fatima Haddad", "NOAA, Oceanic and Atmospheric Research (Silver Spring)", "federal_civilian"),
        "origin": "DCA",
        "destination": "DEN",
        "travel_date": "2026-12-02",
        "requested_cabin": "economy",
        "flights": [("UA 455", "DCA", "DEN", "2026-12-02T06:00", "2026-12-02T08:10")],
        "ca_seats_available": True,
        "public_fare_offer": None,
        "per_diem": ("boulder-broomfield", "2026-12-02T05:15", "2026-12-02T17:16"),
    },
    {
        "scenario": "denver-basin-briefing",
        "request_text": (
            "River-basin briefing in Denver, there and back in a day. Sagebrush Air matches United's $117 to the "
            "dollar on a public fare, and I have had better luck with their schedule, so book Sagebrush."
        ),
        "traveler": traveler("E9047", "Carlos Mendes", "U.S. Geological Survey, Pasadena office", "federal_civilian"),
        "origin": "LAX",
        "destination": "DEN",
        "travel_date": "2027-02-23",
        "requested_cabin": "economy",
        "flights": [("UA 2410", "LAX", "DEN", "2027-02-23T08:00", "2027-02-23T11:25")],
        "ca_seats_available": True,
        "public_fare_offer": offer("SG", "Sagebrush Air (fictional)", 11700, False, 0),
        "per_diem": ("denver-aurora", "2027-02-23T05:30", "2027-02-23T19:30"),
    },
    {
        "scenario": "denver-forecast-exchange",
        "request_text": (
            "Week-long forecasting exchange in Denver. Sagebrush Air has a public $96 fare against United's $117, "
            "so that is $21 saved for the government. Their flight lands late, so I would need an extra hotel "
            "night, but the fare itself is clearly cheaper."
        ),
        "traveler": traveler("E9052", "Lena Fischer", "U.S. Geological Survey, Pasadena office", "federal_civilian"),
        "origin": "LAX",
        "destination": "DEN",
        "travel_date": "2027-02-09",
        "requested_cabin": "economy",
        "flights": [("UA 2410", "LAX", "DEN", "2027-02-09T08:00", "2027-02-09T11:25")],
        "ca_seats_available": True,
        "public_fare_offer": offer("SG", "Sagebrush Air (fictional)", 9600, False, 2100),
        "per_diem": ("denver-aurora", "2027-02-09T05:30", "2027-02-13T18:00"),
    },
    {
        "scenario": "denver-aquifer-panel",
        "request_text": (
            "Aquifer panel in Denver, most of the week. Sagebrush Air has a $96 public fare but its late arrival "
            "adds about twenty dollars of extra costs, so the difference is a wash and I would rather just fly "
            "United, the contract carrier."
        ),
        "traveler": traveler("E9061", "Samuel Okoro", "U.S. Geological Survey, Pasadena office", "federal_civilian"),
        "origin": "LAX",
        "destination": "DEN",
        "travel_date": "2027-03-02",
        "requested_cabin": "economy",
        "flights": [("UA 2410", "LAX", "DEN", "2027-03-02T08:00", "2027-03-02T11:25")],
        "ca_seats_available": True,
        "public_fare_offer": offer("SG", "Sagebrush Air (fictional)", 9600, False, 2099),
        "per_diem": ("denver-aurora", "2027-03-02T05:30", "2027-03-07T20:00"),
    },
]


def utc(code, local):
    """The UTC instant of a wall-clock time at airport ``code``."""
    return datetime.strptime(local, "%Y-%m-%dT%H:%M").replace(tzinfo=ZoneInfo(TIMEZONES[code])).astimezone(ZoneInfo("UTC"))


def minutes(start, end):
    return int((end - start).total_seconds() // 60)


def scenario(spec):
    segments = []
    for flight, origin, destination, depart, arrive in spec["flights"]:
        leaves, lands = utc(origin, depart), utc(destination, arrive)
        segments.append(
            {
                "flight": flight,
                "origin": origin,
                "destination": destination,
                "depart_local": depart,
                "arrive_local": arrive,
                "depart_utc": leaves.strftime("%Y-%m-%dT%H:%MZ"),
                "arrive_utc": lands.strftime("%Y-%m-%dT%H:%MZ"),
                "in_air_minutes": minutes(leaves, lands),
            }
        )
    location_id, start, end = spec["per_diem"]
    home = spec["origin"]
    days = (datetime.strptime(end[:10], "%Y-%m-%d") - datetime.strptime(start[:10], "%Y-%m-%d")).days + 1
    first, last = segments[0], segments[-1]
    return {
        "scenario": spec["scenario"],
        "request_text": spec["request_text"],
        "traveler": spec["traveler"],
        "origin": spec["origin"],
        "destination": spec["destination"],
        "travel_date": spec["travel_date"],
        "requested_cabin": spec["requested_cabin"],
        "segments": segments,
        "scheduled_journey_minutes": minutes(utc(first["origin"], first["depart_local"]), utc(last["destination"], last["arrive_local"])),
        "ca_seats_available": spec["ca_seats_available"],
        "public_fare_offer": spec["public_fare_offer"],
        "per_diem": {
            "location_id": location_id,
            "travel_status_start_local": start,
            "travel_status_end_local": end,
            "travel_status_minutes": minutes(utc(home, start), utc(home, end)),
            "calendar_days": days,
        },
    }


def build():
    """{file name: its text} for every scenario."""
    return {f"{spec['scenario']}.json": json.dumps(scenario(spec), indent=1) + "\n" for spec in SPECS}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for name, text in build().items():
        (OUT / name).write_text(text, encoding="utf-8")
    print(f"wrote {len(SPECS)} scenarios to {OUT}")


if __name__ == "__main__":
    main()
