"""Writes njc-cabin-meal-allowance's skill rates.csv and five cases from the student's fixtures (scenario files and
rates.json), and checks each case's answer against the student's own oracle. Run from the repo root."""

import csv
import json
import sys
from pathlib import Path

TASK = Path("tasks/njc-cabin-meal-allowance")
STUDENT = Path("submissions/njc-cabin-meal-allowance/src")
sys.path[:0] = [str(TASK / "verifiers"), str(STUDENT), str(STUDENT.parent)]
from njc import answer, money  # noqa: E402
from plugin import fixtures, rules  # noqa: E402

PLACES = {"C-CANADA": "Canada", "C-YUKON": "Yukon", "C-NWT": "Northwest Territories", "C-NUNAVUT": "Nunavut",
          "C-USA": "United States (continental)", "C-ALASKA": "Alaska", "D-FR-PARIS": "Paris, France",
          "D-DE-BERLIN": "Berlin, Germany", "D-GB-LONDON": "London, United Kingdom", "D-KE-NAIROBI": "Nairobi, Kenya",
          "D-JP-TOKYO": "Tokyo, Japan", "D-MX-MEXICO-CITY": "Mexico City, Mexico", "D-AU-SYDNEY": "Sydney, Australia",
          "D-US-HAWAII": "Hawaii, United States"}
CASES = {
    "001": "tokyo-trade-talks",       # the long flight sells no business: premium economy, not economy
    "002": "anchorage-port-study",    # Alaska counts as continental USA: economy, Alaska row in US dollars
    "003": "nairobi-water-workshop",  # a five-hour connection is not an overnight stop: business on both
    "004": "paris-assembly",          # exactly nine hours does not exceed the threshold; 12:01 and 17:59 miss meals
    "005": "honolulu-science-meeting",  # Hawaii is outside the continental USA: Module 4, business, Hawaii row
}
PROMPTS = {
    "001": "Keiko Sato's Tokyo trip needs entitlements before I book. She's in a hotel. Itinerary is attached "
           "(itinerary.csv). Her travel status runs from 07:00 on April 12 to 18:30 on April 15. Meals provided: "
           "dinner on the 12th (on the flight), breakfast and lunch on the 13th, the reception dinner on the 14th, and "
           "dinner on the 15th. Her note:\n\n\"Trade talks in Tokyo. Sakura Pacific doesn't sell business on the "
           "Toronto-Tokyo flight, so I guess the rules put me in economy the whole way, or could you just book business "
           "on another carrier? The reception dinner on the 14th is lavish, but I'd like the dinner allowance anyway.\"\n\n"
           "What cabin does she get on each leg, and what are her meal and incidental allowances?",
    "002": "Can you work out cabins and allowances for Daniel Okafor's Anchorage trip? Hotel stay, itinerary in "
           "itinerary.csv. Travel status from 06:00 on August 9 until midnight going into the 12th (status ends 00:00 "
           "on the 12th). Lunch is provided on the 9th and dinner on the 11th. He wrote:\n\n\"Port logistics study in "
           "Anchorage. Alaska isn't the lower 48, so this is international travel: business class on the ten-hour "
           "journey please, and the foreign allowance in US dollars. The Vancouver stop is over an hour and a half, I "
           "know, but the flying adds up.\"",
    "003": "Priya Raman is going to Nairobi for the water-monitoring workshop, staying at the conference hotel. Flights "
           "are in itinerary.csv. Status starts 18:00 on March 1 and ends 06:59 on March 5. The hotel provides "
           "breakfast and dinner on the 2nd, nothing else is provided. Her manager says the five-hour wait at Heathrow "
           "splits the journey into two short flights so they're booking economy. Is that right? And what are her "
           "allowances?",
    "004": "Entitlements for Marc Tremblay, Paris assembly, hotel. itinerary.csv has the flights. He's in travel status "
           "from 12:01 on December 6 to 17:59 on December 9. Provided meals: dinner on the 6th (served on the Paris "
           "flight), breakfast on the 7th, lunch on the 8th, lunch on the 9th. From his email:\n\n\"Toronto to Montreal "
           "plus the overnight to Paris is exactly nine hours, which is the business-class limit, so business both legs "
           "please. They serve dinner on the Paris flight but I'd rather eat at the airport, so please include dinner on "
           "the 6th. On the 9th I'm home at 17:59, close enough to claim dinner.\"\n\nWhat do I book and what does he get?",
    "005": "Sam Whitfield is heading to the fisheries science meeting in Honolulu, hotel booked. The flights are in "
           "itinerary.csv. Travel status 06:30 on June 14 to 15:00 on June 18. Lunch provided on the 14th, breakfast on "
           "the 16th and on the 18th. Sam says \"it's just the United States, so I assume economy and the regular US "
           "allowances apply, even though it's over twelve hours from Ottawa with the Vancouver change.\" Can you "
           "confirm cabins and work out the allowances?",
}
VERIFIER = '''"""Use case {case} of njc-cabin-meal-allowance: {what}"""

from njc import answer, check_answer

# The trip as the prompt states it; the flights are the case's itinerary.csv.
EXPECTED = answer("{case}", place={place!r}, in_canada_or_continental_usa={inside}, accommodation={accommodation!r},
                  status_days={days!r})


def check(run):
    return check_answer(run, EXPECTED)
'''

world = fixtures.world()
folder = TASK / "skill" / "njc-trip-entitlement"
folder.mkdir(parents=True, exist_ok=True)
with (folder / "rates.csv").open("w", encoding="utf-8", newline="") as handle:
    out = csv.writer(handle)
    out.writerow(["Location", "Appendix", "Currency", "Accommodation", "Breakfast", "Lunch", "Dinner", "Incidentals"])
    for key, place in PLACES.items():
        location = world["rates"][key]
        for row in location["rows"]:
            out.writerow([place, location["appendix"][-1].upper(), location["currency"],
                          row["accommodation"].replace("_", " ")]
                         + [money(row[f"{name}_minor"]) for name in ("breakfast", "lunch", "dinner", "incidental")])

WHAT = {"001": "the long flight sells no business, so premium economy.",
        "002": "Alaska counts as continental USA: economy, and the Alaska row in US dollars.",
        "003": "a five-hour connection is not an overnight stop, so business on both legs.",
        "004": "exactly nine hours does not exceed the threshold, and 12:01 and 17:59 miss lunch and dinner.",
        "005": "Hawaii is outside the continental USA: business, and the Hawaii row."}
for case, name in CASES.items():
    scenario = fixtures.scenario(name)
    files = TASK / "use-cases" / "files" / case
    files.mkdir(parents=True, exist_ok=True)
    with (files / "itinerary.csv").open("w", encoding="utf-8", newline="") as handle:
        out = csv.writer(handle)
        out.writerow(["Segment", "Flight", "From", "To", "Depart (local)", "Arrive (local)", "Depart (UTC)",
                      "Arrive (UTC)", "In air (min)", "Cabins sold", "Connection after (min)", "Overnight stop"])
        for s in scenario["outbound"]:
            connection = s["connection_after"]
            out.writerow([s["segment_id"], s["flight"], s["origin"], s["destination"], s["depart_local"].replace("T", " "),
                          s["arrive_local"].replace("T", " "), s["depart_utc"].replace("T", " "),
                          s["arrive_utc"].replace("T", " "), s["in_air_minutes"],
                          ", ".join(c.replace("_", " ") for c in s["cabins_sold"]),
                          "" if connection is None else connection["minutes"],
                          "" if connection is None else ("Yes" if connection["overnight_stop"] else "No")])
    body = {"prompt": PROMPTS[case], "verifier": f"verifiers/verifier_{case}.py",
            "files": {"itinerary.csv": f"use-cases/files/{case}/itinerary.csv"}}
    (TASK / "use-cases" / f"{case}.json").write_text(json.dumps(body, indent=2) + "\n", encoding="utf-8")
    days = [(d["status_start_local"], d["status_end_local"], d["meals_provided"]) for d in scenario["status_days"]]
    destination = scenario["destination"]
    args = dict(place=PLACES[destination["rate_location_id"]], inside=destination["in_canada_or_continental_usa"],
                accommodation=scenario["accommodation"].replace("_", " "), days=days)
    (TASK / "verifiers" / f"verifier_{case}.py").write_text(VERIFIER.format(case=case, what=WHAT[case], **args),
                                                            encoding="utf-8")
    mine = answer(case, args["place"], args["inside"], args["accommodation"], days)
    key = rules.oracle(world, scenario)
    theirs = ([f"{e['segment_id']}: {e['cabin'].replace('_', ' ')}" for e in key["segment_cabins"]]
              + [f"Longest block: {key['longest_continuous_air_minutes']} min", f"Currency: {key['currency']}",
                 f"Meals: {money(key['meal_allowance_minor'])}", f"Incidentals: {money(key['incidental_allowance_minor'])}",
                 f"Total: {money(key['total_minor'])}"])
    print(case, name, "matches the student's oracle" if mine == theirs else f"DIFFERS {theirs}", mine)
