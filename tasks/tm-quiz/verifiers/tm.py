"""Single-tape deterministic Turing machines in Sipser's model, the functions the quiz asks machines to compute,
and the properties of machines its classification problems ask about.

The tape is infinite to the right; the head starts on the input's first cell (on a blank for the empty input) and
stays put when told to move left on the first cell. A transition is (next state, symbol written, "L" or "R"); a
missing transition sends the machine to its reject state in one step, the tape and head unchanged.
"""

import xml.etree.ElementTree as ET
from dataclasses import dataclass
from itertools import product

BLANK = "_"
STEP_LIMIT = 1000
# The longest inputs machines are run on, by the number of input symbols.
INPUT_BOUND = {1: 12, 2: 6, 3: 6}


@dataclass(frozen=True)
class Machine:
    states: tuple[str, ...]
    start: str
    accept: str
    reject: str
    input: tuple[str, ...]
    tape: tuple[str, ...]
    # (state, symbol) -> (next state, write, move)
    delta: dict

    @property
    def transitions(self) -> int:
        return len(self.delta)


def bound(alphabet) -> int:
    return INPUT_BOUND[len(alphabet)]


def inputs(alphabet, longest: int | None = None):
    longest = bound(alphabet) if longest is None else longest
    for n in range(longest + 1):
        for letters in product(alphabet, repeat=n):
            yield "".join(letters)


def run(machine: Machine, word: str, limit: int = STEP_LIMIT, trace: bool = False):
    """(outcome, steps, tape, configurations): outcome "accept", "reject" or "loop" (still running after ``limit``
    steps). The tape is a list of cells; configurations (only with ``trace``) are (left, state, right) triples."""
    tape = list(word) or [BLANK]
    head, state, steps = 0, machine.start, 0
    configs = []

    def snapshot():
        last = max((i for i, c in enumerate(tape) if c != BLANK), default=-1)
        configs.append(("".join(tape[:head]), state, "".join(tape[head : last + 1])))

    if trace:
        snapshot()
    delta = machine.delta
    while state not in (machine.accept, machine.reject):
        if steps == limit:
            return "loop", steps, tape, configs
        move = delta.get((state, tape[head]))
        steps += 1
        if move is None:
            state = machine.reject
        else:
            state, tape[head], direction = move
            if direction == "R":
                head += 1
                if head == len(tape):
                    tape.append(BLANK)
            elif head > 0:
                head -= 1
        if trace:
            snapshot()
    return ("accept" if state == machine.accept else "reject"), steps, tape, configs


def output(tape: list[str]) -> str:
    """What the tape holds: its cells from the first one up to the last non-blank."""
    last = max((i for i, c in enumerate(tape) if c != BLANK), default=-1)
    return "".join(tape[: last + 1])


def from_json(value) -> Machine:
    """A Machine from the skill's JSON; ValueError with the reason if it is not one."""
    keys = {"states", "start", "accept", "reject", "input", "tape", "transitions"}
    if not isinstance(value, dict) or set(value) != keys:
        raise ValueError(f"it does not have exactly the fields {sorted(keys)}")
    states = value["states"]
    if not (isinstance(states, list) and states and all(isinstance(s, str) and s for s in states) and len(set(states)) == len(states)):
        raise ValueError("its states are not distinct names")
    for field in ("start", "accept", "reject"):
        if value[field] not in states:
            raise ValueError(f"its {field} state {value[field]!r} is not one of its states")
    if value["accept"] == value["reject"]:
        raise ValueError("its accept and reject states are the same")
    alphabet, tape = value["input"], value["tape"]
    if not (isinstance(alphabet, list) and all(isinstance(s, str) and len(s) == 1 and s != BLANK for s in alphabet)):
        raise ValueError("its input is not a list of one-character symbols other than _")
    if not (isinstance(tape, list) and all(isinstance(s, str) and len(s) == 1 for s in tape) and len(set(tape)) == len(tape)):
        raise ValueError("its tape is not a list of different one-character symbols")
    if not set(alphabet) | {BLANK} <= set(tape):
        raise ValueError("its tape symbols do not include every input symbol and _")
    table = value["transitions"]
    if not isinstance(table, dict) or not set(table) <= set(states):
        raise ValueError("its transitions are not an object keyed by its states")
    delta = {}
    for state, row in table.items():
        if state in (value["accept"], value["reject"]) and row:
            raise ValueError(f"its halting state {state} has transitions")
        if not isinstance(row, dict) or not set(row) <= set(tape):
            raise ValueError(f"state {state}'s transitions are not keyed by tape symbols")
        for symbol, move in row.items():
            if not (isinstance(move, list) and len(move) == 3 and move[0] in states and move[1] in tape and move[2] in ("L", "R")):
                raise ValueError(f'state {state} on {symbol} is not [next state, tape symbol, "L" or "R"]')
            delta[(state, symbol)] = tuple(move)
    return Machine(tuple(states), value["start"], value["accept"], value["reject"], tuple(alphabet), tuple(tape), delta)


def to_json(machine: Machine) -> dict:
    table = {state: {} for state in machine.states}
    for (state, symbol), move in machine.delta.items():
        table[state][symbol] = list(move)
    return {
        "states": list(machine.states),
        "start": machine.start,
        "accept": machine.accept,
        "reject": machine.reject,
        "input": list(machine.input),
        "tape": list(machine.tape),
        "transitions": {state: row for state, row in table.items() if row},
    }


def read_jflap(path, alphabet) -> Machine:
    """A JFLAP .jff Turing machine (one final state, moves L and R, an empty read or write meaning a blank)."""
    automaton = ET.parse(path).getroot().find("automaton")
    names, start, final = {}, None, None
    for state in automaton.findall("state"):
        names[state.get("id")] = state.get("name")
        if state.find("initial") is not None:
            start = state.get("name")
        if state.find("final") is not None:
            final = state.get("name")
    delta, tape = {}, set(alphabet) | {BLANK}
    for t in automaton.findall("transition"):
        read, write = t.findtext("read") or BLANK, t.findtext("write") or BLANK
        tape |= {read, write}
        delta[(names[t.findtext("from")], read)] = (names[t.findtext("to")], write, t.findtext("move"))
    reject = "reject"
    states = tuple(names.values()) + (reject,)
    return Machine(states, start, final, reject, tuple(alphabet), tuple(sorted(tape)), delta)


def mutants(machine: Machine):
    """Every machine one mistake away, with a description: in the skill's list of mistakes."""
    for (state, symbol), (target, write, move) in machine.delta.items():
        where = f"{state} on {symbol}"

        def changed(new):
            delta = dict(machine.delta)
            if new is None:
                del delta[(state, symbol)]
            else:
                delta[(state, symbol)] = new
            return Machine(machine.states, machine.start, machine.accept, machine.reject, machine.input, machine.tape, delta)

        yield f"{where} left out", changed(None)
        for other in machine.states:
            if other != target:
                yield f"{where} going to {other}", changed((other, write, move))
        for other in machine.tape:
            if other != write:
                yield f"{where} writing {other}", changed((target, other, move))
        yield f"{where} moving {'L' if move == 'R' else 'R'}", changed((target, write, "L" if move == "R" else "R"))


# Functions to compute.

FUNCTIONS = {
    "unary_add": (("1", "+"), "the sum of two unary numbers 1^m+1^n, as 1^(m+n)"),
    "unary_double": (("1",), "a unary number 1^n doubled, as 1^(2n)"),
    "unary_monus": (("1", "-"), "1^m-1^n as 1^(m-n), or nothing when n > m"),
    "binary_increment": (("0", "1"), "a binary number plus one, keeping its width unless it overflows"),
    "copy": (("a", "b"), "a string w over a and b written as w#w"),
    "reverse": (("a", "b"), "a string over a and b reversed"),
}


def domain(function: str, alphabet) -> list[str]:
    """The inputs up to the bound a machine for the function is run on."""
    longest = bound(alphabet)
    if function in ("unary_add", "unary_monus"):
        sign = alphabet[1]
        return [w for w in inputs(alphabet, longest) if w.count(sign) == 1 and set(w.replace(sign, "")) <= {"1"}]
    if function == "binary_increment":
        return [w for w in inputs(alphabet, longest) if w]
    return list(inputs(alphabet, longest))


def compute(function: str, word: str) -> str:
    if function == "unary_add":
        return "1" * word.count("1")
    if function == "unary_double":
        return "1" * (2 * len(word))
    if function == "unary_monus":
        m, n = (len(part) for part in word.split("-"))
        return "1" * max(m - n, 0)
    if function == "binary_increment":
        result = bin(int(word, 2) + 1)[2:]
        return result.rjust(len(word), "0")
    if function == "copy":
        return f"{word}#{word}"
    return word[::-1]


# Properties of machines.

PROPERTIES = {
    # name: (fields, semantic, answer)
    "states_at_most": (("k",), False, "decidable"),
    "states_even": ((), False, "decidable"),
    "halts_within": (("input", "steps"), False, "decidable"),
    "halts_on": (("input",), False, "semi-decidable"),
    "rejects": (("input",), False, "semi-decidable"),
    "accepts": (("input",), True, "semi-decidable"),
    "accepts_at_least": (("k",), True, "semi-decidable"),
    "accepts_at_most": (("k",), True, "neither"),
    "language_finite": ((), True, "neither"),
    "language_infinite": ((), True, "neither"),
    "language_all": ((), True, "neither"),
}


def classify(prop: dict) -> tuple[str, bool]:
    """(answer, whether Rice's theorem applies) for a property in the skill's catalog."""
    name = prop["name"]
    _, semantic, answer = PROPERTIES[name]
    if name == "accepts_at_least" and prop["k"] == 0:
        return "decidable", False
    return answer, semantic


def empty_language(machine: Machine) -> bool:
    """Whether the machine's table plainly never reaches its accept state."""
    seen, todo = {machine.start}, [machine.start]
    while todo:
        state = todo.pop()
        for (source, _), (target, _, _) in machine.delta.items():
            if source == state and target not in seen:
                seen.add(target)
                todo.append(target)
    return machine.accept not in seen


def every_string(machine: Machine) -> bool:
    """Whether the start state plainly goes to accept on every input symbol and on the blank."""
    return all(machine.delta.get((machine.start, s), (None,))[0] == machine.accept for s in (*machine.input, BLANK))


def holds_for(prop: dict, language: str) -> bool:
    """Whether a property of the language holds for the empty language ("empty") or every string ("all")."""
    name = prop["name"]
    everything = language == "all"
    return {
        "accepts": everything,
        "accepts_at_least": everything or prop.get("k") == 0,
        "accepts_at_most": not everything,
        "language_finite": not everything,
        "language_infinite": everything,
        "language_all": everything,
    }[name]


def same_machine(one: Machine, other: Machine) -> bool:
    """Whether two machines are the same up to the names of their states, a transition to the reject state
    counting the same as a missing one."""
    pairs, todo = {one.start: other.start}, [one.start]
    if (one.start in (one.accept, one.reject)) or (other.start in (other.accept, other.reject)):
        return (one.start == one.accept) == (other.start == other.accept)
    symbols = set(one.tape) | set(other.tape)
    while todo:
        a = todo.pop()
        b = pairs[a]
        for symbol in symbols:
            ma, mb = one.delta.get((a, symbol)), other.delta.get((b, symbol))
            if ma is not None and ma[0] == one.reject:
                ma = None
            if mb is not None and mb[0] == other.reject:
                mb = None
            if (ma is None) != (mb is None):
                return False
            if ma is None:
                continue
            (ta, wa, da), (tb, wb, db) = ma, mb
            if wa != wb or da != db:
                return False
            kinds = ("accept" if ta == one.accept else "state", "accept" if tb == other.accept else "state")
            if kinds[0] != kinds[1]:
                return False
            if kinds[0] == "accept":
                continue
            if ta in pairs:
                if pairs[ta] != tb:
                    return False
            else:
                if tb in pairs.values():
                    return False
                pairs[ta] = tb
                todo.append(ta)
    return True
