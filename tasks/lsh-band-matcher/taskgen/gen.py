"""Writes lsh-band-matcher's signature dumps: the MinHash signatures (128 permutations of 5-word shingles) a
near-duplicate pipeline writes, one JSON line per document, for versions of a few press releases.

    python3 gen.py <repo root>          writes the files
    python3 gen.py <repo root> explore  prints each document's shared bands with the query under some layouts
"""

import json
import random
import re
import sys
import zlib
from pathlib import Path

ROOT = Path(sys.argv[1]) / "tasks/lsh-band-matcher/use-cases/files"
PERMS, PRIME = 128, (1 << 61) - 1
RNG = random.Random(118)
COEFFS = [(RNG.randrange(1, PRIME), RNG.randrange(0, PRIME)) for _ in range(PERMS)]

BASE = [
    "Harbor City Transit will extend service on the Blue Line to the new Eastgate station starting March 3.",
    "The extension adds 2.4 miles of track and two stops, Riverside Commons and Eastgate.",
    "Trains will run every eight minutes during weekday rush hours and every fifteen minutes at other times.",
    "Construction was funded by a federal grant and a local sales tax approved by voters in 2019.",
    "Officials expect the extension to carry about 11,000 riders a day within its first year.",
    "Free shuttle buses will connect Eastgate station with the Eastgate Medical Center and the community college.",
    "Riders can plan trips with the updated schedule on the agency website or the Harbor Go app.",
    "A ribbon cutting ceremony will be held at Eastgate station at 10 a.m. on March 1, open to the public.",
    "Fares on the extension are the same as the rest of the system, with transfers to buses included.",
    "The agency thanked neighbors along the route for their patience during two years of construction.",
]
OTHER = [
    "The city council approved a new budget for the public library system on Tuesday evening.",
    "The plan restores Sunday hours at six branches and adds a mobile library van for rural areas.",
    "Library officials said visits rose by twelve percent last year after late fines were eliminated.",
    "The budget also funds repairs to the roof of the central library, which has leaked for years.",
    "A public hearing on the plan drew more than eighty residents, most of them in favor.",
    "The new hours take effect on the first Sunday of April, according to the library director.",
]


def shingles(text):
    words = re.findall(r"[a-z0-9]+", text.lower())
    return {" ".join(words[i:i + 5]) for i in range(len(words) - 4)}


def signature(text):
    values = [zlib.crc32(s.encode()) for s in shingles(text)]
    return [min((a * x + b) % PRIME for x in values) % (1 << 32) for a, b in COEFFS]


def jaccard(one, two):
    a, b = shingles(one), shingles(two)
    return len(a & b) / len(a | b)


def edited(keep, extra=()):
    """The base release with only the sentences numbered in ``keep``, plus extra sentences at the end."""
    return " ".join([BASE[i] for i in keep] + list(extra))


DOCS = {
    "pr-2025-0211-final": edited(range(10)),
    "pr-2025-0211-draft2": edited(range(10)).replace("11,000", "10,500").replace("eight minutes", "ten minutes"),
    "pr-2025-0211-web": edited([0, 1, 2, 3, 4, 5, 6, 8], ["Follow Harbor City Transit on social media for updates."]),
    "pr-2025-0211-short": edited([0, 1, 2, 6]),
    "newsletter-feb-blurb": edited([0, 2], OTHER[:2]),
    "pr-2025-0114-library": " ".join(OTHER),
    "pr-2025-0211-spanish-notes": edited([1, 7], OTHER[3:5]),
    "blog-eastgate-recap": edited([4, 5, 9], OTHER[2:4] + ["Our reporter rode the first train and found it quiet and on time."]),
}
QUERY_TEXT = edited([0, 1, 2, 3, 4, 5, 6, 7, 8], ["Media contact: Dana Ruiz, press office."])




# 002: a water utility's notices, a different team's dump.
WATER = [
    "Lakeside Water Authority has lifted the boil water notice for the Northgate and Mill Creek neighborhoods as of 6 a.m. Thursday.",
    "The notice was issued on Monday after a main break on Cedar Avenue caused a drop in system pressure.",
    "Crews replaced forty feet of sixteen inch pipe and flushed the affected lines overnight.",
    "Two rounds of samples collected on Tuesday and Wednesday tested negative for bacteria.",
    "Customers should run cold water taps for two minutes before using water for drinking or cooking.",
    "Ice made since Monday should be thrown away, and water filters should be replaced if the manufacturer recommends it.",
    "Customers with questions can call the customer service line between 7 a.m. and 7 p.m.",
    "The authority apologizes for the inconvenience and thanks residents for following the notice.",
    "Repaving of Cedar Avenue between Third and Fifth Streets is scheduled to finish next week.",
    "Updates on water quality are posted on the authority website and its social media accounts.",
]
WATER_OTHER = [
    "Lakeside Water Authority has issued a boil water notice for the Northgate and Mill Creek neighborhoods.",
    "A main break on Cedar Avenue on Monday morning caused a drop in pressure that may have let bacteria into the lines.",
    "Until the notice is lifted, customers should boil water for one minute before drinking it or using it for cooking.",
    "Bottled water is available at the Northgate recreation center from noon to 8 p.m. each day.",
    "The board of directors will consider a rate increase for the next fiscal year at its April meeting.",
    "The proposed budget includes funds to replace aging cast iron mains in the oldest parts of the city.",
]


def water(keep, extra=()):
    return " ".join([WATER[i] for i in keep] + list(extra))


WATER_DOCS = {
    "notice-0305-lifted-final": water(range(10)),
    "notice-0305-lifted-draft": water(range(10)).replace("forty feet", "thirty feet").replace("two minutes", "three minutes"),
    "notice-0305-lifted-sms": water([0, 4, 6]),
    "notice-0302-issued": " ".join(WATER_OTHER[:4]),
    "board-agenda-april": " ".join(WATER_OTHER[4:]),
    "newsletter-march": water([3, 9], WATER_OTHER[4:5] + ["Spring hydrant flushing starts in the south service area on March 20."]),
}
WATER_QUERY = water([0, 1, 2, 3, 4, 5, 6, 7, 9], ["Media inquiries: Sam Patel, communications office."])

# 003: a food company's recall notices; the new notice rewrites much of the old one, so no 16-row band matches.
RECALL = [
    "Brightway Foods is voluntarily recalling its 12 ounce Garden Medley frozen vegetable bags because they may contain small pieces of plastic.",
    "The recall covers bags with best by dates from June 2 through June 18 and lot codes beginning with GM24.",
    "The products were sold at grocery stores in Ohio, Indiana, Michigan and Kentucky.",
    "No injuries have been reported, and the company is recalling the product out of an abundance of caution.",
    "The plastic was traced to a conveyor guard that cracked during a production run at the company's Dayton plant.",
    "Customers should not eat the vegetables and can return the bags to the store for a full refund.",
    "Consumers with questions can contact Brightway Foods by phone Monday through Friday.",
    "The company has replaced the guard and added a second plastic detector to the line.",
    "Brightway Foods is working with the Food and Drug Administration on the recall.",
    "A full list of affected lot codes is posted on the company website.",
]
RECALL_DOCS = {
    "recall-garden-medley-final": " ".join(RECALL),
    "recall-garden-medley-retailer": " ".join(RECALL[i] for i in (0, 1, 2, 5, 9)),
    "recall-sweet-corn-2024": " ".join(RECALL[i] for i in (3, 6, 8)).replace("the recall", "last year's sweet corn recall"),
    "plant-expansion-dayton": "Brightway Foods will add a third freezing line at its Dayton plant this fall. "
                              "The expansion creates forty jobs and doubles the plant's capacity for frozen vegetables.",
}
RECALL_QUERY = " ".join([
    "Brightway Foods is expanding its recall of 12 ounce Garden Medley frozen vegetable bags because they may contain small pieces of plastic.",
    "The expanded recall now covers bags with best by dates from May 20 through June 30, with lot codes beginning with GM24 or GM25.",
    RECALL[2], RECALL[3],
    "Customers should not eat the vegetables and can return the bags to the store for a full refund or a replacement.",
    RECALL[4], RECALL[6], RECALL[7], RECALL[8],
    "The updated list of affected lot codes is posted on the company website.",
])

CORPORA = {
    "transit": ("incoming-0219-03", QUERY_TEXT, DOCS),
    "water": ("incoming-0305-11", WATER_QUERY, WATER_DOCS),
    "recall": ("incoming-0412-07", RECALL_QUERY, RECALL_DOCS),
}
CASES = {"001": "transit", "002": "water", "003": "recall", "004": "transit"}


def dump(lines):
    return "".join(json.dumps(line) + "\n" for line in lines)


def records(corpus):
    query_id, query_text, docs = CORPORA[corpus]
    return [{"doc_id": query_id, "minhash": signature(query_text)}] + [
        {"doc_id": doc_id, "minhash": signature(text)} for doc_id, text in docs.items()]


if sys.argv[2:] == ["explore"]:
    for corpus, (query_id, query_text, docs) in CORPORA.items():
        query = signature(query_text)
        print(corpus, query_id)
        for doc_id, text in docs.items():
            sig = signature(text)
            same = sum(a == b for a, b in zip(sig, query)) / PERMS
            layouts = {}
            for bands, rows in ((32, 4), (16, 8), (64, 2), (8, 16)):
                layouts[f"{bands}x{rows}"] = [j for j in range(bands) if sig[j * rows:(j + 1) * rows] == query[j * rows:(j + 1) * rows]]
            print("  ", doc_id, f"J={jaccard(text, query_text):.2f} est={same:.2f}", {k: len(v) for k, v in layouts.items()})
    raise SystemExit

for case, corpus in CASES.items():
    (ROOT / case).mkdir(parents=True, exist_ok=True)
    (ROOT / case / "signatures.jsonl").write_text(dump(records(corpus)))
# 005: the transit dump from a run where one writer was cut off, leaving one signature a value short.
short = records("transit")
short[4]["minhash"] = short[4]["minhash"][:127]
(ROOT / "005").mkdir(parents=True, exist_ok=True)
(ROOT / "005/signatures.jsonl").write_text(dump(short))
