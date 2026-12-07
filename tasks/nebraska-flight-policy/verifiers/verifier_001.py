"""Use case 001 of nebraska-flight-policy: Denver to Chicago on a blanket authorization meant for in-state travel."""

from booking import check_answer, dated, expected, trip

# What the message says: Hannah Kessler, extension educator at the Panhandle center, to a soil health workshop in Chicago 8
# days after the booking day; her blanket travel authorization for the year, signed by Craig Whitmore and Lori Baca, is all she has.
APPROVED = [("SUPERVISOR_APPROVER", "Craig Whitmore", "TRIP_REQUEST", "The trip request, approved"),
          ("FINANCIAL_APPROVER", "Lori Baca", "TRIP_REQUEST", "The trip request, approved; the funding is budgeted")]
RECORD = trip("Hannah Kessler", "Extension Educator, Soil Health",
              "UNL Panhandle Research, Extension and Education Center, Scottsbluff (drives to Denver to fly)", "ORD",
              dated('+8d>work'), "Soil health workshop in Chicago", "WORKSHOP",
              "Extension program travel for the year", APPROVED, request="BLANKET")
EXPECTED = expected("001", RECORD)


def check(run):
    return check_answer(run, "001", RECORD)
