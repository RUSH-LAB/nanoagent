"""Regular expressions in the course's notation: parsing, their DFAs, their one-mistake versions, and DFA to regex.

A parsed regex is a tuple: ("sym", c), ("eps",), ("empty",), ("cat", items), ("alt", items), ("star", x) or
("plus", x), where a run of concatenations or of unions is one "cat" or "alt" of two or more items, however
parenthesized.
"""

from automata import Dfa, from_table, minimize

EPS, EMPTY = "ε", "∅"


class RegexError(ValueError):
    pass


def parse(text: str, alphabet) -> tuple:
    """The regex ``text`` over ``alphabet`` as a tuple; RegexError if it is not one. Whitespace is ignored."""
    tokens = [ch for ch in text if not ch.isspace()]
    position = 0

    def peek():
        return tokens[position] if position < len(tokens) else None

    def union():
        nonlocal position
        items = [concat()]
        while peek() == "|":
            position += 1
            items.append(concat())
        return join("alt", items)

    def concat():
        items = []
        while peek() is not None and peek() not in "|)":
            items.append(postfix())
        if not items:
            raise RegexError(f"an empty part at character {position + 1}")
        return join("cat", items)

    def postfix():
        nonlocal position
        node = atom()
        while peek() in ("*", "+"):
            node = ("star" if peek() == "*" else "plus", node)
            position += 1
        return node

    def atom():
        nonlocal position
        ch = peek()
        position += 1
        if ch == "(":
            node = union()
            if peek() != ")":
                raise RegexError("a ( without its )")
            position += 1
            return node
        if ch == EPS:
            return ("eps",)
        if ch == EMPTY:
            return ("empty",)
        if ch is not None and ch in alphabet:
            return ("sym", ch)
        raise RegexError(f"{ch!r} at character {position} is not a symbol of the alphabet, ε, ∅, |, *, + or a parenthesis")

    node = union()
    if position != len(tokens):
        raise RegexError(f"an unmatched {tokens[position]!r} at character {position + 1}")
    return node


def join(op: str, items) -> tuple:
    """A "cat" or "alt" of ``items``, flattening items of the same kind; a single item stands alone."""
    flat = []
    for item in items:
        flat.extend(item[1] if item[0] == op else [item])
    return flat[0] if len(flat) == 1 else (op, tuple(flat))


def show(node: tuple) -> str:
    kind = node[0]
    if kind == "sym":
        return node[1]
    if kind == "eps":
        return EPS
    if kind == "empty":
        return EMPTY
    if kind in ("star", "plus"):
        inner = show(node[1])
        if node[1][0] in ("cat", "alt"):
            inner = f"({inner})"
        return inner + ("*" if kind == "star" else "+")
    if kind == "cat":
        return "".join(f"({show(item)})" if item[0] == "alt" else show(item) for item in node[1])
    return "|".join(show(item) for item in node[1])


def length(text: str) -> int:
    """The regex's length: its characters, whitespace not counted."""
    return sum(not ch.isspace() for ch in text)


def uses(node: tuple, kind: str) -> bool:
    if node[0] == kind:
        return True
    if node[0] in ("cat", "alt"):
        return any(uses(item, kind) for item in node[1])
    if node[0] in ("star", "plus"):
        return uses(node[1], kind)
    return False


def to_dfa(node: tuple, alphabet) -> Dfa:
    """The minimal complete DFA of the regex's language (Thompson's construction, then subsets)."""
    alphabet = tuple(alphabet)
    moves: list[dict] = []  # per NFA state: symbol or "" (an ε-move) -> list of targets

    def new():
        moves.append({})
        return len(moves) - 1

    def edge(a, label, b):
        moves[a].setdefault(label, []).append(b)

    def build(n):
        start, end = new(), new()
        kind = n[0]
        if kind == "sym":
            edge(start, n[1], end)
        elif kind == "eps":
            edge(start, "", end)
        elif kind == "cat":
            here = start
            for item in n[1]:
                s, e = build(item)
                edge(here, "", s)
                here = e
            edge(here, "", end)
        elif kind == "alt":
            for item in n[1]:
                s, e = build(item)
                edge(start, "", s)
                edge(e, "", end)
        elif kind in ("star", "plus"):
            s, e = build(n[1])
            edge(start, "", s)
            edge(e, "", end)
            edge(e, "", s)
            if kind == "star":
                edge(start, "", end)
        return start, end

    start, end = build(node)

    def closure(states):
        stack, seen = list(states), set(states)
        while stack:
            for target in moves[stack.pop()].get("", []):
                if target not in seen:
                    seen.add(target)
                    stack.append(target)
        return frozenset(seen)

    first = closure({start})
    delta, todo = {}, [first]
    while todo:
        current = todo.pop()
        if current in delta:
            continue
        row = {}
        for symbol in alphabet:
            row[symbol] = closure({t for s in current for t in moves[s].get(symbol, [])})
            if row[symbol] not in delta:
                todo.append(row[symbol])
        delta[current] = row
    accept = {state for state in delta if end in state}
    return minimize(from_table(alphabet, first, accept, delta))


def regex_dfa(text: str, alphabet) -> Dfa:
    return to_dfa(parse(text, alphabet), alphabet)


def _replace(node: tuple, index: int, child: tuple) -> tuple:
    kind = node[0]
    if kind in ("star", "plus"):
        return (kind, child)
    items = list(node[1])
    items[index] = child
    return join(kind, items)


def mutants(node: tuple, alphabet, starred: bool = False):
    """Every regex one mistake away from ``node``, each with a description: in the skill's list of mistakes."""
    kind = node[0]
    here = show(node)
    out = []
    if kind == "sym":
        out += [("sym", other) for other in alphabet if other != node[1]]
    if kind == "eps":
        out.append(("empty",))
    if kind == "empty":
        out.append(("eps",))
    if kind in ("star", "plus"):
        out += [node[1], ("plus" if kind == "star" else "star", node[1])]
    elif not starred:
        out.append(("star", node))
    if kind in ("cat", "alt"):
        items = node[1]
        out += [join(kind, items[:i] + items[i + 1 :]) for i in range(len(items))]
        out.append(join("alt" if kind == "cat" else "cat", items))
    for changed in out:
        yield f"{here} written as {show(changed)}", changed
    children = [node[1]] if kind in ("star", "plus") else list(node[1]) if kind in ("cat", "alt") else []
    for index, child in enumerate(children):
        for description, changed in mutants(child, alphabet, kind in ("star", "plus")):
            yield description, _replace(node, index, changed)


# DFA to regex, by state elimination.


def _alt(x, y):
    if x is None or x == ("empty",):
        return y
    if y is None or y == ("empty",):
        return x
    if x == y:
        return x
    return join("alt", [x, y])


def _cat(*parts):
    if any(p == ("empty",) for p in parts):
        return ("empty",)
    kept = [p for p in parts if p != ("eps",)]
    return ("eps",) if not kept else join("cat", kept)


def _star(x):
    if x is None or x in (("empty",), ("eps",)):
        return ("eps",)
    if x[0] in ("star", "plus"):
        return ("star", x[1])
    return ("star", x)


def from_dfa(dfa: Dfa) -> str:
    """A regex for ``dfa``'s language, by eliminating its states one at a time."""
    start, final = "S", "F"
    edges: dict = {}

    def add(p, q, r):
        edges[(p, q)] = _alt(edges.get((p, q)), r)

    # Only states that can still reach an accepting one matter.
    live = set(dfa.accept)
    while True:
        more = {s for s in range(dfa.size) if any(t in live for t in dfa.delta[s].values())} - live
        if not more:
            break
        live |= more
    if dfa.start not in live:
        return EMPTY
    add(start, dfa.start, ("eps",))
    for state in sorted(live):
        for symbol in dfa.alphabet:
            if dfa.delta[state][symbol] in live:
                add(state, dfa.delta[state][symbol], ("sym", symbol))
        if state in dfa.accept:
            add(state, final, ("eps",))
    remaining = sorted(live)
    while remaining:

        def degree(k):
            ins = sum(1 for (p, q) in edges if q == k and p != k)
            outs = sum(1 for (p, q) in edges if p == k and q != k)
            return ins * outs

        k = min(remaining, key=degree)
        remaining.remove(k)
        loop = _star(edges.pop((k, k), None))
        ins = [(p, r) for (p, q), r in edges.items() if q == k]
        outs = [(q, r) for (p, q), r in edges.items() if p == k]
        for p, _ in ins:
            del edges[(p, k)]
        for q, _ in outs:
            del edges[(k, q)]
        for p, into in ins:
            for q, out in outs:
                add(p, q, _cat(into, loop, out))
    result = edges.get((start, final))
    return show(result) if result is not None else EMPTY
