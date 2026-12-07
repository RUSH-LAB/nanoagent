"""Writes tasks/tamucc-flight-policy/verifiers/verifier_00N.py from the student's scenarios' trip records, as the
messages state them. Run from the repo root. Every case's dates move with the run: the booking date (the call's
second date) is the run's date, and each date of the call is written dated("+Nd"), counted from it."""

import re
from datetime import date
from pathlib import Path

CASES = {
    "001": ("economy sold out on state funds: the contract airline's business fare",
            "Dr. Felix Romero, Professor of Geospatial Computing, flies Houston to Denver the day after booking for a grant "
            "renewal panel at 9 the next morning (so he must land by 8:00), on state funds, economy or whatever the "
            "policy allows; his chair approved the travel request.",
            'trip("001", "Dr. Felix Romero", "Professor of Geospatial Computing", "IAH", "DEN", "2026-12-02", '
            '"2026-12-01", "2026-12-03 08:00", "Defend the lab\'s grant renewal before a review panel in Denver", '
            '"MEETING", "STATE_FUNDS", "Dr. Amy Chen, Chair of Computing Sciences")'),
    "002": ("a state-funded Austin hearing without the President's prior approval: hold",
            "Dr. Luis Garza, Provost, flies Dallas to Austin on the morning 22 days after booking to testify at 1 pm before the "
            "House Higher Education Committee on state funding, and must be in Austin by 11:30; state funds, economy; "
            "the Chief of Staff approved the travel request, nobody else has signed off.",
            'trip("002", "Dr. Luis Garza", "Provost and Vice President for Academic Affairs", "DFW", "AUS", '
            '"2027-03-02", "2027-02-08", "2027-03-02 11:30", "Testify before the Texas House Higher Education '
            'Committee on the university\'s request for state funding of a new science building", "HEARING", '
            '"STATE_FUNDS", "Thomas Reyes, Chief of Staff")'),
    "003": ("a federal grant abroad: Fly America over the cheaper foreign airline",
            "Dr. Isabel Fuentes, Associate Professor of Fisheries Science, flies Houston to Mexico City 35 days after booking "
            "for a talk the next morning, on her federal research grant, cheapest economy the rules allow; her chair "
            "approved the travel request.",
            'trip("003", "Dr. Isabel Fuentes", "Associate Professor of Fisheries Science", "IAH", "MEX", '
            '"2027-02-22", "2027-01-18", "2027-02-23 08:00", "Present research at the Gulf fisheries congress in '
            'Mexico City", "RESEARCH", "FEDERAL_SPONSORED_RESEARCH", "Dr. Amy Chen, Chair of Life Sciences")'),
    "004": ("business class on local funds with a reason but no Vice President's approval yet: hold",
            "Dr. Grace Holloway, Director of the Institute for Water Research, wants business from Houston to London "
            "28 days after booking on the local account, landing by 9:30 for an 11:00 keynote she must give rested; the VP "
            "for Research has not signed yet.",
            'trip("004", "Dr. Grace Holloway", "Director, Institute for Water Research", "IAH", "LHR", "2027-02-24", '
            '"2027-01-27", "2027-02-25 09:30", "Keynote at the partner university\'s research summit in London", '
            '"CONFERENCE", "LOCAL_FUNDS", "Dr. Karen Liu, Associate Vice President for Global Engagement", '
            'requested_cabin="BUSINESS", premium_cabin_reason="Lands the morning of the keynote at the partner '
            'university\'s research summit and must arrive rested to give it")'),
    "005": ("recruiting out-of-state students on state funds: no ticket",
            "Marcus Lee, Admissions Counselor, flies Houston to Chicago 22 days after booking to recruit Illinois high-school "
            "seniors at a college fair the next morning, on the state recruiting account, the only budget for it.",
            'trip("005", "Marcus Lee", "Admissions Counselor", "IAH", "ORD", "2027-02-02", "2027-01-11", '
            '"2027-02-03 08:00", "Recruit Illinois high-school seniors at the Chicago college fair", "RECRUITING", '
            '"STATE_FUNDS", "Diane Ortiz, Director of Admissions", students_recruited_from="Illinois")'),
}
for case, (what, said, call) in CASES.items():
    booked = date.fromisoformat(re.findall(r"\d{4}-\d\d-\d\d", call)[1])
    call = re.sub(r'"(\d{4}-\d\d-\d\d)( \d\d:\d\d)?"', lambda m: f'dated("{(date.fromisoformat(m.group(1)) - booked).days:+d}d")'
                  + (f' + "{m.group(2)}"' if m.group(2) else ""), call)
    Path(f"tasks/tamucc-flight-policy/verifiers/verifier_{case}.py").write_text(
        f'"""Use case {case} of tamucc-flight-policy: {what}."""\n\nfrom booking import check_answer, dated, expected, trip\n\n'
        f"# What the message says: {said}\nRECORD = {call}\nEXPECTED = expected(\"{case}\", RECORD)\n\n\n"
        f"def check(run):\n    return check_answer(run, EXPECTED)\n", encoding="utf-8")
