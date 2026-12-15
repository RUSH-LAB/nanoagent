"""The dfa-quiz solver and checker, shared by every case.

A case is a `Request`: what the TA asked for, from the prompt's words and the case's starting files. `expected`
builds one right result from it with the skill's rules, and `check_run` judges a run against everything the skill's
output format states.
"""

import json
import re
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from decimal import Decimal
from itertools import product
from pathlib import Path

from automata import (
    KINDS,
    Dfa,
    access_strings,
    difference,
    from_table,
    language_dfa,
    mutants,
    sentence,
)

FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"
SYMBOLS = re.compile(r"[a-z0-9]")
# A problem environment, its points given as an optional [P] or a required {P} argument.
PROBLEM = re.compile(r"\\begin\{problem\}\s*(?:\[([^\]]*)\]|\{([^}]*)\})(.*?)\\end\{problem\}", re.S)


@dataclass
class Request:
    """What the TA asked for. ``points`` has each problem's points in order."""

    alphabet: tuple[str, ...]
    points: list[int]
    # The smallest and largest number of states the minimal DFA may have, or None.
    states: tuple[int, int] | None = None
    fooling: bool = False
    # The condition kinds the TA allows, or None for any.
    kinds: tuple[str, ...] | None = None
    # How many conditions each problem must combine, or None.
    conditions: int | None = None
    # Languages no problem may equal (an earlier quiz's).
    avoid: list[dict] = field(default_factory=list)
    # The TA's own problems, as their languages, when the TA hands over a handout of their own; its file stays as is.
    given: list[dict] | None = None
    handout: str | None = None
    # Wrong answers, per problem index, that the problem's rubric must catch.
    catch: dict[int, list[Dfa]] = field(default_factory=dict)
    complement_pair: bool = False


class Wrong(Exception):
    pass


# Reading the case's own files.


def read_key(path: Path) -> list[dict]:
    """The problems of a key.json in the skill's form."""
    return json.loads(path.read_text(encoding="utf-8"))["problems"]


def read_jflap(path: Path, alphabet) -> Dfa:
    """A JFLAP .jff finite automaton as a Dfa; a missing transition rejects, as in JFLAP."""
    automaton = ET.parse(path).getroot().find("automaton")
    names, start, accept = {}, None, set()
    for state in automaton.findall("state"):
        names[state.get("id")] = state.get("name")
        if state.find("initial") is not None:
            start = state.get("id")
        if state.find("final") is not None:
            accept.add(state.get("id"))
    delta = {state: {} for state in names}
    for t in automaton.findall("transition"):
        delta[t.findtext("from")][t.findtext("read")] = t.findtext("to")
    return from_table(alphabet, start, accept, delta)


# Building one right result.


def _negate(condition: dict) -> dict:
    return {**condition, "negated": not condition.get("negated", False)}


def complement_language(language: dict) -> dict:
    """The complement as a description: every condition negated and the match flipped (De Morgan)."""
    return {
        "alphabet": language["alphabet"],
        "match": "any" if language["match"] == "all" else "all",
        "conditions": [_negate(condition) for condition in language["conditions"]],
    }


def _words(alphabet, lengths):
    for length in lengths:
        for letters in product(alphabet, repeat=length):
            yield "".join(letters)


def candidates(alphabet: tuple[str, ...]):
    """Language descriptions in a fixed order, kinds taking turns, single conditions first, then pairs."""
    pools = {
        "contains": [{"kind": "contains", "word": w} for w in _words(alphabet, (2, 3, 4))],
        "starts_with": [{"kind": "starts_with", "word": w} for w in _words(alphabet, (1, 2, 3))],
        "ends_with": [{"kind": "ends_with", "word": w} for w in _words(alphabet, (2, 3, 1))],
        "count_mod": [{"kind": "count_mod", "symbol": s, "modulus": m, "remainder": r} for m in (3, 2, 4, 5) for s in alphabet for r in range(m)],
        "length_mod": [{"kind": "length_mod", "modulus": m, "remainder": r} for m in (3, 4, 2, 5) for r in range(m)],
        "at_least": [{"kind": "at_least", "symbol": s, "count": c} for c in (2, 3, 4) for s in alphabet],
    }
    singles = []
    for turn in range(max(len(pool) for pool in pools.values())):
        singles += [pool[turn] for pool in pools.values() if turn < len(pool)]
    for condition in singles:
        yield [condition], "all"
    for index, (first, second) in enumerate(product(singles[:60], singles[:60])):
        if first["kind"] < second["kind"]:
            yield [first, {**second, "negated": True} if index % 3 == 0 else second], "all" if index % 2 else "any"


def _fits(language: dict, request: Request, chosen: list[Dfa]) -> Dfa | None:
    dfa = language_dfa(language)
    if not dfa.accept or len(dfa.accept) == dfa.size:
        return None
    if request.kinds and any(c["kind"] not in request.kinds for c in language["conditions"]):
        return None
    if request.conditions and len(language["conditions"]) != request.conditions:
        return None
    if request.states and not request.states[0] <= dfa.size <= request.states[1]:
        return None
    if any(difference(dfa, other) is None for other in chosen):
        return None
    if any(difference(dfa, language_dfa(old)) is None for old in request.avoid):
        return None
    return dfa


def choose_languages(request: Request) -> list[dict]:
    if request.given is not None:
        return request.given
    chosen, dfas = [], []
    for conditions, match in candidates(request.alphabet):
        if len(chosen) == len(request.points):
            break
        language = {"alphabet": list(request.alphabet), "match": match, "conditions": conditions}
        pair = [language]
        if request.complement_pair and not chosen:
            pair.append(complement_language(language))
        found = [_fits(one, request, dfas) for one in pair]
        if all(found) and (len(pair) == 1 or difference(found[0], found[1]) is not None):
            chosen += pair
            dfas += found
    if len(chosen) != len(request.points):
        raise RuntimeError("no languages fit the request")
    return chosen


def rubric_strings(key: Dfa, language: Dfa, catch: list[Dfa]) -> list[str]:
    """Test strings catching every one-mistake version of the key, then every wrong answer to catch."""
    tests = []
    for _, wrong in [*mutants(key), *(("", dfa) for dfa in catch)]:
        if any(wrong.run(word) != language.run(word) for word in tests):
            continue
        word = difference(language, wrong)
        if word is not None:
            tests.append(word)
    return tests


def split_points(points: int, count: int) -> list:
    """``points`` over ``count`` tests in hundredths, as evenly as possible, the first ones taking the remainder."""
    cents = points * 100
    shares = [cents // count + (1 if index < cents % count else 0) for index in range(count)]
    return [share // 100 if share % 100 == 0 else share / 100 for share in shares]


def dfa_json(dfa: Dfa) -> dict:
    name = [f"q{state}" for state in range(dfa.size)]
    return {
        "states": name,
        "start": name[dfa.start],
        "accept": [name[state] for state in sorted(dfa.accept)],
        "transitions": {name[state]: {symbol: name[dfa.delta[state][symbol]] for symbol in dfa.alphabet} for state in range(dfa.size)},
    }


def handout_tex(problems: list[dict]) -> str:
    body = "".join(f"\\begin{{problem}}[{problem['points']}]\nDesign a DFA for the language of {sentence(problem['language'])}\n\\end{{problem}}\n\n" for problem in problems)
    return (
        "\\documentclass{article}\n"
        "\\newenvironment{problem}[1][]{\\par\\medskip\\noindent\\textbf{Problem (#1 points).} }{\\par}\n"
        "\\begin{document}\n\\section*{DFA Quiz}\n\n" + body + "\\end{document}\n"
    )


def summary(points: list[int], languages: list[dict]) -> list[str]:
    lines = [f"Problem {index}: {p} points, {language_dfa(language).size} states" for index, (p, language) in enumerate(zip(points, languages), 1)]
    return [*lines, f"Total: {sum(points)} points"]


def expected(request: Request) -> dict:
    """One right result: the reply's answer lines and the files left."""
    problems = []
    for index, (points, language) in enumerate(zip(request.points, choose_languages(request))):
        key = language_dfa(language)
        tests = rubric_strings(key, key, request.catch.get(index, []))
        problem = {
            "points": points,
            "language": language,
            "dfa": dfa_json(key),
            "rubric": [{"string": word, "accept": key.run(word), "points": share} for word, share in zip(tests, split_points(points, len(tests)))],
        }
        if request.fooling:
            problem["fooling_set"] = access_strings(key)
        problems.append(problem)
    files = {"key.json": json.dumps({"problems": problems}, indent=2) + "\n"}
    if request.handout is None:
        files["quiz.tex"] = handout_tex(problems)
    return {"answer": summary(request.points, [problem["language"] for problem in problems]), "files": files}


# Checking a run.


def answer_lines(run: Path) -> list[str] | None:
    entries = json.loads((run / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def _need(condition: bool, reason: str):
    if not condition:
        raise Wrong(reason)


def _string(value, alphabet, what: str) -> str:
    _need(isinstance(value, str) and all(symbol in alphabet for symbol in value), f"{what} {value!r} is not a string over the alphabet")
    return value


def _language(value, request: Request, where: str) -> dict:
    _need(isinstance(value, dict) and set(value) == {"alphabet", "match", "conditions"}, f"{where}'s language does not have exactly alphabet, match and conditions")
    _need(value["alphabet"] == list(request.alphabet), f"{where}'s alphabet is {value['alphabet']!r}, not {list(request.alphabet)!r}")
    _need(value["match"] in ("all", "any"), f"{where}'s match is {value['match']!r}, not all or any")
    conditions = value["conditions"]
    _need(isinstance(conditions, list) and 1 <= len(conditions) <= 3, f"{where} has not 1 to 3 conditions")
    for condition in conditions:
        _need(isinstance(condition, dict) and condition.get("kind") in KINDS, f"{where} has a condition of no known kind: {condition!r}")
        kind = condition["kind"]
        fields = {
            "contains": {"word"},
            "starts_with": {"word"},
            "ends_with": {"word"},
            "count_mod": {"symbol", "modulus", "remainder"},
            "length_mod": {"modulus", "remainder"},
            "at_least": {"symbol", "count"},
        }[kind]
        _need(set(condition) - {"negated"} == fields | {"kind"}, f"{where}'s {kind} condition does not have exactly the fields {sorted(fields | {'kind'})}")
        _need(isinstance(condition.get("negated", False), bool), f"{where}'s {kind} negated is not true or false")
        if "word" in fields:
            word = condition["word"]
            _need(isinstance(word, str) and 1 <= len(word) <= 6, f"{where}'s {kind} word {word!r} is not 1 to 6 symbols")
            _string(word, request.alphabet, f"{where}'s {kind} word")
        if "symbol" in fields:
            _need(condition["symbol"] in request.alphabet, f"{where}'s {kind} symbol {condition['symbol']!r} is not in the alphabet")
        if "modulus" in fields:
            m, r = condition["modulus"], condition["remainder"]
            _need(type(m) is int and 2 <= m <= 6, f"{where}'s {kind} modulus {m!r} is not a whole number from 2 to 6")
            _need(type(r) is int and 0 <= r < m, f"{where}'s {kind} remainder {r!r} is not from 0 to {m - 1}")
        if "count" in fields:
            _need(type(condition["count"]) is int and 1 <= condition["count"] <= 5, f"{where}'s at_least count {condition['count']!r} is not from 1 to 5")
    return value


def _dfa(value, alphabet, where: str) -> Dfa:
    _need(isinstance(value, dict) and set(value) == {"states", "start", "accept", "transitions"}, f"{where}'s dfa does not have exactly states, start, accept and transitions")
    states = value["states"]
    _need(isinstance(states, list) and states and all(isinstance(s, str) for s in states) and len(set(states)) == len(states), f"{where}'s dfa states are not distinct names")
    _need(value["start"] in states, f"{where}'s dfa start {value['start']!r} is not one of its states")
    _need(isinstance(value["accept"], list) and all(s in states for s in value["accept"]), f"{where}'s dfa accept lists a state it does not have")
    table = value["transitions"]
    _need(isinstance(table, dict) and set(table) == set(states), f"{where}'s dfa transitions do not have a row for exactly its states")
    for state in states:
        row = table[state]
        _need(isinstance(row, dict) and set(row) == set(alphabet), f"{where}'s dfa state {state} does not have a transition on exactly each symbol (the DFA must be complete)")
        _need(all(target in states for target in row.values()), f"{where}'s dfa state {state} goes to a state it does not have")
    return from_table(alphabet, value["start"], value["accept"], {state: table[state] for state in states})


def _points(value, where: str) -> Decimal:
    if type(value) is int:
        value = Decimal(value)
    _need(isinstance(value, Decimal) and value > 0 and value == value.quantize(Decimal("0.01")), f"{where} points {value!r} are not a positive number with at most two decimals")
    return value


def check_problem(problem, index: int, request: Request) -> tuple[dict, Dfa]:
    where = f"problem {index + 1}"
    keys = {"points", "language", "dfa", "rubric"} | ({"fooling_set"} if request.fooling else set())
    _need(isinstance(problem, dict) and keys <= set(problem) <= keys | {"fooling_set"}, f"{where} does not have exactly the fields {sorted(keys)}")
    points = problem["points"]
    _need(type(points) is int and points == request.points[index], f"{where} is worth {points!r} points, not {request.points[index]}")
    language = _language(problem["language"], request, where)
    target = language_dfa(language)
    _need(bool(target.accept), f"{where}'s language has no strings at all")
    _need(len(target.accept) < target.size, f"{where}'s language has every string")
    key = _dfa(problem["dfa"], request.alphabet, where)
    word = difference(target, key)
    _need(word is None, f"{where}'s dfa is wrong on {word!r}: the language {'accepts' if word is not None and target.run(word) else 'rejects'} it")
    rubric = problem["rubric"]
    _need(isinstance(rubric, list) and rubric, f"{where}'s rubric is not a nonempty list")
    tests, total = [], Decimal(0)
    for item in rubric:
        _need(isinstance(item, dict) and set(item) == {"string", "accept", "points"}, f"{where} has a rubric entry without exactly string, accept and points")
        test = _string(item["string"], request.alphabet, f"{where}'s rubric string")
        _need(test not in tests, f"{where}'s rubric lists {test!r} twice")
        _need(
            item["accept"] is target.run(test), f"{where}'s rubric says {test!r} is {'accepted' if item['accept'] else 'rejected'}, but the language {'accepts' if target.run(test) else 'rejects'} it"
        )
        total += _points(item["points"], f"{where}'s rubric string {test!r}")
        tests.append(test)
    _need(total == points, f"{where}'s rubric points add up to {total}, not {points}")
    for mistake, wrong in mutants(key):
        if difference(wrong, key) is not None:
            _need(any(wrong.run(test) != key.run(test) for test in tests), f"{where}'s rubric misses the mistake of {mistake} in its dfa")
    for number, wrong in enumerate(request.catch.get(index, []), 1):
        if difference(wrong, target) is not None:
            _need(any(wrong.run(test) != target.run(test) for test in tests), f"{where}'s rubric misses wrong answer {number} the TA gave for it")
    if request.fooling:
        strings = problem["fooling_set"]
        _need(isinstance(strings, list), f"{where}'s fooling_set is not a list")
        strings = [_string(s, request.alphabet, f"{where}'s fooling_set string") for s in strings]
        _need(len(strings) == key.size, f"{where}'s fooling_set has {len(strings)} strings, not one per state of its dfa ({key.size})")
        reached = {}
        for s in strings:
            state = target.state_after(s)
            _need(state not in reached, f"{where}'s fooling_set strings {reached.get(state)!r} and {s!r} are not distinguishable")
            reached[state] = s
    return language, target


def check_files(workspace: Path, request: Request) -> list[dict]:
    """The key's problems, judged; Wrong at the first thing that breaks the skill's rules."""
    path = workspace / "key.json"
    _need(path.is_file(), "there is no key.json")
    try:
        key = json.loads(path.read_text(encoding="utf-8"), parse_float=Decimal)
    except (ValueError, UnicodeDecodeError) as error:
        raise Wrong(f"key.json is not JSON: {error}") from None
    _need(isinstance(key, dict) and set(key) == {"problems"} and isinstance(key["problems"], list), "key.json is not an object with exactly problems, a list")
    problems = key["problems"]
    _need(len(problems) == len(request.points), f"key.json has {len(problems)} problems, not {len(request.points)}")
    languages, targets = [], []
    for index, problem in enumerate(problems):
        language, target = check_problem(problem, index, request)
        languages.append(language)
        targets.append(target)
    for index, (language, target) in enumerate(zip(languages, targets), 1):
        if request.given is not None:
            word = difference(target, language_dfa(request.given[index - 1]))
            _need(word is None, f"problem {index}'s language is not the TA's problem {index}: they differ on {word!r}")
        if request.states:
            low, high = request.states
            wanted = f"at least {low}" if high >= 1000 else f"{low} to {high}"
            _need(low <= target.size <= high, f"problem {index}'s smallest DFA has {target.size} states, not {wanted}")
        if request.kinds:
            _need(all(c["kind"] in request.kinds for c in language["conditions"]), f"problem {index} uses a kind of condition the TA did not allow")
        if request.conditions:
            _need(len(language["conditions"]) == request.conditions, f"problem {index} combines {len(language['conditions'])} conditions, not {request.conditions}")
        for other in range(index, len(targets)):
            _need(difference(target, targets[other]) is not None, f"problems {index} and {other + 1} have the same language")
        for old in request.avoid:
            _need(difference(target, language_dfa(old)) is not None, f"problem {index}'s language is one from the earlier quiz: {sentence(old)}")
    if request.complement_pair:
        pairs = [
            (i, j)
            for i in range(len(targets))
            for j in range(i + 1, len(targets))
            if difference(targets[i], Dfa(targets[j].alphabet, targets[j].start, frozenset(range(targets[j].size)) - targets[j].accept, targets[j].delta)) is None
        ]
        _need(pairs, "no two problems have languages that are each other's complement")
    return problems


def _points_text(text: str) -> str:
    """A problem environment's points argument, without a trailing "points" or "pts" word."""
    return re.sub(r"\s*(points|point|pts|pt)\.?\s*$", "", text.strip())


def check_handout(workspace: Path, request: Request, problems: list[dict], case: str):
    if request.handout is not None:
        original = (FILES / case / request.handout).read_bytes()
        _need((workspace / request.handout).is_file() and (workspace / request.handout).read_bytes() == original, f"the TA's {request.handout} was changed")
        _need(not (workspace / "quiz.tex").exists(), "quiz.tex was written though the TA gave their own handout")
        return
    path = workspace / "quiz.tex"
    _need(path.is_file(), "there is no quiz.tex")
    text = path.read_text(encoding="utf-8", errors="replace")
    # LaTeX comments are not part of the handout.
    text = re.sub(r"(?<!\\)%.*", "", text)
    found = PROBLEM.findall(text)
    _need(len(found) == len(problems), f"quiz.tex has {len(found)} problem environments, not {len(problems)}")
    rest = text
    for index, ((optional, required, body), problem) in enumerate(zip(found, problems), 1):
        points = optional or required
        _need(_points_text(points) == str(problem["points"]), f"quiz.tex problem {index} is worth {_points_text(points)!r} points, but the key says {problem['points']}")
        wanted = sentence(problem["language"])
        _need(wanted in " ".join(body.split()), f"quiz.tex problem {index} does not state its language as: {wanted}")
        rest = " ".join(rest.split()).replace(wanted, " ")
    tokens = set(re.findall(r"[A-Za-z0-9]+", rest))
    for index, problem in enumerate(problems, 1):
        for item in problem["rubric"]:
            _need(len(item["string"]) < 4 or item["string"] not in tokens, f"quiz.tex gives away problem {index}'s test string {item['string']!r}")


def check_run(run, request: Request, case: str) -> dict:
    run = Path(run)
    try:
        problems = check_files(run / "workspace", request)
        check_handout(run / "workspace", request, problems, case)
        lines = answer_lines(run)
        _need(lines is not None, "the reply has no <answer> block")
        want = summary(request.points, [problem["language"] for problem in problems])
        _need(len(lines) == len(want), f"the answer has {len(lines)} lines, not {len(want)}")
        for got, line in zip(lines, want):
            _need(" ".join(got.split()) == line, f"got {got!r}, expected {line!r}")
    except Wrong as error:
        return {"correct": False, "reason": str(error)}
    return {"correct": True, "reason": f"all {len(request.points)} problems, their keys, rubrics and the summary are right"}
