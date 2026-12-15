"""The pumping-quiz solver and checker, shared by every case.

A case is a `Request`: what the TA asked for, from the prompt's words and the case's starting files. `expected`
builds one right result from it with the skill's rules, and `check_run` judges a run against everything the skill's
output format states.
"""

import json
import re
from dataclasses import dataclass, field
from decimal import Decimal
from pathlib import Path

from automata import from_table, minimize
from pumping import (
    FAMILIES,
    LARGEST_P,
    RELATIONS,
    count_at,
    dfa_disagreement,
    first_loss,
    learn_dfa,
    member,
    refutes,
    same_language,
    words,
)

FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"
PROBLEM = re.compile(r"\\begin\{problem\}\s*(?:\[([^\]]*)\]|\{([^}]*)\})(.*?)\\end\{problem\}", re.S)


@dataclass
class Request:
    """What the TA asked for. ``kinds`` has each problem's kind ("nonregular" or "regular"), or None where either may do."""

    alphabet: tuple[str, ...]
    points: list[int]
    kinds: list[str | None]
    # How many problems must be regular, when the TA leaves which ones to you.
    regular_count: int | None = None
    # Families that must each appear in at least one problem.
    families: tuple[str, ...] = ()
    # The TA's own problems, as their languages, when the TA hands over a handout of their own; its file stays as is.
    given: list[dict] | None = None
    handout: str | None = None
    # At least one proof must pump only with i = 0.
    pump_down: bool = False
    # An earlier quiz's languages, which no problem may repeat.
    avoid: list[dict] = field(default_factory=list)
    # Exactly this many pitfalls per proof (else at least 2), and whether their deductions add up to the points.
    pitfalls: int | None = None
    pitfall_sum: bool = False


class Wrong(Exception):
    pass


def _need(condition: bool, reason: str):
    if not condition:
        raise Wrong(reason)


# Building one right result.


def _blk(word, count):
    return {"word": word, "count": count}


P, P1, P2, ONE, SQ = [0, 1, 0], [1, 1, 0], [0, 2, 0], [1, 0, 0], [0, 0, 1]


def _cond(coefficients, relation, constant, modulus=None):
    condition = {"coefficients": coefficients, "relation": relation, "constant": constant}
    if modulus:
        condition["modulus"] = modulus
    return condition


def nonregular_catalog(alphabet):
    """(language, proof) pairs, in a fixed order."""
    al = list(alphabet)
    if len(al) == 1:
        x = al[0]
        return [({"alphabet": al, "family": "squares", "symbol": x}, {"string": [_blk(x, SQ)], "pump": [2]})]
    x, y = al[0], al[1]
    entries = [
        ({"alphabet": al, "family": "blocks", "blocks": [x, y], "conditions": [_cond([1, -1], "=", 0)]}, {"string": [_blk(x, P), _blk(y, P)], "pump": [2]}),
        ({"alphabet": al, "family": "counts", "conditions": [_cond([1, -1] + [0] * (len(al) - 2), "=", 0)]}, {"string": [_blk(x, P), _blk(y, P)], "pump": [2]}),
        ({"alphabet": al, "family": "palindromes", "even": False}, {"string": [_blk(x, P), _blk(y, ONE), _blk(x, P)], "pump": [2]}),
        ({"alphabet": al, "family": "squares", "symbol": x}, {"string": [_blk(x, SQ)], "pump": [2]}),
        ({"alphabet": al, "family": "blocks", "blocks": [x, y], "conditions": [_cond([1, -1], ">", 0)]}, {"string": [_blk(x, P1), _blk(y, P)], "pump": [0]}),
        ({"alphabet": al, "family": "copies"}, {"string": [_blk(x, P), _blk(y, ONE), _blk(x, P), _blk(y, ONE)], "pump": [2]}),
        ({"alphabet": al, "family": "blocks", "blocks": [x, y], "conditions": [_cond([2, -1], "=", 0)]}, {"string": [_blk(x, P), _blk(y, P2)], "pump": [2]}),
        ({"alphabet": al, "family": "palindromes", "even": True}, {"string": [_blk(x, P), _blk(y + y, ONE), _blk(x, P)], "pump": [2]}),
        ({"alphabet": al, "family": "blocks", "blocks": [x, y], "conditions": [_cond([1, -1], "<", 0)]}, {"string": [_blk(x, P), _blk(y, P1)], "pump": [2]}),
        ({"alphabet": al, "family": "counts", "conditions": [_cond([1, -2] + [0] * (len(al) - 2), ">=", 0)]}, {"string": [_blk(x, P2), _blk(y, P)], "pump": [0]}),
    ]
    if len(al) == 3:
        z = al[2]
        entries = [
            ({"alphabet": al, "family": "blocks", "blocks": [x, y, z], "conditions": [_cond([1, 1, -1], "=", 0)]}, {"string": [_blk(x, P), _blk(z, P)], "pump": [2]}),
            (
                {"alphabet": al, "family": "blocks", "blocks": [x, y, z], "conditions": [_cond([1, -1, 0], "=", 0), _cond([0, 1, -1], "=", 0)]},
                {"string": [_blk(x, P), _blk(y, P), _blk(z, P)], "pump": [2]},
            ),
            (
                {"alphabet": al, "family": "blocks", "blocks": [x, y, z], "conditions": [_cond([1, -1, 0], "<", 0), _cond([0, 1, -1], "<", 0)]},
                {"string": [_blk(x, P), _blk(y, P1), _blk(z, [2, 1, 0])], "pump": [2]},
            ),
            ({"alphabet": al, "family": "blocks", "blocks": [x, y, z], "conditions": [_cond([2, 0, -1], "=", 0)]}, {"string": [_blk(x, P), _blk(z, P2)], "pump": [2]}),
        ] + entries
    return entries


def regular_catalog(alphabet):
    al = list(alphabet)
    x, y = al[0], al[-1]
    zeros = [0] * (len(al) - 2)
    return [
        {"alphabet": al, "family": "counts", "conditions": [_cond([1, -1] + zeros, "=", 0, 3)]},
        {"alphabet": al, "family": "blocks", "blocks": [x, y], "conditions": [_cond([1, -1], "=", 0), _cond([1, 0], "<=", 3)]},
        {"alphabet": al, "family": "blocks", "blocks": [x, y], "conditions": [_cond([1, 1], "=", 0, 2)]},
    ]


def pitfall_pool(alphabet):
    al = list(alphabet)
    patterns = [[_blk(s, P)] for s in al]
    if len(al) >= 2:
        x, y = al[0], al[1]
        patterns += [
            [_blk(x + y, P)],
            [_blk(x, ONE), _blk(y, ONE)],
            [_blk(x, P), _blk(y, P)],
            [_blk(y, P), _blk(x, P)],
            [_blk(x, P), _blk(y, P), _blk(x, P)],
            [_blk(x + y, ONE)],
            [_blk(y, P), _blk(x, ONE), _blk(y, P)],
            [_blk(x, P), _blk(x, P)],
            [_blk(y, P), _blk(x, P1)],
            [_blk(x, P), _blk(y, P1)],
            [_blk(x, P1), _blk(y, P)],
            [_blk(x, P), _blk(y + y, ONE), _blk(x, P)],
        ]
    if len(al) == 3:
        patterns += [[_blk("".join(al), P)], [_blk(al[0], P), _blk(al[1], P), _blk(al[2], P2)]]
    patterns += [[_blk(al[0], ONE)], [_blk(al[0], P2)]]
    for pump in ([2], [0]):
        for pattern in patterns:
            yield {"string": pattern, "pump": pump}


def make_pitfalls(language: dict, proof: dict, count: int) -> list[dict]:
    """The first ``count`` losing strategies from the pool, those that lose on a split first."""
    split, other = [], []
    for strategy in pitfall_pool(language["alphabet"]):
        if strategy == proof:
            continue
        loss = first_loss(language, strategy)
        if loss is None:
            continue
        p, how = loss
        pitfall = {**strategy, "p": p, "x": how[1] if how[0] == "split" else None, "y": how[2] if how[0] == "split" else None}
        (split if how[0] == "split" else other).append(pitfall)
    chosen = (split + other)[:count]
    if len(chosen) < count:
        raise RuntimeError("not enough pitfalls")
    return chosen


def split_points(points: int, count: int) -> list:
    cents = points * 100
    shares = [cents // count + (1 if index < cents % count else 0) for index in range(count)]
    return [share // 100 if share % 100 == 0 else share / 100 for share in shares]


def dfa_json(dfa) -> dict:
    name = [f"q{state}" for state in range(dfa.size)]
    return {
        "states": name,
        "start": name[dfa.start],
        "accept": [name[state] for state in sorted(dfa.accept)],
        "transitions": {name[state]: {symbol: name[dfa.delta[state][symbol]] for symbol in dfa.alphabet} for state in range(dfa.size)},
    }


def choose(request: Request) -> list[tuple[str, dict, dict | None]]:
    """Each problem's kind, language and proof (None for a regular one)."""
    if request.given is not None:
        out = []
        for kind, language in zip(request.kinds, request.given):
            proof = None
            if kind == "nonregular":
                proof = next(
                    (pr for lang, pr in nonregular_catalog(request.alphabet) if first_loss(language, pr) is None),
                    None,
                ) or _search_proof(language)
            out.append((kind, language, proof))
        return out
    kinds = list(request.kinds)
    if request.regular_count is not None:
        kinds = ["nonregular"] * (len(request.points) - request.regular_count) + ["regular"] * request.regular_count
    chosen: list[dict] = []
    picks = []
    pool = nonregular_catalog(request.alphabet)
    ordered = []
    if request.pump_down:
        ordered += [entry for entry in pool if entry[1]["pump"] == [0]][:1]
    for family in request.families:
        ordered += [entry for entry in pool if entry[0]["family"] == family and entry not in ordered][:1]
    ordered += [entry for entry in pool if entry not in ordered]
    regulars = regular_catalog(request.alphabet)
    for kind in kinds:
        if kind == "regular":
            language = next(r for r in regulars if _fresh(r, chosen, request))
            picks.append(("regular", language, None))
        else:
            language, proof = next(e for e in ordered if _fresh(e[0], chosen, request))
            picks.append(("nonregular", language, proof))
        chosen.append(language)
    return picks


def _search_proof(language: dict) -> dict:
    for strategy in pitfall_pool(language["alphabet"]):
        if first_loss(language, strategy) is None:
            return strategy
    raise RuntimeError("no proof found")


def _fresh(language, chosen, request) -> bool:
    return all(same_language(language, other) is not None for other in [*chosen, *request.avoid])


def build_key(request: Request) -> list[dict]:
    problems = []
    for (kind, language, proof), points in zip(choose(request), request.points):
        problem = {"kind": kind, "points": points, "language": language}
        if kind == "regular":
            problem["dfa"] = dfa_json(learn_dfa(language))
        else:
            count = request.pitfalls or 2
            pitfalls = make_pitfalls(language, proof, count)
            shares = split_points(points, count) if request.pitfall_sum else [max(1, points // 4)] * count
            problem["proof"] = proof
            problem["pitfalls"] = [{**pitfall, "points": share} for pitfall, share in zip(pitfalls, shares)]
        problems.append(problem)
    return problems


def summary(problems: list[dict], alphabet) -> list[str]:
    lines = []
    for index, problem in enumerate(problems, 1):
        if problem["kind"] == "regular":
            size = minimize(_dfa(problem["dfa"], alphabet, "")).size
            lines.append(f"Problem {index}: {problem['points']} points, regular, {size} states")
        else:
            lines.append(f"Problem {index}: {problem['points']} points, not regular")
    return [*lines, f"Total: {sum(problem['points'] for problem in problems)} points"]


def handout_tex(problems: list[dict]) -> str:
    body = "".join(
        f"\\begin{{problem}}[{p['points']}]\n"
        + ("Is this language regular? Prove your answer.\n" if p["kind"] == "regular" else "Use the pumping lemma to prove that this language is not regular.\n")
        + f"% language: {json.dumps(p['language'])}\n\\end{{problem}}\n\n"
        for p in problems
    )
    return (
        "\\documentclass{article}\n\\newenvironment{problem}[1][]{\\par\\medskip\\noindent\\textbf{Problem (#1 points).} }{\\par}\n\\begin{document}\n\\section*{Pumping Lemma Quiz}\n\n"
        + body
        + "\\end{document}\n"
    )


def expected(request: Request) -> dict:
    problems = build_key(request)
    files = {"key.json": json.dumps({"problems": problems}, indent=2) + "\n"}
    if request.handout is None:
        files["quiz.tex"] = handout_tex(problems)
    return {"answer": summary(problems, request.alphabet), "files": files}


# Checking a run.


def answer_lines(run: Path) -> list[str] | None:
    entries = json.loads((run / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def _int(value, low, high) -> bool:
    return type(value) is int and low <= value <= high


def _language(value, request: Request, where: str) -> dict:
    _need(isinstance(value, dict) and value.get("family") in FAMILIES, f"{where}'s language has no known family")
    family = value["family"]
    keys = {
        "blocks": {"alphabet", "family", "blocks", "conditions"},
        "counts": {"alphabet", "family", "conditions"},
        "palindromes": {"alphabet", "family", "even"},
        "copies": {"alphabet", "family"},
        "squares": {"alphabet", "family", "symbol"},
    }[family]
    _need(set(value) == keys, f"{where}'s {family} language does not have exactly the fields {sorted(keys)}")
    _need(value["alphabet"] == list(request.alphabet), f"{where}'s alphabet is {value['alphabet']!r}, not {list(request.alphabet)!r}")
    if family == "palindromes":
        _need(isinstance(value["even"], bool), f"{where}'s even is not true or false")
    if family == "squares":
        _need(value["symbol"] in request.alphabet, f"{where}'s symbol is not in the alphabet")
    if family in ("blocks", "counts"):
        if family == "blocks":
            blocks = value["blocks"]
            _need(isinstance(blocks, list) and 1 <= len(blocks) <= 4 and all(b in request.alphabet for b in blocks), f"{where}'s blocks are not 1 to 4 symbols of the alphabet")
            _need(all(a != b for a, b in zip(blocks, blocks[1:])), f"{where} has two neighboring blocks of the same symbol")
            width, low = len(blocks), 0
        else:
            width, low = len(request.alphabet), 1
        conditions = value["conditions"]
        _need(isinstance(conditions, list) and low <= len(conditions) <= 3, f"{where} has not {low} to 3 conditions")
        for condition in conditions:
            _need(
                isinstance(condition, dict) and {"coefficients", "relation", "constant"} <= set(condition) <= {"coefficients", "relation", "constant", "modulus"},
                f"{where} has a condition without exactly coefficients, relation, constant and an optional modulus",
            )
            coefficients = condition["coefficients"]
            _need(
                isinstance(coefficients, list) and len(coefficients) == width and all(_int(c, -3, 3) for c in coefficients) and any(coefficients),
                f"{where} has a condition whose coefficients are not {width} whole numbers from -3 to 3, not all 0",
            )
            _need(condition["relation"] in RELATIONS, f"{where} has a condition with relation {condition['relation']!r}")
            _need(_int(condition["constant"], -10, 10), f"{where} has a condition whose constant is not a whole number from -10 to 10")
            if "modulus" in condition:
                _need(_int(condition["modulus"], 2, 6) and condition["relation"] == "=", f"{where} has a modulus that is not 2 to 6 on an = condition")
    _need(any(member(value, w) for w in words(request.alphabet, 8)), f"{where}'s language has no string of length 8 or less")
    return value


def _strategy(value, request: Request, where: str, extra=()) -> dict:
    keys = {"string", "pump", *extra}
    _need(isinstance(value, dict) and set(value) == keys, f"{where} does not have exactly the fields {sorted(keys)}")
    pattern = value["string"]
    _need(isinstance(pattern, list) and 1 <= len(pattern) <= 6, f"{where}'s string is not a list of 1 to 6 blocks")
    for block in pattern:
        _need(isinstance(block, dict) and set(block) == {"word", "count"}, f"{where} has a block without exactly word and count")
        word = block["word"]
        _need(isinstance(word, str) and 1 <= len(word) <= 4 and all(ch in request.alphabet for ch in word), f"{where} has a block word {word!r} that is not 1 to 4 symbols of the alphabet")
        count = block["count"]
        _need(isinstance(count, list) and len(count) == 3 and all(_int(c, -10, 10) for c in count), f"{where} has a block count {count!r} that is not three whole numbers from -10 to 10")
        _need(all(count_at(count, p) >= 0 for p in range(1, LARGEST_P + 1)), f"{where} has a block count {count!r} that is negative for some p from 1 to {LARGEST_P}")
    pump = value["pump"]
    _need(isinstance(pump, list) and 1 <= len(pump) <= 3 and all(_int(i, 0, 5) for i in pump) and len(set(pump)) == len(pump), f"{where}'s pump is not 1 to 3 different whole numbers from 0 to 5")
    return value


def _dfa(value, alphabet, where: str):
    _need(isinstance(value, dict) and set(value) == {"states", "start", "accept", "transitions"}, f"{where}'s dfa does not have exactly states, start, accept and transitions")
    states = value["states"]
    _need(isinstance(states, list) and states and all(isinstance(s, str) for s in states) and len(set(states)) == len(states), f"{where}'s dfa states are not distinct names")
    _need(value["start"] in states, f"{where}'s dfa start is not one of its states")
    _need(isinstance(value["accept"], list) and all(s in states for s in value["accept"]), f"{where}'s dfa accept lists a state it does not have")
    table = value["transitions"]
    _need(isinstance(table, dict) and set(table) == set(states), f"{where}'s dfa transitions do not have a row for exactly its states")
    for state in states:
        row = table[state]
        _need(
            isinstance(row, dict) and set(row) == set(alphabet) and all(t in states for t in row.values()),
            f"{where}'s dfa state {state} does not go to one of its states on exactly each symbol (the DFA must be complete)",
        )
    return from_table(alphabet, value["start"], value["accept"], {state: table[state] for state in states})


def _points(value, where: str) -> Decimal:
    if type(value) is int:
        value = Decimal(value)
    _need(isinstance(value, Decimal) and value > 0 and value == value.quantize(Decimal("0.01")), f"{where} points {value!r} are not a positive number with at most two decimals")
    return value


def describe(loss) -> str:
    p, how = loss
    if how[0] == "not in":
        return f"at p = {p} its string {how[1]!r} is not in the language"
    if how[0] == "short":
        return f"at p = {p} its string {how[1]!r} is shorter than p"
    return f"at p = {p} the split with |x| = {how[1]}, |y| = {how[2]} stays in the language for every pumping value"


def check_problem(problem, index: int, request: Request) -> dict:
    where = f"problem {index + 1}"
    _need(isinstance(problem, dict) and problem.get("kind") in ("nonregular", "regular"), f"{where}'s kind is not nonregular or regular")
    kind = problem["kind"]
    want = request.kinds[index] if request.regular_count is None else None
    _need(want is None or kind == want, f"{where} says its language is {'not ' if kind == 'nonregular' else ''}regular, but it is {'' if want == 'regular' else 'not '}regular")
    keys = {"kind", "points", "language", "proof", "pitfalls"} if kind == "nonregular" else {"kind", "points", "language", "dfa"}
    _need(set(problem) == keys, f"{where} does not have exactly the fields {sorted(keys)}")
    points = problem["points"]
    _need(type(points) is int and points == request.points[index], f"{where} is worth {points!r} points, not {request.points[index]}")
    language = _language(problem["language"], request, where)
    if request.given is not None:
        word = same_language(language, request.given[index])
        _need(word is None, f"{where}'s language is not the TA's problem {index + 1}: they differ on {word!r}")
    if kind == "regular":
        dfa = _dfa(problem["dfa"], request.alphabet, where)
        word = dfa_disagreement(language, dfa)
        _need(word is None, f"{where}'s dfa is wrong on {word!r}")
        return language
    proof = _strategy(problem["proof"], request, f"{where}'s proof")
    loss = first_loss(language, proof)
    _need(loss is None, f"{where}'s proof loses: {describe(loss) if loss else ''}")
    pitfalls = problem["pitfalls"]
    _need(isinstance(pitfalls, list), f"{where}'s pitfalls is not a list")
    if request.pitfalls is not None:
        _need(len(pitfalls) == request.pitfalls, f"{where} has {len(pitfalls)} pitfalls, not {request.pitfalls}")
    else:
        _need(len(pitfalls) >= 2, f"{where} has fewer than 2 pitfalls")
    seen, total = [], Decimal(0)
    for number, pitfall in enumerate(pitfalls, 1):
        label = f"{where}'s pitfall {number}"
        _strategy(pitfall, request, label, ("p", "x", "y", "points"))
        _need((pitfall["string"], sorted(pitfall["pump"])) not in seen, f"{label} repeats an earlier pitfall")
        seen.append((pitfall["string"], sorted(pitfall["pump"])))
        _need(_int(pitfall["p"], 1, LARGEST_P), f"{label}'s p is not a whole number from 1 to {LARGEST_P}")
        _need((pitfall["x"] is None) == (pitfall["y"] is None), f"{label} gives only one of x and y")
        _need(pitfall["x"] is None or (_int(pitfall["x"], 0, LARGEST_P) and _int(pitfall["y"], 1, LARGEST_P)), f"{label}'s x and y are not whole numbers")
        reason = refutes(language, pitfall)
        _need(reason is None, f"{label}'s refutation does not hold: {reason}")
        total += _points(pitfall["points"], label)
        _need(_points(pitfall["points"], label) <= points, f"{label} takes off more than the problem's points")
    if request.pitfall_sum:
        _need(total == points, f"{where}'s pitfall deductions add up to {total}, not {points}")
    return language


def check_files(workspace: Path, request: Request) -> list[dict]:
    path = workspace / "key.json"
    _need(path.is_file(), "there is no key.json")
    try:
        key = json.loads(path.read_text(encoding="utf-8"), parse_float=Decimal)
    except (ValueError, UnicodeDecodeError) as error:
        raise Wrong(f"key.json is not JSON: {error}") from None
    _need(isinstance(key, dict) and set(key) == {"problems"} and isinstance(key["problems"], list), "key.json is not an object with exactly problems, a list")
    problems = key["problems"]
    _need(len(problems) == len(request.points), f"key.json has {len(problems)} problems, not {len(request.points)}")
    languages = []
    for index, problem in enumerate(problems):
        language = check_problem(problem, index, request)
        where = f"problem {index + 1}"
        for other_index, other in enumerate(languages, 1):
            _need(same_language(language, other) is not None, f"{where} has the same language as problem {other_index}")
        for old in request.avoid:
            _need(same_language(language, old) is not None, f"{where} has the same language as a problem of the earlier set")
        languages.append(language)
    if request.regular_count is not None:
        count = sum(problem["kind"] == "regular" for problem in problems)
        _need(count == request.regular_count, f"{count} problems are regular, not {request.regular_count}")
    for family in request.families:
        _need(any(language["family"] == family for language in languages), f"no problem's language is of the {family} family")
    if request.pump_down:
        _need(any(p["kind"] == "nonregular" and p["proof"]["pump"] == [0] for p in problems), "no proof pumps down with only i = 0")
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
    text = re.sub(r"(?<!\\)%.*", "", path.read_text(encoding="utf-8", errors="replace"))
    found = PROBLEM.findall(text)
    _need(len(found) == len(problems), f"quiz.tex has {len(found)} problem environments, not {len(problems)}")
    for index, ((optional, required, _), problem) in enumerate(zip(found, problems), 1):
        _need(_points_text(optional or required) == str(problem["points"]), f"quiz.tex problem {index} is worth {_points_text(optional or required)!r} points, but the key says {problem['points']}")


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
    return {"correct": True, "reason": f"all {len(request.points)} problems, their proofs, pitfalls and the summary are right"}
