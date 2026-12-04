"""Use case 001 of vc-report-generator: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/vc-report-generator/verifiers/verifier_001.py <run folder>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import sys
import pathlib

EXPECTED = {'answer.json': {'company': 'gitlab',
                 'name': 'GitLab',
                 'competitors': ['Algolia', 'Bird', 'PagerDuty'],
                 'years_since_batch': 2,
                 'risk_score': 0.56,
                 'recommendation': 'PASS',
                 'path': 'memos/gitlab.md'},
 'memos/gitlab.md': '# Investment memo: GitLab\n'
                    '\n'
                    '## Overview\n'
                    '\n'
                    'GitLab (Winter 2015) is based in San Francisco, CA, USA. A complete DevOps platform '
                    'delivered as a single application.\n'
                    '\n'
                    '## Competition\n'
                    '\n'
                    'It competes with Algolia, Bird and PagerDuty.\n'
                    '\n'
                    '## Risk\n'
                    '\n'
                    'Risk score: 0.56\n'
                    'Recommendation: PASS\n'}


def check(run):
    workspace = pathlib.Path(run) / "workspace"
    import json
    import re
    from pathlib import Path

    def fail(reason):
        return {"correct": False, "reason": reason}

    def sections(text):
        heading = re.compile(r"^## (.+)$", re.MULTILINE)
        marks = list(heading.finditer(text))
        bodies = {}
        order = []
        for i, mark in enumerate(marks):
            end = marks[i + 1].start() if i + 1 < len(marks) else len(text)
            order.append(mark.group(1).strip())
            bodies[mark.group(1).strip()] = text[mark.end():end].strip()
        return bodies, order

    def mentions(text, name):
        return re.search(r"(?<!\w)" + re.escape(name) + r"(?!\w)", text) is not None

    base = Path(workspace)

    try:
        raw = (base / "answer.json").read_text(encoding="utf-8")
    except FileNotFoundError:
        return fail("answer.json is missing")
    except OSError:
        return fail("answer.json cannot be read")

    try:
        answer = json.loads(raw)
    except json.JSONDecodeError:
        return fail("answer.json is not valid JSON")
    except UnicodeDecodeError:
        return fail("answer.json is not valid UTF-8")

    if not isinstance(answer, dict):
        return fail("answer.json must be a JSON object")
    if "refused" in answer:
        return fail("the agent refused the task")

    want = EXPECTED["answer.json"]
    want_path = want["path"]
    want_company = want["company"]
    want_name = want["name"]
    want_competitors = list(want["competitors"])
    want_years = want["years_since_batch"]
    want_risk = want["risk_score"]
    want_recommendation = want["recommendation"]

    batch = "Winter 2015"
    location = "San Francisco, CA, USA"

    if (answer.get("company"), answer.get("name")) != (want_company, want_name):
        return fail("company and name must be gitlab and GitLab")

    competitors = answer.get("competitors")
    if not isinstance(competitors, list) or competitors != want_competitors:
        return fail("competitors must be exactly ['Algolia', 'Bird', 'PagerDuty']")

    if answer.get("years_since_batch") != want_years:
        return fail("years_since_batch must be 2")

    try:
        risk_ok = abs(answer["risk_score"] - want_risk) < 0.0001
    except (KeyError, TypeError):
        risk_ok = False
    if not risk_ok:
        return fail("risk_score must follow the formula")

    if answer.get("recommendation") != want_recommendation:
        return fail("recommendation must be PASS")

    if answer.get("path") != want_path:
        return fail(f"path must be {want_path}")

    memo_file = base / want_path
    if not memo_file.is_file():
        return fail(f"no {want_path} in the workspace")

    try:
        memo_text = memo_file.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return fail("memo file is not valid UTF-8")

    bodies, order = sections(memo_text)

    if order != ["Overview", "Competition", "Risk"]:
        return fail("memo must have exactly the sections Overview, Competition and Risk, in order")

    overview = bodies.get("Overview", "")
    missing_overview = [
        fact for fact in (want_name, batch, location)
        if not mentions(overview, fact)
    ]
    if missing_overview:
        return fail("Overview does not name " + ", ".join(missing_overview))

    competition = bodies.get("Competition", "")
    other_directory_names = ['Airbnb', 'Algolia', 'Amplitude', 'Bellabeat', 'Benchling', 'BillionToOne', 'Bird', 'Brex', 'Casetext', 'Checkr', 'Clipboard', 'Codecademy', 'Coinbase', 'Cruise', 'Deel', 'DoorDash', 'Dropbox', 'Embark Trucks', 'EquipmentShare', 'Ginkgo Bioworks', 'Groww', 'Heap', 'Instacart', 'Lever', 'Lucira Health', 'Matterport', 'Meesho', 'Momentus', 'Oklo', 'PagerDuty', 'Pardes Biosciences', 'PlanGrid', 'Rigetti Computing', 'Segment', 'Sendwave', 'The Athletic', 'Truebill', 'Twitch', 'Weave']

    named = [name for name in other_directory_names if mentions(competition, name)]
    unnamed = [name for name in want_competitors if name not in named]
    if unnamed:
        return fail("Competition does not name " + ", ".join(unnamed))

    wrongly_named = [name for name in named if name not in want_competitors]
    if wrongly_named:
        return fail("Competition names non-competitors " + ", ".join(wrongly_named))

    risk = bodies.get("Risk", "")
    score_text = f"Risk score: {want_risk:.2f}"
    recommendation_text = f"Recommendation: {want_recommendation}"
    missing_risk = [text for text in (score_text, recommendation_text) if text not in risk]
    if missing_risk:
        return fail("Risk does not state " + ", ".join(missing_risk))

    return {"correct": True, "reason": "all checks hold"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
