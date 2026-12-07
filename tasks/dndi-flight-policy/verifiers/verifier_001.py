"""Use case 001 of dndi-flight-policy: six travellers on one routing: five colleagues are already on the Kenya Airways flight."""

from booking import check_answer, expected, trip

# What the message says: Esther Chebet, Clinical Trial Manager in the Nairobi office, economy from Nairobi to
# Johannesburg on 8 February 2027 for the clinical-trial investigators' meeting on the 9th; five colleagues are
# already ticketed on Kenya Airways KQ 1460 that morning.
COLLEAGUES = ["Joseph Kiprop", "Mercy Achieng", "Peter Mutua", "Lucy Wairimu", "Daniel Korir"]
RECORD = trip("Esther Chebet", "Clinical Trial Manager", "STAFF", "NBO", "NBO", "JNB", "2027-02-08",
              "Clinical-trial investigators' meeting", "2027-02-09", "ECONOMY",
              travelling_with=[(name, "KQ 1460") for name in COLLEAGUES])
EXPECTED = expected("001", RECORD)


def check(run):
    return check_answer(run, EXPECTED)
