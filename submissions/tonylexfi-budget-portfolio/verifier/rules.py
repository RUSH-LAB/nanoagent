from itertools import combinations


def expected(data):
    eligible = sorted([row for row in data.candidates if row.verified], key=lambda row: row.id)
    options = []
    for size in range(min(data.max_sources, len(eligible)) + 1):
        for subset in combinations(eligible, size):
            cost = sum(row.cost for row in subset)
            covered = {target for row in subset for target in row.targets}
            if cost <= data.budget and set(data.required_targets) <= covered:
                value = sum(row.value for row in subset)
                ids = [row.id for row in subset]
                options.append((-value, cost, ids))
    if not options:
        return {"rows": [], "feasible": False, "total_cost": 0, "total_value": 0}
    negative_value, cost, ids = min(options)
    return {
        "rows": [{"source_id": id} for id in ids],
        "feasible": True,
        "total_cost": cost,
        "total_value": -negative_value,
    }
