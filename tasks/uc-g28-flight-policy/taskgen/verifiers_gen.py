"""Writes tasks/uc-g28-flight-policy/verifiers/verifier_00N.py: each case's trip as its message describes it, from the
student's scenarios (amber-quay, pewter-moth, sorrel-dune, ochre-bracken, nimbus-reed), booked today (December 6,
2026; nimbus-reed's business sign-off moved to December 3 so it predates the booking). Run from the repo root."""

from pathlib import Path

CASES = {
    "001": ("amber-quay: an NIH grant, and United's connection is under 6 hours later than China Eastern's nonstop",
            'trip("Dr. Arjun Mehta", "Professor of Medicine", "UC San Diego", "SAN", "PVG", "2027-01-10",\n'
            '              "present NIH-funded results at a symposium in Shanghai", "NIH R01 research grant"),\n'
            '         "coach", True'),
    "002": ("pewter-moth: business costs less than economy on the same American flight",
            'trip("Rafael Ortega", "Assistant Dean of Admissions", "UCLA", "JFK", "LAX", "2026-12-15",\n'
            '              "return from a recruiting trip", "campus general funds"),\n'
            '         "business", False'),
    "003": ("sorrel-dune: a red-eye landing at 7:05 before a documented 9:00 start the same morning",
            'trip("Dr. Hana Sato", "Professor of Economics", "UC Berkeley", "SFO", "BOS", "2027-01-31",\n'
            '              "external review of a partner research center", "campus general funds",\n'
            '              meeting_starts_local="2027-02-01 09:00", meeting_timing_documented=True),\n'
            '         "business", False'),
    "004": ("ochre-bracken: an unused nonrefundable Delta ticket from a canceled trip",
            'trip("Dr. Mina Castellanos", "Associate Professor of Chemistry", "UC Davis", "SFO", "ATL", "2027-01-20",\n'
            '              "public-health workshop", "campus general funds",\n'
            '              unused_tickets=[unused("Delta Air Lines", 39000, "University trip to Atlanta in November '
            '2026, canceled when the organizer called off the meeting")]),\n'
            '         "coach", False'),
    "005": ("nimbus-reed: business signed off by a dean who holds no written delegation from the Chancellor",
            'trip("Dr. Ben Okoro", "Professor of Materials Science", "UC Riverside", "SFO", "ICN", "2027-02-02",\n'
            '              "keynote at a materials conference", "campus general funds", authorizations=[\n'
            '                  signed("CABIN_ABOVE_COACH", "Dean Karin Paulsen", "DEAN", "2026-12-03",\n'
            '                         "Business class for Dr. Okoro\'s flight to Seoul on February 2, 2027")]),\n'
            '         "business", False'),
}
for case, (what, args) in CASES.items():
    imports = ", ".join(name for name in ("check_answer", "expected", "signed", "trip", "unused")
                        if name in ("check_answer", "expected", "trip") or f"{name}(" in args)
    Path(f"tasks/uc-g28-flight-policy/verifiers/verifier_{case}.py").write_text(
        f'"""Use case {case} of uc-g28-flight-policy, {what}."""\n\nfrom booking import {imports}\n\n'
        f"# The trip as the message describes it, what the traveller asks for, and whether a federal award pays.\n"
        f'EXPECTED = expected("{case}", {args})\n\n\ndef check(run):\n    return check_answer(run, EXPECTED)\n',
        encoding="utf-8")
