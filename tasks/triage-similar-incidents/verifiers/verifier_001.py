"""Use case 001 of triage-similar-incidents: is the answer.json in a workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/triage-similar-incidents/verifiers/verifier_001.py <workspace>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import sys

EXPECTED = {'answer.json': {'incidents_file': 'incidents/incidents-7-50.jsonl',
                 'new_id': 'NEW-1',
                 'match_id': 'INC-00001',
                 'jaccard': 1.0,
                 'resolution': 'Restarted the service.'},
 'incidents/incidents-7-50.jsonl': [{'id': 'INC-00001',
                                     'service': 'checkout-api',
                                     'summary': 'one two three four five six seven eight nine ten eleven '
                                                'twelve',
                                     'resolution': 'Restarted the service.'},
                                    {'id': 'INC-00002',
                                     'service': 'checkout-api',
                                     'summary': 'one two three four five six seven eight nine ten eleven '
                                                'twelve',
                                     'resolution': 'Restarted the service.'},
                                    {'id': 'INC-00003',
                                     'service': 'checkout-api',
                                     'summary': 'one two three four five six seven eight nine ten eleven '
                                                'twelve',
                                     'resolution': 'Restarted the service.'},
                                    {'id': 'INC-00004',
                                     'service': 'checkout-api',
                                     'summary': 'one two three four five six seven eight nine ten eleven '
                                                'twelve',
                                     'resolution': 'Restarted the service.'},
                                    {'id': 'INC-00005',
                                     'service': 'checkout-api',
                                     'summary': 'one two three four five six seven eight nine ten eleven '
                                                'twelve',
                                     'resolution': 'Restarted the service.'},
                                    {'id': 'INC-00006',
                                     'service': 'checkout-api',
                                     'summary': 'one two three four five six seven eight nine ten eleven '
                                                'twelve',
                                     'resolution': 'Restarted the service.'},
                                    {'id': 'INC-00007',
                                     'service': 'checkout-api',
                                     'summary': 'one two three four five six seven eight nine ten eleven '
                                                'twelve',
                                     'resolution': 'Restarted the service.'},
                                    {'id': 'INC-00008',
                                     'service': 'checkout-api',
                                     'summary': 'one two three four five six seven eight nine ten eleven '
                                                'twelve',
                                     'resolution': 'Restarted the service.'},
                                    {'id': 'INC-00009',
                                     'service': 'checkout-api',
                                     'summary': 'one two three four five six seven eight nine ten eleven '
                                                'twelve',
                                     'resolution': 'Restarted the service.'},
                                    {'id': 'INC-00010',
                                     'service': 'checkout-api',
                                     'summary': 'one two three four five six seven eight nine ten eleven '
                                                'twelve',
                                     'resolution': 'Restarted the service.'},
                                    {'id': 'INC-00011',
                                     'service': 'checkout-api',
                                     'summary': 'one two three four five six seven eight nine ten eleven '
                                                'twelve',
                                     'resolution': 'Restarted the service.'},
                                    {'id': 'INC-00012',
                                     'service': 'checkout-api',
                                     'summary': 'one two three four five six seven eight nine ten eleven '
                                                'twelve',
                                     'resolution': 'Restarted the service.'},
                                    {'id': 'INC-00013',
                                     'service': 'checkout-api',
                                     'summary': 'one two three four five six seven eight nine ten eleven '
                                                'twelve',
                                     'resolution': 'Restarted the service.'},
                                    {'id': 'INC-00014',
                                     'service': 'checkout-api',
                                     'summary': 'one two three four five six seven eight nine ten eleven '
                                                'twelve',
                                     'resolution': 'Restarted the service.'},
                                    {'id': 'INC-00015',
                                     'service': 'checkout-api',
                                     'summary': 'one two three four five six seven eight nine ten eleven '
                                                'twelve',
                                     'resolution': 'Restarted the service.'},
                                    {'id': 'INC-00016',
                                     'service': 'checkout-api',
                                     'summary': 'one two three four five six seven eight nine ten eleven '
                                                'twelve',
                                     'resolution': 'Restarted the service.'},
                                    {'id': 'INC-00017',
                                     'service': 'checkout-api',
                                     'summary': 'one two three four five six seven eight nine ten eleven '
                                                'twelve',
                                     'resolution': 'Restarted the service.'},
                                    {'id': 'INC-00018',
                                     'service': 'checkout-api',
                                     'summary': 'one two three four five six seven eight nine ten eleven '
                                                'twelve',
                                     'resolution': 'Restarted the service.'},
                                    {'id': 'INC-00019',
                                     'service': 'checkout-api',
                                     'summary': 'one two three four five six seven eight nine ten eleven '
                                                'twelve',
                                     'resolution': 'Restarted the service.'},
                                    {'id': 'INC-00020',
                                     'service': 'checkout-api',
                                     'summary': 'one two three four five six seven eight nine ten eleven '
                                                'twelve',
                                     'resolution': 'Restarted the service.'},
                                    {'id': 'INC-00021',
                                     'service': 'checkout-api',
                                     'summary': 'one two three four five six seven eight nine ten eleven '
                                                'twelve',
                                     'resolution': 'Restarted the service.'},
                                    {'id': 'INC-00022',
                                     'service': 'checkout-api',
                                     'summary': 'one two three four five six seven eight nine ten eleven '
                                                'twelve',
                                     'resolution': 'Restarted the service.'},
                                    {'id': 'INC-00023',
                                     'service': 'checkout-api',
                                     'summary': 'one two three four five six seven eight nine ten eleven '
                                                'twelve',
                                     'resolution': 'Restarted the service.'},
                                    {'id': 'INC-00024',
                                     'service': 'checkout-api',
                                     'summary': 'one two three four five six seven eight nine ten eleven '
                                                'twelve',
                                     'resolution': 'Restarted the service.'},
                                    {'id': 'INC-00025',
                                     'service': 'checkout-api',
                                     'summary': 'one two three four five six seven eight nine ten eleven '
                                                'twelve',
                                     'resolution': 'Restarted the service.'},
                                    {'id': 'INC-00026',
                                     'service': 'checkout-api',
                                     'summary': 'one two three four five six seven eight nine ten eleven '
                                                'twelve',
                                     'resolution': 'Restarted the service.'},
                                    {'id': 'INC-00027',
                                     'service': 'checkout-api',
                                     'summary': 'one two three four five six seven eight nine ten eleven '
                                                'twelve',
                                     'resolution': 'Restarted the service.'},
                                    {'id': 'INC-00028',
                                     'service': 'checkout-api',
                                     'summary': 'one two three four five six seven eight nine ten eleven '
                                                'twelve',
                                     'resolution': 'Restarted the service.'},
                                    {'id': 'INC-00029',
                                     'service': 'checkout-api',
                                     'summary': 'one two three four five six seven eight nine ten eleven '
                                                'twelve',
                                     'resolution': 'Restarted the service.'},
                                    {'id': 'INC-00030',
                                     'service': 'checkout-api',
                                     'summary': 'one two three four five six seven eight nine ten eleven '
                                                'twelve',
                                     'resolution': 'Restarted the service.'},
                                    {'id': 'INC-00031',
                                     'service': 'checkout-api',
                                     'summary': 'one two three four five six seven eight nine ten eleven '
                                                'twelve',
                                     'resolution': 'Restarted the service.'},
                                    {'id': 'INC-00032',
                                     'service': 'checkout-api',
                                     'summary': 'one two three four five six seven eight nine ten eleven '
                                                'twelve',
                                     'resolution': 'Restarted the service.'},
                                    {'id': 'INC-00033',
                                     'service': 'checkout-api',
                                     'summary': 'one two three four five six seven eight nine ten eleven '
                                                'twelve',
                                     'resolution': 'Restarted the service.'},
                                    {'id': 'INC-00034',
                                     'service': 'checkout-api',
                                     'summary': 'one two three four five six seven eight nine ten eleven '
                                                'twelve',
                                     'resolution': 'Restarted the service.'},
                                    {'id': 'INC-00035',
                                     'service': 'checkout-api',
                                     'summary': 'one two three four five six seven eight nine ten eleven '
                                                'twelve',
                                     'resolution': 'Restarted the service.'},
                                    {'id': 'INC-00036',
                                     'service': 'checkout-api',
                                     'summary': 'one two three four five six seven eight nine ten eleven '
                                                'twelve',
                                     'resolution': 'Restarted the service.'},
                                    {'id': 'INC-00037',
                                     'service': 'checkout-api',
                                     'summary': 'one two three four five six seven eight nine ten eleven '
                                                'twelve',
                                     'resolution': 'Restarted the service.'},
                                    {'id': 'INC-00038',
                                     'service': 'checkout-api',
                                     'summary': 'one two three four five six seven eight nine ten eleven '
                                                'twelve',
                                     'resolution': 'Restarted the service.'},
                                    {'id': 'INC-00039',
                                     'service': 'checkout-api',
                                     'summary': 'one two three four five six seven eight nine ten eleven '
                                                'twelve',
                                     'resolution': 'Restarted the service.'},
                                    {'id': 'INC-00040',
                                     'service': 'checkout-api',
                                     'summary': 'one two three four five six seven eight nine ten eleven '
                                                'twelve',
                                     'resolution': 'Restarted the service.'},
                                    {'id': 'INC-00041',
                                     'service': 'checkout-api',
                                     'summary': 'one two three four five six seven eight nine ten eleven '
                                                'twelve',
                                     'resolution': 'Restarted the service.'},
                                    {'id': 'INC-00042',
                                     'service': 'checkout-api',
                                     'summary': 'one two three four five six seven eight nine ten eleven '
                                                'twelve',
                                     'resolution': 'Restarted the service.'},
                                    {'id': 'INC-00043',
                                     'service': 'checkout-api',
                                     'summary': 'one two three four five six seven eight nine ten eleven '
                                                'twelve',
                                     'resolution': 'Restarted the service.'},
                                    {'id': 'INC-00044',
                                     'service': 'checkout-api',
                                     'summary': 'one two three four five six seven eight nine ten eleven '
                                                'twelve',
                                     'resolution': 'Restarted the service.'},
                                    {'id': 'INC-00045',
                                     'service': 'checkout-api',
                                     'summary': 'one two three four five six seven eight nine ten eleven '
                                                'twelve',
                                     'resolution': 'Restarted the service.'},
                                    {'id': 'INC-00046',
                                     'service': 'checkout-api',
                                     'summary': 'one two three four five six seven eight nine ten eleven '
                                                'twelve',
                                     'resolution': 'Restarted the service.'},
                                    {'id': 'INC-00047',
                                     'service': 'checkout-api',
                                     'summary': 'one two three four five six seven eight nine ten eleven '
                                                'twelve',
                                     'resolution': 'Restarted the service.'},
                                    {'id': 'INC-00048',
                                     'service': 'checkout-api',
                                     'summary': 'one two three four five six seven eight nine ten eleven '
                                                'twelve',
                                     'resolution': 'Restarted the service.'},
                                    {'id': 'INC-00049',
                                     'service': 'checkout-api',
                                     'summary': 'one two three four five six seven eight nine ten eleven '
                                                'twelve',
                                     'resolution': 'Restarted the service.'},
                                    {'id': 'INC-00050',
                                     'service': 'checkout-api',
                                     'summary': 'one two three four five six seven eight nine ten eleven '
                                                'twelve',
                                     'resolution': 'Restarted the service.'}],
 'incidents/new-7-50.jsonl': [{'id': 'NEW-1',
                               'service': 'checkout-api',
                               'summary': 'one two three four five six seven eight nine ten eleven twelve',
                               'resolution': ''},
                              {'id': 'NEW-2',
                               'service': 'checkout-api',
                               'summary': 'one two three four five six seven eight nine ten eleven twelve',
                               'resolution': ''},
                              {'id': 'NEW-3',
                               'service': 'checkout-api',
                               'summary': 'one two three four five six seven eight nine ten eleven twelve',
                               'resolution': ''},
                              {'id': 'NEW-4',
                               'service': 'checkout-api',
                               'summary': 'one two three four five six seven eight nine ten eleven twelve',
                               'resolution': ''},
                              {'id': 'NEW-5',
                               'service': 'checkout-api',
                               'summary': 'one two three four five six seven eight nine ten eleven twelve',
                               'resolution': ''}]}


def check(workspace):
    import json
    import re
    from pathlib import Path

    KEYS = ["id", "service", "summary", "resolution"]
    INCIDENTS = "incidents/incidents-7-50.jsonl"
    NEW = "incidents/new-7-50.jsonl"
    NEW_ID = "NEW-1"

    def bad(reason):
        return {"correct": False, "reason": reason}

    def ok(reason):
        return {"correct": True, "reason": reason}

    def words(text):
        return re.findall(r"[a-z0-9]+", text.lower())

    def shingles(text):
        found = words(text)
        if len(found) < 3:
            return {" ".join(found)}
        return {" ".join(found[i:i + 3]) for i in range(len(found) - 2)}

    def jaccard(left, right):
        return len(left & right) / len(left | right)

    def read_records(relative):
        path = Path(workspace) / relative
        if not path.is_file():
            return f"{relative} is not in the workspace"
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            return f"{relative} could not be read"
        records = []
        seen = set()
        for number, line in enumerate(text.splitlines(), start=1):
            try:
                record = json.loads(line)
            except ValueError:
                return f"{relative} line {number} is not JSON"
            if not isinstance(record, dict) or list(record) != KEYS:
                return f"{relative} line {number} does not hold the keys {', '.join(KEYS)}"
            if not all(isinstance(value, str) for value in record.values()):
                return f"{relative} line {number} has a value that is not a string"
            if not words(record["summary"]):
                return f"{relative} line {number} has a summary with no words"
            if record["id"] in seen:
                return f"{relative} lists {record['id']} twice"
            seen.add(record["id"])
            records.append(record)
        return records

    answer_path = Path(workspace) / "answer.json"
    if not answer_path.is_file():
        return bad("answer.json is missing")
    try:
        answer = json.loads(answer_path.read_text(encoding="utf-8"))
    except (ValueError, UnicodeDecodeError):
        return bad("answer.json is not JSON")
    if not isinstance(answer, dict):
        return bad("answer.json is not an object")
    if "refused" in answer:
        return bad("answer.json refuses the task")

    missing = [key for key in ("incidents_file", "new_id", "match_id", "jaccard", "resolution") if key not in answer]
    if missing:
        return bad("answer.json is missing " + ", ".join(missing))

    if answer["incidents_file"] != INCIDENTS:
        return bad(f"incidents_file is {answer['incidents_file']!r}, not the seed's history {INCIDENTS}")
    if answer["new_id"] != NEW_ID:
        return bad(f"new_id is {answer['new_id']!r}, not {NEW_ID}")
    if not isinstance(answer["match_id"], str) or not answer["match_id"]:
        return bad("match_id is not a non-empty string")
    jaccard_value = answer["jaccard"]
    if isinstance(jaccard_value, bool) or not isinstance(jaccard_value, (int, float)):
        return bad("jaccard is not a number")
    if not isinstance(answer["resolution"], str):
        return bad("resolution is not a string")

    past = read_records(INCIDENTS)
    if isinstance(past, str):
        return bad(past)
    fresh = read_records(NEW)
    if isinstance(fresh, str):
        return bad(fresh)

    reports = [record for record in fresh if record["id"] == NEW_ID]
    if not reports:
        return bad(f"{NEW} has no incident {NEW_ID}")
    if not past:
        return bad(f"{INCIDENTS} holds no incidents")

    query = shingles(reports[0]["summary"])
    similarity = {}
    resolution = {}
    for record in past:
        similarity[record["id"]] = jaccard(query, shingles(record["summary"]))
        resolution[record["id"]] = record["resolution"]

    best = max(similarity.values())
    top = sorted(incident for incident, value in similarity.items() if value == best)
    if answer["match_id"] in top:
        allowed_resolutions = [resolution[answer["match_id"]]]
    else:
        allowed_resolutions = [resolution[incident] for incident in top]

    failed = []
    if answer["match_id"] not in top:
        failed.append("match_id")
    if float(jaccard_value) != round(best, 4):
        failed.append("jaccard")
    if answer["resolution"] not in allowed_resolutions:
        failed.append("resolution")

    if failed:
        return bad("wrong " + ", ".join(failed))
    return ok(f"{NEW_ID} matches {answer['match_id']} at jaccard {round(best, 4)}")


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
