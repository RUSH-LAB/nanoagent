"""The five cases' shared solver: audits a manifest under the HTSUS 2025 Basic Edition (USITC release 2025HTSBasic),
reading rates and footnotes from the edition's rows the skill carries, with the skill's rules."""

import csv
import json
import re
from fractions import Fraction
from math import floor
from pathlib import Path

TASK = Path(__file__).resolve().parent.parent
CASES = TASK / "use-cases"
REFERENCE = TASK / "skill/audit-manifest/reference/hts_2025_basic_ch42_69_95.json"

EMBARGOED = {"CU", "IR", "KP"}  # 31 CFR 515.204, 31 CFR 560.201, 31 CFR 510.205
COLUMN_2 = {"BY", "CU", "KP", "RU"}  # General Note 3(b)
SECTION_301 = ("9903.88.03", "9903.88.15")  # U.S. note 20 to subchapter III of chapter 99, products of China
RUSSIA = "9903.90.08"  # U.S. note 30 to subchapter III of chapter 99, in lieu of column 2
DE_MINIMIS = 80000  # cents: 19 U.S.C. 1321, 19 CFR 10.151
PARTIES = {  # General Note 3(c)(i); GSP (A, A*, A+) has lapsed and is no one's (General Note 4)
    "AU": {"AU"}, "BH": {"BH"}, "CL": {"CL"}, "CO": {"CO"}, "IL": {"IL"}, "JO": {"JO"}, "JP": {"JP"}, "KR": {"KR"},
    "MA": {"MA"}, "OM": {"OM"}, "PA": {"PA"}, "PE": {"PE"}, "SG": {"SG"}, "NP": {"NP"}, "B": {"CA"}, "S": {"CA", "MX"},
    "P": {"CR", "DO", "SV", "GT", "HN", "NI"},
    "D": set("AO BJ BW CV TD KM CG CD CI DJ SZ GM GH GW KE LS LR MG MW MR MU MZ NA NG RW ST SN SL ZA TZ TG ZM".split()),
    "E": set("AG AW BS BB BZ CW DM GD GY HT JM MS KN LC VC TT VG".split()),
    "R": set("BB BZ CW GY HT JM LC TT".split()),
}
PROBLEMS = ("invalid HTS number", "embargoed origin", "invalid preference claim")
NUMBER = r"(\d+(?:\.\d+)?)"


def half_up(value):
    return floor(value + Fraction(1, 2))


def cents(text):
    return int(Fraction(text) * 100)


def reference():
    rows = json.loads(REFERENCE.read_text(encoding="utf-8"))
    return {row["htsno"]: row for row in rows if row["htsno"]}


def cited(row):
    return {heading for note in row["footnotes"] or [] for heading in re.findall(r"\d{4}\.\d\d\.\d\d", note["value"])}


def subheading(rows, digits):
    """The rate row and every footnote heading of a ten-digit statistical reporting number, or None if it is not one."""
    code = f"{digits[:4]}.{digits[4:6]}.{digits[6:8]}.{digits[8:]}"
    if len(digits) != 10 or code not in rows:
        return None
    stat = rows[code]
    rated = stat if stat["general"] else rows[code[:10]]
    return rated, cited(rated) | cited(stat)


def amount(rate, line):
    """The duty in cents, unrounded, of one rate of the edition on a line."""
    total = Fraction(0)
    for part in re.split(r"\s*\+\s*", rate.strip()):
        if part == "Free":
            continue
        if match := re.fullmatch(NUMBER + r"(?: (\d+)/(\d+))?%", part):
            percent = Fraction(match[1]) + (Fraction(int(match[2]), int(match[3])) if match[2] else 0)
            total += line["value"] * percent / 100
        elif match := re.fullmatch(NUMBER + r"¢/kg", part):
            total += Fraction(match[1]) * line["kg"]
        elif match := re.fullmatch(r"\$" + NUMBER + r"/kg", part):
            total += Fraction(match[1]) * 100 * line["kg"]
        elif match := re.fullmatch(NUMBER + r"¢( each|/pack)", part):
            unit = {" each": "No.", "/pack": "pack"}[match[2]]
            if line["unit"] != unit:
                raise ValueError(f"line {line['line']}: the rate {part!r} needs a quantity in {unit}, not {line['unit']}")
            total += Fraction(match[1]) * line["quantity"]
        else:
            raise ValueError(f"line {line['line']}: no rule for the rate {part!r}")
    return total


def special(text):
    """{symbol: rate} of a Special column, such as 'Free (AU,BH) 16.6% (E)'."""
    return {symbol.strip(): rate for rate, symbols in re.findall(r"\s*([^()]+?)\s*\(([^)]*)\)", text) for symbol in symbols.split(",")}


def manifest(path):
    with open(path, encoding="utf-8-sig", newline="") as file:
        return [
            {
                "line": row["Line"].strip(),
                "digits": re.sub(r"[.\s]", "", row["HTS number"]),
                "origin": row["Country of origin"].strip(),
                "spi": row["SPI"].strip(),
                "quantity": Fraction(row["Quantity"]),
                "unit": row["Unit"].strip(),
                "kg": Fraction(row["Net weight (kg)"]),
                "value": cents(row["Value (USD)"]),
            }
            for row in csv.DictReader(file)
        ]


def audit(path):
    """The answer's lines: each line with problems, in manifest order, then the total duty."""
    rows = reference()
    additional = {heading: Fraction(re.search(r"\+ " + NUMBER + "%", rows[heading]["general"])[1]) for heading in SECTION_301}
    answer, duty = [], 0
    lines = manifest(path)
    for line in lines:
        found = subheading(rows, line["digits"])
        problems = {
            "invalid HTS number": found is None,
            "embargoed origin": line["origin"] in EMBARGOED,
            "invalid preference claim": bool(found and line["spi"])
            and not (line["spi"] in special(found[0]["special"]) and line["origin"] in PARTIES.get(line["spi"], set())),
        }
        if any(problems.values()):
            answer.append(f"Line {line['line']}: " + ", ".join(name for name in PROBLEMS if problems[name]))
        if problems["invalid HTS number"] or problems["embargoed origin"]:
            continue
        rated, headings = found
        if line["origin"] in COLUMN_2:
            rate = rows[RUSSIA]["other"] if line["origin"] == "RU" and RUSSIA in headings else rated["other"]
        elif line["spi"] and not problems["invalid preference claim"]:
            rate = special(rated["special"])[line["spi"]]
        else:
            rate = rated["general"]
        duty += half_up(amount(rate, line))
        if line["origin"] == "CN":
            duty += sum(half_up(line["value"] * additional[heading] / 100) for heading in SECTION_301 if heading in headings)
    if sum(line["value"] for line in lines) <= DE_MINIMIS:
        duty = 0
    return answer + [f"Total duty: {duty // 100}.{duty % 100:02d}"]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [" ".join(line.split()) for line in found[-1].splitlines() if line.strip()] if found else None


def check(run, expected):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    if lines != expected:
        wrong = next((got for got, want in zip(lines, expected) if got != want), None)
        return {"correct": False, "reason": f"the answer is {lines!r}, not {expected!r}" + (f": {wrong!r} is wrong" if wrong else "")}
    return {"correct": True, "reason": "every line with a problem and the total duty are right"}
