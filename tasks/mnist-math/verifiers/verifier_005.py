"""Use case 005 of mnist-math."""

from answer import check_answer

EXPECTED = {
    "Number 1": "814",
    "Number 2": "157",
    "Number 3": "356",
    "Number 4": "683",
    "Number 5": "112",
    "Number 6": "91",
    "Number 7": "571",
    "Number 8": "52",
    "Number 9": "293",
    "Number 10": "205",
    "Number 11": "384",
    "Number 12": "899",
    "Number 13": "512",
    "Number 14": "275",
    "Number 15": "550",
    "Number 16": "767",
    "Number 17": "921",
    "Number 18": "747",
    "Number 19": "200",
    "Number 20": "363",
    "Number 21": "427",
    "Number 22": "7",
    "Number 23": "794",
    "Number 24": "679",
    "Number 25": "582",
    "Number 26": "489",
    "Number 27": "45",
    "Number 28": "179",
    "Number 29": "279",
    "Number 30": "51",
    "Number 31": "877",
    "Number 32": "403",
    "Number 33": "605",
    "Number 34": "166",
    "Number 35": "231",
    "Number 36": "749",
    "Number 37": "122",
    "Number 38": "510",
    "Number 39": "280",
    "Number 40": "328",
    "Result": "16755",
}


def check(run):
    return check_answer(run, EXPECTED)
