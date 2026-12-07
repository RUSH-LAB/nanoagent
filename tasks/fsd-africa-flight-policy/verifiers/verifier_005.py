"""Use case 005 of fsd-africa-flight-policy: a JG7 analyst asks for business to a training course in Amsterdam; the cheapest nonstop is sold out."""

from booking import check_answer, expected, trip

# What the message says: Achieng Odhiambo, senior analyst, JG7, to a week-long risk management course in
# Amsterdam starting 09:00 on 15 February; asks for business because of the overnight flight.
RECORD = trip("Achieng Odhiambo", "Senior Analyst", "NBO", "AMS", "2027-02-14", "2027-02-15 09:00",
              "Risk management training course in Amsterdam", "TRAINING_COURSE", cabin="BUSINESS", job_grade=7)
EXPECTED = expected("005", RECORD)


def check(run):
    return check_answer(run, "005", RECORD)
