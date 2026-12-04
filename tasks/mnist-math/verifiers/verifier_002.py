"""Use case 002 of mnist-math."""

from answer import check_answer

EXPECTED = {
    "Number 1": "236176",
    "Number 2": "8696",
    "Number 3": "6646",
    "Number 4": "6061",
    "Number 5": "6924",
    "Number 6": "7215",
    "Number 7": "6078",
    "Number 8": "6857",
    "Number 9": "6252",
    "Number 10": "5275",
    "Number 11": "8956",
    "Number 12": "4366",
    "Number 13": "9633",
    "Number 14": "8073",
    "Number 15": "9246",
    "Number 16": "7601",
    "Number 17": "5169",
    "Number 18": "9745",
    "Number 19": "4293",
    "Number 20": "5395",
    "Number 21": "6522",
    "Number 22": "6969",
    "Number 23": "9661",
    "Number 24": "6472",
    "Number 25": "3594",
    "Number 26": "8136",
    "Number 27": "5936",
    "Number 28": "7845",
    "Number 29": "8086",
    "Number 30": "8877",
    "Number 31": "5953",
    "Number 32": "5667",
    "Number 33": "3368",
    "Number 34": "4187",
    "Number 35": "7526",
    "Number 36": "6800",
    "Result": "-1904",
}


def check(run):
    return check_answer(run, EXPECTED)
