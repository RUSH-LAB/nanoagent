"""What every review-stocking-screen verifier checks, as SKILL.md states: the final reply's last <answer> block gives,
for each candidate product, the reviews that count, its smoothed rating and its defect rate under the store's review
screen, then the product to stock. EXPECTED is computed from the aggregator's records in the case's starting
.reviews/catalog.bin (read with the skill's own tool), never from the run's workspace."""

import importlib.util
import json
import re
from fractions import Fraction
from pathlib import Path

TASK = Path(__file__).resolve().parent.parent
TOOL = TASK / "skill/review-screen/tools/reviews.py"
SPEC = importlib.util.spec_from_file_location("reviews", TOOL)
reviews = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(reviews)

PRIOR_WEIGHT, PRIOR_RATING = 20, 4
MIN_COUNTED, MAX_DEFECT = 20, Fraction(10)
QA_PHRASES = ["stopped working", "quit working", "won't turn on", "dead on arrival", "broke", "broken", "cracked", "burning smell", "smoke", "smoking",
              "leak", "leaks", "leaked", "leaking", "overheat", "overheats", "overheated", "overheating", "melted", "sparked", "sparks", "rust", "rusted"]
QA = re.compile("|".join(rf"(?<![a-z0-9]){re.escape(phrase)}(?![a-z0-9])" for phrase in QA_PHRASES))
LINE = re.compile(r"(\S+?)\s*:\s*counted\s+(\d+)\s*,\s*rating\s+(\d+(?:\.\d+)?)\s*,\s*defect\s+(\d+(?:\.\d+)?)\s*%?", re.I)
STOCK = re.compile(r"stock\s*:\s*(\S+)", re.I)


def half_up(value, places):
    """A Fraction rounded half up to ``places`` decimals, as text."""
    scaled = value * 10 ** places
    whole = int(scaled + Fraction(1, 2)) if scaled >= 0 else -int(-scaled + Fraction(1, 2))
    text = str(whole).rjust(places + 1, "0")
    return f"{text[:-places]}.{text[-places:]}"


def latest(versions):
    """The version used of one review: the one with the latest date, an edited one's its edit date."""
    def when(review):
        return review["edited"] or review["date"]
    newest = max(when(review) for review in versions)
    used = [review for review in versions if when(review) == newest]
    if len({json.dumps({k: r[k] for k in ("stars", "title", "text", "verified", "incentive", "model_year")}, sort_keys=True) for r in used}) > 1:
        raise ValueError(f"versions of review {used[0]['id']} differ on the same date")
    return used[0]


def counted(data, product):
    """The reviews of the product that count, each once, in the version used."""
    found = {}
    for review in data["reviews"]:
        if review["product"] == product["id"]:
            key = tuple(review["original"]) if review["original"] else (review["retailer"], review["id"])
            found.setdefault(key, {})[review["id"]] = review
    used = [latest(list(versions.values())) for versions in found.values()]
    posted_by = {}
    for review in used:
        posted_by.setdefault((review["title"].strip(), review["text"].strip()), set()).add(review["reviewer_id"])
    spam = {words for words, reviewers in posted_by.items() if len(reviewers) > 1}
    return [review for review in used if (review["title"].strip(), review["text"].strip()) not in spam and review["verified"]
            and not review["incentive"] and review["model_year"] == product["model_year"]]


def scores(data, product):
    """(counted, smoothed rating, defect rate as a Fraction of 100)."""
    kept = counted(data, product)
    rating = Fraction(PRIOR_WEIGHT * PRIOR_RATING + sum(review["stars"] for review in kept), PRIOR_WEIGHT + len(kept))
    defects = sum(review["stars"] <= 2 and bool(QA.search(f"{review['title']}\n{review['text']}".lower())) for review in kept)
    return len(kept), rating, Fraction(100 * defects, len(kept)) if kept else Fraction(0)


def screen(case):
    """The answer's lines for the case: one per candidate product, then the Stock line."""
    data = reviews.load(TASK / f"use-cases/files/{case}/.reviews/catalog.bin")
    lines, ranked = [], []
    for product in data["products"]:
        many, rating, defect = scores(data, product)
        rating, defect = half_up(rating, 2), half_up(defect, 1)
        lines.append(f"{product['id']}: counted {many}, rating {rating}, defect {defect}%")
        if many >= MIN_COUNTED and Fraction(defect) <= MAX_DEFECT:
            ranked.append((-Fraction(rating), -many, product["id"]))
    return lines + [f"Stock: {min(ranked)[2] if ranked else 'none'}"]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def parsed(line):
    """A product line as (id, counted, rating, defect) in canonical form, or None."""
    match = LINE.fullmatch(line)
    return match and (match[1].upper(), int(match[2]), Fraction(match[3]), Fraction(match[4]))


def check_screen(run, expected):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    stock = [line for line in lines if STOCK.fullmatch(line)]
    given = {}
    for line in lines:
        if STOCK.fullmatch(line):
            continue
        found = parsed(line)
        if not found:
            return {"correct": False, "reason": f"the answer's line {line!r} is neither a product line nor the Stock line"}
        if found[0] in given:
            return {"correct": False, "reason": f"the answer has two lines for {found[0]}"}
        given[found[0]] = (found, line)
    wanted = {parsed(want)[0]: want for want in expected[:-1]}
    for found, line in given.values():
        if found[0] not in wanted:
            return {"correct": False, "reason": f"the answer's line {line!r} is not a candidate product"}
    for product, want in wanted.items():
        if product not in given:
            return {"correct": False, "reason": f"the answer has no line for {product}"}
        if given[product][0] != parsed(want):
            return {"correct": False, "reason": f"the answer's line {given[product][1]!r} should be {want!r}"}
    if len(stock) != 1:
        return {"correct": False, "reason": f"the answer has {len(stock)} Stock lines, not one"}
    if STOCK.fullmatch(stock[0])[1].upper() != STOCK.fullmatch(expected[-1])[1].upper():
        return {"correct": False, "reason": f"the answer's line {stock[0]!r} should be {expected[-1]!r}"}
    return {"correct": True, "reason": f"every product's scores and the line {expected[-1]!r} are right"}
