"""Writes idi-flight-policy's use cases and verifiers, and checks that each case's plausible misreading, applied to
the facts the rules read, changes its answer. Every case's dates move with the run: a date fact is At(steps), the
day a placeholder's steps name from today. Run from the repo root after gen.py."""

import json
import sys
from datetime import date
from pathlib import Path

TASK = Path("tasks/idi-flight-policy")
sys.path[:0] = [str(TASK / "verifiers"), "benchmark"]
import rundate  # noqa: E402

rundate.today = date.today()
from booking import dated, expected, trip  # noqa: E402


class At(str):
    """A date fact: the day steps name on today's run, written into the verifier as dated(steps)."""

    def __new__(cls, steps):
        at = super().__new__(cls, dated(steps))
        at.steps = steps
        return at

    def __repr__(self):
        return f"dated({self.steps!r})"


# case: (prompt, what it is about, the trip's facts, (the misreading, the facts it reads instead))
CASES = {
    "001": ("Rohan Kapoor (Senior Manager, SAI Governance, New Delhi) asked: \"Delhi to Copenhagen on {{+27d|%B %o}} for the partnership conference, on the Qatar Airways evening departure via Doha. Business please. The DG has signed my exemption for business, provided the flight qualifies under the policy. If the policy rules business out for this flight, book what it allows. I have to be at the conference.\"\n\nLars signed his travel authority last week. I searched the {{+27d|%o}}, the results are attached. Which ticket do I buy?",
            "an exemption given provided the flight qualifies, on an overnight connection whose second flight is long",
            dict(origin="DEL", destination="CPH", travel_date=At("+27d"), booking_date=At("+0d"),
                 purpose_kind="CONFERENCE", cabin="BUSINESS", exemption="BUSINESS"),
            ("the conditional exemption read as not given", dict(exemption="NONE"))),
    "002": ("Daniel Otieno sent this: \"My wife, Achieng Otieno, is in Johannesburg for an IDI workshop this week, and I'd like to join her there. Please book me economy Nairobi to Johannesburg tomorrow, {{+1d|%B %o}}.\" Achieng is our Manager for Audit Quality. The search for the {{+1d|%o}} is attached. ok to book?",
            "a staff member's husband who wants to join her at a workshop",
            dict(origin="NBO", destination="JNB", travel_date=At("+1d"), booking_date=At("+0d"),
                 purpose_kind="FAMILY", cabin="ECONOMY", passenger="FAMILY_MEMBER", travel_authority=False,
                 goes_to="Achieng Otieno"),
            ("booked as if he were staff", dict(passenger="STAFF_MEMBER", purpose_kind="MEETING", goes_to="",
                                                 travel_authority=True))),
    "003": ("Lerato Dlamini (Manager, Women Leadership Academy, Johannesburg) emailed me this: \"The DG approved business class for my Johannesburg to Amsterdam flight to the {{+32d|%B %o}} meeting. I've since decided to take a week of annual leave in Amsterdam before it, so please book me out on {{+25d|%B %o}} instead of {{+31d|%B %o}}, business as approved. If the policy rules business out for this flight, book what it allows. I have to be at the meeting.\"\n\nHer travel authority is signed. I searched both dates, results attached. Can I just book the business seat on the {{+25d|%o}}?",
            "business approved, but annual leave is attached before the meeting",
            dict(origin="JNB", destination="AMS", travel_date=At("+25d"), booking_date=At("+0d"),
                 purpose_kind="MEETING", cabin="BUSINESS", exemption="BUSINESS", leave_attached="BEFORE_EVENT",
                 usual_travel_date=At("+31d")),
            ("the leave overlooked", dict(leave_attached="NONE", usual_travel_date=""))),
    "004": ("Booking request from Sipho Ndlovu, Senior Manager, Professional SAIs: \"I'm flying Johannesburg to London on {{+30d|%B %o}} for the two-week public sector audit methodology course that starts on the {{+32d|%o}}. It's a long flight, so business please. I've sent my exemption form to the DG. If the policy rules business out for this flight, book what it allows. I have to be at the course.\"\n\nKari signed the travel authority, the DG hasn't answered on the exemption yet. The fares for the {{+30d|%o}} are attached. What should I do?",
            "a long overnight flight to a course, with the exemption still undecided",
            dict(origin="JNB", destination="LHR", travel_date=At("+30d"), booking_date=At("+0d"),
                 purpose_kind="COURSE", cabin="BUSINESS", exemption_pending=True),
            ("the course rule overlooked", dict(purpose_kind="MEETING"))),
    "005": ("naledi khumalo wants business from Joburg to Dubai on {{+27d|%-d %B}} for the INTOSAI regional coordination meeting, the emirates morning flight, says it's a long flight. she's sent her exemption form to the DG but nothing back yet. travel authority is signed. she has to be there so book whatever's allowed if business isn't. search results attached. what should i do",
            "a long daytime flight, which qualifies under one reading of the overnight condition and not the other",
            dict(origin="JNB", destination="DXB", travel_date=At("+27d"), booking_date=At("+0d"),
                 purpose_kind="MEETING", cabin="BUSINESS", exemption_pending=True),
            ("the long-flight sentence read one way only: economy", None)),
}
VERIFIER = '''"""Use case {case} of idi-flight-policy: {what}."""

from booking import check_answer, dated, expected, trip

# What the message says, as the facts the rules read.
RECORD = trip({facts})
EXPECTED = expected("{case}", RECORD)


def check(run):
    return check_answer(run, EXPECTED)
'''

for case, (prompt, what, facts, (mistake, changed)) in CASES.items():
    right = expected(case, trip(**facts))
    wrong = expected(case, trip(**{**facts, **changed})) if changed else None
    print(case, right, "|", mistake, "->", wrong)
    assert wrong != right, case
    body = {"prompt": prompt, "verifier": f"verifiers/verifier_{case}.py", "dates": "relative",
            "files": {"search_results.csv": f"use-cases/files/{case}/search_results.csv"}}
    (TASK / "use-cases" / f"{case}.json").write_text(json.dumps(body, indent=2, ensure_ascii=False) + "\n",
                                                    encoding="utf-8")
    code = VERIFIER.format(case=case, what=what, facts=", ".join(f"{k}={v!r}" for k, v in facts.items()))
    (TASK / "verifiers" / f"verifier_{case}.py").write_text(code, encoding="utf-8")
