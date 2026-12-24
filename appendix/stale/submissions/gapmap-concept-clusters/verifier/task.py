"""The cluster-concepts verdict: 6 constraints, in order, on the answer key, the task, and the submitted
clusters. The verdict is valid only when every one holds. Any failure among the first 5 (the answer key, the
task and the output's structure) scores 0; otherwise the score is the share of concepts whose submitted
cluster has exactly the members of the cluster the rules give.

The rules are applied here to the raw graph the answer key pinned, never read from the expected output it
carries (the answer-key constraint holds only when that output agrees with them)."""

from .checks import constraint, input_problem, plain_clusters, plain_edges, result, summary
from .pin import pin_problem
from .rules import MOST_NAMED, clusters

TEXT = {
    "answer-key": "The answer key pinned this task's dataset and threshold, and its graph",
    "task-input": "The task names a known dataset and an integer threshold from 0 to 100",
    "echo": "The output echoes the task's dataset and threshold",
    "form": "Every cluster has sorted, unique, known members, is named by its first, and the clusters are sorted by name",
    "partition": "Every concept is in exactly one cluster",
    "clusters-exact": "Each concept's cluster has exactly the members the rules give",
}
ORDER = tuple(TEXT)
GATES = ORDER[:5]  # the answer key, the task and the output's structure: any failure scores 0


def named(items):
    """Up to MOST_NAMED items joined by "; ", and how many more."""
    shown = "; ".join(items[:MOST_NAMED])
    return shown + (f"; and {len(items) - MOST_NAMED} more" if len(items) > MOST_NAMED else "")


def listed(members):
    return "[" + ", ".join(members) + "]"


def form_problems(known, submitted):
    """What is wrong with each submitted cluster, in words (no members, an unknown or repeated member,
    unsorted members, a name other than the first member), then with their order: a repeated name, or
    names out of order."""
    problems = []
    for cluster in submitted:
        name, members = cluster["name"], cluster["members"]
        unknown = [member for member in members if member not in known]
        repeated = sorted({member for member in members if members.count(member) > 1})
        if not members:
            problems.append(f"cluster {name!r} has no members")
        elif unknown:
            problems.append(f"cluster {name!r} has {unknown[0]!r}, which is not a concept")
        elif repeated:
            problems.append(f"cluster {name!r} lists {repeated[0]!r} more than once")
        elif members != sorted(members):
            problems.append(f"cluster {name!r}: the members are not sorted ascending")
        elif name != members[0]:
            problems.append(f"cluster {name!r} is not named by its first member, {members[0]!r}")
    names = [cluster["name"] for cluster in submitted]
    problems += [f"{names.count(name)} clusters are named {name!r}" for name in sorted(set(names)) if names.count(name) > 1]
    if names != sorted(names):
        first = next(index for index in range(len(names) - 1) if names[index] > names[index + 1])
        problems.append(f"the clusters are not sorted by name: {names[first]!r} comes before {names[first + 1]!r}")
    return problems


def partition_problems(known, submitted):
    """Each concept in no cluster, or in more than one (with the clusters' names)."""
    problems = []
    for concept in known:
        holding = [cluster["name"] for cluster in submitted if concept in cluster["members"]]
        if not holding:
            problems.append(f"concept {concept!r} is in no cluster")
        elif len(holding) > 1:
            problems.append(f"concept {concept!r} is in {len(holding)} clusters: {', '.join(map(repr, holding))}")
    return problems


def mismatches(expected, submitted):
    """Each expected cluster not submitted exactly, with the submitted clusters its members landed in. A
    concept is correct only when its submitted cluster has its expected cluster's member set (whatever
    their order: form judges that), so a wrong cluster's members are all wrong."""
    holding = {member: sorted(set(cluster["members"])) for cluster in submitted for member in cluster["members"]}
    found = []
    for cluster in expected:
        landed = sorted({tuple(holding[member]) for member in cluster["members"]})
        if landed != [tuple(cluster["members"])]:
            found.append({"name": cluster["name"], "expected": cluster["members"], "submitted": [list(members) for members in landed]})
    return found


def described(mismatch):
    return f"{mismatch['name']}: expected {listed(mismatch['expected'])}, submitted {' + '.join(map(listed, mismatch['submitted']))}"


def verify_task(arguments, output, reference, workspace):
    """The verdict on a submitted ClusterOutput (see the module's docstring)."""
    checks = {}
    details = {}

    def put(identifier, ok, expected=None, actual=None, message=""):
        checks[identifier] = constraint(identifier, TEXT[identifier], ok, expected, actual, message)

    def skip(identifier, *needs):
        """Not checked: one of the checks it needs did not hold."""
        blocking = [need for need in needs if checks[need]["ok"] is not True]
        checks[identifier] = constraint(identifier, TEXT[identifier], None, message=f"Not checked: {' and '.join(blocking)} did not hold.")

    def hold(*identifiers):
        return all(checks[identifier]["ok"] is True for identifier in identifiers)

    # 1-2: the answer key and the task.
    if reference is None:
        put("answer-key", False, message="No answer key: pin_clusters never pinned the graph.")
    else:
        problem = pin_problem(arguments, reference)
        put("answer-key", problem is None, message=problem and problem[0].upper() + problem[1:])
    problem = input_problem(arguments)
    put("task-input", problem is None, message=problem)

    # 3-5: the output's structure.
    want = {"dataset": arguments.dataset.value, "threshold": arguments.threshold}
    got = {"dataset": output.dataset.value, "threshold": output.threshold}
    wrong = [f"{key} {got[key]!r}" for key in want if got[key] != want[key] or type(got[key]) is not type(want[key])]
    put("echo", not wrong, want, got, f"The output says {' and '.join(wrong)}: copy dataset and threshold from the task")
    submitted = plain_clusters(output.clusters)
    if hold("answer-key"):
        known = list(reference.concepts)
        problems = form_problems(set(known), submitted)
        put("form", not problems, None, problems or None, named(problems))
        problems = partition_problems(known, submitted)
        put("partition", not problems, None, problems or None, named(problems))
    else:
        skip("form", "answer-key")
        skip("partition", "answer-key")

    # 6: the clusters, recomputed from the pinned graph.
    if hold("answer-key", "task-input", "partition"):
        expected = clusters(list(reference.concepts), plain_edges(reference.edges), arguments.threshold)
        found = mismatches(expected, submitted)
        total = len(reference.concepts)
        misplaced = sum(len(item["expected"]) for item in found)
        details.update(matched=total - misplaced, concepts=total, mismatches=found)
        message = f"{misplaced} of {total} concepts are in the wrong cluster: {named([described(item) for item in found])}"
        put(
            "clusters-exact",
            not found,
            {item["name"]: item["expected"] for item in found},
            {item["name"]: item["submitted"] for item in found},
            message,
        )
    else:
        skip("clusters-exact", "answer-key", "task-input", "partition")

    constraints = [checks[identifier] for identifier in ORDER]
    if not all(checks[identifier]["ok"] is True for identifier in GATES):
        return result(False, summary(constraints), score=0.0, constraints=constraints, **details)
    if checks["clusters-exact"]["ok"] is not True:
        return result(False, summary(constraints), score=details["matched"] / details["concepts"], constraints=constraints, **details)
    message = (
        f"All {len(ORDER)} checks hold: {len(submitted)} clusters of {details['concepts']} concepts, on the "
        f"{want['dataset']} graph at threshold {want['threshold']}."
    )
    return result(True, message, score=1.0, constraints=constraints, **details)
