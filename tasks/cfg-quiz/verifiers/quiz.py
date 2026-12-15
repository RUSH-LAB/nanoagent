"""The cfg-quiz solver and checker, shared by every case.

A case is a `Request`: what the TA asked for, from the prompt's words and the case's starting files. `expected`
builds one right result from it with the skill's rules, and `check_run` judges a run against everything the skill's
output format states.
"""

import csv
import json
import re
from dataclasses import dataclass, field
from decimal import Decimal
from pathlib import Path

from grammar import EPS, Grammar, GrammarError, check_derivation, generate, is_cnf, is_variable, leftmost, mutants, parse, show, trees
from pumping import RELATIONS, member, words

FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"
PROBLEM = re.compile(r"\\begin\{problem\}\s*(?:\[([^\]]*)\]|\{([^}]*)\})(.*?)\\end\{problem\}", re.S)
LONGEST = {1: 16, 2: 10, 3: 7, 4: 6}
WRITE_FAMILIES = ("blocks", "counts", "palindromes")
KINDS = ("write", "cnf", "derive", "ambiguous")


@dataclass
class Request:
    """What the TA asked for: each problem's kind and points, in order."""

    alphabet: tuple[str, ...]
    problems: list[tuple[str, int]]
    # The most variables and productions a grammar in the key may have.
    max_variables: int = 12
    max_productions: int = 30
    # The TA's grammars for the cnf problems, in order.
    given_grammars: list[Grammar] = field(default_factory=list)
    # The TA's own write problems, as their languages, when the TA hands over a handout of their own.
    given: list[dict] | None = None
    handout: str | None = None
    # Wrong student grammars, per problem index, that the problem's rubric must catch.
    catch: dict[int, list[tuple[str, Grammar]]] = field(default_factory=dict)
    # An earlier set's languages, which no write problem may repeat.
    avoid: list[dict] = field(default_factory=list)
    # The TA's grammar every derive problem must use, and the string length each derive problem asks for.
    derive_grammar: Grammar | None = None
    derive_lengths: list[int] = field(default_factory=list)


class Wrong(Exception):
    pass


def _need(condition: bool, reason: str):
    if not condition:
        raise Wrong(reason)


def longest(alphabet) -> int:
    return LONGEST[len(alphabet)]


def language_set(language: dict, alphabet) -> set[str]:
    return {w for w in words(alphabet, longest(alphabet)) if member(language, w)}


# Reading the case's own files.


def read_grammars(path: Path, alphabet) -> list[Grammar]:
    """The grammars of a text file: blocks of rule lines, each block under a line that ends with a colon."""
    blocks, current = [], None
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip().endswith(":"):
            current = []
            blocks.append(current)
        elif "->" in line and current is not None:
            current.append(line.strip())
    return [parse(block, alphabet) for block in blocks]


def read_gradescope(path: Path, alphabet, columns: list[str]) -> dict[int, list[tuple[str, Grammar]]]:
    """Each column's student grammars, as (student, grammar), for the answers that are grammars at all."""
    answers: dict[int, list] = {index: [] for index in range(len(columns))}
    with path.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            for index, column in enumerate(columns):
                lines = [line.strip() for line in row[column].splitlines() if line.strip()]
                try:
                    answers[index].append((row["Name"], parse(lines, alphabet)))
                except GrammarError:
                    pass
    return answers


# Building one right result.


def _cond(coefficients, relation, constant):
    return {"coefficients": coefficients, "relation": relation, "constant": constant}


def write_catalog(alphabet):
    """(language, grammar lines) pairs, in a fixed order."""
    al = list(alphabet)
    x, y = al[0], al[1]
    if len(al) == 3:
        z = al[2]
        return [
            ({"alphabet": al, "family": "blocks", "blocks": [x, y, z], "conditions": [_cond([1, 1, -1], "=", 0)]}, [f"S -> {x}S{z} | B", f"B -> {y}B{z} | ε"]),
            ({"alphabet": al, "family": "blocks", "blocks": [x, y, z], "conditions": [_cond([1, 0, -1], "=", 0)]}, [f"S -> {x}S{z} | B", f"B -> {y}B | ε"]),
            ({"alphabet": al, "family": "blocks", "blocks": [x, y, z], "conditions": [_cond([1, -1, 0], "=", 0)]}, ["S -> TC", f"T -> {x}T{y} | ε", f"C -> {z}C | ε"]),
            ({"alphabet": al, "family": "blocks", "blocks": [x, y, z], "conditions": [_cond([1, -1, -1], "=", 0)]}, [f"S -> {x}S{z} | B", f"B -> {x}B{y} | ε"]),
            ({"alphabet": al, "family": "blocks", "blocks": [x, y, z], "conditions": [_cond([0, 1, -1], "=", 0)]}, ["S -> AT", f"A -> {x}A | ε", f"T -> {y}T{z} | ε"]),
        ]
    return [
        ({"alphabet": al, "family": "blocks", "blocks": [x, y], "conditions": [_cond([1, -1], "=", 0)]}, [f"S -> {x}S{y} | ε"]),
        ({"alphabet": al, "family": "palindromes", "even": False}, [f"S -> {x}S{x} | {y}S{y} | {x} | {y} | ε"]),
        ({"alphabet": al, "family": "counts", "conditions": [_cond([1, -1], "=", 0)]}, [f"S -> {x}S{y}S | {y}S{x}S | ε"]),
        ({"alphabet": al, "family": "blocks", "blocks": [x, y], "conditions": [_cond([2, -1], "=", 0)]}, [f"S -> {x}S{y}{y} | ε"]),
        ({"alphabet": al, "family": "palindromes", "even": True}, [f"S -> {x}S{x} | {y}S{y} | ε"]),
        ({"alphabet": al, "family": "blocks", "blocks": [x, y], "conditions": [_cond([1, -1], "<=", 0)]}, [f"S -> {x}S{y} | S{y} | ε"]),
        ({"alphabet": al, "family": "blocks", "blocks": [x, y, x], "conditions": [_cond([1, 0, -1], "=", 0)]}, [f"S -> {x}S{x} | B", f"B -> {y}B | ε"]),
        ({"alphabet": al, "family": "blocks", "blocks": [x, y], "conditions": [_cond([1, -1], "=", -1)]}, [f"S -> {x}S{y} | {y}"]),
    ]


def ambiguous_catalog(alphabet):
    x, y = alphabet[0], alphabet[1]
    return [
        [f"S -> SS | {x}"],
        [f"S -> {x}S | S{x} | {x}"],
        [f"S -> {x}S{y} | {x}S{y}{y} | ε"],
        ["S -> AB", f"A -> {x}A | ε", f"B -> {x}B | {y}"],
        [f"S -> {x}S{y}S | {y}S{x}S | ε"],
        [f"S -> {x}S | {x}S{y}S | ε"],
    ]


def cnf_catalog(alphabet):
    x, y = alphabet[0], alphabet[1]
    return [[f"S -> {x}S{y} | ε"], ["S -> ASA | aB".replace("a", x), "A -> B | S", f"B -> {y} | ε"], [f"S -> {x}S{x} | {y}S{y} | {x} | {y} | ε"]]


def leftmost_derivations(grammar: Grammar, target: str, want: int = 1) -> list[list[str]]:
    """Up to ``want`` different leftmost derivations of ``target``, one per parse tree."""
    return [leftmost(tree) for tree in trees(grammar, target, want)]


def to_cnf(grammar: Grammar, alphabet) -> Grammar:
    """Sipser's conversion: a new start variable, ε rules removed, unit rules removed, long rules and terminals split."""
    unused = [chr(c) for c in range(ord("A"), ord("Z") + 1) if chr(c) not in grammar.variables]
    start = unused.pop(0)
    rules = {start: {(grammar.start,)}}
    for variable, body in grammar.productions():
        rules.setdefault(variable, set()).add(body)
    nullable, changed = set(), True
    while changed:
        changed = False
        for variable, bodies in rules.items():
            if variable not in nullable and any(all(s in nullable for s in body) for body in bodies):
                nullable.add(variable)
                changed = True
    expanded = {}
    for variable, bodies in rules.items():
        out = set()
        for body in bodies:
            options = [""]
            for symbol in body:
                options = [o + symbol for o in options] + ([o for o in options] if symbol in nullable else [])
            out |= {tuple(o) for o in options if o}
        expanded[variable] = out
    if start in nullable:
        expanded[start].add(())
    units = {v: {v} for v in expanded}
    changed = True
    while changed:
        changed = False
        for v in expanded:
            for u in list(units[v]):
                for body in expanded[u]:
                    if len(body) == 1 and is_variable(body[0]) and body[0] not in units[v]:
                        units[v].add(body[0])
                        changed = True
    direct = {v: {b for u in units[v] for b in expanded[u] if not (len(b) == 1 and is_variable(b[0]))} for v in expanded}
    terminal_var, final = {}, {v: set() for v in direct}
    pair_var = {}

    def fresh():
        return unused.pop(0)

    for v, bodies in direct.items():
        for body in bodies:
            if len(body) <= 1:
                final[v].add(body)
                continue
            symbols = []
            for s in body:
                if not is_variable(s):
                    if s not in terminal_var:
                        terminal_var[s] = fresh()
                        final[terminal_var[s]] = {(s,)}
                    s = terminal_var[s]
                symbols.append(s)
            while len(symbols) > 2:
                tail = tuple(symbols[-2:])
                if tail not in pair_var:
                    pair_var[tail] = fresh()
                    final[pair_var[tail]] = {tail}
                symbols = symbols[:-2] + [pair_var[tail]]
            final[v].add(tuple(symbols))
    reachable, todo = {start}, [start]
    while todo:
        for body in final[todo.pop()]:
            for s in body:
                if is_variable(s) and s not in reachable:
                    reachable.add(s)
                    todo.append(s)
    order = [start] + sorted(v for v in final if v in reachable and v != start)
    return Grammar(start, tuple((v, tuple(sorted(final[v], key=lambda b: (len(b), b)))) for v in order if final[v]))


def rubric_strings(key: Grammar, target: set[str], catch, alphabet) -> list[str]:
    tests, n = [], longest(alphabet)
    wrongs = [generate(m, n) for _, m in mutants(key, alphabet)] + [generate(g, n) for _, g in catch]
    for wrong in wrongs:
        if wrong == target or any((t in wrong) != (t in target) for t in tests):
            continue
        tests.append(min(wrong ^ target, key=lambda w: (len(w), w)))
    return tests


def split_points(points: int, count: int) -> list:
    cents = points * 100
    shares = [cents // count + (1 if index < cents % count else 0) for index in range(count)]
    return [share // 100 if share % 100 == 0 else share / 100 for share in shares]


def _rubric(problem, key: Grammar, target: set[str], request: Request, index: int):
    tests = rubric_strings(key, target, request.catch.get(index, []), request.alphabet)
    problem["rubric"] = [{"string": w, "accept": w in target, "points": p} for w, p in zip(tests, split_points(problem["points"], len(tests)))]


def _fits(grammar: Grammar, request: Request) -> bool:
    return len(grammar.variables) <= request.max_variables and grammar.size <= request.max_productions


def _derivation_list(path):
    return [form if form else EPS for form in path]


def build_key(request: Request) -> list[dict]:
    alphabet = request.alphabet
    writes = list(write_catalog(alphabet))
    ambiguous = list(ambiguous_catalog(alphabet))
    cnfs = list(cnf_catalog(alphabet))
    given = list(request.given or [])
    given_grammars = list(request.given_grammars)
    lengths = list(request.derive_lengths)
    used: list[set] = [language_set(old, alphabet) for old in request.avoid]
    used_strings: set[str] = set()
    problems = []
    for index, (kind, points) in enumerate(request.problems):
        problem = {"kind": kind, "points": points}
        if kind == "write":
            if request.given is not None:
                language = given.pop(0)
                target = language_set(language, alphabet)
                lines = next(lines for lang, lines in writes if language_set(lang, alphabet) == target)
            else:
                for language, lines in writes:
                    target = language_set(language, alphabet)
                    if target not in used and _fits(parse(lines, alphabet), request):
                        writes.remove((language, lines))
                        break
                else:
                    raise RuntimeError("no language fits")
            key = parse(lines, alphabet)
            assert generate(key, longest(alphabet)) == target, lines
            used.append(target)
            problem.update(language=language, grammar=lines)
            _rubric(problem, key, target, request, index)
        elif kind == "cnf":
            source = given_grammars.pop(0) if given_grammars else parse(cnfs.pop(1), alphabet)
            key = to_cnf(source, alphabet)
            target = generate(source, longest(alphabet))
            assert generate(key, longest(alphabet)) == target and is_cnf(key) is None
            problem.update(given=show(source), grammar=show(key))
            _rubric(problem, source, target, request, index)
        elif kind == "derive":
            grammar = request.derive_grammar or parse(writes[0][1], alphabet)
            length = lengths.pop(0) if lengths else 6
            word = min((w for w in generate(grammar, length) if len(w) == length and w not in used_strings), key=lambda w: w)
            used_strings.add(word)
            path = leftmost_derivations(grammar, word)[0]
            problem.update(grammar=show(grammar), string=word, derivation=_derivation_list(path))
        else:
            for lines in ambiguous:
                grammar = parse(lines, alphabet)
                target = generate(grammar, longest(alphabet))
                if target in used:
                    continue
                found = next(
                    (paths for w in sorted(generate(grammar, 6), key=lambda w: (len(w), w)) if len(paths := leftmost_derivations(grammar, w, 2)) == 2),
                    None,
                )
                if found:
                    ambiguous.remove(lines)
                    used.append(target)
                    break
            problem.update(grammar=lines, string=found[0][-1], derivations=[_derivation_list(p) for p in found])
        problems.append(problem)
    return problems


def summary(problems: list[dict], alphabet) -> list[str]:
    lines = []
    for index, problem in enumerate(problems, 1):
        kind = problem["kind"]
        if kind == "write":
            target = language_set(problem["language"], alphabet)
            tail = f"{sum(len(w) <= 6 for w in target)} strings of length at most 6"
        elif kind == "cnf":
            tail = f"{parse(problem['grammar'], alphabet).size} rules"
        elif kind == "derive":
            tail = f"{len(problem['derivation']) - 1} steps"
        else:
            tail = f"witness length {len(problem['string'])}"
        lines.append(f"Problem {index}: {problem['points']} points, {tail}")
    return [*lines, f"Total: {sum(problem['points'] for problem in problems)} points"]


def handout_tex(problems: list[dict]) -> str:
    def text(p):
        rules = " \\\\\n".join(line.replace("->", "$\\to$").replace("ε", "$\\varepsilon$") for line in p.get("given", p.get("grammar", [])))
        if p["kind"] == "write":
            return "Give a context-free grammar for this language.\n" + f"% {json.dumps(p['language'])}"
        if p["kind"] == "cnf":
            return f"Convert this grammar to Chomsky normal form:\\\\\n{rules}"
        if p["kind"] == "derive":
            return f"Give a leftmost derivation of \\texttt{{{p['string']}}} in this grammar:\\\\\n{rules}"
        return f"Show that this grammar is ambiguous:\\\\\n{rules}"

    body = "".join(f"\\begin{{problem}}[{p['points']}]\n{text(p)}\n\\end{{problem}}\n\n" for p in problems)
    return (
        "\\documentclass{article}\n\\newenvironment{problem}[1][]{\\par\\medskip\\noindent\\textbf{Problem (#1 points).} }{\\par}\n"
        "\\begin{document}\n\\section*{Context-Free Grammars Quiz}\n\n" + body + "\\end{document}\n"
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


def _int(value, low, high) -> bool:
    return type(value) is int and low <= value <= high


def _string(value, alphabet, what: str, limit: int) -> str:
    _need(isinstance(value, str) and all(ch in alphabet for ch in value) and len(value) <= limit, f"{what} {value!r} is not a string over the alphabet of length at most {limit}")
    return value


def _grammar(value, request: Request, where: str) -> Grammar:
    try:
        grammar = parse(value, request.alphabet)
    except GrammarError as error:
        raise Wrong(f"{where} is not a grammar: {error}") from None
    _need(len(grammar.variables) <= request.max_variables, f"{where} has {len(grammar.variables)} variables, more than {request.max_variables}")
    _need(grammar.size <= request.max_productions, f"{where} has {grammar.size} productions, more than {request.max_productions}")
    return grammar


def _language(value, request: Request, where: str) -> dict:
    _need(isinstance(value, dict) and value.get("family") in WRITE_FAMILIES, f"{where}'s language family is not blocks, counts or palindromes")
    family = value["family"]
    keys = {"blocks": {"alphabet", "family", "blocks", "conditions"}, "counts": {"alphabet", "family", "conditions"}, "palindromes": {"alphabet", "family", "even"}}[family]
    _need(set(value) == keys, f"{where}'s {family} language does not have exactly the fields {sorted(keys)}")
    _need(value["alphabet"] == list(request.alphabet), f"{where}'s alphabet is {value['alphabet']!r}, not {list(request.alphabet)!r}")
    if family == "palindromes":
        _need(isinstance(value["even"], bool), f"{where}'s even is not true or false")
        return value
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


def _points(value, where: str) -> Decimal:
    if type(value) is int:
        value = Decimal(value)
    _need(isinstance(value, Decimal) and value > 0 and value == value.quantize(Decimal("0.01")), f"{where} points {value!r} are not a positive number with at most two decimals")
    return value


FIELDS = {
    "write": {"kind", "points", "language", "grammar", "rubric"},
    "cnf": {"kind", "points", "given", "grammar", "rubric"},
    "derive": {"kind", "points", "grammar", "string", "derivation"},
    "ambiguous": {"kind", "points", "grammar", "string", "derivations"},
}


def _check_rubric(problem, key: Grammar, target: set[str], request: Request, index: int, where: str, mutated: str = "its grammar"):
    n = longest(request.alphabet)
    rubric = problem["rubric"]
    _need(isinstance(rubric, list) and rubric, f"{where}'s rubric is not a nonempty list")
    tests, total = [], Decimal(0)
    for item in rubric:
        _need(isinstance(item, dict) and set(item) == {"string", "accept", "points"}, f"{where} has a rubric entry without exactly string, accept and points")
        test = "" if item["string"] == EPS else _string(item["string"], request.alphabet, f"{where}'s rubric string", n)
        _need(test not in tests, f"{where}'s rubric lists {test!r} twice")
        _need(item["accept"] is (test in target), f"{where}'s rubric says {test!r} is {'in' if item['accept'] else 'not in'} the language, but it is {'' if test in target else 'not '}")
        total += _points(item["points"], f"{where}'s rubric string {test!r}")
        tests.append(test)
    _need(total == problem["points"], f"{where}'s rubric points add up to {total}, not {problem['points']}")
    for mistake, changed in mutants(key, request.alphabet):
        wrong = generate(changed, n)
        if wrong != target:
            _need(any((t in wrong) != (t in target) for t in tests), f"{where}'s rubric misses the mistake of {mistake} in {mutated}")
    for student, grammar in request.catch.get(index, []):
        wrong = generate(grammar, n)
        if wrong != target:
            _need(any((t in wrong) != (t in target) for t in tests), f"{where}'s rubric misses {student}'s wrong grammar")


def check_problem(problem, index: int, request: Request):
    """What the problem must differ from the others in: its language (as a set of short strings), or its string."""
    where = f"problem {index + 1}"
    kind, points = request.problems[index]
    _need(isinstance(problem, dict) and problem.get("kind") == kind, f"{where} is not a {kind} problem")
    _need(set(problem) == FIELDS[kind], f"{where} does not have exactly the fields {sorted(FIELDS[kind])}")
    _need(type(problem["points"]) is int and problem["points"] == points, f"{where} is worth {problem['points']!r} points, not {points}")
    alphabet, n = request.alphabet, longest(request.alphabet)
    if kind == "write":
        language = _language(problem["language"], request, where)
        target = language_set(language, alphabet)
        _need(target and len(target) < sum(len(alphabet) ** k for k in range(n + 1)), f"{where}'s language has no strings or every string up to length {n}")
        if request.given is not None:
            fact = language_set(request.given[index], alphabet)
            word = min(target ^ fact, key=lambda w: (len(w), w)) if target != fact else None
            _need(word is None, f"{where}'s language is not the TA's problem {index + 1}: they differ on {word!r}")
        key = _grammar(problem["grammar"], request, f"{where}'s grammar")
        generated = generate(key, n)
        word = min(generated ^ target, key=lambda w: (len(w), w)) if generated != target else None
        _need(word is None, f"{where}'s grammar is wrong on {word!r}: the language {'has' if word in target else 'does not have'} it")
        _check_rubric(problem, key, target, request, index, where)
        return target
    if kind == "cnf":
        source = _grammar(problem["given"], request, f"{where}'s given grammar")
        if request.given_grammars:
            fact = generate(request.given_grammars[index - sum(1 for k, _ in request.problems[:index] if k != "cnf")], n)
            _need(generate(source, n) == fact, f"{where}'s given grammar is not the TA's grammar for it")
        else:
            _need(is_cnf(source) is not None, f"{where}'s given grammar is already in Chomsky normal form")
        key = _grammar(problem["grammar"], request, f"{where}'s grammar")
        reason = is_cnf(key)
        _need(reason is None, f"{where}'s grammar is not in Chomsky normal form: {reason}")
        target, generated = generate(source, n), generate(key, n)
        word = min(generated ^ target, key=lambda w: (len(w), w)) if generated != target else None
        _need(word is None, f"{where}'s grammar is wrong on {word!r}: the given grammar {'generates' if word in target else 'does not generate'} it")
        _check_rubric(problem, source, target, request, index, where, "the given grammar")
        return target
    grammar = _grammar(problem["grammar"], request, f"{where}'s grammar")
    if kind == "derive":
        if request.derive_grammar is not None:
            _need(set(grammar.productions()) == set(request.derive_grammar.productions()) and grammar.start == request.derive_grammar.start, f"{where}'s grammar is not the TA's grammar")
        word = _string(problem["string"], alphabet, f"{where}'s string", 40)
        if request.derive_lengths:
            _need(len(word) == request.derive_lengths[index], f"{where}'s string has length {len(word)}, not {request.derive_lengths[index]}")
        reason = check_derivation(grammar, problem["derivation"], word, alphabet)
        _need(reason is None, f"{where}'s derivation is not a leftmost derivation of {word!r}: {reason}")
        return ("string", word)
    word = _string(problem["string"], alphabet, f"{where}'s string", 40)
    derivations = problem["derivations"]
    _need(isinstance(derivations, list) and len(derivations) == 2, f"{where} does not give exactly two derivations")
    for number, steps in enumerate(derivations, 1):
        reason = check_derivation(grammar, steps, word, alphabet)
        _need(reason is None, f"{where}'s derivation {number} is not a leftmost derivation of {word!r}: {reason}")
    _need(["".join(s.split()).replace(EPS, "") for s in derivations[0]] != ["".join(s.split()).replace(EPS, "") for s in derivations[1]], f"{where}'s two derivations are the same")
    return generate(grammar, n)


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
    old = [language_set(language, request.alphabet) for language in request.avoid]
    seen: list[tuple[str, object]] = []
    for index, problem in enumerate(problems):
        result = check_problem(problem, index, request)
        kind = problem["kind"]
        where = f"problem {index + 1}"
        group = "string" if kind == "derive" else "ambiguous" if kind == "ambiguous" else "language"
        _need((group, result) not in seen, f"{where} has the same {'string' if group == 'string' else 'language'} as an earlier problem")
        if kind == "write":
            _need(result not in old, f"{where} has the same language as a problem of the earlier set")
        seen.append((group, result))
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
    return {"correct": True, "reason": f"all {len(request.problems)} problems, their keys, rubrics and the summary are right"}
