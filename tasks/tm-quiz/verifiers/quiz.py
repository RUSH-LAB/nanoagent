"""The tm-quiz solver and checker, shared by every case.

A case is a `Request`: what the TA asked for, from the prompt's words and the case's starting files. `expected`
builds one right result from it with the skill's rules, and `check_run` judges a run against everything the skill's
output format states.
"""

import json
import re
from dataclasses import dataclass, field
from decimal import Decimal
from pathlib import Path

import machines as M
from pumping import FAMILIES, RELATIONS, member
from tm import (
    FUNCTIONS,
    PROPERTIES,
    STEP_LIMIT,
    Machine,
    classify,
    compute,
    domain,
    empty_language,
    every_string,
    from_json,
    holds_for,
    inputs,
    mutants,
    output,
    run,
    same_machine,
    to_json,
)

FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"
PROBLEM = re.compile(r"\\begin\{problem\}\s*(?:\[([^\]]*)\]|\{([^}]*)\})(.*?)\\end\{problem\}", re.S)
MAX_STATES = 20
LABELS = ("decidable", "semi-decidable", "neither")


@dataclass
class Request:
    """What the TA asked for: each problem's kind and points, in order."""

    alphabet: tuple[str, ...]
    problems: list[tuple[str, int]]
    # The TA's own decide problems, as their languages, when the TA hands over a handout of their own.
    given: list[dict] | None = None
    handout: str | None = None
    # Wrong student machines, per problem index, that the problem's rubric must catch.
    catch: dict[int, list[tuple[str, Machine]]] = field(default_factory=dict)
    # Families that must each appear among the decide problems.
    families: tuple[str, ...] = ()
    # The function each compute problem asks for, in order, when the TA names them.
    functions: list[str] | None = None
    # The TA's machine and the inputs for the trace problems, when the TA gives them.
    trace_machine: Machine | None = None
    trace_inputs: list[str] = field(default_factory=list)
    # The TA's broken machine and the language it should decide, for the debug problems.
    debug_machine: Machine | None = None
    debug_language: dict | None = None
    # How many classify problems must have each answer, and how many at least must use Rice's theorem.
    answers: dict[str, int] | None = None
    rice_at_least: int = 0
    # The TA's own classify problems, as their properties.
    properties: list[dict] | None = None


class Wrong(Exception):
    pass


def _need(condition: bool, reason: str):
    if not condition:
        raise Wrong(reason)


def outcome_list(machine: Machine, words) -> list:
    return [run(machine, w)[0] for w in words]


# Building one right result.


def _cond(coefficients, relation, constant):
    return {"coefficients": coefficients, "relation": relation, "constant": constant}


def decide_catalog(alphabet):
    al = list(alphabet)
    x, y = al[0], al[1] if len(al) > 1 else None
    entries = []
    if len(al) == 3:
        entries += [
            ({"alphabet": al, "family": "blocks", "blocks": al, "conditions": [_cond([1, -1, 0], "=", 0), _cond([0, 1, -1], "=", 0)]}, M.anbncn(*al)),
            ({"alphabet": al, "family": "powers", "symbol": x}, M.powers_of_two(x, alphabet)),
            ({"alphabet": al, "family": "counts", "conditions": [_cond([1, -1, 0], "=", 0), _cond([0, 1, -1], "=", 0)]}, M.equal_counts3(alphabet)),
            ({"alphabet": al, "family": "palindromes", "even": False}, M.palindromes(alphabet)),
            ({"alphabet": al, "family": "blocks", "blocks": [x, y], "conditions": [_cond([1, -1], "=", 0)]}, _widen(M.anbn(x, y), alphabet)),
        ]
    elif len(al) == 2:
        entries += [
            ({"alphabet": al, "family": "blocks", "blocks": [x, y], "conditions": [_cond([1, -1], "=", 0)]}, M.anbn(x, y)),
            ({"alphabet": al, "family": "counts", "conditions": [_cond([1, -1], "=", 0)]}, M.equal_counts(x, y)),
            ({"alphabet": al, "family": "palindromes", "even": False}, M.palindromes(alphabet)),
            ({"alphabet": al, "family": "powers", "symbol": x}, M.powers_of_two(x, alphabet)),
            ({"alphabet": al, "family": "blocks", "blocks": [y, x], "conditions": [_cond([1, -1], "=", 0)]}, M.anbn(y, x)),
            ({"alphabet": al, "family": "palindromes", "even": True}, M.even_palindromes(alphabet)),
        ]
    else:
        entries.append(({"alphabet": al, "family": "powers", "symbol": x}, M.powers_of_two(x, alphabet)))
    return [(language, _widen(machine, alphabet)) for language, machine in entries]


def _widen(machine: Machine, alphabet) -> Machine:
    tape = tuple(alphabet) + tuple(s for s in machine.tape if s not in alphabet)
    return Machine(machine.states, machine.start, machine.accept, machine.reject, tuple(alphabet), tape, machine.delta)


COMPUTE_MACHINES = {"unary_add": M.unary_add, "unary_double": M.unary_double, "binary_increment": M.binary_increment}

PROPERTY_CATALOG = [
    {"name": "states_at_most", "k": 5},
    {"name": "accepts", "input": "ab"},
    {"name": "accepts_at_most", "k": 2},
    {"name": "halts_within", "input": "", "steps": 100},
    {"name": "halts_on", "input": "a"},
    {"name": "language_infinite"},
    {"name": "states_even"},
    {"name": "accepts_at_least", "k": 3},
    {"name": "language_finite"},
    {"name": "rejects", "input": "b"},
    {"name": "language_all"},
]


def decide_rubric(key: Machine, language: dict, catch, alphabet) -> list[str]:
    words = list(inputs(alphabet))
    truth = {w: member(language, w) for w in words}
    tests = []
    for wrong in [m for _, m in mutants(key)] + [m for _, m in catch]:
        if any((run(wrong, t)[0] == "accept") != truth[t] for t in tests):
            continue
        for w in words:
            if (run(wrong, w)[0] == "accept") != truth[w]:
                tests.append(w)
                break
    return tests


def compute_rubric(key: Machine, function: str, alphabet) -> list[str]:
    words = domain(function, alphabet)
    want = {w: compute(function, w) for w in words}

    def right(machine, w):
        result, _, tape, _ = run(machine, w)
        return result == "accept" and output(tape) == want[w]

    tests = []
    for _, wrong in mutants(key):
        if any(not right(wrong, t) for t in tests):
            continue
        for w in words:
            if not right(wrong, w):
                tests.append(w)
                break
    return tests


def split_points(points: int, count: int) -> list:
    cents = points * 100
    shares = [cents // count + (1 if index < cents % count else 0) for index in range(count)]
    return [share // 100 if share % 100 == 0 else share / 100 for share in shares]


def configurations(machine: Machine, word: str) -> list[dict]:
    return [{"left": left, "state": state, "right": right} for left, state, right in run(machine, word, trace=True)[3]]


def build_key(request: Request) -> list[dict]:
    alphabet = request.alphabet
    catalog_decides = list(decide_catalog(alphabet))
    decides = [next(e for e in catalog_decides if e[0]["family"] == family) for family in request.families]
    decides += [e for e in catalog_decides if e not in decides]
    given = list(request.given or [])
    functions = list(request.functions or [])
    trace_inputs = list(request.trace_inputs)
    props = list(request.properties or [])
    problems, first_machine = [], None
    classify_left = dict(request.answers or {})
    rice_left = request.rice_at_least
    catalog = list(PROPERTY_CATALOG)
    for index, (kind, points) in enumerate(request.problems):
        problem = {"kind": kind, "points": points}
        if kind == "decide":
            if request.given is not None:
                language = given.pop(0)
                machine = next(m for lang, m in decide_catalog(alphabet) if all(member(lang, w) == member(language, w) for w in inputs(alphabet)))
            else:
                language, machine = decides.pop(0)
            first_machine = first_machine or machine
            tests = decide_rubric(machine, language, request.catch.get(index, []), alphabet)
            problem.update(language=language, machine=to_json(machine))
            problem["rubric"] = [{"input": w, "accept": member(language, w), "points": p} for w, p in zip(tests, split_points(points, len(tests)))]
        elif kind == "compute":
            function = functions.pop(0) if functions else "unary_add"
            machine = COMPUTE_MACHINES[function]()
            tests = compute_rubric(machine, function, FUNCTIONS[function][0])
            problem.update(function=function, machine=to_json(machine))
            problem["rubric"] = [{"input": w, "output": compute(function, w), "points": p} for w, p in zip(tests, split_points(points, len(tests)))]
        elif kind == "trace":
            machine = request.trace_machine or first_machine
            word = trace_inputs.pop(0) if trace_inputs else alphabet[0] * 2 + alphabet[1] * 2
            problem.update(machine=to_json(machine), input=word, configurations=configurations(machine, word))
        elif kind == "debug":
            language, broken = request.debug_language, request.debug_machine
            word = next(w for w in inputs(alphabet) if (run(broken, w)[0] == "accept") != member(language, w) or run(broken, w)[0] == "loop")
            fixed = next(m for lang, m in decide_catalog(alphabet) if all(member(lang, w) == member(language, w) for w in inputs(alphabet)))
            problem.update(machine=to_json(broken), language=language, input=word, fixed=to_json(fixed))
        else:
            if request.properties is not None:
                prop = props.pop(0)
            else:
                remaining = len([k for k, _ in request.problems[index:] if k == "classify"])
                for prop in catalog:
                    answer, rice = classify(prop)
                    if classify_left and classify_left.get(answer, 0) == 0:
                        continue
                    if rice_left >= remaining and not rice:
                        continue
                    break
                catalog.remove(prop)
                answer, rice = classify(prop)
                if classify_left:
                    classify_left[answer] -= 1
                rice_left -= rice
            answer, rice = classify(prop)
            problem.update(property=prop, answer=answer, rice=rice)
            if rice:
                yes = "all" if holds_for(prop, "all") else "empty"
                no = "empty" if yes == "all" else "all"
                make = {"all": M.all_machine, "empty": M.empty_machine}
                problem["witnesses"] = {"yes": to_json(make[yes](alphabet)), "no": to_json(make[no](alphabet))}
            else:
                problem["witnesses"] = None
        problems.append(problem)
    return problems


def summary(problems: list[dict], alphabet) -> list[str]:
    lines = []
    for index, problem in enumerate(problems, 1):
        kind = problem["kind"]
        if kind == "decide":
            tail = f"{sum(member(problem['language'], w) for w in inputs(alphabet, 4))} strings of length at most 4 in the language"
        elif kind == "compute":
            tail = f"{len(problem['machine']['states'])} states"
        elif kind == "trace":
            tail = f"{len(problem['configurations']) - 1} steps"
        elif kind == "debug":
            tail = f"shortest failing input length {len(problem['input'])}"
        else:
            tail = problem["answer"]
        lines.append(f"Problem {index}: {problem['points']} points, {tail}")
    return [*lines, f"Total: {sum(problem['points'] for problem in problems)} points"]


def handout_tex(problems: list[dict]) -> str:
    def text(p):
        return {
            "decide": "Give a Turing machine that decides this language.",
            "compute": f"Give a Turing machine that computes {FUNCTIONS[p.get('function', 'unary_add')][1]}.",
            "trace": f"Give the sequence of configurations of this machine on input {p.get('input', '')}.",
            "debug": "This machine is supposed to decide the language below. Find a shortest input it gets wrong, and fix it.",
            "classify": "Is this language of machine descriptions decidable, semi-decidable but not decidable, or neither? Prove it.",
        }[p["kind"]]

    body = "".join(f"\\begin{{problem}}[{p['points']}]\n{text(p)}\n\\end{{problem}}\n\n" for p in problems)
    return (
        "\\documentclass{article}\n\\newenvironment{problem}[1][]{\\par\\medskip\\noindent\\textbf{Problem (#1 points).} }{\\par}\n"
        "\\begin{document}\n\\section*{Turing Machines Quiz}\n\n" + body + "\\end{document}\n"
    )


def expected(request: Request) -> dict:
    problems = build_key(request)
    files = {"key.json": json.dumps({"problems": problems}, indent=2) + "\n"}
    if request.handout is None:
        files["quiz.tex"] = handout_tex(problems)
    return {"answer": summary(problems, request.alphabet), "files": files}


# Checking a run.


def answer_lines(run_folder: Path) -> list[str] | None:
    entries = json.loads((run_folder / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def _int(value, low, high) -> bool:
    return type(value) is int and low <= value <= high


def _machine(value, where: str, alphabet) -> Machine:
    try:
        machine = from_json(value)
    except ValueError as error:
        raise Wrong(f"{where} is not a machine: {error}") from None
    _need(list(machine.input) == list(alphabet), f"{where}'s input symbols are {list(machine.input)!r}, not {list(alphabet)!r}")
    _need(len(machine.states) <= MAX_STATES, f"{where} has {len(machine.states)} states, more than {MAX_STATES}")
    return machine


def _language(value, request: Request, where: str) -> dict:
    _need(isinstance(value, dict) and value.get("family") in FAMILIES, f"{where}'s language has no known family")
    family = value["family"]
    keys = {
        "blocks": {"alphabet", "family", "blocks", "conditions"},
        "counts": {"alphabet", "family", "conditions"},
        "palindromes": {"alphabet", "family", "even"},
        "copies": {"alphabet", "family"},
        "squares": {"alphabet", "family", "symbol"},
        "powers": {"alphabet", "family", "symbol"},
    }[family]
    _need(set(value) == keys, f"{where}'s {family} language does not have exactly the fields {sorted(keys)}")
    _need(value["alphabet"] == list(request.alphabet), f"{where}'s alphabet is {value['alphabet']!r}, not {list(request.alphabet)!r}")
    if family == "palindromes":
        _need(isinstance(value["even"], bool), f"{where}'s even is not true or false")
    if family in ("squares", "powers"):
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
            _need(isinstance(condition, dict) and set(condition) == {"coefficients", "relation", "constant"}, f"{where} has a condition without exactly coefficients, relation and constant")
            coefficients = condition["coefficients"]
            _need(
                isinstance(coefficients, list) and len(coefficients) == width and all(_int(c, -3, 3) for c in coefficients) and any(coefficients),
                f"{where} has a condition whose coefficients are not {width} whole numbers from -3 to 3, not all 0",
            )
            _need(condition["relation"] in RELATIONS, f"{where} has a condition with relation {condition['relation']!r}")
            _need(_int(condition["constant"], -10, 10), f"{where} has a condition whose constant is not a whole number from -10 to 10")
    return value


def _decides(machine: Machine, language: dict, alphabet, where: str):
    for w in inputs(alphabet):
        result = run(machine, w)[0]
        _need(result != "loop", f"{where} does not halt within {STEP_LIMIT} steps on {w!r}")
        _need((result == "accept") == member(language, w), f"{where} {result}s {w!r}, which is {'' if member(language, w) else 'not '}in the language")


def _points(value, where: str) -> Decimal:
    if type(value) is int:
        value = Decimal(value)
    _need(isinstance(value, Decimal) and value > 0 and value == value.quantize(Decimal("0.01")), f"{where} points {value!r} are not a positive number with at most two decimals")
    return value


def _rubric_entries(problem, where: str, fields: set, valid_input) -> tuple[list, Decimal]:
    rubric = problem["rubric"]
    _need(isinstance(rubric, list) and rubric, f"{where}'s rubric is not a nonempty list")
    tests, total = [], Decimal(0)
    for item in rubric:
        _need(isinstance(item, dict) and set(item) == fields, f"{where} has a rubric entry without exactly {', '.join(sorted(fields))}")
        test = item["input"]
        _need(isinstance(test, str) and valid_input(test), f"{where}'s rubric input {test!r} is not one of the inputs machines are run on")
        _need(test not in [t["input"] for t in tests], f"{where}'s rubric lists {test!r} twice")
        total += _points(item["points"], f"{where}'s rubric input {test!r}")
        tests.append(item)
    _need(total == problem["points"], f"{where}'s rubric points add up to {total}, not {problem['points']}")
    return tests, total


FIELDS = {
    "decide": {"kind", "points", "language", "machine", "rubric"},
    "compute": {"kind", "points", "function", "machine", "rubric"},
    "trace": {"kind", "points", "machine", "input", "configurations"},
    "debug": {"kind", "points", "machine", "language", "input", "fixed"},
    "classify": {"kind", "points", "property", "answer", "rice", "witnesses"},
}


def _property(value, where: str, alphabet) -> dict:
    _need(isinstance(value, dict) and value.get("name") in PROPERTIES, f"{where}'s property has no known name")
    fields = PROPERTIES[value["name"]][0]
    _need(set(value) == {"name", *fields}, f"{where}'s {value['name']} property does not have exactly the fields {sorted({'name', *fields})}")
    if "k" in fields:
        _need(_int(value["k"], 0, 5), f"{where}'s k is not a whole number from 0 to 5")
    if "input" in fields:
        _need(isinstance(value["input"], str) and len(value["input"]) <= 6 and all(c in alphabet for c in value["input"]), f"{where}'s input is not a string over the alphabet of at most 6 symbols")
    if "steps" in fields:
        _need(_int(value["steps"], 1, 10000), f"{where}'s steps is not a whole number from 1 to 10000")
    return value


def check_problem(problem, index: int, request: Request):
    where = f"problem {index + 1}"
    kind, points = request.problems[index]
    alphabet = request.alphabet
    _need(isinstance(problem, dict) and problem.get("kind") == kind, f"{where} is not a {kind} problem")
    _need(set(problem) == FIELDS[kind], f"{where} does not have exactly the fields {sorted(FIELDS[kind])}")
    _need(type(problem["points"]) is int and problem["points"] == points, f"{where} is worth {problem['points']!r} points, not {points}")
    if kind == "decide":
        language = _language(problem["language"], request, where)
        if request.given is not None:
            fact = request.given[index]
            word = next((w for w in inputs(alphabet) if member(fact, w) != member(language, w)), None)
            _need(word is None, f"{where}'s language is not the TA's problem {index + 1}: they differ on {word!r}")
        machine = _machine(problem["machine"], f"{where}'s machine", alphabet)
        _decides(machine, language, alphabet, f"{where}'s machine")
        words = set(inputs(alphabet))
        tests, _ = _rubric_entries(problem, where, {"input", "accept", "points"}, lambda w: w in words)
        for t in tests:
            _need(
                t["accept"] is member(language, t["input"]),
                f"{where}'s rubric says {t['input']!r} is {'' if t['accept'] else 'not '}in the language, but it is {'' if member(language, t['input']) else 'not'}",
            )
        wrongs = [(f"the mistake of {d} in its machine", m) for d, m in mutants(machine)] + [(f"{name}'s wrong machine", m) for name, m in request.catch.get(index, [])]
        for label, wrong in wrongs:
            if any((run(wrong, w)[0] == "accept") != member(language, w) for w in inputs(alphabet)):
                _need(any((run(wrong, t["input"])[0] == "accept") != t["accept"] for t in tests), f"{where}'s rubric misses {label}")
        return ("language", tuple(member(language, w) for w in inputs(alphabet, 6 if len(alphabet) < 3 else 4)))
    if kind == "compute":
        function = problem["function"]
        _need(function in FUNCTIONS, f"{where}'s function {function!r} is not one of the skill's functions")
        if request.functions:
            want = request.functions[sum(1 for k, _ in request.problems[:index] if k == "compute")]
            _need(function == want, f"{where} computes {function}, not the TA's {want}")
        symbols = FUNCTIONS[function][0]
        machine = _machine(problem["machine"], f"{where}'s machine", symbols)
        words = domain(function, symbols)
        for w in words:
            result, _, tape, _ = run(machine, w)
            _need(
                result == "accept" and output(tape) == compute(function, w),
                f"{where}'s machine on {w!r} {'leaves ' + repr(output(tape)) if result == 'accept' else result + 's'}, not {compute(function, w)!r}",
            )
        tests, _ = _rubric_entries(problem, where, {"input", "output", "points"}, lambda w: w in words)
        for t in tests:
            _need(t["output"] == compute(function, t["input"]), f"{where}'s rubric says {t['input']!r} gives {t['output']!r}, not {compute(function, t['input'])!r}")

        def right(m, w):
            result, _, tape, _ = run(m, w)
            return result == "accept" and output(tape) == compute(function, w)

        for description, wrong in mutants(machine):
            if any(not right(wrong, w) for w in words):
                _need(any(not right(wrong, t["input"]) for t in tests), f"{where}'s rubric misses the mistake of {description} in its machine")
        return ("function", function)
    if kind == "trace":
        machine = _machine(problem["machine"], f"{where}'s machine", alphabet)
        if request.trace_machine is not None:
            _need(same_machine(machine, request.trace_machine), f"{where}'s machine is not the TA's machine")
        word = problem["input"]
        _need(isinstance(word, str) and all(c in alphabet for c in word) and len(word) <= 12, f"{where}'s input is not a string over the alphabet of at most 12 symbols")
        if request.trace_inputs:
            want = request.trace_inputs[sum(1 for k, _ in request.problems[:index] if k == "trace")]
            _need(word == want, f"{where}'s input is {word!r}, not the TA's {want!r}")
        else:
            _need(len(word) >= 3, f"{where}'s input is shorter than 3 symbols")
        _need(run(machine, word)[0] != "loop", f"{where}'s machine does not halt on {word!r} within {STEP_LIMIT} steps")
        right = configurations(machine, word)
        given = problem["configurations"]
        _need(
            isinstance(given, list) and all(isinstance(c, dict) and set(c) == {"left", "state", "right"} for c in given),
            f"{where}'s configurations are not a list of objects with exactly left, state and right",
        )
        for number, (got, want) in enumerate(zip(given, right), 1):
            _need(got == want, f"{where}'s configuration {number} is {got}, not {want}")
        _need(len(given) == len(right), f"{where} has {len(given)} configurations, not {len(right)}")
        return ("trace", word)
    if kind == "debug":
        machine = _machine(problem["machine"], f"{where}'s machine", alphabet)
        _need(same_machine(machine, request.debug_machine), f"{where}'s machine is not the TA's machine")
        language = _language(problem["language"], request, where)
        word = next((w for w in inputs(alphabet) if member(language, w) != member(request.debug_language, w)), None)
        _need(word is None, f"{where}'s language is not the one the TA's machine should decide: they differ on {word!r}")

        def fails(w):
            result = run(machine, w)[0]
            return result == "loop" or (result == "accept") != member(language, w)

        failing = problem["input"]
        _need(isinstance(failing, str) and all(c in alphabet for c in failing), f"{where}'s input is not a string over the alphabet")
        _need(fails(failing), f"{where}'s input {failing!r} is not one the machine gets wrong")
        shortest = next(w for w in inputs(alphabet) if fails(w))
        _need(len(failing) == len(shortest), f"{where}'s input {failing!r} is not a shortest one: {shortest!r} is shorter")
        fixed = _machine(problem["fixed"], f"{where}'s fixed machine", alphabet)
        _decides(fixed, language, alphabet, f"{where}'s fixed machine")
        return ("debug", index)
    prop = _property(problem["property"], where, alphabet)
    if request.properties is not None:
        _need(prop == request.properties[index], f"{where}'s property is not the TA's problem {index + 1}")
    answer, rice = classify(prop)
    _need(problem["answer"] in LABELS, f"{where}'s answer {problem['answer']!r} is not decidable, semi-decidable or neither")
    _need(problem["answer"] == answer, f"{where} says {problem['answer']}, but the property is {answer}")
    _need(problem["rice"] is rice, f"{where} says Rice's theorem {'applies' if problem['rice'] else 'does not apply'}, but it {'does' if rice else 'does not'}")
    if rice:
        witnesses = problem["witnesses"]
        _need(isinstance(witnesses, dict) and set(witnesses) == {"yes", "no"}, f"{where}'s witnesses do not have exactly yes and no")
        for side in ("yes", "no"):
            machine = _machine(witnesses[side], f"{where}'s {side} witness", alphabet)
            plain = "empty" if empty_language(machine) else "all" if every_string(machine) else None
            _need(plain is not None, f"{where}'s {side} witness has neither a plainly empty language nor plainly every string")
            _need(
                holds_for(prop, plain) is (side == "yes"),
                f"{where}'s {side} witness, whose language is {'empty' if plain == 'empty' else 'every string'}, {'lacks' if side == 'yes' else 'has'} the property",
            )
    else:
        _need(problem["witnesses"] is None, f"{where}'s witnesses are not null though Rice's theorem does not apply")
    return ("property", json.dumps(prop, sort_keys=True))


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
    seen = []
    for index, problem in enumerate(problems):
        identity = check_problem(problem, index, request)
        _need(identity not in seen, f"problem {index + 1} repeats an earlier problem's {identity[0]}")
        seen.append(identity)
    found = [p for p in problems if p["kind"] == "classify"]
    if request.answers:
        for label, count in request.answers.items():
            got = sum(p["answer"] == label for p in found)
            _need(got == count, f"{got} classify problems are {label}, not {count}")
    if request.rice_at_least:
        got = sum(p["rice"] for p in found)
        _need(got >= request.rice_at_least, f"only {got} classify problems use Rice's theorem, not at least {request.rice_at_least}")
    for family in request.families:
        _need(any(p["kind"] == "decide" and p["language"]["family"] == family for p in problems), f"no decide problem's language is of the {family} family")
    return problems


def _points_text(text: str) -> str:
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


def check_run(run_folder, request: Request, case: str) -> dict:
    run_folder = Path(run_folder)
    try:
        problems = check_files(run_folder / "workspace", request)
        check_handout(run_folder / "workspace", request, problems, case)
        lines = answer_lines(run_folder)
        _need(lines is not None, "the reply has no <answer> block")
        want = summary(problems, request.alphabet)
        _need(len(lines) == len(want), f"the answer has {len(lines)} lines, not {len(want)}")
        for got, line in zip(lines, want):
            _need(" ".join(got.split()) == line, f"got {got!r}, expected {line!r}")
    except Wrong as error:
        return {"correct": False, "reason": str(error)}
    return {"correct": True, "reason": f"all {len(request.problems)} problems, their keys, rubrics and the summary are right"}
