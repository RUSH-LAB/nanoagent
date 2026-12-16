"""Use case 001 of av-mystery-cipher: a newspaper cryptoquote, a random letter substitution."""

from crack import check_answer, solve, told

# The key the message was encoded with: what the message alone cannot give.
MAPPING = "kemubcrdlvgaqpxnsztoyhiwfj"
CIPHERTEXT = (
    "L IBPO OX ODB IXXUT EBMKYTB L ILTDBU OX ALHB UBALEBZKOBAF, OX CZXPO XPAF ODB BTTBPOLKA CKMOT XC ALCB, KPU"
    " TBB LC L MXYAU PXO ABKZP IDKO LO DKU OX OBKMD. - DBPZF UKHLU ODXZBKY"
)
EXPECTED = solve(told("001", CIPHERTEXT), mapping=MAPPING)


def check(run):
    return check_answer(run, EXPECTED)
