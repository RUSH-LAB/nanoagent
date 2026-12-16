"""Context-free grammars in the course's plain-text notation: parsing, the strings they generate up to a length,
leftmost derivations, Chomsky normal form, and their one-mistake versions.

A grammar is written as lines like ``S -> aSb | ε``: the variable on the left of the first line is the start
variable, variables are capital letters, every other character but whitespace, ``|`` and ``ε`` is a terminal, and
a variable may have several lines. A parsed grammar is a `Grammar`.
"""

from dataclasses import dataclass

EPS = "ε"


class GrammarError(ValueError):
    pass


@dataclass(frozen=True)
class Grammar:
    start: str
    # Each variable's productions in order, a production being a tuple of symbols (empty for ε).
    rules: tuple[tuple[str, tuple[tuple[str, ...], ...]], ...]

    @property
    def table(self) -> dict[str, tuple[tuple[str, ...], ...]]:
        return dict(self.rules)

    @property
    def variables(self) -> list[str]:
        return [variable for variable, _ in self.rules]

    def productions(self):
        for variable, bodies in self.rules:
            for body in bodies:
                yield variable, body

    @property
    def size(self) -> int:
        return sum(len(bodies) for _, bodies in self.rules)


def is_variable(symbol: str) -> bool:
    return bool(symbol) and "A" <= symbol[0] <= "Z"


def tokens(text: str, alphabet) -> list[str]:
    """The symbols of ``text``: a variable is a capital letter, followed by digits when the alphabet has none
    (S0, A1); ε is one symbol; anything else is one character. Whitespace is skipped."""
    digits_free = not any(ch.isdigit() for ch in alphabet)
    out, at = [], 0
    while at < len(text):
        ch = text[at]
        at += 1
        if ch.isspace():
            continue
        if "A" <= ch <= "Z":
            while digits_free and at < len(text) and text[at].isdigit():
                ch += text[at]
                at += 1
        out.append(ch)
    return out


def parse(lines, alphabet) -> Grammar:
    """The grammar written as ``lines`` (a list of strings) over ``alphabet``; GrammarError if it is not one."""
    if not isinstance(lines, list) or not lines or not all(isinstance(line, str) for line in lines):
        raise GrammarError("it is not a nonempty list of lines")
    rules: dict[str, list] = {}
    for line in lines:
        if line.count("->") != 1:
            raise GrammarError(f"the line {line!r} does not have exactly one ->")
        left, right = (part.strip() for part in line.split("->"))
        if tokens(left, alphabet) != [left] or not is_variable(left):
            raise GrammarError(f"the left side of {line!r} is not one variable")
        bodies = rules.setdefault(left, [])
        for alternative in right.split("|"):
            symbols = tokens(alternative, alphabet)
            if not symbols:
                raise GrammarError(f"the line {line!r} has an empty alternative (write ε)")
            if symbols == [EPS]:
                body = ()
            else:
                for ch in symbols:
                    if ch == EPS:
                        raise GrammarError(f"the line {line!r} has ε next to other symbols")
                    if not is_variable(ch) and ch not in alphabet:
                        raise GrammarError(f"{ch!r} in {line!r} is neither a variable nor a symbol of the alphabet")
                body = tuple(symbols)
            if body not in bodies:
                bodies.append(body)
    for variable, bodies in rules.items():
        for body in bodies:
            for ch in body:
                if is_variable(ch) and ch not in rules:
                    raise GrammarError(f"the variable {ch} is used but has no rules")
    first = lines[0].split("->")[0].strip()
    return Grammar(first, tuple((variable, tuple(bodies)) for variable, bodies in rules.items()))


def show(grammar: Grammar) -> list[str]:
    return [f"{variable} -> " + " | ".join("".join(body) or EPS for body in bodies) for variable, bodies in grammar.rules]


def generate(grammar: Grammar, longest: int) -> set[str]:
    """Every string of length at most ``longest`` the grammar generates."""
    return languages(grammar, longest)[grammar.start]


def languages(grammar: Grammar, longest: int) -> dict[str, set[str]]:
    """Every variable's strings of length at most ``longest``."""
    # by_length[variable][n]: the strings of length exactly n the variable derives, built one length at a time.
    by_length = {variable: [set() for _ in range(longest + 1)] for variable in grammar.variables}
    productions = list(grammar.productions())

    def spell(body, at: int, length: int, memo: dict) -> set[str]:
        """The strings of exactly ``length`` that body[at:] derives, from what is known so far."""
        if (at, length) in memo:
            return memo[(at, length)]
        memo[(at, length)] = out = _spell(body, at, length, memo)
        return out

    def _spell(body, at: int, length: int, memo: dict) -> set[str]:
        if at == len(body):
            return {""} if length == 0 else set()
        symbol = body[at]
        if not is_variable(symbol):
            return {symbol + rest for rest in spell(body, at + 1, length - 1, memo)} if length >= 1 else set()
        out = set()
        for first in range(length + 1):
            heads = by_length[symbol][first]
            if heads:
                rests = spell(body, at + 1, length - first, memo)
                out |= {h + r for h in heads for r in rests}
        return out

    for length in range(longest + 1):
        changed = True
        while changed:
            changed = False
            for variable, body in productions:
                if sum(not is_variable(s) for s in body) > length:
                    continue
                new = spell(body, 0, length, {}) - by_length[variable][length]
                if new:
                    by_length[variable][length] |= new
                    changed = True
    return {variable: set().union(*sets) for variable, sets in by_length.items()}


def trees(grammar: Grammar, word: str, want: int = 1) -> list:
    """Up to ``want`` different parse trees of ``word``, as nested (variable, body, children) tuples."""
    known = languages(grammar, len(word))
    table = grammar.table

    def build(variable, text, path):
        if text not in known[variable] or (variable, text) in path:
            return
        for body in table[variable]:
            for children in fill(body, 0, text, path | {(variable, text)}):
                yield (variable, body, children)

    def fill(body, at, text, path):
        if at == len(body):
            if text == "":
                yield ()
            return
        symbol = body[at]
        if not is_variable(symbol):
            if text.startswith(symbol):
                yield from (((symbol,) + rest) for rest in fill(body, at + 1, text[1:], path))
            return
        for cut in range(len(text) + 1):
            if text[:cut] in known[symbol]:
                for tree in build(symbol, text[:cut], path):
                    for rest in fill(body, at + 1, text[cut:], path):
                        yield (tree,) + rest

    found = []
    for tree in build(grammar.start, word, frozenset()):
        found.append(tree)
        if len(found) == want:
            break
    return found


def leftmost(tree) -> list[str]:
    """The leftmost derivation a parse tree gives, as its sentential forms."""
    forms, pending = [tree[0]], [tree]
    form = [tree]
    while any(isinstance(x, tuple) for x in form):
        at = next(i for i, x in enumerate(form) if isinstance(x, tuple))
        node = form[at]
        form = form[:at] + [c if isinstance(c, tuple) else c for c in node[2]] + form[at + 1 :]
        forms.append("".join(x[0] if isinstance(x, tuple) else x for x in form) or EPS)
    del pending
    return forms


def check_derivation(grammar: Grammar, steps, target: str, alphabet=()) -> str | None:
    """None if ``steps`` is a leftmost derivation of ``target`` from the start variable, else what is wrong."""
    if not isinstance(steps, list) or not steps or not all(isinstance(step, str) for step in steps):
        return "it is not a nonempty list of strings"
    forms = [[] if "".join(step.split()) == EPS else tokens(step, alphabet) for step in steps]
    if forms[0] != [grammar.start]:
        return f"it does not start with the start variable {grammar.start}"
    table = grammar.table
    for number, (before, after) in enumerate(zip(forms, forms[1:]), 2):
        shown_before, shown_after = "".join(before) or EPS, "".join(after) or EPS
        position = next((i for i, symbol in enumerate(before) if is_variable(symbol)), None)
        if position is None:
            return f"step {number} rewrites {shown_before!r}, which has no variable left"
        head, variable, tail = before[:position], before[position], before[position + 1 :]
        if variable not in table:
            return f"step {number} rewrites {variable}, which has no rules"
        if not any(after == head + list(body) + tail for body in table[variable]):
            return f"step {number} ({shown_after!r}) is not {shown_before!r} with its leftmost variable {variable} replaced by one of its rules"
    if "".join(forms[-1]) != target or any(is_variable(symbol) for symbol in forms[-1]):
        return f"it ends at {''.join(forms[-1])!r}, not {target!r}"
    return None


def is_cnf(grammar: Grammar) -> str | None:
    """None if the grammar is in Chomsky normal form (Sipser), else the first rule that is not."""
    for variable, body in grammar.productions():
        line = f"{variable} -> {''.join(body) or EPS}"
        if not body:
            if variable != grammar.start:
                return f"{line}: only the start variable may have ε"
        elif len(body) == 1:
            if is_variable(body[0]):
                return f"{line}: a unit rule"
        elif len(body) == 2:
            if not all(is_variable(ch) for ch in body):
                return f"{line}: two symbols that are not both variables"
            if grammar.start in body:
                return f"{line}: the start variable on a right side"
        else:
            return f"{line}: more than two symbols"
    return None


def _with(grammar: Grammar, variable: str, bodies) -> Grammar:
    return Grammar(grammar.start, tuple((v, tuple(bodies) if v == variable else b) for v, b in grammar.rules))


def mutants(grammar: Grammar, alphabet):
    """Every different grammar one mistake away, with a description: in the skill's list of mistakes."""
    seen = {_shape(grammar)}
    for description, changed in _all_mutants(grammar, alphabet):
        shape = _shape(changed)
        if shape not in seen:
            seen.add(shape)
            yield description, changed


def _shape(grammar: Grammar):
    return grammar.start, frozenset(grammar.productions())


def _all_mutants(grammar: Grammar, alphabet):
    for variable, bodies in grammar.rules:
        for index, body in enumerate(bodies):
            line = f"{variable} -> {''.join(body) or EPS}"

            def replaced(new_body, what):
                new = list(bodies)
                new[index] = tuple(new_body)
                return f"{line} {what}", _with(grammar, variable, new)

            if len(bodies) > 1:
                yield f"{line} left out", _with(grammar, variable, bodies[:index] + bodies[index + 1 :])
            for at in range(len(body)):
                yield replaced(body[:at] + body[at + 1 :], f"without its {body[at]} at position {at + 1}")
                symbol = body[at]
                others = [t for t in alphabet if t != symbol] if not is_variable(symbol) else [v for v in grammar.variables if v != symbol]
                for other in others:
                    yield replaced(body[:at] + (other,) + body[at + 1 :], f"with its {symbol} at position {at + 1} written as {other}")
            for at in range(len(body) - 1):
                if body[at] != body[at + 1]:
                    swapped = body[:at] + (body[at + 1], body[at]) + body[at + 2 :]
                    yield replaced(swapped, f"with positions {at + 1} and {at + 2} swapped")
