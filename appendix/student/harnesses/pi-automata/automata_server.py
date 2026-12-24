"""An MCP server of automata and computability tools: languages, DFAs, regexes, grammars, the pumping game and
Turing machines, built and compared exactly (or on every string up to a stated length where that is the most code
can do). Standard library only.

MCP over stdio is JSON-RPC 2.0, one message per line: the harness starts this program and writes requests to its
stdin, and it answers each on stdout. It answers initialize, tools/list, tools/call and ping, and ignores
notifications (messages with no id).

A "subject" names a language in one of these forms, each over the "alphabet" given beside it:
  {"language": <a description>}   conditions {"alphabet", "match", "conditions"} or a family {"alphabet", "family", ...}
  {"dfa": {"states", "start", "accept", "transitions"}}
  {"regex": "<regex in course notation: | * + ( ) ε ∅>"}
  {"grammar": ["S -> aSb | ε", ...]}
  {"tm": {"states", "start", "accept", "reject", "input", "tape", "transitions"}}
"""

import json
import sys
from itertools import product

import automata
import grammar as cfg
import pumping
import regexes
import tm

# How far languages that code cannot compare exactly are compared: every string up to this length.
BOUND = {1: 16, 2: 10, 3: 7, 4: 6}
LIMIT_STRINGS = 300


class ToolError(ValueError):
    pass


def words(alphabet, longest):
    for n in range(longest + 1):
        for letters in product(alphabet, repeat=n):
            yield "".join(letters)


def dfa_from_json(value, alphabet) -> automata.Dfa:
    try:
        states, table = value["states"], value["transitions"]
        return automata.from_table(tuple(alphabet), value["start"], value["accept"], {s: table[s] for s in states})
    except (KeyError, TypeError) as error:
        raise ToolError(f"not a DFA in the form states/start/accept/transitions: {error}") from None


def dfa_to_json(dfa: automata.Dfa) -> dict:
    name = [f"q{s}" for s in range(dfa.size)]
    return {
        "states": name,
        "start": name[dfa.start],
        "accept": [name[s] for s in sorted(dfa.accept)],
        "transitions": {name[s]: {c: name[dfa.delta[s][c]] for c in dfa.alphabet} for s in range(dfa.size)},
    }


class Subject:
    """A language: a DFA when it is regular in form, else a membership test (and, for a TM, its runs)."""

    def __init__(self, value, alphabet):
        if not isinstance(value, dict) or len(value) != 1:
            raise ToolError("a subject is an object with exactly one of language, dfa, regex, grammar, tm")
        ((self.kind, body),) = value.items()
        self.alphabet = tuple(alphabet)
        self.dfa = None
        self.grammar = None
        self.machine = None
        try:
            if self.kind == "dfa":
                self.dfa = dfa_from_json(body, alphabet)
            elif self.kind == "regex":
                self.dfa = regexes.regex_dfa(body, alphabet)
            elif self.kind == "language" and "conditions" in body and "family" not in body:
                self.dfa = automata.language_dfa(body)
            elif self.kind == "language":
                self.description = body
            elif self.kind == "grammar":
                self.grammar = cfg.parse(body, alphabet)
            elif self.kind == "tm":
                self.machine = tm.from_json(body)
            else:
                raise ToolError(f"unknown subject {self.kind}")
        except (regexes.RegexError, cfg.GrammarError, ValueError, KeyError, TypeError) as error:
            raise ToolError(f"cannot read the {self.kind}: {error}") from None
        self._sets = {}

    def member(self, word: str) -> bool:
        if self.dfa is not None:
            return self.dfa.run(word)
        if self.kind == "language":
            return pumping.member(self.description, word)
        if self.machine is not None:
            return tm.run(self.machine, word)[0] == "accept"
        return word in self.set(len(word))

    def set(self, longest: int) -> set[str]:
        if longest not in self._sets:
            if self.grammar is not None:
                self._sets[longest] = cfg.generate(self.grammar, longest)
            else:
                self._sets[longest] = {w for w in words(self.alphabet, longest) if self.member(w)}
        return self._sets[longest]


def bound(alphabet) -> int:
    return BOUND.get(len(alphabet), 6)


def compare(args):
    alphabet = args["alphabet"]
    a, b = Subject(args["a"], alphabet), Subject(args["b"], alphabet)
    if a.dfa is not None and b.dfa is not None:
        word = automata.difference(a.dfa, b.dfa)
        if word is None:
            return {"equal": True, "exact": True}
        return {"equal": False, "exact": True, "shortest_difference": word, "in_a": a.dfa.run(word), "in_b": b.dfa.run(word)}
    n = args.get("max_length") or bound(alphabet)
    diff = a.set(n) ^ b.set(n)
    if not diff:
        return {"equal": True, "exact": False, "compared_up_to_length": n}
    word = min(diff, key=lambda w: (len(w), w))
    return {"equal": False, "exact": False, "compared_up_to_length": n, "shortest_difference": word, "in_a": a.member(word), "in_b": b.member(word)}


def minimal(args):
    s = Subject(args["subject"], args["alphabet"])
    if s.dfa is None:
        raise ToolError("only a dfa, regex or condition language has a minimal DFA here")
    m = automata.minimize(s.dfa)
    return {
        "states": m.size,
        "dfa": dfa_to_json(m),
        "access_strings": automata.access_strings(m),
        "note": "access_strings has one shortest string reaching each state; they are pairwise distinguishable, a fooling set",
    }


def list_strings(args):
    s = Subject(args["subject"], args["alphabet"])
    n = args.get("max_length", 6)
    found = sorted(s.set(n), key=lambda w: (len(w), w))
    return {"count": len(found), "strings": found[:LIMIT_STRINGS], "truncated": len(found) > LIMIT_STRINGS, "max_length": n}


def _cover(differs, candidates, catch_list):
    """Test strings, shortest first, so that each wrong version in catch_list differs from the key on one of them."""
    tests = []
    for label, wrong in catch_list:
        if any(differs(wrong, t) for t in tests):
            continue
        hit = next((w for w in candidates if differs(wrong, w)), None)
        if hit is not None:
            tests.append(hit)
    return tests


def rubric_tests(args):
    """Test strings catching every one-mistake version of a key, as the quiz skills define one-mistake versions."""
    alphabet, kind = tuple(args["alphabet"]), args["kind"]
    extra = [Subject(x, alphabet) for x in args.get("also_catch", [])]
    if kind in ("dfa", "regex"):
        if kind == "dfa":
            key = dfa_from_json(args["key"], alphabet)
            wrongs = [m for _, m in automata_mutants(key)]
            target = key
        else:
            node = regexes.parse(args["key"], alphabet)
            target = regexes.to_dfa(node, alphabet)
            wrongs = [regexes.to_dfa(m, alphabet) for _, m in regexes.mutants(node, alphabet)]
        wrongs += [x.dfa if x.dfa is not None else None for x in extra]
        tests = []
        for wrong in wrongs:
            if wrong is None or any(wrong.run(t) != target.run(t) for t in tests):
                continue
            word = automata.difference(target, wrong)
            if word is not None:
                tests.append(word)
        return {"tests": [{"string": t, "accept": target.run(t)} for t in tests]}
    if kind == "grammar":
        key = cfg.parse(args["key"], alphabet)
        n = args.get("max_length") or bound(alphabet)
        target = cfg.generate(key, n)
        wrong_sets = [cfg.generate(m, n) for _, m in cfg.mutants(key, alphabet)] + [x.set(n) for x in extra]
        tests = []
        for wrong in wrong_sets:
            if wrong == target or any((t in wrong) != (t in target) for t in tests):
                continue
            tests.append(min(wrong ^ target, key=lambda w: (len(w), w)))
        return {"tests": [{"string": t, "accept": t in target} for t in tests], "compared_up_to_length": n}
    if kind == "tm_decide":
        key = tm.from_json(args["key"])
        judged = list(tm.inputs(alphabet))
        truth = {w: tm.run(key, w)[0] == "accept" for w in judged}
        wrongs = [m for _, m in tm.mutants(key)] + [x.machine for x in extra if x.machine is not None]
        tests = _cover(lambda m, w: (tm.run(m, w)[0] == "accept") != truth[w], judged, [("", m) for m in wrongs])
        return {"tests": [{"input": t, "accept": truth[t]} for t in tests]}
    if kind == "tm_compute":
        key, function = tm.from_json(args["key"]), args["function"]
        judged = tm.domain(function, tm.FUNCTIONS[function][0])
        want = {w: tm.compute(function, w) for w in judged}

        def wrong_on(m, w):
            result, _, tape, _ = tm.run(m, w)
            return result != "accept" or tm.output(tape) != want[w]

        tests = _cover(wrong_on, judged, [("", m) for _, m in tm.mutants(key)])
        return {"tests": [{"input": t, "output": want[t]} for t in tests]}
    raise ToolError("kind is one of dfa, regex, grammar, tm_decide, tm_compute")


def automata_mutants(dfa):
    """One-mistake versions of a DFA: a transition sent elsewhere, or a state's accepting flipped."""
    yield from automata.mutants(dfa)


def pumping_game(args):
    language = args["language"]
    if "pitfall" in args:
        reason = pumping.refutes(language, args["pitfall"])
        return {"refutation_holds": reason is None, "reason": reason}
    loss = pumping.first_loss(language, args["strategy"])
    if loss is None:
        return {"wins": True, "checked": f"every p from 1 to {pumping.LARGEST_P} and every split"}
    p, how = loss
    out = {"wins": False, "p": p, "how": how[0]}
    if how[0] == "split":
        out.update(x=how[1], y=how[2])
    else:
        out["string"] = how[1]
    return out


def derivations(args):
    g = cfg.parse(args["grammar"], args["alphabet"])
    found = cfg.trees(g, args["string"], args.get("count", 2))
    return {"found": len(found), "leftmost_derivations": [cfg.leftmost(t) for t in found]}


def run_tm(args):
    machine = tm.from_json(args["machine"])
    out = []
    for word in args["inputs"]:
        result, steps, tape, configs = tm.run(machine, word, trace=args.get("trace", False))
        item = {"input": word, "result": result, "steps": steps, "tape": tm.output(tape)}
        if args.get("trace"):
            item["configurations"] = [{"left": a, "state": b, "right": c} for a, b, c in configs]
        out.append(item)
    return {"runs": out}


def judge_tm(args):
    """Whether a machine decides a language on every judged input, or computes a function on its domain."""
    machine = tm.from_json(args["machine"])
    if "function" in args:
        f = args["function"]
        for w in tm.domain(f, tm.FUNCTIONS[f][0]):
            result, _, tape, _ = tm.run(machine, w)
            if result != "accept" or tm.output(tape) != tm.compute(f, w):
                return {"correct": False, "input": w, "result": result, "tape": tm.output(tape), "want": tm.compute(f, w)}
        return {"correct": True}
    language = Subject(args["language"], machine.input)
    for w in tm.inputs(machine.input):
        result = tm.run(machine, w)[0]
        if result == "loop" or (result == "accept") != language.member(w):
            return {"correct": False, "input": w, "result": result, "in_language": language.member(w)}
    return {"correct": True, "checked_up_to_length": tm.bound(machine.input), "step_limit": tm.STEP_LIMIT}


SUBJECT = {"type": "object", "description": "one of {language}, {dfa}, {regex}, {grammar}, {tm}"}
ALPHABET = {"type": "array", "items": {"type": "string"}}
TOOLS = {
    "compare_languages": (
        compare,
        "Compare two languages. Exact for DFAs, regexes and condition languages; otherwise on every string up to "
        "max_length (default 10 over two symbols). Returns equal, and else the shortest string in exactly one.",
        {"a": SUBJECT, "b": SUBJECT, "alphabet": ALPHABET, "max_length": {"type": "integer"}},
        ["a", "b", "alphabet"],
    ),
    "minimal_dfa": (
        minimal,
        "The minimal complete DFA of a regular subject (dfa, regex or condition language): its state count, the DFA, and one access string per state (a fooling set).",
        {"subject": SUBJECT, "alphabet": ALPHABET},
        ["subject", "alphabet"],
    ),
    "list_strings": (
        list_strings,
        "The strings of a subject up to max_length (default 6): how many, and the first 300.",
        {"subject": SUBJECT, "alphabet": ALPHABET, "max_length": {"type": "integer"}},
        ["subject", "alphabet"],
    ),
    "rubric_tests": (
        rubric_tests,
        "Test strings that catch every one-mistake version of a key, as the quiz skills define them, plus every "
        "wrong answer in also_catch (subjects). kind: dfa (key a DFA), regex (key a regex), grammar (key rule lines), "
        "tm_decide (key a TM), tm_compute (key a TM and function). Returns the tests with their right answers.",
        {"kind": {"type": "string"}, "key": {}, "alphabet": ALPHABET, "function": {"type": "string"}, "also_catch": {"type": "array", "items": SUBJECT}, "max_length": {"type": "integer"}},
        ["kind", "key", "alphabet"],
    ),
    "pumping_game": (
        pumping_game,
        "Play the pumping game for a language description (family form): with strategy {string, pump}, whether it wins "
        "for every p from 1 to 8 and every split, else the first p and how it loses; with pitfall {string, pump, p, x, y}, "
        "whether its refutation holds.",
        {"language": {"type": "object"}, "strategy": {"type": "object"}, "pitfall": {"type": "object"}},
        ["language"],
    ),
    "derivations": (
        derivations,
        "Up to count (default 2) different leftmost derivations of a string in a grammar, one per parse tree: two show the grammar is ambiguous.",
        {"grammar": {"type": "array", "items": {"type": "string"}}, "alphabet": ALPHABET, "string": {"type": "string"}, "count": {"type": "integer"}},
        ["grammar", "alphabet", "string"],
    ),
    "run_tm": (
        run_tm,
        "Run a Turing machine (Sipser model, 1000-step limit) on inputs: result, steps, tape, and with trace the configurations (left, state, right).",
        {"machine": {"type": "object"}, "inputs": {"type": "array", "items": {"type": "string"}}, "trace": {"type": "boolean"}},
        ["machine", "inputs"],
    ),
    "judge_tm": (
        judge_tm,
        "Check a Turing machine on every judged input: that it decides a language (give language, a subject) or "
        "computes a function (give function). Returns correct, or the first input it gets wrong.",
        {"machine": {"type": "object"}, "language": SUBJECT, "function": {"type": "string"}},
        ["machine"],
    ),
}


def answer(request: dict) -> dict:
    method, params = request["method"], request.get("params") or {}
    if method == "initialize":
        return {"protocolVersion": params.get("protocolVersion", "2025-06-18"), "capabilities": {"tools": {}}, "serverInfo": {"name": "automata", "version": "1.0.0"}}
    if method == "ping":
        return {}
    if method == "tools/list":
        return {"tools": [{"name": name, "description": text, "inputSchema": {"type": "object", "properties": props, "required": required}} for name, (_, text, props, required) in TOOLS.items()]}
    if method == "tools/call" and params.get("name") in TOOLS:
        function = TOOLS[params["name"]][0]
        try:
            text, failed = json.dumps(function(params.get("arguments") or {}), ensure_ascii=False), False
        except (ToolError, ValueError, KeyError, TypeError, IndexError, regexes.RegexError, cfg.GrammarError) as error:
            text, failed = f"error: {type(error).__name__}: {error}", True
        return {"content": [{"type": "text", "text": text}], "isError": failed}
    raise LookupError(method)


for line in sys.stdin:
    request = json.loads(line)
    if "id" not in request:
        continue
    try:
        reply = {"jsonrpc": "2.0", "id": request["id"], "result": answer(request)}
    except LookupError as error:
        reply = {"jsonrpc": "2.0", "id": request["id"], "error": {"code": -32601, "message": f"no method {error}"}}
    print(json.dumps(reply), flush=True)
