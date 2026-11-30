"""Restricted formula lexer and Pratt parser. No eval, Python syntax, or external services."""

import re

TOKEN = re.compile(r"\s*(<->|<=>|->|=>|[()!~&|^¬∧∨⊕→↔]|[A-Za-z][A-Za-z0-9_]*)")
WORDS = {
    "not": "not",
    "and": "and",
    "xor": "xor",
    "or": "or",
    "implies": "imp",
    "imp": "imp",
    "iff": "iff",
    "true": "true",
    "false": "false",
}
SIGNS = {
    "!": "not",
    "~": "not",
    "¬": "not",
    "&": "and",
    "∧": "and",
    "^": "xor",
    "⊕": "xor",
    "|": "or",
    "∨": "or",
    "->": "imp",
    "=>": "imp",
    "→": "imp",
    "<->": "iff",
    "<=>": "iff",
    "↔": "iff",
}
POWER = {"iff": 1, "imp": 2, "or": 3, "xor": 4, "and": 5}


def parse(source, names):
    if not source or len(source) > 8192:
        raise ValueError("each formula must have 1 to 8192 characters")
    tokens, position, nesting = [], 0, 0
    while position < len(source):
        if not source[position:].strip():
            break
        match = TOKEN.match(source, position)
        if match is None:
            raise ValueError(f"unsupported formula text at character {position + 1}; use propositional connectives")
        raw = match.group(1)
        token = WORDS.get(raw.lower(), SIGNS.get(raw, raw))
        tokens.append(token)
        position = match.end()
        if token == "(":
            nesting += 1
        elif token == ")":
            nesting -= 1
        if nesting > 64 or len(tokens) > 4096:
            raise ValueError("formula exceeds 64 nested parentheses or 4096 tokens")
    if not tokens:
        raise ValueError("formula cannot be blank")
    cursor = 0

    def expression(minimum=1, depth=0):
        nonlocal cursor
        if depth > 192:
            raise ValueError("formula nesting is too deep")
        if cursor >= len(tokens):
            raise ValueError("formula ends where a proposition is required")
        token = tokens[cursor]
        cursor += 1
        if token == "not":
            left = ("not", expression(6, depth + 1))
        elif token == "(":
            left = expression(1, depth + 1)
            if cursor >= len(tokens) or tokens[cursor] != ")":
                raise ValueError("unclosed parenthesis")
            cursor += 1
        elif token in ("true", "false"):
            left = ("const", token == "true")
        elif token in names:
            left = ("atom", token)
        else:
            raise ValueError("unknown proposition or unexpected token: " + token)
        while cursor < len(tokens) and POWER.get(tokens[cursor], 0) >= minimum:
            operator = tokens[cursor]
            cursor += 1
            right = expression(POWER[operator] + (operator != "imp"), depth + 1)
            left = (operator, left, right)
        return left

    tree = expression()
    if cursor != len(tokens):
        raise ValueError("unexpected trailing token: " + tokens[cursor])
    stack = [(tree, 1)]
    while stack:
        node, depth = stack.pop()
        if depth > 64:
            raise ValueError("formula exceeds 64 logical nesting levels")
        if node[0] == "not":
            stack.append((node[1], depth + 1))
        elif node[0] not in ("atom", "const"):
            stack.extend([(node[1], depth + 1), (node[2], depth + 1)])
    return tree, len(tokens)


def prepare(argument):
    if len(argument.propositions) > 256 or len(argument.premises) > 512:
        raise ValueError("at most 256 propositions and 512 premises are supported")
    names = [item.name for item in argument.propositions]
    if len(names) != len(set(names)):
        raise ValueError("proposition identifiers must be unique")
    for item in argument.propositions:
        if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{0,31}", item.name) or item.name.lower() in WORDS:
            raise ValueError("invalid or reserved proposition identifier: " + item.name)
        if not item.meaning.strip() or len(item.meaning) > 1000 or not item.meaning.isprintable():
            raise ValueError("proposition meanings must be nonblank printable text of at most 1000 characters")
    trees, total = [], 0
    for statement in [*argument.premises, argument.conclusion]:
        if not statement.text.strip() or len(statement.text) > 4000:
            raise ValueError("statement text must have 1 to 4000 nonblank characters")
        tree, size = parse(statement.formula, set(names))
        trees.append(tree)
        total += size
        if total > 32768:
            raise ValueError("argument exceeds the total limit of 32768 formula tokens")
    return names, trees
