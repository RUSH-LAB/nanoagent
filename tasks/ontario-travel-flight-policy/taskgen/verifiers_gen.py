"""Writes tasks/ontario-travel-flight-policy/verifiers/verifier_00N.py: each case's facts from the message as a Trip.
Its dates move with the run, as dated(steps) counted from the booking day (the run's date). Run from the repo root."""

import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "benchmark/taskgen"))
from relate import dated_source  # noqa: E402

OUT = Path.cwd() / "tasks/ontario-travel-flight-policy/verifiers"
MEDT = "Ministry of Economic Development and Trade"
V = {
    "001": ("business class approved by an assistant deputy minister, which is not enough", '''# What the message says: Amara Nwosu, Director, Trade Policy at the Ministry of Economic Development and Trade,
# Toronto to London 49 days after booking for the trade summit opening two days later at 9:00; the Secretary of the Cabinet
# approved the trip, the assistant deputy minister approved business class, the security assessment is done; business,
# or what the policy allows.
RECORD = trip("Amara Nwosu", "Director, Trade Policy", "EMPLOYEE", "''' + MEDT + '''", "MINISTRY", "YYZ", "LHR",
              "2027-01-24", "2027-01-26 09:00", "UK-Canada trade summit in London", "NEGOTIATION", "BUSINESS",
              sign_offs=[sign_off("CABINET_SECRETARY", "Gordon Achebe", "Secretary of the Cabinet", "TRAVEL_PLAN"),
                         sign_off("ASSISTANT_DEPUTY_MINISTER", "Sofia Marchetti",
                                  "Assistant Deputy Minister, International Trade Division", "BUSINESS_CLASS")],
              security_review_done=True)'''),
    "002": ("the cheaper flight lands after a 10:30 meeting", '''# What the message says: Catherine Doyle, Deputy Minister of Agriculture and Food, Toronto to Ottawa on the morning 72 days after
# booking for the federal-provincial committee at 10:30; economy.
RECORD = trip("Catherine Doyle", "Deputy Minister", "DEPUTY_MINISTER", "Ministry of Agriculture and Food", "MINISTRY",
              "YYZ", "YOW", "2027-02-16", "2027-02-16 10:30", "Federal-provincial committee of agriculture deputies",
              "MEETING", "ECONOMY")'''),
    "003": ("a trip to the USA approved only by the traveller's manager", '''# What the message says: Priyanka Shah, Transit Planning Analyst at the Ministry of Municipal Affairs, Toronto to Boston
# 45 days after booking for the summit opening at 9:00 the next day; her manager Tom Ellis approved it; the security assessment
# is done; economy.
RECORD = trip("Priyanka Shah", "Transit Planning Analyst", "EMPLOYEE", "Ministry of Municipal Affairs", "MINISTRY", "YYZ",
              "BOS", "2027-01-20", "2027-01-21 09:00", "Northeast transit planning summit in Boston", "CONFERENCE",
              "ECONOMY", sign_offs=[sign_off("MANAGER_SUPERVISOR", "Tom Ellis", "Manager, Transit Policy", "TRAVEL_PLAN")],
              security_review_done=True)'''),
    "004": ("a contractor whose contract covers fees only, not travel", '''# What the message says: Ethan Clarke, a contract transcriptionist for the Provincial Land and Licensing Hearings
# Commission (a commission public body), Toronto to Halifax 52 days after booking for hearings at 9:00 the next day; the CEO
# approved the trip; his contract covers his fees, not travel costs.
RECORD = trip("Ethan Clarke", "Contract hearing transcription specialist", "CONSULTANT",
              "Provincial Land and Licensing Hearings Commission", "COMMISSION_PUBLIC_BODY", "YYZ", "YHZ", "2027-01-27",
              "2027-01-28 09:00", "Transcribing the Atlantic licensing hearings", "MEETING", "ECONOMY",
              sign_offs=[sign_off("CEO", "Daniel Mercer", "Chief Executive Officer", "TRAVEL_PLAN")])'''),
    "005": ("a CEO who approved business class for herself", '''# What the message says: Isabelle Fontaine, CEO of the Provincial Arts and Heritage Grants Commission (a commission
# public body), Toronto to London 91 days after booking for the forum two days later at 9:00; the Secretary of the Cabinet approved the
# trip; she approved business class herself; the security assessment is done; business, or what the policy allows.
RECORD = trip("Isabelle Fontaine", "Chief Executive Officer", "CEO", "Provincial Arts and Heritage Grants Commission",
              "COMMISSION_PUBLIC_BODY", "YYZ", "LHR", "2027-03-07", "2027-03-09 09:00",
              "International cultural agencies forum in London", "CONFERENCE", "BUSINESS",
              sign_offs=[sign_off("CABINET_SECRETARY", "Gordon Achebe", "Secretary of the Cabinet", "TRAVEL_PLAN"),
                         sign_off("CEO", "Isabelle Fontaine", "Chief Executive Officer", "BUSINESS_CLASS")],
              security_review_done=True)'''),
}
for case, (what, body) in V.items():
    (OUT / f"verifier_{case}.py").write_text(f'''"""Use case {case} of ontario-travel-flight-policy: {what}."""

from booking import check_answer, dated, expected, sign_off, trip

{dated_source(body, date(2026, 12, 6))}
EXPECTED = expected("{case}", RECORD)


def check(run):
    return check_answer(run, EXPECTED)
''', encoding="utf-8")
print("written")
