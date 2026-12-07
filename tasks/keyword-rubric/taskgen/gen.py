"""Writes keyword-rubric's use cases and verifiers, and checks that no case is degenerate.

python3 gen.py <task folder>
"""

import csv
import json
import re
import sys
import unicodedata
from pathlib import Path

task = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(task / "verifiers"))
import scoring  # noqa: E402
from grades import FILES, lines  # noqa: E402

# Each case: (answers as (student, text), the rubric source code for the verifier, prompt, files)
ONE = [
    ("Jordan", "Each call gets pushed on the stack until we hit the base case."),
    ("Priya", "Recursion uses a stack. Calls push frames."),
    ("Sam", "The function calls itself until the base case returns."),
    ("Lee", "It stacks up calls and pushes them."),
]
THREE = [
    ("s1", "A stack is LIFO: last  in,\nfirst out. The Call Stack keeps local variables."),
    ("s2", "The call-stack stores each frame's return address, and too deep gives you a stack-overflow."),
    ("s3", "call_stack holds local_variables. Deep recursion causes StackOverflow."),
    ("s4", "Last in first out. Frames on the call stack hold the return address and local variables, and too much"
           " recursion gives a stack overflow."),
    ("s5", "Whatever went in last comes first out. The call stack has the return address of each call."),
]
FIVE = [
    ("Jonas", "Gehen Sie geradeaus bis zur Ampel, dann links abbiegen. Das Café ist in der Bahnhofstraße."),
    ("Mia", "Geradeaus, dann LINKS ABBIEGEN in die Strasse am Cafe."),
    ("Ben", "Biegen Sie links ab und gehen Sie die Straße entlang, das Café ist rechts."),
    ("Lara", "Gehen Sie\ngeradeaus, die Straße hoch. Links  abbiegen beim Café."),
]
CASES = {
    "001": (ONE, 'rubric(["stack"], ["push", "pushed"], ["base case"])',
            "Can you score these four recursion answers with my keyword rubric? It has three groups, equal weight:"
            " \"stack\", then \"push\" or \"pushed\", then \"base case\".\n\n"
            + "\n".join(f"{s}: {t}" for s, t in ONE), {}),
    "002": (None, 'rubric(["hash function"], ["bucket", "buckets", "slot"],'
                  ' [(["collision"], ["can\'t happen"]), (["collisions"], ["can\'t happen"])],'
                  ' ["chaining", "open addressing", "probing"])',
            "I'm grading the hash table quiz question. The student answers are attached. My keyword rubric has"
            " four groups, equal weight. Group 1 is \"hash function\". Group 2 is any of \"bucket\", \"buckets\" or"
            " \"slot\". Group 3 is \"collision\" or \"collisions\", but neither counts if the answer also says \"can't"
            " happen\". Group 4 is any of \"chaining\", \"open addressing\" or \"probing\". What does each student get?",
            {"answers.csv": "use-cases/files/002/answers.csv"}),
    "003": (THREE, 'rubric([["last in", "first out"], "lifo"], ["call stack"], ["return address", "local variables"],'
                   ' ["stack overflow"])',
            "score these against the rubric pls\n\nrubric:\n(a) both \"last in\" and \"first out\", OR just \"LIFO\"\n"
            "(b) \"call stack\"\n(c) \"return address\" or \"local variables\"\n(d) \"stack overflow\"\n\n"
            + "\n".join(f"{s}: {t}" for s, t in THREE), {}),
    "004": (None, 'rubric(["photosynthesis"], ["chlorophyll", "chloroplast"], ["carbon dioxide", "co2"], ["water"],'
                  ' [(["light"], ["no light"]), "sunlight"], ["glucose", "sugar"], ["oxygen"], [["energy", "stored"]])',
            "Our biology dept exported the class's short answers on photosynthesis, attached. Could you score every"
            " response with my keyword rubric? Eight groups, equal weight. Group 1 is \"photosynthesis\". Group 2 is"
            " \"chlorophyll\" or \"chloroplast\". Group 3 is \"carbon dioxide\" or \"CO2\". Group 4 is \"water\". Group"
            " 5 is \"sunlight\", or \"light\" as long as the answer doesn't say \"no light\". Group 6 is \"glucose\" or"
            " \"sugar\". Group 7 is \"oxygen\". Group 8 needs both \"energy\" and \"stored\". Someone left theirs blank,"
            " they should still be on the list.",
            {"responses.json": "use-cases/files/004/responses.json"}),
    "005": (FIVE, 'rubric(["geradeaus"], ["links abbiegen", "biegen sie links ab"], ["straße"], ["café"])',
            "I teach German 2 and I'm trying keyword scoring on the giving directions question. Rubric is four groups,"
            " equal weight: \"geradeaus\", then \"links abbiegen\" or \"biegen Sie links ab\", then \"Straße\", then"
            " \"Café\". Here are four answers:\n\n" + "\n\n".join(f"{s}: {t}" for s, t in FIVE), {}),
}


def answers_of(case, given):
    if given is not None:
        return given
    if case == "002":
        with (FILES / "002" / "answers.csv").open(newline="", encoding="utf-8") as file:
            return [(row["student_id"], row["answer"]) for row in csv.DictReader(file)]
    rows = json.loads((FILES / "004" / "responses.json").read_text(encoding="utf-8"))
    return [(row["student"], row["text"]) for row in rows]


inputs = {}
for case, (given, source, prompt, files) in CASES.items():
    groups = eval(source)
    inputs[case] = (answers_of(case, given), groups)
    use = {"prompt": prompt, "verifier": f"verifiers/verifier_{case}.py"}
    if files:
        use["files"] = files
    (task / f"use-cases/{case}.json").write_text(json.dumps(use, indent=2, ensure_ascii=False) + "\n")
    if given is None:
        read = ("csv_answers()" if case == "002" else "json_answers()")
        body = f"ANSWERS = {read}\n"
    else:
        body = "# The answers, as the prompt gives them.\nANSWERS = [\n" + "".join(
            f"    ({s!r}, {t!r}),\n" for s, t in given) + "]\n"
    helper = {
        "002": '\n\ndef csv_answers():\n    with (FILES / "002" / "answers.csv").open(newline="", encoding="utf-8") as file:\n'
               '        return [(row["student_id"], row["answer"]) for row in csv.DictReader(file)]\n\n\n',
        "004": '\n\ndef json_answers():\n    rows = json.loads((FILES / "004" / "responses.json").read_text(encoding="utf-8"))\n'
               '    return [(row["student"], row["text"]) for row in rows]\n\n\n',
    }.get(case, "\n")
    imports = {"002": "import csv\n\n", "004": "import json\n\n"}.get(case, "")
    names = "FILES, check_answer, lines" + ", rubric" if case in ("002", "004") else "check_answer, lines, rubric"
    (task / f"verifiers/verifier_{case}.py").write_text(
        f'"""Use case {case} of keyword-rubric: every answer\'s score under the rubric the prompt gives."""\n\n'
        f"{imports}from grades import {names}\n{helper}"
        f"{body}"
        f"# The rubric, as the prompt gives it.\nRUBRIC = {source}\n"
        "EXPECTED = lines(ANSWERS, RUBRIC)\n\n\n"
        "def check(run):\n    return check_answer(run, EXPECTED)\n")
    print(case, lines(*inputs[case]))


# Check: every plausible mistake changes some case's answer.
right = {case: lines(*args) for case, args in inputs.items()}


def changes(label, mistake):
    found = [case for case, args in inputs.items() if mistake(*args) != right[case]]
    assert found, label
    print(f"{label}: changes cases {found}")


def with_patterns(pattern=None, normalize=None):
    def run(answers, groups):
        saved = scoring.phrase_pattern, scoring.normalize
        if pattern:
            scoring.phrase_pattern = pattern
        if normalize:
            scoring.normalize = normalize
        try:
            return lines(answers, groups)
        finally:
            scoring.phrase_pattern, scoring.normalize = saved
    return run


changes("substring match, no word boundary", with_patterns(pattern=lambda p: re.compile(re.escape(scoring.normalize(p)))))
changes("lower() instead of NFKC casefold", with_patterns(normalize=lambda t: " ".join(t.lower().split())))
changes("whitespace not collapsed", with_patterns(normalize=lambda t: unicodedata.normalize("NFKC", t).casefold()))
changes("punctuation read as a space", with_patterns(normalize=lambda t: " ".join(re.sub(r"[^\w\s']", " ", unicodedata.normalize("NFKC", t).casefold()).split())))
changes("accents removed", with_patterns(normalize=lambda t: " ".join("".join(c for c in unicodedata.normalize("NFKD", t.casefold()) if not unicodedata.combining(c)).split())))
changes("none_of ignored", lambda answers, groups: lines(answers, [type(g)([type(a)(a.all_of, []) for a in g.alternatives]) for g in groups]))
changes("any all_of phrase enough", lambda answers, groups: lines(answers, [type(g)([type(a)([p], a.none_of) for a in g.alternatives for p in a.all_of]) for g in groups]))
changes("alternatives counted instead of groups", lambda answers, groups: lines(answers, [type(g)([a]) for g in groups for a in g.alternatives]))
changes("score as matched / groups x 4", lambda answers, groups: [f"{line.rpartition(': ')[0]}: {(float(line.rpartition(': ')[2]) - 1) * 4 / 3:g}" for line in lines(answers, groups)])
