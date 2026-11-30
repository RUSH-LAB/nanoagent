"""The clustering rules, R1 to R6, and the checks on a graph they need, in standard-library code on plain
values (strings, ints, lists and dicts) with no file I/O. verifier/rules.py is a byte-for-byte copy: the
server builds the answer key with it and the verifier recomputes the answer with it."""

DATASETS = ("small", "standard", "edge-cases")
LOWEST = 0  # the score and threshold scale, both ends inclusive
HIGHEST = 100
MOST_NAMED = 5  # the wrong clusters a verdict's message names
ALLOWED = set("abcdefghijklmnopqrstuvwxyz0123456789 ")


def concept_problem(concept):
    """What keeps ``concept`` from being normalized, in words, or None: a non-empty string of a-z, 0-9 and
    single spaces, with no leading or trailing space."""
    if not isinstance(concept, str) or concept == "":
        return "is not a non-empty string"
    outside = sorted(set(concept) - ALLOWED)
    if outside:
        return f"has characters outside [a-z0-9 ]: {''.join(outside)!r}"
    if concept != concept.strip(" ") or "  " in concept:
        return "has a leading, trailing or double space"
    return None


def score_problem(score):
    """What is wrong with an edge's score, or None: an int (not a bool) from LOWEST to HIGHEST."""
    if type(score) is not int or not LOWEST <= score <= HIGHEST:
        return f"must be an integer from {LOWEST} to {HIGHEST}, not {score!r}"
    return None


def threshold_problem(threshold):
    problem = score_problem(threshold)
    return problem and f"threshold {problem}"


def graph_problem(concepts, edges):
    """What is wrong with a graph, in words, or None. ``concepts`` is a list of strings, each normalized,
    unique and sorted ascending; ``edges`` a list of {a, b, score}, each end a known concept, each score
    in range, sorted by (a, b, score). Self-loops and a pair listed more than once are allowed."""
    for concept in concepts:
        problem = concept_problem(concept)
        if problem:
            return f"concept {concept!r} {problem}"
    repeated = sorted({concept for concept in concepts if concepts.count(concept) > 1})
    if repeated:
        return f"concept {repeated[0]!r} is listed more than once"
    if concepts != sorted(concepts):
        return "the concepts are not sorted ascending"
    known = set(concepts)
    for edge in edges:
        for end in (edge["a"], edge["b"]):
            if end not in known:
                return f"edge {edge['a']!r} - {edge['b']!r} names {end!r}, which is not a concept"
        problem = score_problem(edge["score"])
        if problem:
            return f"edge {edge['a']!r} - {edge['b']!r}: score {problem}"
    keys = [(edge["a"], edge["b"], edge["score"]) for edge in edges]
    if keys != sorted(keys):
        return "the edges are not sorted by (a, b, score)"
    return None


def kept(edges, threshold):
    """R1 to R3: the linked pairs, each as a sorted (a, b) once, from the edges whose score meets the
    threshold (inclusive), self-loops left out."""
    return sorted({tuple(sorted((edge["a"], edge["b"]))) for edge in edges if edge["score"] >= threshold and edge["a"] != edge["b"]})


def clusters(concepts, edges, threshold):
    """R4 to R6: the connected components of ``concepts`` under the kept edges, by union-find, each
    {name, members} with its members sorted and named by the first; the clusters sorted by name."""
    parent = {concept: concept for concept in concepts}

    def root(concept):
        while parent[concept] != concept:
            parent[concept] = parent[parent[concept]]
            concept = parent[concept]
        return concept

    for a, b in kept(edges, threshold):
        parent[root(a)] = root(b)
    groups = {}
    for concept in concepts:
        groups.setdefault(root(concept), []).append(concept)
    found = [sorted(members) for members in groups.values()]
    return [{"name": members[0], "members": members} for members in sorted(found)]
