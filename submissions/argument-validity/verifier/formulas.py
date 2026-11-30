"""Independent shunting-yard reader and propositional circuit encoding."""

import re

KEYWORDS = {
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
SYMBOLS = {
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
PRECEDENCE = {"iff": 1, "imp": 2, "or": 3, "xor": 4, "and": 5, "not": 6}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def program(source, names):
    require(bool(source) and len(source) <= 8192, "formula must contain 1 to 8192 characters")
    output, operators, count, nesting = [], [], 0, 0
    cursor, expecting_atom = 0, True
    while cursor < len(source):
        if source[cursor].isspace():
            cursor += 1
            continue
        begin = cursor
        if source[cursor].isascii() and source[cursor].isalpha():
            cursor += 1
            while (
                cursor < len(source)
                and source[cursor].isascii()
                and (source[cursor].isalnum() or source[cursor] == "_")
            ):
                cursor += 1
            raw = source[begin:cursor]
        else:
            raw = next((sign for sign in ["<=>", "<->", "->", "=>"] if source.startswith(sign, cursor)), source[cursor])
            cursor += len(raw)
        token = KEYWORDS.get(raw.lower(), SYMBOLS.get(raw, raw))
        count += 1
        require(count <= 4096, "too many formula tokens")
        if token in ("true", "false") or token in names:
            require(expecting_atom, "missing logical connective")
            output.append(("const", token == "true") if token in ("true", "false") else ("atom", token))
            expecting_atom = False
        elif token == "(":
            require(expecting_atom, "missing connective before parenthesis")
            nesting += 1
            require(nesting <= 64, "too many nested parentheses")
            operators.append(token)
        elif token == ")":
            require(not expecting_atom, "empty or incomplete parenthesized formula")
            while operators and operators[-1] != "(":
                output.append((operators.pop(),))
            require(bool(operators), "unmatched closing parenthesis")
            operators.pop()
            nesting -= 1
        elif token == "not":
            require(expecting_atom, "negation must precede its operand")
            operators.append(token)
        elif token in PRECEDENCE:
            require(not expecting_atom, "binary connective has no left operand")
            while (
                operators
                and operators[-1] != "("
                and (
                    PRECEDENCE[operators[-1]] > PRECEDENCE[token]
                    or (PRECEDENCE[operators[-1]] == PRECEDENCE[token] and token != "imp")
                )
            ):
                output.append((operators.pop(),))
            operators.append(token)
            expecting_atom = True
        else:
            raise ValueError("unsupported token or undeclared proposition: " + raw)
    require(not expecting_atom, "blank or incomplete formula")
    while operators:
        operation = operators.pop()
        require(operation != "(", "unclosed parenthesis")
        output.append((operation,))
    heights = []
    for instruction in output:
        operation = instruction[0]
        if operation in ("atom", "const"):
            height = 1
        elif operation == "not":
            height = heights.pop() + 1
        else:
            right, left = heights.pop(), heights.pop()
            height = max(left, right) + 1
        require(height <= 64, "too many logical nesting levels")
        heights.append(height)
    require(len(heights) == 1, "malformed formula")
    return output, count


def read_argument(value):
    require(len(value.propositions) <= 256 and len(value.premises) <= 512, "too many propositions or premises")
    names = [item.name for item in value.propositions]
    require(len(set(names)) == len(names), "duplicate proposition identifier")
    for item in value.propositions:
        require(
            bool(re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{0,31}", item.name)) and item.name.lower() not in KEYWORDS,
            "invalid proposition identifier",
        )
        require(
            bool(item.meaning.strip()) and len(item.meaning) <= 1000 and item.meaning.isprintable(),
            "invalid proposition meaning",
        )
    programs, total = [], 0
    for statement in [*value.premises, value.conclusion]:
        require(bool(statement.text.strip()) and len(statement.text) <= 4000, "invalid original statement text")
        parsed, count = program(statement.formula, set(names))
        programs.append(parsed)
        total += count
        require(total <= 32768, "too many total formula tokens")
    return names, programs


def evaluate(instructions, values):
    stack = []
    for item in instructions:
        op = item[0]
        if op == "atom":
            stack.append(values[item[1]])
        elif op == "const":
            stack.append(item[1])
        elif op == "not":
            stack.append(not stack.pop())
        else:
            right, left = stack.pop(), stack.pop()
            if op == "and":
                truth = left and right
            elif op == "or":
                truth = left or right
            elif op == "xor":
                truth = left != right
            elif op == "imp":
                truth = not left or right
            else:
                truth = left == right
            stack.append(truth)
    return stack[0]


def circuit(names, programs):
    variables = {name: i + 1 for i, name in enumerate(names)}
    equations, cache, next_variable, roots = [], {}, len(names), []
    for instructions in programs:
        stack = []
        for instruction in instructions:
            op = instruction[0]
            if op == "atom":
                stack.append(((op, instruction[1]), variables[instruction[1]]))
                continue
            if op == "not":
                key, literal = stack.pop()
                stack.append(((op, key), -literal))
                continue
            if op == "const":
                key = instruction
                if key not in cache:
                    next_variable += 1
                    cache[key] = next_variable
                    equations.append([next_variable if instruction[1] else -next_variable])
                stack.append((key, cache[key]))
                continue
            (right_key, b), (left_key, a) = stack.pop(), stack.pop()
            key = (op, left_key, right_key)
            if key not in cache:
                next_variable += 1
                v = next_variable
                cache[key] = v
                if op == "and":
                    equations.extend([[a, -v], [b, -v], [-a, -b, v]])
                elif op in ("or", "imp"):
                    first = -a if op == "imp" else a
                    equations.extend([[-first, v], [-b, v], [first, b, -v]])
                else:
                    # Exclude the four invalid rows of the XOR/equivalence gate's truth table.
                    for left in (False, True):
                        for right in (False, True):
                            expected = left != right if op == "xor" else left == right
                            equations.append([-a if left else a, -b if right else b, v if expected else -v])
            stack.append((key, cache[key]))
        roots.append(stack[0][1])
    clauses = []
    for equation in equations:
        row = set(equation)
        if not row.intersection({-literal for literal in row}):
            clauses.append(tuple(row))
    premises = clauses + [(root,) for root in roots[:-1]]
    return premises, [*premises, (-roots[-1],)]
