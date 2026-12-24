"""Tseitin encoding and bounded DPLL search producing original-variable refutation trees."""

from collections import Counter
from pathlib import Path

from contract import ArgumentInput, ArgumentOutput, TruthValue, Validity

from .formulas import prepare

MAX_SEARCH_NODES = 2047


class SearchLimit(ValueError):
    """A search limit is a failure to decide, never evidence that an argument is invalid."""


def encode(names, trees):
    ids = {name: i + 1 for i, name in enumerate(names)}
    clauses, memo = [], {}
    next_id = len(names)

    def visit(node):
        nonlocal next_id
        if node[0] == "atom":
            return ids[node[1]]
        if node[0] == "not":
            return -visit(node[1])
        if node in memo:
            return memo[node]
        if node[0] == "const":
            next_id += 1
            clauses.append([next_id if node[1] else -next_id])
            memo[node] = next_id
            return next_id
        left, right = visit(node[1]), visit(node[2])
        next_id += 1
        root = next_id
        if node[0] == "and":
            clauses.extend([[-root, left], [-root, right], [root, -left, -right]])
        elif node[0] == "or":
            clauses.extend([[root, -left], [root, -right], [-root, left, right]])
        elif node[0] == "imp":
            clauses.extend([[root, left], [root, -right], [-root, -left, right]])
        elif node[0] == "xor":
            clauses.extend([[-root, left, right], [-root, -left, -right], [root, -left, right], [root, left, -right]])
        else:
            clauses.extend([[-root, -left, right], [-root, left, -right], [root, left, right], [root, -left, -right]])
        memo[node] = root
        return root

    roots = [visit(tree) for tree in trees]
    # Deduplication and tautology removal preserve the gate equations and improve propagation.
    clean = []
    for clause in clauses:
        literals = set(clause)
        if not any(-literal in literals for literal in literals):
            clean.append(sorted(literals, key=lambda literal: (abs(literal), literal)))
    baseline = clean + [[root] for root in roots[:-1]]
    return baseline, [*baseline, [-roots[-1]]]


def propagate(clauses, assumptions):
    values = dict(assumptions)
    remaining = clauses
    while True:
        simplified, units = [], []
        for clause in remaining:
            if any(values.get(abs(literal)) == (literal > 0) for literal in clause):
                continue
            pending = [literal for literal in clause if abs(literal) not in values]
            if not pending:
                return None, values
            if len(pending) == 1:
                units.append(pending[0])
            simplified.append(pending)
        if not units:
            return simplified, values
        for literal in units:
            variable, truth = abs(literal), literal > 0
            if variable in values and values[variable] != truth:
                return None, values
            values[variable] = truth
        remaining = simplified


def solve(clauses, atom_count, max_nodes=MAX_SEARCH_NODES):
    visited = 0

    def search(assumptions):
        nonlocal visited
        visited += 1
        if visited > max_nodes:
            raise SearchLimit(
                f"SAT search exceeded {max_nodes} nodes; no validity claim was made. Simplify or split the argument."
            )
        remaining, values = propagate(clauses, assumptions)
        if remaining is None:
            return None, [0]
        if not remaining:
            return values, []
        activity = Counter(abs(literal) for clause in remaining for literal in clause if abs(literal) <= atom_count)
        available = [variable for variable in range(1, atom_count + 1) if variable not in values]
        if not available:
            raise ValueError("internal SAT encoding did not resolve after all original propositions were assigned")
        variable = min(available, key=lambda item: (-activity[item], item))
        model, negative_proof = search({**values, variable: False})
        if model is not None:
            return model, []
        model, positive_proof = search({**values, variable: True})
        if model is not None:
            return model, []
        return None, [variable, *negative_proof, *positive_proof]

    return search({})


def evaluate_argument(argument: ArgumentInput, workspace: Path) -> ArgumentOutput:
    names, trees = prepare(argument)
    premises, counterexample_query = encode(names, trees)
    consistent_model, inconsistent_proof = solve(premises, len(names))
    countermodel, validity_proof = solve(counterexample_query, len(names))

    def witness(model):
        return [] if model is None else [TruthValue(name, model.get(i + 1, False)) for i, name in enumerate(names)]

    return ArgumentOutput(
        argument,
        Validity.VALID if countermodel is None else Validity.INVALID,
        consistent_model is not None,
        witness(countermodel),
        witness(consistent_model),
        validity_proof,
        inconsistent_proof,
    )
