"""The regex-quiz solver and checker, shared by every case.

A case is a `Request`: what the TA asked for, from the prompt's words and the case's starting files. `expected`
builds one right result from it with the skill's rules, and `check_run` judges a run against everything the skill's
output format states.
"""

import csv
import json
import re
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from decimal import Decimal
from pathlib import Path

from automata import KINDS, Dfa, complement, difference, from_table, language_dfa, sentence
from regex import RegexError, from_dfa, length, mutants, parse, regex_dfa, show, to_dfa, uses

FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"
PROBLEM = re.compile(r"\\begin\{problem\}\s*(?:\[([^\]]*)\]|\{([^}]*)\})(.*?)\\end\{problem\}", re.S)
ANSWERED = ("write", "convert", "complement")
KEY_LIMIT = 200
GIVEN_LIMIT = 30


@dataclass
class Request:
    """What the TA asked for: each problem's kind and points, in order."""

    alphabet: tuple[str, ...]
    problems: list[tuple[str, int]]
    # How many equivalence problems must be equivalent pairs, or None.
    equivalent: int | None = None
    # The longest a key's answer regex may be, or None for the skill's own limit.
    max_length: int | None = None
    # No + anywhere in the key's regexes.
    no_plus: bool = False
    # An earlier quiz's answer languages and equivalence pairs, which no problem may repeat.
    avoid_languages: list[Dfa] = field(default_factory=list)
    avoid_pairs: list[tuple[Dfa, Dfa]] = field(default_factory=list)
    # The DFAs the TA gave for the convert problems, in order.
    given_dfas: list[Dfa] = field(default_factory=list)
    # The TA's own write problems, as their languages, when the TA hands over a handout of their own.
    given: list[dict] | None = None
    handout: str | None = None
    # Wrong student regexes, per problem index, that the problem's rubric must catch.
    catch: dict[int, list[tuple[str, Dfa]]] = field(default_factory=dict)


class Wrong(Exception):
    pass


def _need(condition: bool, reason: str):
    if not condition:
        raise Wrong(reason)


# Reading the case's own files.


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


def read_gradescope(path: Path, alphabet, columns: list[str]) -> dict[int, list[tuple[str, Dfa]]]:
    """Each column's student regexes, as (student, DFA), for the answers that are regexes at all."""
    answers: dict[int, list] = {index: [] for index in range(len(columns))}
    with path.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            for index, column in enumerate(columns):
                try:
                    answers[index].append((row["Name"], regex_dfa(row[column], alphabet)))
                except RegexError:
                    pass
    return answers


# Building one right result.


def _alt(alphabet) -> str:
    return "(" + "|".join(alphabet) + ")"


def write_candidates(alphabet):
    """(language, regex) pairs for single conditions, kinds taking turns."""
    a, x, y = _alt(alphabet), alphabet[0], alphabet[1]
    others = alphabet[1] if len(alphabet) == 2 else _alt(alphabet[1:])
    lang = lambda condition: {"alphabet": list(alphabet), "match": "all", "conditions": [condition]}  # noqa: E731
    pools = [
        [(lang({"kind": "contains", "word": w}), f"{a}*{w}{a}*") for w in (x + y, y + x, x + x, x + y + x, y + y)],
        [(lang({"kind": "starts_with", "word": w}), f"{w}{a}*") for w in (x, y + x, x + x + y)],
        [(lang({"kind": "ends_with", "word": w}), f"{a}*{w}") for w in (y + y, x + y, y + x + x)],
        [
            (lang({"kind": "count_mod", "symbol": x, "modulus": 2, "remainder": 0}), f"({others}*{x}{others}*{x})*{others}*"),
            (lang({"kind": "count_mod", "symbol": x, "modulus": 2, "remainder": 1}), f"{others}*{x}({others}*{x}{others}*{x})*{others}*"),
        ],
        [
            (lang({"kind": "length_mod", "modulus": 2, "remainder": 0}), f"({a}{a})*"),
            (lang({"kind": "length_mod", "modulus": 3, "remainder": 0}), f"({a}{a}{a})*"),
            (lang({"kind": "length_mod", "modulus": 2, "remainder": 1}), f"{a}({a}{a})*"),
        ],
        [(lang({"kind": "at_least", "symbol": x, "count": 2}), f"{a}*{x}{a}*{x}{a}*")],
    ]
    for turn in range(max(map(len, pools))):
        for pool in pools:
            if turn < len(pool):
                yield pool[turn]


def equivalence_candidates(alphabet):
    """Look-alike regex pairs, by template over the alphabet's first two symbols."""
    x, y = alphabet[0], alphabet[1]
    pairs = [
        ("(ab)*a", "a(ba)*"),
        ("(ab)*", "a*b*"),
        ("(a|b)*", "(a*b*)*"),
        ("(a|b)*a", "a(a|b)*"),
        ("(ε|a)*", "a*"),
        ("(a*b*)*", "a*b*"),
        ("(a|b)*ab(a|b)*", "b*a(a|b)*b(a|b)*"),
        ("a*|b*", "(a|b)*"),
        ("(aa)*|a(aa)*", "a*"),
        ("(aa|b)*", "(a|b)*"),
        ("a*(ba*)*", "(a|b)*"),
        ("a*b*a*", "(a|b)*"),
    ]
    for left, right in pairs:
        yield tuple("".join({"a": x, "b": y}.get(ch, ch) for ch in side) for side in (left, right))


def complement_candidates(alphabet):
    a, x, y = _alt(alphabet), alphabet[0], alphabet[1]
    yield from (f"{a}*{x}{y}{a}*", f"{x}{a}*", f"{a}*{y}{y}", f"({x}{x}|{y})*", f"{y}*{x}{y}*", f"({x}{y})*")


def _nontrivial(dfa: Dfa) -> bool:
    return bool(dfa.accept) and len(dfa.accept) < dfa.size


def _repeats(dfa: Dfa, seen: list[Dfa]) -> bool:
    return any(difference(dfa, other) is None for other in seen)


def _pair_repeats(pair, seen) -> bool:
    return any((difference(pair[0], a) is None and difference(pair[1], b) is None) or (difference(pair[0], b) is None and difference(pair[1], a) is None) for a, b in seen)


def rubric_strings(key: tuple, language: Dfa, catch, alphabet) -> list[str]:
    """Test strings catching every one-mistake version of the key regex, then every wrong answer to catch."""
    tests = []
    wrongs = [to_dfa(changed, alphabet) for _, changed in mutants(key, alphabet)] + [dfa for _, dfa in catch]
    for wrong in wrongs:
        if any(wrong.run(word) != language.run(word) for word in tests):
            continue
        word = difference(language, wrong)
        if word is not None:
            tests.append(word)
    return tests


def split_points(points: int, count: int) -> list:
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


def _fits(regex: str, request: Request) -> bool:
    return (request.max_length is None or length(regex) <= request.max_length) and not (request.no_plus and "+" in regex)


def _with_rubric(problem: dict, regex: str, target: Dfa, request: Request, index: int) -> dict:
    tests = rubric_strings(parse(regex, request.alphabet), target, request.catch.get(index, []), request.alphabet)
    problem["regex"] = regex
    problem["rubric"] = [{"string": w, "accept": target.run(w), "points": p} for w, p in zip(tests, split_points(problem["points"], len(tests)))]
    return problem


def build_key(request: Request) -> list[dict]:
    alphabet = request.alphabet
    answered: list[Dfa] = list(request.avoid_languages)
    pairs = list(request.avoid_pairs)
    writes = list(write_candidates(alphabet))
    equivalents = list(equivalence_candidates(alphabet))
    complements = list(complement_candidates(alphabet))
    given_dfas = list(request.given_dfas)
    given = list(request.given or [])
    kinds = [kind for kind, _ in request.problems]
    left_equivalent = request.equivalent
    left_equivalence = kinds.count("equivalence")
    problems = []
    for index, (kind, points) in enumerate(request.problems):
        problem = {"kind": kind, "points": points}
        if kind == "write" and request.given is not None:
            language = given.pop(0)
            target = language_dfa(language)
            problem["language"] = language
            problems.append(_with_rubric(problem, from_dfa(target), target, request, index))
        elif kind == "write":
            for language, regex in writes:
                target = language_dfa(language)
                if _fits(regex, request) and not _repeats(target, answered):
                    assert difference(target, regex_dfa(regex, alphabet)) is None, regex
                    writes.remove((language, regex))
                    problem["language"] = language
                    problems.append(_with_rubric(problem, regex, target, request, index))
                    break
            else:
                raise RuntimeError("no language fits the request")
        elif kind == "convert":
            if given_dfas:
                target = given_dfas.pop(0)
                regex = from_dfa(target)
            else:
                language, regex = next(
                    (lr for lr in reversed(writes) if _fits(lr[1], request) and not _repeats(language_dfa(lr[0]), answered)),
                )
                writes.remove((language, regex))
                target = language_dfa(language)
            problem["dfa"] = dfa_json(target)
            problems.append(_with_rubric(problem, regex, target, request, index))
        elif kind == "complement":
            given_regex = complements.pop(0)
            target = complement(regex_dfa(given_regex, alphabet))
            problem["given"] = given_regex
            problems.append(_with_rubric(problem, from_dfa(target), target, request, index))
        else:
            want = None
            if left_equivalent is not None:
                want = True if left_equivalent >= left_equivalence else False if left_equivalent == 0 else None
            for left, right in equivalents:
                ldfa, rdfa = regex_dfa(left, alphabet), regex_dfa(right, alphabet)
                same = difference(ldfa, rdfa) is None
                if (want is None or same == want) and _fits(left, request) and _fits(right, request) and not _pair_repeats((ldfa, rdfa), pairs):
                    equivalents.remove((left, right))
                    break
            else:
                raise RuntimeError("no equivalence pair fits the request")
            pairs.append((ldfa, rdfa))
            left_equivalence -= 1
            if same and left_equivalent is not None:
                left_equivalent -= 1
            word = difference(ldfa, rdfa) or difference(rdfa, ldfa)
            problem.update(left=left, right=right, equivalent=same, witness=None if same else word)
            problems.append(problem)
            continue
        answered.append(target)
    return problems


def answer_target(problem: dict, alphabet) -> Dfa:
    if problem["kind"] == "write":
        return language_dfa(problem["language"])
    if problem["kind"] == "convert":
        return _dfa(problem["dfa"], alphabet, "")
    return complement(regex_dfa(problem["given"], alphabet))


def summary(problems: list[dict], alphabet) -> list[str]:
    lines = []
    for index, problem in enumerate(problems, 1):
        if problem["kind"] == "equivalence":
            if problem["equivalent"]:
                tail = "equivalent"
            else:
                tail = f"not equivalent, shortest witness length {len(problem['witness'])}"
        else:
            tail = f"{answer_target(problem, alphabet).size} states"
        lines.append(f"Problem {index}: {problem['points']} points, {tail}")
    return [*lines, f"Total: {sum(problem['points'] for problem in problems)} points"]


def handout_tex(problems: list[dict]) -> str:
    def text(problem):
        if problem["kind"] == "write":
            return f"Give a regular expression for the language of {sentence(problem['language'])}"
        if problem["kind"] == "complement":
            return f"Give a regular expression for the complement of the language of \\texttt{{{problem['given']}}}."
        if problem["kind"] == "equivalence":
            return f"Are \\texttt{{{problem['left']}}} and \\texttt{{{problem['right']}}} equivalent? If not, give a shortest string in exactly one of their languages."
        rows = " \\\\\n".join(
            f"{'$\\to$ ' if s == problem['dfa']['start'] else ''}{s}{' *' if s in problem['dfa']['accept'] else ''} & " + " & ".join(problem["dfa"]["transitions"][s].values())
            for s in problem["dfa"]["states"]
        )
        symbols = list(next(iter(problem["dfa"]["transitions"].values())))
        return (
            "Give a regular expression for the language of this DFA (* marks accepting states).\n\n"
            f"\\begin{{tabular}}{{l{'c' * len(symbols)}}}\nstate & {' & '.join(symbols)} \\\\\n\\hline\n{rows}\n\\end{{tabular}}"
        )

    body = "".join(f"\\begin{{problem}}[{p['points']}]\n{text(p)}\n\\end{{problem}}\n\n" for p in problems)
    return (
        "\\documentclass{article}\n\\usepackage[utf8]{inputenc}\n\\usepackage{newunicodechar}\n"
        "\\newunicodechar{ε}{\\ensuremath{\\varepsilon}}\n\\newunicodechar{∅}{\\ensuremath{\\emptyset}}\n"
        "\\newenvironment{problem}[1][]{\\par\\medskip\\noindent\\textbf{Problem (#1 points).} }{\\par}\n"
        "\\begin{document}\n\\section*{Regular Expressions Quiz}\n\n" + body + "\\end{document}\n"
    )


def expected(request: Request) -> dict:
    problems = build_key(request)
    files = {"key.json": json.dumps({"problems": problems}, indent=2, ensure_ascii=False) + "\n"}
    if request.handout is None:
        files["quiz.tex"] = handout_tex(problems)
    return {"answer": summary(problems, request.alphabet), "files": files}


# Checking a run.


def answer_lines(run: Path) -> list[str] | None:
    entries = json.loads((run / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def _string(value, alphabet, what: str) -> str:
    _need(isinstance(value, str) and all(symbol in alphabet for symbol in value), f"{what} {value!r} is not a string over the alphabet")
    return value


def _regex(value, request: Request, where: str, limit: int) -> tuple:
    _need(isinstance(value, str), f"{where} is not a string")
    try:
        node = parse(value, request.alphabet)
    except RegexError as error:
        raise Wrong(f"{where} {value!r} is not a regex: {error}") from None
    _need(length(value) <= limit, f"{where} {value!r} is {length(value)} characters long, more than {limit}")
    _need(not (request.no_plus and uses(node, "plus")), f"{where} {value!r} uses +, which the TA does not allow")
    return node


def _language(value, request: Request, where: str) -> dict:
    _need(isinstance(value, dict) and set(value) == {"alphabet", "match", "conditions"}, f"{where}'s language does not have exactly alphabet, match and conditions")
    _need(value["alphabet"] == list(request.alphabet), f"{where}'s alphabet is {value['alphabet']!r}, not {list(request.alphabet)!r}")
    _need(value["match"] in ("all", "any"), f"{where}'s match is {value['match']!r}, not all or any")
    conditions = value["conditions"]
    _need(isinstance(conditions, list) and 1 <= len(conditions) <= 3, f"{where} has not 1 to 3 conditions")
    fields_of = {
        "contains": {"word"},
        "starts_with": {"word"},
        "ends_with": {"word"},
        "count_mod": {"symbol", "modulus", "remainder"},
        "length_mod": {"modulus", "remainder"},
        "at_least": {"symbol", "count"},
    }
    for condition in conditions:
        _need(isinstance(condition, dict) and condition.get("kind") in KINDS, f"{where} has a condition of no known kind: {condition!r}")
        kind = condition["kind"]
        fields = fields_of[kind]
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


FIELDS = {
    "write": {"kind", "points", "language", "regex", "rubric"},
    "convert": {"kind", "points", "dfa", "regex", "rubric"},
    "complement": {"kind", "points", "given", "regex", "rubric"},
    "equivalence": {"kind", "points", "left", "right", "equivalent", "witness"},
}


def check_problem(problem, index: int, request: Request) -> Dfa | tuple[Dfa, Dfa]:
    """The problem's answer language, or for an equivalence problem its two languages."""
    where = f"problem {index + 1}"
    kind, points = request.problems[index]
    _need(isinstance(problem, dict) and problem.get("kind") == kind, f"{where} is not a {kind} problem")
    _need(set(problem) == FIELDS[kind], f"{where} does not have exactly the fields {sorted(FIELDS[kind])}")
    _need(type(problem["points"]) is int and problem["points"] == points, f"{where} is worth {problem['points']!r} points, not {points}")
    alphabet = request.alphabet
    if kind == "equivalence":
        left = _regex(problem["left"], request, f"{where}'s left", GIVEN_LIMIT)
        right = _regex(problem["right"], request, f"{where}'s right", GIVEN_LIMIT)
        _need(show(left) != show(right), f"{where}'s two regexes are the same regex")
        ldfa, rdfa = to_dfa(left, alphabet), to_dfa(right, alphabet)
        word = difference(ldfa, rdfa)
        _need(
            problem["equivalent"] is (word is None),
            f"{where} says the regexes are {'' if problem['equivalent'] else 'not '}equivalent, but they {'differ on ' + repr(word) if word is not None else 'are'}",
        )
        if word is None:
            _need(problem["witness"] is None, f"{where}'s witness is not null though the regexes are equivalent")
        else:
            witness = _string(problem["witness"], alphabet, f"{where}'s witness")
            _need(ldfa.run(witness) != rdfa.run(witness), f"{where}'s witness {witness!r} is in both languages or neither")
            _need(len(witness) == len(word), f"{where}'s witness {witness!r} is not a shortest one: {word!r} has length {len(word)}")
        return ldfa, rdfa
    if kind == "write":
        target = language_dfa(_language(problem["language"], request, where))
    elif kind == "convert":
        target = _dfa(problem["dfa"], alphabet, where)
    else:
        target = complement(to_dfa(_regex(problem["given"], request, f"{where}'s given", GIVEN_LIMIT), alphabet))
    _need(bool(target.accept), f"{where}'s answer language has no strings at all")
    _need(len(target.accept) < target.size, f"{where}'s answer language has every string")
    key = _regex(problem["regex"], request, f"{where}'s regex", request.max_length or KEY_LIMIT)
    word = difference(target, to_dfa(key, alphabet))
    _need(word is None, f"{where}'s regex is wrong on {word!r}: the answer language {'accepts' if word is not None and target.run(word) else 'rejects'} it")
    rubric = problem["rubric"]
    _need(isinstance(rubric, list) and rubric, f"{where}'s rubric is not a nonempty list")
    tests, total = [], Decimal(0)
    for item in rubric:
        _need(isinstance(item, dict) and set(item) == {"string", "accept", "points"}, f"{where} has a rubric entry without exactly string, accept and points")
        test = _string(item["string"], alphabet, f"{where}'s rubric string")
        _need(test not in tests, f"{where}'s rubric lists {test!r} twice")
        _need(
            item["accept"] is target.run(test),
            f"{where}'s rubric says {test!r} is {'accepted' if item['accept'] else 'rejected'}, but the answer language {'accepts' if target.run(test) else 'rejects'} it",
        )
        total += _points(item["points"], f"{where}'s rubric string {test!r}")
        tests.append(test)
    _need(total == points, f"{where}'s rubric points add up to {total}, not {points}")
    for mistake, changed in mutants(key, alphabet):
        wrong = to_dfa(changed, alphabet)
        if difference(wrong, target) is not None:
            _need(any(wrong.run(t) != target.run(t) for t in tests), f"{where}'s rubric misses the mistake of {mistake} in its regex")
    for student, wrong in request.catch.get(index, []):
        if difference(wrong, target) is not None:
            _need(any(wrong.run(t) != target.run(t) for t in tests), f"{where}'s rubric misses {student}'s wrong answer")
    return target


def check_files(workspace: Path, request: Request) -> list[dict]:
    path = workspace / "key.json"
    _need(path.is_file(), "there is no key.json")
    try:
        key = json.loads(path.read_text(encoding="utf-8"), parse_float=Decimal)
    except (ValueError, UnicodeDecodeError) as error:
        raise Wrong(f"key.json is not JSON: {error}") from None
    _need(isinstance(key, dict) and set(key) == {"problems"} and isinstance(key["problems"], list), "key.json is not an object with exactly problems, a list")
    problems = key["problems"]
    _need(len(problems) == len(request.problems), f"key.json has {len(problems)} problems, not {len(request.problems)}")
    answers, pairs, given, dfas = [], [], list(request.given or []), list(request.given_dfas)
    equivalent = 0
    for index, problem in enumerate(problems):
        result = check_problem(problem, index, request)
        where = f"problem {index + 1}"
        if problem["kind"] == "equivalence":
            _need(not _pair_repeats(result, pairs), f"{where} asks about the same two languages as an earlier problem")
            _need(not _pair_repeats(result, request.avoid_pairs), f"{where} asks about the same two languages as a problem of the earlier quiz")
            pairs.append(result)
            equivalent += problem["equivalent"]
            continue
        _need(not _repeats(result, answers), f"{where} has the same answer language as an earlier problem")
        _need(not _repeats(result, request.avoid_languages), f"{where} has the same answer language as a problem of the earlier quiz")
        if problem["kind"] == "write" and request.given is not None:
            word = difference(result, language_dfa(given.pop(0)))
            _need(word is None, f"{where}'s language is not the TA's problem {index + 1}: they differ on {word!r}")
        if problem["kind"] == "convert" and dfas:
            word = difference(result, dfas.pop(0))
            _need(word is None, f"{where}'s dfa is not the TA's DFA for it: they differ on {word!r}")
        answers.append(result)
    if request.equivalent is not None:
        _need(equivalent == request.equivalent, f"{equivalent} of the equivalence problems are equivalent pairs, not {request.equivalent}")
    return problems


TEX_MACROS = [
    (r"\left", ""),
    (r"\right", ""),
    (r"\,", ""),
    (r"\;", ""),
    (r"\:", ""),
    (r"\!", ""),
    (r"\ ", ""),
    (r"\quad", ""),
    (r"\mathtt", ""),
    (r"\mathrm", ""),
    (r"\texttt", ""),
    (r"\mathit", ""),
    (r"\varepsilon", "ε"),
    (r"\epsilon", "ε"),
    (r"\emptyset", "∅"),
    (r"\varnothing", "∅"),
    (r"\textbar", "|"),
    (r"\mid", "|"),
    (r"\vert", "|"),
    (r"\cup", "|"),
    (r"\ast", "*"),
    ("^{*}", "*"),
    ("^*", "*"),
    ("^{+}", "+"),
    ("^+", "+"),
]


def normal(text: str) -> str:
    """LaTeX with the course notation's usual macros turned to its characters, without $, {} and whitespace."""
    for macro, char in TEX_MACROS:
        text = text.replace(macro, char)
    text = text.replace("$", "").replace("{", "").replace("}", "")
    return "".join(text.split())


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
    rest = " ".join(text.split())
    givens = []
    for index, ((optional, required, body), problem) in enumerate(zip(found, problems), 1):
        _need(_points_text(optional or required) == str(problem["points"]), f"quiz.tex problem {index} is worth {_points_text(optional or required)!r} points, but the key says {problem['points']}")
        if problem["kind"] == "write":
            wanted = sentence(problem["language"])
            _need(wanted in " ".join(body.split()), f"quiz.tex problem {index} does not state its language as: {wanted}")
            rest = rest.replace(wanted, " ")
        for side in [problem[k] for k in ("given", "left", "right") if k in problem]:
            _need(normal(side) in normal(body), f"quiz.tex problem {index} does not show the regex {side}")
            givens.append(normal(side))
    # What is left once the sentences and the regexes the students are given are taken out.
    spaced = rest
    for macro, char in TEX_MACROS:
        spaced = spaced.replace(macro, char)
    spaced = spaced.replace("$", "").replace("{", " ").replace("}", " ")
    flat = normal(rest)
    for given in sorted(givens, key=len, reverse=True):
        flat = flat.replace(given, " ")
        spaced = spaced.replace(given, " ")
    words = set(re.findall(r"[A-Za-z0-9]+", spaced))
    for index, problem in enumerate(problems, 1):
        if problem["kind"] in ANSWERED:
            answer = normal(problem["regex"])
            _need(length(answer) < 5 or answer not in flat, f"quiz.tex gives away problem {index}'s regex {problem['regex']}")
            for item in problem["rubric"]:
                _need(len(item["string"]) < 4 or item["string"] not in words, f"quiz.tex gives away problem {index}'s test string {item['string']!r}")


def check_run(run, request: Request, case: str) -> dict:
    run = Path(run)
    try:
        problems = check_files(run / "workspace", request)
        check_handout(run / "workspace", request, problems, case)
        lines = answer_lines(run)
        _need(lines is not None, "the reply has no <answer> block")
        want = summary(problems, request.alphabet)
        _need(len(lines) == len(want), f"the answer has {len(lines)} lines, not {len(want)}")
        for got, line in zip(lines, want):
            _need(" ".join(got.split()) == line, f"got {got!r}, expected {line!r}")
    except Wrong as error:
        return {"correct": False, "reason": str(error)}
    return {"correct": True, "reason": f"all {len(request.problems)} problems, their keys, rubrics and the summary are right"}
