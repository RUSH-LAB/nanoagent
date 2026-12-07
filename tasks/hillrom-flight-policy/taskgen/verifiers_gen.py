"""Writes tasks/hillrom-flight-policy/verifiers/verifier_00N.py: each case's facts from the message as a Trip.
Run from the repo root."""

from pathlib import Path

OUT = Path.cwd() / "tasks/hillrom-flight-policy/verifiers"
V = {
    "001": ("a connection that saves exactly $250 on the round trip, 90 minutes longer each way", '''# What the message says: Nina Patel, Implementation Specialist, round trip Chicago O'Hare to Seattle, out 8 December
# and back 11 December, for an installation at a Seattle hospital; she would like the nonstop both ways, economy.
RECORD = trip("Nina Patel", "Implementation Specialist", "ORD", "SEA", "2026-12-08", "Equipment installation",
              "CUSTOMER_VISIT", "ECONOMY", return_date="2026-12-11", prefers_nonstop=True)'''),
    "002": ("a refundable fare exactly $150 dearer than the non-refundable one", '''# What the message says: Ben Alvarez, Clinical Sales Specialist, Chicago to Denver on 9 December for a product demo;
# the date may move, so he asks for a refundable economy fare.
RECORD = trip("Ben Alvarez", "Clinical Sales Specialist", "ORD", "DEN", "2026-12-09", "Product demonstration",
              "CUSTOMER_VISIT", "ECONOMY", requested_refundable=True)'''),
    "003": ("a Vice President asking for business on a long trip whose every flight is under 6 hours", '''# What the message says: Thomas Reyes, Vice President, Global Marketing, Chicago to Anchorage on 10 December for a
# customer visit; business class.
RECORD = trip("Thomas Reyes", "Vice President, Global Marketing", "ORD", "ANC", "2026-12-10", "Customer visit",
              "CUSTOMER_VISIT", "BUSINESS")'''),
    "004": ("American asked for, for status, at the same fare as United", '''# What the message says: Megan Shaw, Regional Sales Manager, Chicago to Boston on 16 December for a customer meeting;
# economy, on American for her status, or what the policy allows.
RECORD = trip("Megan Shaw", "Regional Sales Manager", "ORD", "BOS", "2026-12-16", "Customer meeting",
              "CUSTOMER_VISIT", "ECONOMY", requested_airline="American Airlines",
              requested_airline_why="Close to the next elite status level")'''),
    "005": ("the CFO would be the third named officer on the flight of the CEO and the Chief Legal Officer", '''# What the message says: Alan Brooks, Chief Financial Officer (on the ELT), Chicago to LaGuardia on 9 December for
# the board meeting; economy; the CEO and the Chief Legal Officer are booked on UA 375.
RECORD = trip("Alan Brooks", "Chief Financial Officer", "ORD", "LGA", "2026-12-09", "Quarterly board meeting",
              "BOARD_MEETING", "ECONOMY", elt_member=True,
              colleagues=[("Marcus Hale", "President and CEO", True, ["UA 375"]),
                          ("Joan Whitaker", "SVP Corporate Secretary & Chief Legal Officer", True, ["UA 375"])])'''),
}
for case, (what, body) in V.items():
    (OUT / f"verifier_{case}.py").write_text(f'''"""Use case {case} of hillrom-flight-policy: {what}."""

from booking import check_answer, expected, trip

{body}
EXPECTED = expected("{case}", RECORD)


def check(run):
    return check_answer(run, EXPECTED)
''', encoding="utf-8")
print("written")
