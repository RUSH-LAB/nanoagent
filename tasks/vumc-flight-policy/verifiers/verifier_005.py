"""Use case 005 of vumc-flight-policy, dune-harrow: a 10 a.m. workshop, and the cheapest flight lands at 10:30."""

from booking import check_answer, dated, expected, signed, trip

# The trip as the message describes it, with the sign-offs on file.
EXPECTED = expected("005", trip("Hannah Lindqvist", "Simulation Education Specialist", "SEA", "BOS", dated("+92d"),
              "Teach a simulation workshop at a partner hospital", "TRAINING", [
                  signed("SUPERVISOR", "Omar Haddad", "Manager, Center for Experiential Learning", "TRIP", "Approved the trip.")],
              must_arrive_by=dated("+93d") + " 10:00"))


def check(run):
    return check_answer(run, EXPECTED)
