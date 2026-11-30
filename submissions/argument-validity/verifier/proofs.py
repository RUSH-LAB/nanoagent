"""A certificate checker, not a call to the runtime SAT solver."""

from .formulas import require


def force(clauses, choices):
    values = dict(choices)
    while True:
        changed = False
        for clause in clauses:
            satisfied, unknown = False, []
            for literal in clause:
                variable = abs(literal)
                if variable not in values:
                    unknown.append(literal)
                elif values[variable] == (literal > 0):
                    satisfied = True
                    break
            if satisfied:
                continue
            if not unknown:
                return True, values
            if len(unknown) == 1:
                literal = unknown[0]
                values[abs(literal)] = literal > 0
                changed = True
        if not changed:
            return False, values


def check_refutation(clauses, proof, atoms):
    require(0 < len(proof) <= 2047, "a refutation must contain 1 to 2047 tree nodes")
    pending = [{}]
    for node in proof:
        require(bool(pending), "refutation has trailing tree nodes")
        contradiction, forced = force(clauses, pending.pop())
        if node == 0:
            require(contradiction, "a claimed conflict leaf is satisfiable by unit propagation")
        else:
            require(not contradiction, "a conflict must be marked as a conflict leaf")
            require(1 <= node <= atoms and node not in forced, "illegal or already forced split proposition")
            pending.append({**forced, node: True})
            pending.append({**forced, node: False})
    require(not pending, "refutation omits a branch")


def assignment(rows, names):
    require(
        len(rows) == len(names) and {row.proposition for row in rows} == set(names),
        "witness must assign every proposition exactly once",
    )
    return {row.proposition: row.value for row in rows}
