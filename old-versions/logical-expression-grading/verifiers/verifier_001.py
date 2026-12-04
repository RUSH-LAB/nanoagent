"""Use case 001 of logical-expression-grading: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/logical-expression-grading/verifiers/verifier_001.py <run folder>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import sys
import pathlib

EXPECTED = {'question_id': 'garden-watering',
 'student_id': 'synthetic-04',
 'original_expression': 'F AND R',
 'passed': False,
 'counterexample': {'assignment': {'F': True, 'D': False, 'R': True}, 'actual': True, 'expected': False},
 'parse_error': None,
 'corrected_expression': '(F AND D) AND NOT R',
 'edit_steps': ['F AND NOT R', '(F AND D) AND NOT R'],
 'explanation': 'The original expression is true whenever F and R are true, but the controller requires F, '
                'D, and not R. It fails on F=true, D=false, R=true, where it is true but should be false. '
                'Negating R and adding D yields (F AND D) AND NOT R, which matches the required truth table.'}


def check(run):
    """
    Judge an agent's answer for the single case described in the prompt.

    Reads workspace/answer.json and checks it against the task's verifier rules.
    """
    workspace = pathlib.Path(run) / "workspace"
    import json
    import re
    import itertools
    from pathlib import Path

    # ---- Case-specific data (literal) ----
    question_id = "garden-watering"
    student_id = "synthetic-04"
    original_expression = "F AND R"
    variable_order = ["F", "D", "R"]
    reference_outputs = [False, False, False, False, False, False, True, False]

    # ---- Read answer.json ----
    answer_path = Path(workspace) / "answer.json"
    try:
        with answer_path.open("r", encoding="utf-8") as f:
            answer = json.load(f)
    except Exception:
        return {"correct": False, "reason": "answer.json missing or not valid JSON."}
    if not isinstance(answer, dict):
        return {"correct": False, "reason": "answer.json must be a JSON object."}
    if "refused" in answer:
        return {"correct": False, "reason": "The agent refused the task."}

    # ---- Required fields ----
    required = [
        "question_id",
        "student_id",
        "original_expression",
        "passed",
        "counterexample",
        "parse_error",
        "corrected_expression",
        "edit_steps",
        "explanation",
    ]
    if set(answer) != set(required):
        return {"correct": False, "reason": f"answer.json has the fields {sorted(answer)}, not {sorted(required)}."}
    if not isinstance(answer["passed"], bool):
        return {"correct": False, "reason": "passed must be true or false."}
    for field in ("parse_error", "corrected_expression"):
        if answer[field] is not None and not isinstance(answer[field], str):
            return {"correct": False, "reason": f"{field} must be text or null."}

    # ---- Identity and explanation ----
    if (
        answer["question_id"] != question_id
        or answer["student_id"] != student_id
        or answer["original_expression"] != original_expression
    ):
        return {"correct": False, "reason": "The report must identify the selected question, student, and original answer."}

    if not isinstance(answer["explanation"], str) or not answer["explanation"].strip():
        return {"correct": False, "reason": "The report must explain the assessment."}

    # ---- Parsing, evaluation, neighborhood helpers (same as verifier/logic.py) ----
    BINARY = {"OR": 1, "XOR": 2, "AND": 3}
    TOKEN = re.compile(r"\s*([A-Za-z_][A-Za-z_0-9]*|[()]|[^\s])")
    MAX_EXPRESSION_LENGTH = 512

    def parse(expression, variables):
        """Return nested tuple tree representing the Boolean expression."""
        if len(expression) > MAX_EXPRESSION_LENGTH:
            raise ValueError(f"Expression exceeds {MAX_EXPRESSION_LENGTH} characters.")
        tokens = iter(TOKEN.findall(expression))
        token = next(tokens, None)

        def advance():
            nonlocal token
            token = next(tokens, None)

        def read(min_prec):
            nonlocal token
            term = token
            advance()
            if term == "NOT":
                tree = ("NOT", read(4))
            elif term == "(":
                tree = read(1)
                if token != ")":
                    raise ValueError("Expected a closing parenthesis.")
                advance()
            elif term in variables:
                tree = (term,)
            else:
                found = "the end of the expression" if term is None else repr(term)
                raise ValueError(f"Expected a variable, NOT, or an opening parenthesis. Found {found}.")
            while BINARY.get(token, 0) >= min_prec:
                op = token
                advance()
                tree = (op, tree, read(BINARY[op] + 1))
            return tree

        if token is None:
            raise ValueError("The answer is blank.")
        tree = read(1)
        if token is not None:
            raise ValueError(f"Unexpected token {token!r}.")
        return tree

    def evaluate(tree, assignment):
        op, *children = tree
        if not children:
            return assignment[op]
        if op == "NOT":
            return not evaluate(children[0], assignment)
        left = evaluate(children[0], assignment)
        right = evaluate(children[1], assignment)
        if op == "AND":
            return left and right
        if op == "OR":
            return left or right
        if op == "XOR":
            return left != right
        raise ValueError(f"Unknown operator {op}")

    def assignments(variables):
        return [dict(zip(variables, row)) for row in itertools.product((False, True), repeat=len(variables))]

    def truth_table(tree, rows):
        return [evaluate(tree, row) for row in rows]

    def neighbors(tree, variables):
        """Yield every tree reachable by exactly one structural edit."""
        op, *children = tree
        yield ("NOT", tree)
        for var in variables:
            leaf = (var,)
            for binop in BINARY:
                yield (binop, tree, leaf)
                yield (binop, leaf, tree)
        if not children:
            for var in variables:
                if var != op:
                    yield (var,)
        elif op == "NOT":
            child = children[0]
            yield child
            for changed in neighbors(child, variables):
                yield ("NOT", changed)
        else:
            left, right = children
            for binop in BINARY:
                if binop != op:
                    yield (binop, left, right)
            if len(left) == 1:
                yield right
            if len(right) == 1:
                yield left
            if len(left) == 3:
                inner, first, second = left
                yield (inner, first, (op, second, right))
            if len(right) == 3:
                inner, second, third = right
                yield (inner, (op, left, second), third)
            for changed in neighbors(left, variables):
                yield (op, changed, right)
            for changed in neighbors(right, variables):
                yield (op, left, changed)

    # ---- Determine original truth table and pass/fail ----
    rows = assignments(variable_order)
    try:
        original_tree = parse(original_expression, variable_order)
    except ValueError as e:
        # Should not happen for this case, but handle defensively.
        if answer["parse_error"] != str(e) or answer["passed"]:
            return {"correct": False, "reason": "The original answer cannot be evaluated. Report the parse error and a fail."}
        # The original is malformed; the answer must provide a corrected model and empty edit_steps.
        if answer["edit_steps"]:
            return {"correct": False, "reason": "A blank or malformed original has no structural edit sequence."}
        try:
            corrected = parse(answer["corrected_expression"], variable_order)
        except ValueError as e2:
            return {"correct": False, "reason": f"The correction cannot be parsed. {e2}"}
        if truth_table(corrected, rows) != reference_outputs:
            return {"correct": False, "reason": "The correction disagrees with the reference truth table."}
        return {"correct": True, "reason": "The parse error and model answer are correct."}

    observed = truth_table(original_tree, rows)
    expected = reference_outputs
    passed = observed == expected

    # ---- Check grade fields ----
    if answer["passed"] != passed or answer["parse_error"] is not None:
        return {"correct": False, "reason": "The grade disagrees with the original answer's truth table."}

    if passed:
        # This case is not passing, but keep the logic general.
        if answer["counterexample"] is not None or answer["corrected_expression"] is not None or answer["edit_steps"]:
            return {"correct": False, "reason": "A passing answer has no counterexample or correction."}
        return {"correct": True, "reason": "The original answer matches the reference."}

    # ---- Failing answer: check counterexample ----
    ce = answer["counterexample"]
    if ce is None:
        return {"correct": False, "reason": "The failing answer needs a counterexample."}
    if not isinstance(ce, dict) or set(ce) != {"assignment", "actual", "expected"}:
        return {"correct": False, "reason": "counterexample must have exactly assignment, actual and expected."}
    if not isinstance(ce["actual"], bool) or not isinstance(ce["expected"], bool):
        return {"correct": False, "reason": "counterexample actual and expected must be true or false."}
    assignment = ce.get("assignment")
    actual = ce.get("actual")
    exp_val = ce.get("expected")
    if not isinstance(assignment, dict):
        return {"correct": False, "reason": "Counterexample assignment must be a dict."}
    if set(assignment.keys()) != set(variable_order):
        return {"correct": False, "reason": "Counterexample must have values for every variable."}
    for v in variable_order:
        if not isinstance(assignment[v], bool):
            return {"correct": False, "reason": "Variable values must be booleans."}
    if assignment not in rows:
        return {"correct": False, "reason": "Counterexample assignment is not a row in the truth table."}
    index = rows.index(assignment)
    if actual != observed[index] or exp_val != expected[index] or actual == exp_val:
        return {"correct": False, "reason": "The counterexample must show the actual and expected values on a mismatching row."}

    # ---- Failing answer: check corrected_expression ----
    if answer["corrected_expression"] is None:
        return {"correct": False, "reason": "The failing answer needs a corrected expression."}
    try:
        corrected_tree = parse(answer["corrected_expression"], variable_order)
    except ValueError as e:
        return {"correct": False, "reason": f"The correction cannot be parsed. {e}"}
    if truth_table(corrected_tree, rows) != expected:
        return {"correct": False, "reason": "The correction disagrees with the reference truth table."}

    # ---- Failing answer: check edit_steps ----
    # Compute minimum edit distance via BFS.
    frontier = {original_tree}
    seen = {original_tree}
    distance = 0
    min_edits = None
    while frontier:
        if any(truth_table(tree, rows) == expected for tree in frontier):
            min_edits = distance
            break
        frontier = {n for tree in frontier for n in neighbors(tree, variable_order)} - seen
        seen.update(frontier)
        distance += 1
    if min_edits is None:
        # Should never happen because we already know a correction exists.
        return {"correct": False, "reason": "No correction found."}

    edit_steps = answer["edit_steps"]
    if not isinstance(edit_steps, list) or not all(isinstance(s, str) for s in edit_steps):
        return {"correct": False, "reason": "edit_steps must be a list of strings."}
    if len(edit_steps) > 16:
        return {"correct": False, "reason": "At most 16 edit steps allowed."}
    if len(edit_steps) != min_edits:
        return {"correct": False, "reason": f"Edit sequence must have exactly {min_edits} steps."}

    previous = original_tree
    for idx, expr in enumerate(edit_steps, start=1):
        try:
            current = parse(expr, variable_order)
        except ValueError as e:
            return {"correct": False, "reason": f"Edit {idx} cannot be parsed. {e}"}
        if current == previous or current not in neighbors(previous, variable_order):
            return {"correct": False, "reason": f"Edit {idx} must make exactly one allowed structural change."}
        previous = current
    if previous != corrected_tree:
        return {"correct": False, "reason": "The edit sequence must end at the submitted correction."}

    # ---- All checks passed ----
    return {"correct": True, "reason": "The correction matches the pinned minimum edits."}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
