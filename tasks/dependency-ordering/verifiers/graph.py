"""The submission's graph checks (verifier/rules.py), unchanged: the jobs' dependencies, whether they hold a
cycle, and whether an order puts every prerequisite first. Job is its contract type."""

from dataclasses import dataclass


@dataclass
class Job:
    job_id: str
    requires: list[str]


def dependencies(jobs):
    result_map={}
    for job in jobs:
        if not job.job_id or job.job_id in result_map or len(set(job.requires)) != len(job.requires):
            return None
        result_map[job.job_id] = set(job.requires)
    if any(dep not in result_map for deps in result_map.values() for dep in deps):
        return None
    return result_map

def cycle_exists(deps):
    pending = {k: set(v) for k,v in deps.items()}
    while pending:
        ready = [k for k,v in pending.items() if not v]
        if not ready:
            return True
        for key in ready:
            del pending[key]
        for v in pending.values():
            v.difference_update(ready)
    return False

def order_ok(order, deps):
    if len(order) != len(deps) or len(set(order)) != len(order) or set(order) != set(deps):
        return False
    before = set()
    for job in order:
        if not deps[job].issubset(before):
            return False
        before.add(job)
    return True
