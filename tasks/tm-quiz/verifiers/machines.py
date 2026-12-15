"""Reference machines: one right machine for each language and function the solver uses, written as rule lists."""

from tm import BLANK, Machine

_ = BLANK


def build(rules, alphabet, extra=(), start="q0") -> Machine:
    """A machine from (state, read, next, write, move) rules; its accept and reject states are qa and qr."""
    states = [start]
    for state, _read, target, _write, _move in rules:
        for s in (state, target):
            if s not in states and s not in ("qa", "qr"):
                states.append(s)
    states += ["qa", "qr"]
    tape = list(alphabet) + [s for s in extra if s not in alphabet] + [BLANK]
    delta = {(state, read): (target, write, move) for state, read, target, write, move in rules}
    return Machine(tuple(states), start, "qa", "qr", tuple(alphabet), tuple(tape), delta)


def anbn(x="a", y="b"):
    """x^n y^n: cross off an x, then the first y, and go back; accept when only crossed symbols are left."""
    return build(
        [
            ("q0", x, "q1", "X", "R"),
            ("q0", "Y", "q3", "Y", "R"),
            ("q0", _, "qa", _, "R"),
            ("q1", x, "q1", x, "R"),
            ("q1", "Y", "q1", "Y", "R"),
            ("q1", y, "q2", "Y", "L"),
            ("q2", x, "q2", x, "L"),
            ("q2", "Y", "q2", "Y", "L"),
            ("q2", "X", "q0", "X", "R"),
            ("q3", "Y", "q3", "Y", "R"),
            ("q3", _, "qa", _, "R"),
        ],
        (x, y),
        ("X", "Y"),
    )


def equal_counts(x="a", y="b"):
    """As many x's as y's in any order: cross off the first unmarked symbol and one of the other kind, then go back
    to the start, which is marked."""
    rules = []
    # q0: at the first cell; mark it as the left end with L-versions while crossing.
    for first, other, find in ((x, y, "fy"), (y, x, "fx")):
        rules += [("q0", first, find, "E", "R")]
    rules += [("q0", _, "qa", _, "R")]
    # s: scanning right from the left end for the first unmarked symbol.
    for first, other, find in ((x, y, "fy"), (y, x, "fx")):
        rules += [("s", first, find, "Z", "R")]
    rules += [("s", "Z", "s", "Z", "R"), ("s", _, "qa", _, "R")]
    # fy / fx: look right for an unmarked symbol of the other kind.
    for find, want, skip in (("fy", y, x), ("fx", x, y)):
        rules += [(find, skip, find, skip, "R"), (find, "Z", find, "Z", "R"), (find, want, "back", "Z", "L")]
    # back: return to the left end marker E, then scan.
    rules += [("back", x, "back", x, "L"), ("back", y, "back", y, "L"), ("back", "Z", "back", "Z", "L"), ("back", "E", "s", "E", "R")]
    return build(rules, (x, y), ("E", "Z"))


def palindromes(alphabet=("a", "b")):
    """Palindromes: erase the first symbol, remember it, check the last one matches and erase it."""
    rules = []
    for c in alphabet:
        rules += [("q0", c, f"r{c}", _, "R")]
        for d in alphabet:
            rules += [(f"r{c}", d, f"r{c}", d, "R")]
        rules += [(f"r{c}", _, f"t{c}", _, "L"), (f"t{c}", c, "back", _, "L"), (f"t{c}", _, "qa", _, "R")]
        rules += [("back", c, "back", c, "L")]
    rules += [("q0", _, "qa", _, "R"), ("back", _, "q0", _, "R")]
    return build(rules, alphabet)


def anbncn(x="a", y="b", z="c", alphabet=None):
    """x^n y^n z^n: cross off one of each in order, go back, repeat; then only crossed symbols may be left."""
    alphabet = alphabet or (x, y, z)
    return build(
        [
            ("q0", x, "q1", "X", "R"),
            ("q0", "Y", "q5", "Y", "R"),
            ("q0", _, "qa", _, "R"),
            ("q1", x, "q1", x, "R"),
            ("q1", "Y", "q1", "Y", "R"),
            ("q1", y, "q2", "Y", "R"),
            ("q2", y, "q2", y, "R"),
            ("q2", "Z", "q2", "Z", "R"),
            ("q2", z, "q3", "Z", "L"),
            ("q3", x, "q3", x, "L"),
            ("q3", y, "q3", y, "L"),
            ("q3", "Y", "q3", "Y", "L"),
            ("q3", "Z", "q3", "Z", "L"),
            ("q3", "X", "q0", "X", "R"),
            ("q5", "Y", "q5", "Y", "R"),
            ("q5", "Z", "q5", "Z", "R"),
            ("q5", _, "qa", _, "R"),
        ],
        alphabet,
        ("X", "Y", "Z"),
    )


def powers_of_two(x="a", alphabet=("a",)):
    """x^(2^k): Sipser's M2. Mark the first x as the left end, cross off every other x on each sweep; accept
    when one x is left, reject when an odd number (more than one) is left."""
    return build(
        [
            ("q0", x, "q1", "E", "R"),
            ("q1", _, "qa", _, "R"),
            ("q1", "x", "q1", "x", "R"),
            ("q1", x, "q2", "x", "R"),
            ("q2", "x", "q2", "x", "R"),
            ("q2", x, "q3", x, "R"),
            ("q2", _, "q4", _, "L"),
            ("q3", "x", "q3", "x", "R"),
            ("q3", x, "q2", "x", "R"),
            ("q4", x, "q4", x, "L"),
            ("q4", "x", "q4", "x", "L"),
            ("q4", "E", "q1", "E", "R"),
        ],
        alphabet,
        ("E", "x"),
    )


def unary_add():
    """1^m+1^n -> 1^(m+n): the + becomes a 1, then the last 1 is erased."""
    return build(
        [
            ("q0", "1", "q0", "1", "R"),
            ("q0", "+", "q1", "1", "R"),
            ("q1", "1", "q1", "1", "R"),
            ("q1", _, "q2", _, "L"),
            ("q2", "1", "qa", _, "R"),
        ],
        ("1", "+"),
    )


def unary_double():
    """1^n -> 1^(2n): cross off each 1 and write a y at the end for it, then turn every x and y into 1."""
    return build(
        [
            ("q0", "1", "q1", "x", "R"),
            ("q0", "y", "q3", "y", "L"),
            ("q0", _, "qa", _, "R"),
            ("q1", "1", "q1", "1", "R"),
            ("q1", "y", "q1", "y", "R"),
            ("q1", _, "q2", "y", "L"),
            ("q2", "1", "q2", "1", "L"),
            ("q2", "y", "q2", "y", "L"),
            ("q2", "x", "q0", "x", "R"),
            ("q3", "x", "q3", "1", "L"),
            ("q3", "1", "q4", "1", "R"),
            ("q4", "1", "q4", "1", "R"),
            ("q4", "y", "q4", "1", "R"),
            ("q4", _, "qa", _, "R"),
        ],
        ("1",),
        ("x", "y"),
    )


def binary_increment():
    """Binary plus one: mark the first digit, add from the right end with a carry; on overflow make the first digit
    1 and append a 0; finally unmark the first digit."""
    return build(
        [
            ("q0", "0", "q1", "A", "R"),
            ("q0", "1", "q1", "B", "R"),
            ("q1", "0", "q1", "0", "R"),
            ("q1", "1", "q1", "1", "R"),
            ("q1", _, "c", _, "L"),
            ("c", "1", "c", "0", "L"),
            ("c", "0", "u", "1", "L"),
            ("c", "A", "qa", "1", "R"),
            ("c", "B", "o", "1", "R"),
            ("o", "0", "o", "0", "R"),
            ("o", _, "qa", "0", "R"),
            ("u", "0", "u", "0", "L"),
            ("u", "1", "u", "1", "L"),
            ("u", "A", "qa", "0", "R"),
            ("u", "B", "qa", "1", "R"),
        ],
        ("0", "1"),
        ("A", "B"),
    )


def buggy_anbn(x="a", y="b"):
    """The TA's x^n y^n machine from case 010: it forgets to check for y's left over after the x's run out."""
    return build(
        [
            ("q0", x, "q1", "X", "R"),
            ("q0", "Y", "qa", "Y", "R"),
            ("q0", _, "qa", _, "R"),
            ("q1", x, "q1", x, "R"),
            ("q1", "Y", "q1", "Y", "R"),
            ("q1", y, "q2", "Y", "L"),
            ("q2", x, "q2", x, "L"),
            ("q2", "Y", "q2", "Y", "L"),
            ("q2", "X", "q0", "X", "R"),
        ],
        (x, y),
        ("X", "Y"),
    )


def equal_counts3(alphabet=("a", "b", "c")):
    """As many of each of three symbols in any order: cross off the first unmarked symbol, then one of each other
    kind further right, then go back to the left end (marked E)."""
    kinds = list(alphabet)
    rules = [("q0", _, "qa", _, "R"), ("s", "Z", "s", "Z", "R"), ("s", _, "qa", _, "R")]

    def need_state(need):
        return "n" + "".join(sorted(need))

    for k in kinds:
        others = frozenset(kinds) - {k}
        rules += [("q0", k, need_state(others), "E", "R"), ("s", k, need_state(others), "Z", "R")]
    needs = {frozenset(s) for k in kinds for s in ([x for x in kinds if x != k],)} | {frozenset([k]) for k in kinds}
    for need in needs:
        state = need_state(need)
        rules.append((state, "Z", state, "Z", "R"))
        for k in kinds:
            if k in need:
                rest = need - {k}
                rules.append((state, k, need_state(rest) if rest else "back", "Z", "R" if rest else "L"))
            else:
                rules.append((state, k, state, k, "R"))
    rules += [("back", k, "back", k, "L") for k in kinds] + [("back", "Z", "back", "Z", "L"), ("back", "E", "s", "E", "R")]
    return build(rules, alphabet, ("E", "Z"))


def even_palindromes(alphabet=("a", "b")):
    m = palindromes(alphabet)
    delta = dict(m.delta)
    for c in alphabet:
        delta[(f"t{c}", _)] = ("qr", _, "R")
    return Machine(m.states, m.start, m.accept, m.reject, m.input, m.tape, delta)


def empty_machine(alphabet):
    return build([], alphabet)


def all_machine(alphabet):
    return build([("q0", s, "qa", s, "R") for s in (*alphabet, _)], alphabet)
