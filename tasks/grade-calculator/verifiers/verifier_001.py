"""Use case 001 of grade-calculator: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/grade-calculator/verifiers/verifier_001.py <run folder>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import sys
import pathlib

EXPECTED = {'answer.json': {'task': {'syllabus': 'tests/fixtures/syllabus_strict.json',
                          'gradebook': 'tests/fixtures/gradebook.json'},
                 'run': 'bf4adbc2d840c614',
                 'grades': [{'student': 'Ada', 'percent': '90.00', 'letter': 'B'},
                            {'student': 'Ben', 'percent': '89.99', 'letter': 'B'},
                            {'student': 'Cleo', 'percent': '90.00', 'letter': 'B'},
                            {'student': 'Dev', 'percent': '71.25', 'letter': 'D'},
                            {'student': 'Eve', 'percent': '79.00', 'letter': 'C'},
                            {'student': 'Fay', 'percent': '70.00', 'letter': 'D'},
                            {'student': 'Gus', 'percent': '83.00', 'letter': 'C'},
                            {'student': 'Hana', 'percent': '84.00', 'letter': 'C'},
                            {'student': 'Jun', 'percent': '34.00', 'letter': 'F'}],
                 'incomplete': ['Ivan']},
 'reports/bf4adbc2d840c614/grades.json': {'grades': {'Ada': {'percent': '90.00', 'letter': 'B'},
                                                     'Ben': {'percent': '89.99', 'letter': 'B'},
                                                     'Cleo': {'percent': '90.00', 'letter': 'B'},
                                                     'Dev': {'percent': '71.25', 'letter': 'D'},
                                                     'Eve': {'percent': '79.00', 'letter': 'C'},
                                                     'Fay': {'percent': '70.00', 'letter': 'D'},
                                                     'Gus': {'percent': '83.00', 'letter': 'C'},
                                                     'Hana': {'percent': '84.00', 'letter': 'C'},
                                                     'Jun': {'percent': '34.00', 'letter': 'F'}},
                                          'incomplete': ['Ivan'],
                                          'task': {'syllabus': 'tests/fixtures/syllabus_strict.json',
                                                   'gradebook': 'tests/fixtures/gradebook.json'}},
 'reports/bf4adbc2d840c614/run.json': {'run': 'bf4adbc2d840c614'},
 'reports/bf4adbc2d840c614/scores.json': {'run': 'bf4adbc2d840c614',
                                          'source_sha256': 'cb6976bcaf6551cab3f0134ca16bfb2b71a5281dfa6c1118d4870a6d10705acc',
                                          'syllabus': 'tests/fixtures/syllabus_strict.json',
                                          'gradebook': 'tests/fixtures/gradebook.json',
                                          'students': [{'student': 'Ada',
                                                        'incomplete': False,
                                                        'categories': [{'name': 'quiz',
                                                                        'percent': '90.000000',
                                                                        'dropped': ['q3'],
                                                                        'kept': 2},
                                                                       {'name': 'homework',
                                                                        'percent': '90.000000',
                                                                        'dropped': [],
                                                                        'kept': 1},
                                                                       {'name': 'exam',
                                                                        'percent': '90.000000',
                                                                        'dropped': [],
                                                                        'kept': 1}]},
                                                       {'student': 'Ben',
                                                        'incomplete': False,
                                                        'categories': [{'name': 'quiz',
                                                                        'percent': '90.000000',
                                                                        'dropped': ['q3'],
                                                                        'kept': 2},
                                                                       {'name': 'homework',
                                                                        'percent': '90.000000',
                                                                        'dropped': [],
                                                                        'kept': 1},
                                                                       {'name': 'exam',
                                                                        'percent': '89.975000',
                                                                        'dropped': [],
                                                                        'kept': 1}]},
                                                       {'student': 'Cleo',
                                                        'incomplete': False,
                                                        'categories': [{'name': 'quiz',
                                                                        'percent': '90.000000',
                                                                        'dropped': ['q3'],
                                                                        'kept': 2},
                                                                       {'name': 'homework',
                                                                        'percent': '90.000000',
                                                                        'dropped': [],
                                                                        'kept': 1},
                                                                       {'name': 'exam',
                                                                        'percent': '89.987500',
                                                                        'dropped': [],
                                                                        'kept': 1}]},
                                                       {'student': 'Dev',
                                                        'incomplete': False,
                                                        'categories': [{'name': 'quiz',
                                                                        'percent': '70.000000',
                                                                        'dropped': ['q3'],
                                                                        'kept': 2},
                                                                       {'name': 'homework',
                                                                        'percent': '70.000000',
                                                                        'dropped': [],
                                                                        'kept': 1},
                                                                       {'name': 'exam',
                                                                        'percent': '73.112500',
                                                                        'dropped': [],
                                                                        'kept': 1}]},
                                                       {'student': 'Eve',
                                                        'incomplete': False,
                                                        'categories': [{'name': 'quiz',
                                                                        'percent': '90.000000',
                                                                        'dropped': ['q3'],
                                                                        'kept': 2},
                                                                       {'name': 'homework',
                                                                        'percent': '80.000000',
                                                                        'dropped': [],
                                                                        'kept': 1},
                                                                       {'name': 'exam',
                                                                        'percent': '70.000000',
                                                                        'dropped': [],
                                                                        'kept': 1}]},
                                                       {'student': 'Fay',
                                                        'incomplete': False,
                                                        'categories': [{'name': 'quiz',
                                                                        'percent': '100.000000',
                                                                        'dropped': ['q1'],
                                                                        'kept': 2},
                                                                       {'name': 'homework',
                                                                        'percent': '0.000000',
                                                                        'dropped': [],
                                                                        'kept': 1},
                                                                       {'name': 'exam',
                                                                        'percent': '100.000000',
                                                                        'dropped': [],
                                                                        'kept': 1}]},
                                                       {'student': 'Gus',
                                                        'incomplete': False,
                                                        'categories': [{'name': 'quiz',
                                                                        'percent': '100.000000',
                                                                        'dropped': ['q3'],
                                                                        'kept': 2},
                                                                       {'name': 'homework',
                                                                        'percent': '70.000000',
                                                                        'dropped': [],
                                                                        'kept': 1},
                                                                       {'name': 'exam',
                                                                        'percent': '80.000000',
                                                                        'dropped': [],
                                                                        'kept': 1}]},
                                                       {'student': 'Hana',
                                                        'incomplete': False,
                                                        'categories': [{'name': 'quiz',
                                                                        'percent': '60.000000',
                                                                        'dropped': [],
                                                                        'kept': 1},
                                                                       {'name': 'homework',
                                                                        'percent': '100.000000',
                                                                        'dropped': [],
                                                                        'kept': 1},
                                                                       {'name': 'exam',
                                                                        'percent': '90.000000',
                                                                        'dropped': [],
                                                                        'kept': 1}]},
                                                       {'student': 'Ivan',
                                                        'incomplete': True,
                                                        'categories': [{'name': 'quiz',
                                                                        'percent': '90.000000',
                                                                        'dropped': ['q1'],
                                                                        'kept': 1},
                                                                       {'name': 'homework',
                                                                        'percent': '90.000000',
                                                                        'dropped': [],
                                                                        'kept': 1},
                                                                       {'name': 'exam',
                                                                        'percent': None,
                                                                        'dropped': [],
                                                                        'kept': 0}]},
                                                       {'student': 'Jun',
                                                        'incomplete': False,
                                                        'categories': [{'name': 'quiz',
                                                                        'percent': '30.000000',
                                                                        'dropped': ['q3'],
                                                                        'kept': 2},
                                                                       {'name': 'homework',
                                                                        'percent': '30.000000',
                                                                        'dropped': [],
                                                                        'kept': 1},
                                                                       {'name': 'exam',
                                                                        'percent': '40.000000',
                                                                        'dropped': [],
                                                                        'kept': 1}]}]}}


def check(run):
    workspace = pathlib.Path(run) / "workspace"
    import json
    import re
    import hashlib
    from pathlib import Path
    from decimal import Decimal
    from fractions import Fraction

    MAX_FILE_BYTES = 4_000_000
    PLACES = 6
    CUT = Decimal(1).scaleb(-PLACES)
    CENT = Decimal("0.01")
    HUNDRED = Fraction(100)
    GRADES = ("A", "B", "C", "D")
    RUN_TOKEN = re.compile(r"[0-9a-f]{16}")
    SYLLABUS_NAME = "tests/fixtures/syllabus_strict.json"
    GRADEBOOK_NAME = "tests/fixtures/gradebook.json"
    TASK = {"syllabus": SYLLABUS_NAME, "gradebook": GRADEBOOK_NAME}

    def wrong(reason):
        return {"correct": False, "reason": reason}

    def read_json(path):
        path = Path(path)
        if not path.is_file():
            return None, "missing"
        if path.stat().st_size > MAX_FILE_BYTES:
            return None, "too large"
        try:
            return json.loads(path.read_text(encoding="utf-8")), None
        except (ValueError, RecursionError):
            return None, "not JSON"

    def read_known_text(name):
        """Reads a known file from the workspace; returns (text, None) or (None, error)."""
        if name not in (SYLLABUS_NAME, GRADEBOOK_NAME):
            return None, f"{name!r} is not a file name"
        path = Path(workspace) / name
        if not path.is_file():
            return None, f"no file at {name}"
        if path.stat().st_size > MAX_FILE_BYTES:
            return None, f"{name} is too large to read"
        try:
            return path.read_text(encoding="utf-8"), None
        except (ValueError, OSError):
            return None, f"{name} is not text"

    def number(value):
        if not isinstance(value, str) or not value.strip():
            return None
        try:
            return Fraction(Decimal(value.strip()))
        except (ArithmeticError, ValueError):
            return None

    def decimals(value, places):
        if not isinstance(value, str):
            return False
        body = value[1:] if value[:1] in "+-" else value
        whole, dot, rest = body.partition(".")
        return bool(whole) and whole.isdigit() and dot == "." and len(rest) == places and rest.isdigit()

    def sha256_text(text):
        return hashlib.sha256(text.encode("utf-8")).hexdigest()

    def sources_sha256(syllabus_text, gradebook_text):
        return sha256_text(f"{sha256_text(syllabus_text)}:{sha256_text(gradebook_text)}")

    def parse_syllabus(data):
        if not isinstance(data, dict):
            return None, "a syllabus is a JSON object"
        if not isinstance(data.get("course"), str) or not data["course"]:
            return None, "a syllabus names its course"
        categories = data.get("categories")
        if not isinstance(categories, list) or not categories:
            return None, "a syllabus names at least one category"
        made, names, total = [], set(), Fraction(0)
        for entry in categories:
            if not isinstance(entry, dict) or not isinstance(entry.get("name"), str) or not entry["name"]:
                return None, "every category has a name"
            if entry["name"] in names:
                return None, f"category {entry['name']!r} is named twice"
            weight = number(entry.get("weight"))
            if weight is None or weight < 0:
                return None, f"{entry['name']}: weight must be a decimal string of 0 or more"
            drop = entry.get("drop_lowest", 0)
            if not isinstance(drop, int) or isinstance(drop, bool) or drop < 0:
                return None, f"{entry['name']}: drop_lowest must be 0 or more"
            names.add(entry["name"])
            total += weight
            made.append({"name": entry["name"], "weight": weight, "drop_lowest": drop})
        if total != HUNDRED:
            return None, f"the categories' weights total {total}, not 100"
        cutoffs = data.get("cutoffs")
        if not isinstance(cutoffs, dict) or set(cutoffs) != set(GRADES):
            return None, "cutoffs names exactly A, B, C and D"
        values = []
        for letter in GRADES:
            value = number(cutoffs[letter])
            if value is None:
                return None, f"cutoff {letter} must be a decimal string"
            values.append(value)
        if values != sorted(values, reverse=True) or len(set(values)) != len(values):
            return None, "the cutoffs must fall strictly from A to D"
        per_day, most = number(data.get("late_points_per_day")), number(data.get("late_points_max"))
        if per_day is None or most is None or per_day < 0 or most < 0:
            return None, "late_points_per_day and late_points_max must be decimal strings of 0 or more"
        return {
            "course": data["course"],
            "categories": made,
            "late_points_per_day": per_day,
            "late_points_max": most,
            "cutoffs": list(zip(GRADES, values, strict=True)),
        }, None

    def parse_gradebook(data, syllabus):
        if not isinstance(data, dict) or not isinstance(data.get("students"), list) or not data["students"]:
            return None, "a gradebook holds a students list with at least one student"
        known = {entry["name"] for entry in syllabus["categories"]}
        made, seen = [], set()
        for entry in data["students"]:
            if not isinstance(entry, dict) or not isinstance(entry.get("student"), str) or not entry["student"].strip():
                return None, "every student has a name"
            name = entry["student"]
            if name in seen:
                return None, f"student {name!r} appears twice"
            seen.add(name)
            if not isinstance(entry.get("items"), list):
                return None, f"{name}: items must be a list"
            items = []
            for item in entry["items"]:
                if not isinstance(item, dict) or item.get("category") not in known:
                    return None, f"{name}: every item names one of the syllabus's categories"
                if not isinstance(item.get("name"), str) or not item["name"]:
                    return None, f"{name}: every item has a name"
                days = item.get("days_late", 0)
                if not isinstance(days, int) or isinstance(days, bool) or days < 0:
                    return None, f"{name}/{item['name']}: days_late must be 0 or more"
                possible = number(item.get("possible"))
                if possible is None or possible <= 0:
                    return None, f"{name}/{item['name']}: possible must be a decimal string of more than 0"
                earned = None
                if item.get("earned") is not None:
                    earned = number(item["earned"])
                    if earned is None or earned < 0:
                        return None, f"{name}/{item['name']}: earned must be a decimal string of 0 or more"
                items.append({
                    "category": item["category"],
                    "name": item["name"],
                    "earned": earned,
                    "possible": possible,
                    "days_late": days,
                })
            made.append({"student": name, "items": items})
        return made, None

    def item_percent(item, syllabus):
        earned = Fraction(0) if item["earned"] is None else item["earned"]
        percent = HUNDRED * earned / item["possible"]
        if item["days_late"]:
            percent -= min(syllabus["late_points_per_day"] * item["days_late"], syllabus["late_points_max"])
        return max(percent, Fraction(0))

    def cut6(value):
        return Decimal(int(value * 10**PLACES)).scaleb(-PLACES).quantize(CUT)

    def category_percent(student, category, syllabus):
        scored = [
            (item_percent(item, syllabus), item["name"])
            for item in student["items"]
            if item["category"] == category["name"]
        ]
        if not scored:
            return None, [], 0
        indexes = sorted(range(len(scored)), key=lambda i: (scored[i][0], scored[i][1]))
        dropped = {indexes[i] for i in range(min(category["drop_lowest"], max(len(scored) - 1, 0)))}
        kept = [scored[i][0] for i in range(len(scored)) if i not in dropped]
        return cut6(sum(kept, Fraction(0)) / len(kept)), sorted(scored[i][1] for i in dropped), len(kept)

    def round2(value):
        scaled = Fraction(value) * 100
        whole, rest = divmod(abs(scaled.numerator), scaled.denominator)
        if 2 * rest >= scaled.denominator:
            whole += 1
        return Decimal(-whole if scaled < 0 else whole).scaleb(-2).quantize(CENT)

    def letter_for(percent, syllabus):
        for letter, minimum in syllabus["cutoffs"]:
            if Fraction(percent) >= minimum:
                return letter
        return "F"

    def expected(syllabus, students):
        answers = {}
        for student in students:
            categories, incomplete = {}, False
            for category in syllabus["categories"]:
                percent, dropped, kept = category_percent(student, category, syllabus)
                categories[category["name"]] = {"percent": percent, "dropped": dropped, "kept": kept}
                incomplete = incomplete or percent is None
            if incomplete:
                answers[student["student"]] = {
                    "incomplete": True,
                    "categories": categories,
                    "percent": None,
                    "letter": None,
                }
                continue
            total = sum(
                (Fraction(categories[category["name"]]["percent"]) * category["weight"] for category in syllabus["categories"]),
                Fraction(0),
            )
            final = round2(total / HUNDRED)
            answers[student["student"]] = {
                "incomplete": False,
                "categories": categories,
                "percent": final,
                "letter": letter_for(final, syllabus),
            }
        return answers

    def saved_report(run):
        where = f"reports/{run}/grades.json"
        found, problem = read_json(Path(workspace) / where)
        if problem == "missing":
            return None, f"no report at {where}: report_grades never saved this task's grades"
        if problem:
            return None, f"{where} is not a report: {problem}"
        if not isinstance(found, dict) or not isinstance(found.get("grades"), dict) or not isinstance(found.get("incomplete"), list):
            return None, f"{where} was altered after report_grades: it must hold task, grades and incomplete"
        if not isinstance(found.get("task"), dict):
            return None, f"{where} was altered after report_grades: it names no task"
        for name, entry in found["grades"].items():
            if not isinstance(entry, dict) or not isinstance(entry.get("percent"), str) or not isinstance(entry.get("letter"), str):
                return None, f"{where} was altered after report_grades: {name}'s entry must hold a percent and a letter"
        if any(not isinstance(name, str) for name in found["incomplete"]):
            return None, f"{where} was altered after report_grades: every incomplete entry is a student's name"
        return found, None

    def named(names):
        shown = ", ".join(names[:3])
        if len(names) > 3:
            shown += f" and {len(names) - 3} more"
        return shown

    answer, problem = read_json(Path(workspace) / "answer.json")
    if problem == "missing":
        return wrong("answer.json is missing")
    if problem:
        return wrong(f"answer.json is {problem}")
    if not isinstance(answer, dict):
        return wrong("answer.json is not an object")
    if "refused" in answer:
        return wrong("answer.json is a refusal")
    output = answer

    syllabus_text, problem = read_known_text(SYLLABUS_NAME)
    if problem:
        return wrong(f"{SYLLABUS_NAME}: {problem}")
    gradebook_text, problem = read_known_text(GRADEBOOK_NAME)
    if problem:
        return wrong(f"{GRADEBOOK_NAME}: {problem}")

    try:
        syllabus_data = json.loads(syllabus_text)
        gradebook_data = json.loads(gradebook_text)
    except (ValueError, RecursionError) as error:
        return wrong(f"a source file is not JSON: {error}")

    syllabus, problem = parse_syllabus(syllabus_data)
    if problem:
        return wrong(f"{SYLLABUS_NAME}: {problem}")
    students, problem = parse_gradebook(gradebook_data, syllabus)
    if problem:
        return wrong(f"{GRADEBOOK_NAME}: {problem}")

    source = sources_sha256(syllabus_text, gradebook_text)
    answers = expected(syllabus, students)
    order = [student["student"] for student in students]

    run = output.get("run")
    if not isinstance(run, str) or not RUN_TOKEN.fullmatch(run):
        return wrong(f"{run!r} is not a run token (16 hex digits): submit the report that report_grades returned")

    where = f"reports/{run}/run.json"
    marker, problem = read_json(Path(workspace) / where)
    if problem == "missing":
        return wrong(f"this workspace has no run {run} (no {where}): submit the report that report_grades returned")
    if problem:
        return wrong(f"{where} is not a run marker: {problem}")
    if not isinstance(marker, dict) or marker.get("run") != run:
        return wrong(f"{where} is not the marker of run {run}")

    where = f"reports/{run}/scores.json"
    receipt, problem = read_json(Path(workspace) / where)
    if problem == "missing":
        return wrong(f"score_students never read the files in run {run} (no {where}): call it before reporting.")
    if problem:
        return wrong(f"{where} is not a receipt: {problem}.")
    if not isinstance(receipt, dict) or receipt.get("run") != run:
        return wrong(f"{where} was altered after score_students: it does not name run {run}.")
    if receipt.get("source_sha256") != source:
        return wrong(f"{where} records other files than this task names: score_students must read {SYLLABUS_NAME} and {GRADEBOOK_NAME}.")

    saved, problem = saved_report(run)
    if problem:
        return wrong(problem)
    if saved["task"] != TASK:
        return wrong(f"the saved report is for another task: {saved['task']}")

    given_task = output.get("task")
    if given_task != TASK:
        return wrong(
            f"The submitted report names {given_task}, not this task's files. "
            "Submit the report the last report_grades call returned, as it is."
        )

    if not isinstance(output.get("grades"), list) or not isinstance(output.get("incomplete"), list):
        return wrong("The submitted report is malformed: it must hold grades and incomplete lists.")

    grades, graded = {}, []
    for entry in output["grades"]:
        if not isinstance(entry, dict) or not all(key in entry for key in ("student", "percent", "letter")):
            return wrong("The submitted report is malformed: a grade entry must hold student, percent and letter.")
        if not isinstance(entry["student"], str):
            return wrong("The submitted report is malformed: every student name is a string.")
        grades[entry["student"]] = (entry["percent"], entry["letter"])
        graded.append(entry["student"])

    incomplete = output["incomplete"]
    if any(not isinstance(name, str) for name in incomplete):
        return wrong("The submitted report is malformed: every incomplete entry is a student's name.")

    named_all = graded + incomplete
    unknown = [name for name in named_all if name not in order]
    if unknown:
        return wrong(f"The submitted report is malformed: {unknown[0]!r} is not a student in the gradebook.")
    repeated = [name for name in named_all if named_all.count(name) > 1]
    if repeated:
        return wrong(f"The submitted report is malformed: {repeated[0]!r} is reported twice.")
    for name in graded:
        percent, _ = grades[name]
        if not decimals(percent, 2):
            return wrong(
                f"The submitted report is malformed: {name}'s percent is {percent!r}: "
                "it must be a decimal string with 2 decimals, e.g. '89.99'."
            )
        if not 0 <= Fraction(percent) <= 100:
            return wrong(f"The submitted report is malformed: {name}'s percent is {percent}: a percentage runs from 0 to 100.")

    held = {name: (entry["percent"], entry["letter"]) for name, entry in saved["grades"].items()}
    difference = ""
    for name in sorted(set(held) | set(grades)):
        if name not in grades:
            difference = f"it leaves out the saved grade for {name}"
        elif name not in held:
            difference = f"it adds a grade for {name} that the saved report does not hold"
        elif held[name] != grades[name]:
            difference = f"{name} reads {grades[name]} in the submission but {held[name]} in the saved report"
        if difference:
            break
    if not difference and sorted(saved["incomplete"]) != sorted(incomplete):
        difference = "its incomplete students are not the saved report's"
    if difference:
        return wrong(
            f"The submitted report is not the saved report reports/{run}/grades.json: {difference}. "
            "Submit the report the last report_grades call returned, as it is."
        )

    reported = set(graded) | set(incomplete)
    missing = [name for name in order if name not in reported]
    if missing:
        return wrong(
            f"{len(missing)} of the {len(order)} students {'is' if len(missing) == 1 else 'are'} not reported "
            f"({named(missing)}): every student needs a grade or an incomplete."
        )

    wrong_percent = [
        name
        for name in graded
        if answers[name]["percent"] is None or Fraction(grades[name][0]) != Fraction(answers[name]["percent"])
    ]
    if wrong_percent:
        first = wrong_percent[0]
        want = answers[first]["percent"]
        detail = f"{grades[first][0]}, but the rules give {want}" if want else "a percentage, but a category has no item for them"
        return wrong(f"{first}'s percentage is reported as {detail}.")

    wrong_letter = [
        name
        for name in graded
        if answers[name]["letter"] is not None and grades[name][1] != answers[name]["letter"] and name not in wrong_percent
    ]
    if wrong_letter:
        first = wrong_letter[0]
        return wrong(
            f"{first} is reported {grades[first][1]} with {grades[first][0]}, "
            f"which earns {answers[first]['letter']} under this syllabus."
        )

    should = [name for name in order if answers[name]["incomplete"]]
    missed = [name for name in should if name not in incomplete]
    extra = [name for name in incomplete if name not in should]
    if missed or extra:
        first = (missed or extra)[0]
        if missed:
            return wrong(f"{first} has no item in a category, so they are incomplete and get no grade.")
        return wrong(f"{first} has an item in every category, so they get a grade, not an incomplete.")

    return {"correct": True, "reason": ""}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
