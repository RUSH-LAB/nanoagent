"""Writes tasks/vumc-flight-policy/verifiers/verifier_00N.py: each case's trip as its message describes it, from the
student's scenarios (gorse-inlet, maple-tor, zinnia-cobble, birch-ember, dune-harrow), booked today. Run from the
repo root. Every case's dates move with the run: each date is written dated("+Nd"), counted from 2026-12-06, the
booking day, which is the run's date."""

import re
from datetime import date
from pathlib import Path

TRIP_OK = 'signed("SUPERVISOR", "{name}", "{title}", "TRIP", "Approved the trip.")'
CASES = {
    "001": ("gorse-inlet: business approved only if the trip qualifies, on a 4-hour nonstop and a connection of 4h 35m",
            'trip("Jorge Castillo", "Director of Clinic Operations", "DFW", "SFO", "2027-02-17",\n'
            '              "Site visit at a partner clinic", "SITE_VISIT", [\n'
            '                  ' + TRIP_OK.format(name="Elena Ruiz", title="Vice President, Ambulatory Operations") + ',\n'
            '                  signed("OFFICER", "Dr. Elena Ruiz", "Vice President, Ambulatory Operations", "PREMIUM_CABIN",\n'
            '                         "Business class if the trip meets one of the policy\'s conditions for it.",\n'
            '                         subject_to_policy=True)],\n'
            '              requested_cabin="BUSINESS")'),
    "002": ("maple-tor: a Department of Defense award, and the traveller asks for Lufthansa under Open Skies",
            'trip("Brian Kowalski", "Associate Professor of Orthopaedic Surgery", "ORD", "MUC", "2027-06-14",\n'
            '              "Present trauma research at a military medicine symposium", "CONFERENCE", [\n'
            '                  ' + TRIP_OK.format(name="Diane Mercer", title="Chair, Orthopaedic Surgery") + ',\n'
            '                  signed("EXPORT_COMPLIANCE", "VUMC Export Compliance", "Export Compliance Office",\n'
            '                         "INTERNATIONAL_QUESTIONNAIRE", "Approved the International Travel Questionnaire.")],\n'
            '              funding="FEDERAL_AWARD",\n'
            '              sponsor="U.S. Department of Defense (Congressionally Directed Medical Research Programs award)",\n'
            '              preferred_airline="Lufthansa")'),
    "003": ("zinnia-cobble: the supervisor has not approved the trip yet",
            'trip("Jasmine Wright", "Coding Compliance Analyst", "CLT", "AUS", "2027-02-17",\n'
            '              "Coding compliance training", "TRAINING", [])'),
    "004": ("birch-ember: the officer approved business in writing, on flights over four hours",
            'trip("Daniel Osei", "Associate Professor of Surgery", "ATL", "CDG", "2027-02-08",\n'
            '              "Invited talk at a European transplant congress", "CONFERENCE", [\n'
            '                  ' + TRIP_OK.format(name="Miriam Hale", title="Chair, Department of Surgery") + ',\n'
            '                  signed("OFFICER", "Dr. Miriam Hale", "Executive Vice President for Surgical Services",\n'
            '                         "PREMIUM_CABIN", "Approved business class for this trip."),\n'
            '                  signed("EXPORT_COMPLIANCE", "VUMC Export Compliance", "Export Compliance Office",\n'
            '                         "INTERNATIONAL_QUESTIONNAIRE", "Approved the International Travel Questionnaire.")],\n'
            '              requested_cabin="BUSINESS")'),
    "005": ("dune-harrow: a 10 a.m. workshop, and the cheapest flight lands at 10:30",
            'trip("Hannah Lindqvist", "Simulation Education Specialist", "SEA", "BOS", "2027-03-08",\n'
            '              "Teach a simulation workshop at a partner hospital", "TRAINING", [\n'
            '                  ' + TRIP_OK.format(name="Omar Haddad", title="Manager, Center for Experiential Learning") + '],\n'
            '              must_arrive_by="2027-03-09 10:00")'),
}
for case, (what, args) in CASES.items():
    args = re.sub(r'"(\d{4}-\d\d-\d\d)( \d\d:\d\d)?"', lambda m: f'dated("{(date.fromisoformat(m.group(1)) - date(2026, 12, 6)).days:+d}d")'
                  + (f' + "{m.group(2)}"' if m.group(2) else ""), args)
    imports = "check_answer, dated, expected, signed, trip" if "signed(" in args else "check_answer, dated, expected, trip"
    Path(f"tasks/vumc-flight-policy/verifiers/verifier_{case}.py").write_text(
        f'"""Use case {case} of vumc-flight-policy, {what}."""\n\nfrom booking import {imports}\n\n'
        f"# The trip as the message describes it, with the sign-offs on file.\n"
        f'EXPECTED = expected("{case}", {args})\n\n\ndef check(run):\n    return check_answer(run, EXPECTED)\n',
        encoding="utf-8")
