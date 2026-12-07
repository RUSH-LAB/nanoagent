"""Use case 004 of nebraska-flight-policy: Denver to Seattle, where the traveller wants to buy a fare seen on the airline's site two days ago."""

from booking import check_answer, expected, trip

# What the message says: Mark Olsen, range management specialist at North Platte, to a meeting in Seattle on 16 December;
# approved by Craig Whitmore and Lori Baca. He saw AS 351 for $179 on alaskaair.com on Friday, 4 December, and
# wants to buy it himself.
APPROVED = [("SUPERVISOR_APPROVER", "Craig Whitmore", "TRIP_REQUEST", "The trip request, approved"),
          ("FINANCIAL_APPROVER", "Lori Baca", "TRIP_REQUEST", "The trip request, approved; the funding is budgeted")]
RECORD = trip("Mark Olsen", "Range Management Specialist",
              "UNL West Central Research, Extension and Education Center, North Platte (drives to Denver to fly)", "SEA",
              "2026-12-16", "Rangeland research meeting in Seattle", "RESEARCH", "Research meeting in Seattle, December 16-18",
              APPROVED, wants_to_book_outside=True, outside_fares=[("alaskaair.com", "AS 351", 17900, "2026-12-04")])
EXPECTED = expected("004", RECORD)


def check(run):
    return check_answer(run, "004", RECORD)
