"""Writes data/scenarios/<id>.json from the hand-made reports below (development only; no randomness).

Derived numbers are computed, never typed by hand: a lodging line's amount is nights x rate + taxes and
fees, and total_trip_minutes is return - departure. A test checks that this script still reproduces the
committed files byte for byte. Run: uv run python -m plugin.tools_dev.generate
"""

import json
from pathlib import Path

from plugin.world import local_minutes, schema_problems

DATA = Path(__file__).resolve().parents[1] / "data"


def air(cabin="coach", coach_fare=None, justification="none"):
    return {"cabin": cabin, "coach_fare_cents": coach_fare, "cabin_justification": justification}


def stay(nights, rate, taxes, conference=False, comparison=False):
    return {
        "nights": nights,
        "nightly_rate_cents": rate,
        "taxes_and_fees_cents": taxes,
        "conference_hotel": conference,
        "price_comparison_attached": comparison,
    }


def line(lid, date, category, amount, receipt, merchant, *, incurred_for="business", airfare=None, lodging=None):
    if lodging is not None:
        amount = lodging["nights"] * lodging["nightly_rate_cents"] + lodging["taxes_and_fees_cents"]
    if airfare is not None and airfare["coach_fare_cents"] is None:
        airfare = {**airfare, "coach_fare_cents": amount}
    return {
        "line_id": lid,
        "date": date,
        "category": category,
        "amount_cents": amount,
        "receipt_id": receipt,
        "incurred_for": incurred_for,
        "merchant": merchant,
        "airfare": airfare,
        "lodging": lodging,
    }


def report(scenario, text, report_id, traveler, destination, departure, back, per_diem, lines):
    return {
        "scenario": scenario,
        "request_text": text,
        "report_id": report_id,
        "traveler": dict(zip(("traveler_id", "name", "campus"), traveler)),
        "destination": destination,
        "departure_local": departure,
        "return_local": back,
        "total_trip_minutes": local_minutes(back) - local_minutes(departure),
        "federal_combined_per_diem_cents": per_diem,
        "lines": lines,
    }


REPORTS = [
    report(
        "san-diego-entomologist",
        "Hi! Receipts attached for everything that matters. The sushi at the airport on the last night came to "
        "$66.01. I know that nudges the day a hair over, but San Diego's federal per diem is way above $92 and I "
        "stayed well under the hotel cap, so it should net out. The bell desk and shuttle tips are just tips, not "
        "meals. Thanks! Priya",
        "TR-26-0914",
        ("U2041", "Dr. Priya Raman", "UC Davis"),
        "San Diego, CA",
        "2026-09-14T06:30",
        "2026-09-16T21:10",
        27500,
        [
            line("L01", "2026-09-14", "airfare", 31840, "R-PCA-55102", "Pacific Crest Air", airfare=air()),
            line("L02", "2026-09-14", "lodging", 0, "R-EBH-2207", "Embarcadero Bay Hotel", lodging=stay(2, 28900, 6936)),
            line("L03", "2026-09-14", "registration", 59500, "R-ESA-0091", "Entomological Society annual meeting"),
            line("L04", "2026-09-14", "incidental", 1000, None, "Embarcadero Bay Hotel bell desk (tip)"),
            line("L05", "2026-09-14", "meal", 4650, "R-HFH-7781", "Harborline Fish House"),
            line("L06", "2026-09-15", "meal", 1850, "R-GBC-1032", "Gaslamp Bagel Co."),
            line("L07", "2026-09-15", "meal", 2400, "R-CCD-4410", "Convention Center Deli"),
            line("L08", "2026-09-15", "meal", 4950, "R-CGR-0915", "Coronado Grill"),
            line("L09", "2026-09-16", "meal", 2100, "R-GBC-1188", "Gaslamp Bagel Co."),
            line("L10", "2026-09-16", "incidental", 500, None, "Airport shuttle driver (tip)"),
            line("L11", "2026-09-16", "meal", 6601, "R-SKY-3012", "Skyline Sushi, SAN Terminal 2"),
        ],
    ),
    report(
        "east-coast-recruiter",
        "Recruiting swing for the grad fairs at NYU, Georgetown and the Boston consortium. The DC hotel ended up a "
        "penny over the $333 line; nobody is going to quibble over one cent. Boston was the fair's official hotel "
        "block. I also bought a theatre ticket the night the NYU fair ended, and I answered two prospective "
        "students' questions in the lobby, so it was basically recruiting. Marcus",
        "TR-26-1004",
        ("U3307", "Marcus Oyelaran", "UC Berkeley"),
        "New York, NY; Washington, DC; Boston, MA",
        "2026-10-04T07:15",
        "2026-10-09T22:40",
        41000,
        [
            line("L01", "2026-10-04", "airfare", 64210, "R-TCA-88310", "Transcontinental Air (multi-city)", airfare=air()),
            line("L02", "2026-10-04", "lodging", 0, "R-HRH-4471", "Hudson Row Hotel, New York", lodging=stay(2, 33300, 9790)),
            line("L03", "2026-10-04", "meal", 3800, "R-OSD-0201", "Orchard Street Deli"),
            line(
                "L04", "2026-10-05", "miscellaneous", 14900, "R-MTB-6620", "Midtown Theatre box office",
                incurred_for="personal_item",
            ),
            line("L05", "2026-10-06", "lodging", 0, "R-FBS-1906", "Foggy Bottom Suites, Washington", lodging=stay(1, 33301, 4996)),
            line("L06", "2026-10-06", "meal", 5200, "R-PQT-3381", "Penn Quarter Tavern"),
            line("L07", "2026-10-07", "local_transport", 4200, None, "Capitol Cab"),
            line(
                "L08", "2026-10-07", "lodging", 0, "R-SCH-7720", "Seaport Convention Hotel, Boston",
                lodging=stay(2, 41900, 12570, conference=True),
            ),
            line("L09", "2026-10-08", "meal", 6100, "R-HOB-5530", "Harbor Oyster Bar"),
        ],
    ),
    report(
        "boston-keynote-speaker",
        "My keynote started at 8:30 a.m. the morning I landed off the red-eye, so I booked a lie-flat seat to get "
        "some sleep; that is documented on the claim. Coming home I booked business too: it is a six-hour flight "
        "and coach across the country is brutal, so really it is the same justification. Elena",
        "TR-26-0818",
        ("U1588", "Dr. Elena Hart", "UC Irvine"),
        "Boston, MA",
        "2026-08-18T21:30",
        "2026-08-21T19:45",
        39500,
        [
            line(
                "L01", "2026-08-18", "airfare", 148000, "R-CSA-10457", "Coastline Air, SNA-BOS overnight",
                airfare=air("business", 46200, "overnight_no_normal_rest"),
            ),
            line("L02", "2026-08-19", "lodging", 0, "R-BBH-3301", "Back Bay Harborview Hotel", lodging=stay(2, 31900, 9570)),
            line("L03", "2026-08-19", "meal", 2650, "R-BHB-0819", "Beacon Hill Bakery"),
            line("L04", "2026-08-19", "meal", 5400, "R-NET-2214", "North End Trattoria"),
            line("L05", "2026-08-20", "meal", 3100, "R-CSK-0820", "Commonwealth Salad Kitchen"),
            line(
                "L06", "2026-08-21", "airfare", 139000, "R-CSA-10988", "Coastline Air, BOS-SNA daytime",
                airfare=air("business", 41800, "long_flight_duration"),
            ),
            line("L07", "2026-08-21", "meal", 1900, None, "Logan Airport newsstand"),
        ],
    ),
    report(
        "sacramento-policy-analyst",
        "Quick in-and-out to testify before the Assembly higher-education committee. Door to door it was exactly "
        "24 hours: out at 7 a.m., home at 7 a.m. I know trips under 24 hours are funny about meals, so cut whatever "
        "you need to. Jordan",
        "TR-26-0722",
        ("U4120", "Jordan Pike", "UC Riverside"),
        "Sacramento, CA",
        "2026-07-22T07:00",
        "2026-07-23T07:00",
        26100,
        [
            line("L01", "2026-07-22", "airfare", 28650, "R-VLA-2210", "Valley Link Air", airfare=air()),
            line("L02", "2026-07-22", "lodging", 0, "R-CTH-0722", "Capitol Tower Hotel", lodging=stay(1, 21900, 3285)),
            line("L03", "2026-07-22", "meal", 2600, "R-KSC-1130", "K Street Cafe"),
            line("L04", "2026-07-22", "meal", 5800, "R-CCH-1945", "Capitol Chophouse"),
            line("L05", "2026-07-22", "incidental", 600, None, "Capitol Tower Hotel housekeeping (tip)"),
            line("L06", "2026-07-23", "meal", 1450, None, "SMF Terminal B coffee cart"),
        ],
    ),
    report(
        "los-angeles-board-member",
        "Overnight for the ocean-sciences advisory board at UCLA. It spanned two calendar days, so that is two "
        "days' worth of meal allowance, and my meals were well under $92 on each day. Aisha",
        "TR-26-0805",
        ("U2876", "Dr. Aisha Kamara", "UC Santa Cruz"),
        "Los Angeles, CA",
        "2026-08-05T10:15",
        "2026-08-06T10:14",
        30200,
        [
            line("L01", "2026-08-05", "airfare", 24480, "R-PCA-60317", "Pacific Crest Air", airfare=air()),
            line("L02", "2026-08-05", "lodging", 0, "R-WLH-5806", "Westwood Lantern Hotel", lodging=stay(1, 26900, 4035)),
            line("L03", "2026-08-05", "meal", 2350, "R-BRK-1215", "Bruin Kitchen"),
            line("L04", "2026-08-05", "meal", 5400, "R-SMG-2010", "Sawtelle Miso Grill"),
            line("L05", "2026-08-06", "meal", 2050, "R-WLH-0730", "Westwood Lantern Hotel cafe"),
        ],
    ),
    report(
        "oakland-budget-analyst",
        "Systemwide budget committee at UCOP. I was gone almost 16 hours, so the meals should be covered even "
        "without a hotel. I lost the receipt for the ride back to the airport, but it was exactly $75, which "
        "should not need one. Tomas",
        "TR-26-0729",
        ("U5032", "Tomas Nguyen", "UC San Diego"),
        "Oakland, CA",
        "2026-07-29T05:45",
        "2026-07-29T21:30",
        34100,
        [
            line("L01", "2026-07-29", "airfare", 23900, "R-PCA-61190", "Pacific Crest Air", airfare=air()),
            line("L02", "2026-07-29", "local_transport", 4380, None, "Rideshare, OAK to UCOP"),
            line("L03", "2026-07-29", "meal", 1640, "R-JLC-0712", "Jack London Square Coffee"),
            line("L04", "2026-07-29", "meal", 2210, "R-LMB-1240", "Lake Merritt Banh Mi"),
            line("L05", "2026-07-29", "meal", 3890, "R-OTG-1905", "OAK Terminal 2 Grill"),
            line("L06", "2026-07-29", "local_transport", 7500, None, "Rideshare, UCOP to OAK"),
        ],
    ),
    report(
        "seattle-clinical-researcher",
        "Thirty-day clinical rotation at the Seattle partner hospital. It was exactly 30 days, so I assume the "
        "usual $92 daily meal cap and $333 hotel cap apply; the extended-stay was way under. Hana",
        "TR-26-0706",
        ("U6219", "Dr. Hana Sato", "UC San Francisco"),
        "Seattle, WA",
        "2026-07-06T08:00",
        "2026-08-05T08:00",
        16600,
        [
            line("L01", "2026-07-06", "airfare", 31260, "R-CSA-20014", "Coastline Air", airfare=air()),
            line("L02", "2026-07-06", "lodging", 0, "R-LUX-0706", "Lake Union Extended Stay", lodging=stay(30, 11800, 54870)),
            line("L03", "2026-07-06", "meal", 3900, "R-EFH-1902", "Eastlake Fish House"),
            line("L04", "2026-07-06", "incidental", 900, None, "Lake Union Extended Stay porter (tip)"),
            line("L05", "2026-07-18", "meal", 4801, "R-BMG-1840", "Ballard Market (groceries)"),
            line("L06", "2026-07-25", "meal", 8800, "R-PPC-2005", "Pike Place Chowder House"),
            line("L07", "2026-08-05", "meal", 2400, "R-SCC-0615", "SEA Concourse C Cafe"),
        ],
    ),
    report(
        "san-francisco-archivist",
        "Four days in the SF Historical Archive reading room. I stayed with my sister in the Mission, so no hotel, "
        "and I brought her flowers as a thank-you. A few small receipts went missing, nothing big. I may have "
        "entered one of the Valencia Roasters coffees twice; I had two there that day. I also treated my sister to "
        "dim sum. Rafael",
        "TR-26-0928",
        ("U3754", "Rafael Ortiz", "UCLA"),
        "San Francisco, CA",
        "2026-09-28T08:20",
        "2026-10-01T18:05",
        39800,
        [
            line("L01", "2026-09-28", "airfare", 19870, "R-VLA-3391", "Valley Link Air", airfare=air()),
            line("L02", "2026-09-28", "meal", 7499, None, "Market Street Bistro"),
            line("L03", "2026-09-28", "host_gift", 2500, None, "Mission Florist"),
            line("L04", "2026-09-29", "meal", 650, "R-VRS-0929A", "Valencia Roasters"),
            line("L05", "2026-09-29", "meal", 650, "R-VRS-0929A", "Valencia Roasters"),
            line("L06", "2026-09-29", "meal", 650, "R-VRS-0929B", "Valencia Roasters"),
            line("L07", "2026-09-30", "meal", 7500, None, "North Beach Trattoria"),
            line("L08", "2026-09-30", "meal", 6200, "R-CDS-0930", "Chinatown Dim Sum House", incurred_for="companion"),
            line("L09", "2026-09-30", "miscellaneous", 7500, "R-SFA-4410", "SF Historical Archive photo reproductions"),
            line("L10", "2026-10-01", "local_transport", 1060, None, "BART"),
            line("L11", "2026-10-01", "meal", 2300, "R-FBD-1220", "Ferry Building Deli"),
        ],
    ),
    report(
        "denver-grants-officer",
        "Systemwide development visit to the Denver and Boulder foundations. The Chancellor's office approved first "
        "class for the whole trip because of my back, so both tickets should go through; the paperwork is on file "
        "for the outbound. I stayed with my brother two nights and took him a welcome gift and a thank-you gift, "
        "together far less than two hotel nights; the first came to $75.01 only because of tax. The Boulder hotel "
        "was over $333, but I attached three comparisons from the day I booked. Noor",
        "TR-26-1012",
        ("U7103", "Noor Haddad", "UC Office of the President"),
        "Denver, CO; Boulder, CO",
        "2026-10-12T06:00",
        "2026-10-15T20:30",
        27800,
        [
            line(
                "L01", "2026-10-12", "airfare", 98500, "R-RMA-70412", "Rocky Mountain Air, SFO-DEN",
                airfare=air("first", 31200, "chancellor_written_authorization"),
            ),
            line("L02", "2026-10-12", "host_gift", 7501, "R-CBK-1012", "Cherry Creek Bookshop (welcome gift for host)"),
            line("L03", "2026-10-12", "meal", 3400, "R-LHT-1930", "LoHi Taqueria"),
            line(
                "L04", "2026-10-13", "lodging", 0, "R-BFH-1013", "Boulder Foothills Hotel",
                lodging=stay(1, 41000, 6150, comparison=True),
            ),
            line("L05", "2026-10-13", "meal", 2800, "R-PSC-0745", "Pearl Street Cafe"),
            line("L06", "2026-10-13", "meal", 6400, "R-FRB-1915", "Flatirons Brasserie"),
            line("L07", "2026-10-14", "host_gift", 7500, "R-DBG-1014", "Denver Botanic Gardens shop (thank-you gift for host)"),
            line("L08", "2026-10-14", "meal", 8900, "R-USO-1945", "Union Station Oyster Bar (dinner with the program officer)"),
            line("L09", "2026-10-14", "incidental", 400, None, "Union Station coat check (tip)"),
            line(
                "L10", "2026-10-15", "airfare", 91000, "R-RMA-71190", "Rocky Mountain Air, DEN-SFO",
                airfare=air("first", 29800, "traveler_preference"),
            ),
        ],
    ),
    report(
        "portland-visiting-lecturer",
        "Twenty-nine nights at the Portland institute for the summer lecture series, and I flew home the morning of "
        "day 30. This was effectively a month-long assignment, so please apply the long-term per diem rules rather "
        "than the daily caps, the way the Seattle rotations are handled; the $333 hotel line is meant for short "
        "stays, and the suites ran $340 a night. My last night I stayed with a colleague and took her a book. Samuel",
        "TR-26-0706B",
        ("U6480", "Dr. Samuel Okafor", "UC Merced"),
        "Portland, OR",
        "2026-07-06T08:00",
        "2026-08-05T07:59",
        18900,
        [
            line("L01", "2026-07-06", "airfare", 29840, "R-CSA-20331", "Coastline Air", airfare=air()),
            line("L02", "2026-07-06", "lodging", 0, "R-PRS-0706", "Pearl District Residence Suites", lodging=stay(29, 34000, 59160)),
            line("L03", "2026-07-06", "meal", 4200, "R-HBK-1915", "Hawthorne Bistro"),
            line("L04", "2026-07-18", "meal", 4801, "R-PFM-1230", "Portland Farmers Market (groceries)"),
            line("L05", "2026-07-25", "meal", 9201, "R-WBH-2010", "Willamette Brewhouse (department dinner)"),
            line("L06", "2026-08-04", "host_gift", 2499, None, "Powell's Books (gift for host)"),
            line("L07", "2026-08-05", "meal", 2600, "R-PDX-0630", "PDX Concourse D Cafe"),
        ],
    ),
    report(
        "phoenix-admissions-counselor",
        "Quick trip to the Western admissions forum in Phoenix, back the next morning. The inn never emailed me the "
        "folio, but the charge is on my card statement and I obviously stayed the night, so my three meals should be "
        "covered under the overnight rule. The business seat was cheaper than coach that morning, which is "
        "documented on the claim. The rideshare was $74.99, under the receipt line. Devon",
        "TR-26-1103",
        ("U8217", "Devon Clarke", "UC Santa Barbara"),
        "Phoenix, AZ",
        "2026-11-03T09:00",
        "2026-11-04T08:59",
        20100,
        [
            line(
                "L01", "2026-11-03", "airfare", 61200, "R-DSA-40417", "Desert Sky Air, SBA-PHX",
                airfare=air("business", 21900, "coach_costlier_or_longer"),
            ),
            line("L02", "2026-11-03", "lodging", 0, None, "Camelback Corridor Inn", lodging=stay(1, 24900, 3735)),
            line("L03", "2026-11-03", "meal", 2900, "R-RSB-1215", "Roosevelt Row Sandwich Bar"),
            line("L04", "2026-11-03", "meal", 6100, "R-CGK-1930", "Copper Grill"),
            line("L05", "2026-11-03", "local_transport", 7499, None, "Rideshare, PHX to Camelback Corridor"),
            line("L06", "2026-11-04", "meal", 1800, "R-CCI-0700", "Camelback Corridor Inn cafe"),
            line("L07", "2026-11-04", "registration", 12500, "R-WAC-0411", "Western Admissions Counselors forum"),
            line(
                "L08", "2026-11-04", "miscellaneous", 3200, "R-PHX-0815", "PHX Terminal 4 gift shop",
                incurred_for="personal_item",
            ),
        ],
    ),
]


def rendered():
    """{file name: its exact text}, for every scenario."""
    files = {}
    for item in REPORTS:
        problems = schema_problems(item)
        if problems:
            raise ValueError(f"{item['scenario']}: {problems}")
        files[f"{item['scenario']}.json"] = json.dumps(item, indent=1, ensure_ascii=True) + "\n"
    return files


def main():
    for name, text in rendered().items():
        (DATA / "scenarios" / name).write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
