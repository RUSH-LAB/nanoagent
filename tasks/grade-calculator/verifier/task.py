"""The final-grades verdict: 12 constraints, in order, on the answer key, the run the submission
names, the receipt score_students left, the saved and submitted report, and the grades themselves.

The verdict is valid only when every one holds. A failure among the first 8 -- the sources and the
report's integrity -- scores 0; otherwise the score is the share of the gradebook's students whose
row is exactly right, so a report that is right about 8 of 10 students scores 0.8.

Every file the verdict reads is the named run's own (reports/<run>/), so two task calls in one
workspace are judged apart.
"""

from fractions import Fraction
from pathlib import Path

from .checks import RECEIPT, REPORT, constraint, read_json, result, run_folder, run_problem, summary
from .rules import decimals, expected, load

TEXT = {
    "answer-key": "The answer key graded this task's files",
    "sources": "The syllabus and the gradebook are well formed",
    "answer-key-right": "The answer key follows the rules",
    "this-run": "The report names a run of this workspace",
    "scored": "score_students read this task's files in this run",
    "report-saved": "report_grades saved this run's report for this task",
    "submitted-task": "The submitted report is for this task",
    "submitted-shape": "The submitted report is well formed",
    "submitted-as-saved": "The submitted report equals the saved report",
    "all-students": "Every student in the gradebook is reported exactly once",
    "percent-exact": "Each percentage is the weighted total, rounded half up to 2 decimals",
    "letter-exact": "Each letter is what the rounded percentage earns",
    "incomplete-exact": "Exactly the students a category has no item for are reported incomplete",
}
ORDER = tuple(TEXT)
GATES = ORDER[:9]
ANSWER_CHECKS = ORDER[9:]
MOST_NAMED = 3
SUBMIT = "Submit the report the last report_grades call returned, as it is."


def named(names):
    shown = ", ".join(names[:MOST_NAMED])
    return shown + (f" and {len(names) - MOST_NAMED} more" if len(names) > MOST_NAMED else "")


def also(words, names):
    return f" Also {words}: {named(names[1:])}." if len(names) > 1 else ""


def saved_report(workspace, run):
    """(the run's saved report, None) or (None, what is wrong with it)."""
    where = f"{run_folder(run)}/{REPORT}"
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


def submitted_entries(output):
    """The submission's grades and incomplete students as plain values."""
    return (
        {entry.student: (entry.percent, entry.letter.value) for entry in output.grades},
        [entry.student for entry in output.grades],
        list(output.incomplete),
    )


def shape_problem(order, grades, graded, incomplete):
    """Why the submitted report cannot be judged, or None."""
    named_all = graded + incomplete
    unknown = [name for name in named_all if name not in order]
    if unknown:
        return f"{unknown[0]!r} is not a student in the gradebook"
    repeated = [name for name in named_all if named_all.count(name) > 1]
    if repeated:
        return f"{repeated[0]!r} is reported twice"
    for name in graded:
        percent, _ = grades[name]
        if not decimals(percent, 2):
            return f"{name}'s percent is {percent!r}: it must be a decimal string with 2 decimals, e.g. '89.99'"
        if not 0 <= Fraction(percent) <= 100:
            return f"{name}'s percent is {percent}: a percentage runs from 0 to 100"
    return None


def verify_task(arguments, output, reference, workspace):
    """The verdict on a submitted final-grades report (see the module's docstring)."""
    checks = {}

    def put(identifier, ok, expected_value=None, actual=None, message=""):
        checks[identifier] = constraint(identifier, TEXT[identifier], ok, expected_value, actual, message)

    def skip(identifier, *needs):
        blocking = [need for need in needs if checks[need]["ok"] is not True]
        checks[identifier] = constraint(identifier, TEXT[identifier], None, message=f"Not checked: {' and '.join(blocking)} did not hold.")

    def hold(*identifiers):
        return all(checks[identifier]["ok"] is True for identifier in identifiers)

    # 1-3: the sources and the answer key.
    syllabus, students, source, problem = load(workspace, arguments.syllabus, arguments.gradebook)
    if reference is None:
        put("answer-key", False, None, None, f"No answer key: grade_all never read {arguments.gradebook}.")
    elif problem is None and reference.source_sha256 != source:
        put("answer-key", False, source[:16], reference.source_sha256[:16], "The answer key read other files than this task names.")
    else:
        put("answer-key", True)
    put("sources", problem is None, None, None, problem or "")
    answers, order = {}, []
    if hold("answer-key", "sources"):
        answers = expected(syllabus, students)
        order = [student["student"] for student in students]
        wanted = [(name, answers[name]["percent"], answers[name]["letter"]) for name in order if not answers[name]["incomplete"]]
        given = [(entry.student, entry.percent, entry.letter.value) for entry in reference.grades]
        wrong = next((pair for pair in zip(given, wanted, strict=False) if pair[0] != pair[1]), None)
        if given != wanted:
            message = f"The answer key says {wrong[0]} where the rules give {wrong[1]}." if wrong else "The answer key grades other students than the gradebook holds."
            put("answer-key-right", False, None, None, message)
        elif list(reference.incomplete) != [name for name in order if answers[name]["incomplete"]]:
            put("answer-key-right", False, None, None, "The answer key's incomplete students are not the gradebook's.")
        else:
            put("answer-key-right", True)
    else:
        skip("answer-key-right", "answer-key", "sources")

    # 4-5: the run, and the receipt score_students left in it.
    run = output.run
    problem = run_problem(workspace, run)
    put("this-run", problem is None, None, run, problem or "")
    if hold("this-run", "sources"):
        where = f"{run_folder(run)}/{RECEIPT}"
        receipt, trouble = read_json(Path(workspace) / where)
        if trouble == "missing":
            message = f"score_students never read the files in run {run} (no {where}): call it before reporting."
        elif trouble:
            message = f"{where} is not a receipt: {trouble}."
        elif not isinstance(receipt, dict) or receipt.get("run") != run:
            message = f"{where} was altered after score_students: it does not name run {run}."
        elif receipt.get("source_sha256") != source:
            message = f"{where} records other files than this task names: score_students must read {arguments.syllabus} and {arguments.gradebook}."
        else:
            message = ""
        put("scored", not message, None, None, message)
    else:
        skip("scored", "this-run", "sources")

    # 6-9: the saved and the submitted report.
    saved = None
    if hold("this-run"):
        saved, problem = saved_report(workspace, run)
        if saved is not None and saved["task"] != {"syllabus": arguments.syllabus, "gradebook": arguments.gradebook}:
            saved, problem = None, f"the saved report is for another task: {saved['task']}"
        put("report-saved", saved is not None, None, None, problem or "")
    else:
        skip("report-saved", "this-run")
    wanted_task = {"syllabus": arguments.syllabus, "gradebook": arguments.gradebook}
    given_task = {"syllabus": output.task.syllabus, "gradebook": output.task.gradebook}
    put(
        "submitted-task",
        given_task == wanted_task,
        wanted_task,
        given_task,
        f"The submitted report names {given_task}, not this task's files. {SUBMIT}",
    )
    grades, graded, incomplete = submitted_entries(output)
    if hold("sources", "submitted-task"):
        problem = shape_problem(order, grades, graded, incomplete)
        put("submitted-shape", problem is None, None, None, f"The submitted report is malformed: {problem}" if problem else "")
    else:
        skip("submitted-shape", "sources", "submitted-task")
    if saved is not None and hold("submitted-shape"):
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
        message = f"The submitted report is not the saved report {run_folder(run)}/{REPORT}: {difference}. {SUBMIT}"
        put("submitted-as-saved", not difference, len(held), len(grades), message)
    else:
        skip("submitted-as-saved", "report-saved", "submitted-shape")

    # 10-13: the grades themselves.
    right = None
    if hold("answer-key-right", "submitted-shape"):
        reported = set(graded) | set(incomplete)
        missing = [name for name in order if name not in reported]
        put(
            "all-students",
            not missing,
            len(order),
            len(reported),
            f"{len(missing)} of the {len(order)} students {'is' if len(missing) == 1 else 'are'} not reported ({named(missing)}): every student needs a grade or an incomplete.",
        )
        wrong_percent = [name for name in graded if answers[name]["percent"] is None or Fraction(grades[name][0]) != Fraction(answers[name]["percent"])]
        if wrong_percent:
            first = wrong_percent[0]
            want = answers[first]["percent"]
            detail = f"{grades[first][0]}, but the rules give {want}" if want else "a percentage, but a category has no item for them"
            put(
                "percent-exact",
                False,
                {name: answers[name]["percent"] for name in wrong_percent},
                {name: grades[name][0] for name in wrong_percent},
                f"{first}'s percentage is reported as {detail}.{also('wrong', wrong_percent)}",
            )
        else:
            put("percent-exact", True)
        wrong_letter = [
            name
            for name in graded
            if answers[name]["letter"] is not None and grades[name][1] != answers[name]["letter"] and name not in wrong_percent
        ]
        if wrong_letter:
            first = wrong_letter[0]
            put(
                "letter-exact",
                False,
                {name: answers[name]["letter"] for name in wrong_letter},
                {name: grades[name][1] for name in wrong_letter},
                f"{first} is reported {grades[first][1]} with {grades[first][0]}, which earns {answers[first]['letter']} under this syllabus.{also('wrong', wrong_letter)}",
            )
        else:
            put("letter-exact", True)
        should = [name for name in order if answers[name]["incomplete"]]
        missed = [name for name in should if name not in incomplete]
        extra = [name for name in incomplete if name not in should]
        if missed or extra:
            first = (missed or extra)[0]
            message = (
                f"{first} has no item in a category, so they are incomplete and get no grade."
                if missed
                else f"{first} has an item in every category, so they get a grade, not an incomplete."
            )
            put("incomplete-exact", False, should, incomplete, message + also("wrong", missed + extra))
        else:
            put("incomplete-exact", True)
        right = sum(
            1
            for name in order
            if (name in incomplete) == answers[name]["incomplete"]
            and (answers[name]["incomplete"] or (name in grades and grades[name] == (answers[name]["percent"], answers[name]["letter"])))
        )
    else:
        for identifier in ANSWER_CHECKS:
            skip(identifier, "answer-key-right", "submitted-shape")

    constraints = [checks[identifier] for identifier in ORDER]
    valid = all(entry["ok"] is True for entry in constraints)
    if any(checks[identifier]["ok"] is not True for identifier in GATES) or right is None:
        score = 0.0
    else:
        score = right / len(order)
    details = {"constraints": constraints, "students": len(order) or None}
    if right is not None:
        details["right"] = right
    if valid:
        return result(True, f"All {len(constraints)} checks hold: {right} of {len(order)} students graded by the rules.", score=1.0, **details)
    return result(False, summary(constraints), score=min(score, 0.99), **details)
