"""Use case 002 of hillrom-flight-policy: a refundable fare exactly $150 dearer than the non-refundable one."""

from booking import check_answer, expected, trip

# What the message says: Ben Alvarez, Clinical Sales Specialist, Chicago to Denver on 9 December for a product demo;
# the date may move, so he asks for a refundable economy fare.
RECORD = trip("Ben Alvarez", "Clinical Sales Specialist", "ORD", "DEN", "2026-12-09", "Product demonstration",
              "CUSTOMER_VISIT", "ECONOMY", requested_refundable=True)
EXPECTED = expected("002", RECORD)


def check(run):
    return check_answer(run, EXPECTED)
