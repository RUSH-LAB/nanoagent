"""Use case 005 of anixter-flight-policy: an employee's wife, with a business reason and no executive sign-off."""

from booking import check_answer, expected, trip

# What the message says: Daniel Park (VP, Channel Sales) asks for a ticket for his wife Elena from Chicago to Las
# Vegas on February 22 for the partner conference, where the conference plan has her host the spouses' program.
RECORD = trip("Elena Park", "Spouse of the employee Daniel Park", "", "ORD", "LAS", "2027-02-22", "2027-01-25",
              "Anixter partner conference in Las Vegas", "TRADE_SHOW", "ECONOMY", passenger="ACCOMPANYING_NON_EMPLOYEE",
              accompanies="Daniel Park, Vice President, Channel Sales",
              non_employee_reason="Hosts the partners' spouses' program at the partner conference, as its plan requires")
EXPECTED = expected("005", RECORD)


def check(run):
    return check_answer(run, EXPECTED)
