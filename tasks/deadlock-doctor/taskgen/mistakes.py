"""Checks that no deadlock-doctor case is degenerate: each plausible mistake, written as another way to pick the
sessions to kill, changes at least one case's answer. Run from tasks/deadlock-doctor/verifiers."""

import importlib
import sys

sys.path.insert(0, ".")
import snapshot  # noqa: E402

CASES = ["001", "002", "003", "004", "005"]
MODULES = {case: importlib.import_module(f"verifier_{case}") for case in CASES}


def answer(case, ignore_protection=False, bystanders=False, partial=False, tie="id", freed="all", chain_head=False):
    data = snapshot.read_snapshot(case, set() if ignore_protection else MODULES[case].PROTECTED)
    threads = {t.id: t for t in data.threads}
    owner = {lock: t.id for t in data.threads for lock in t.held_locks}
    succ = {t.id: owner[t.waiting_for] for t in data.threads if t.waiting_for in owner}
    cycles, seen = [], set()
    for start in threads:
        path, cur = [], start
        while cur in succ and cur not in path and cur not in seen:
            path.append(cur)
            cur = succ[cur]
        if cur in path:
            cycles.append(path[path.index(cur):])
        seen.update(path)
    if not cycles:
        if chain_head and succ:
            victim = min(succ, key=lambda t: threads[t].rollback_cost)
            return ["Status: deadlock", f"Kill: {victim}", f"Rows lost: {threads[victim].rollback_cost}",
                    f"Locks freed: {', '.join(sorted(threads[victim].held_locks)) or 'none'}"]
        return ["Status: no deadlock", "Kill: none", "Rows lost: 0", "Locks freed: none"]
    victims = []
    for cycle in cycles:
        pool = [t for t in cycle if threads[t].can_abort]
        if bystanders:
            pool += [t for t in threads if t not in cycle and threads[t].can_abort and succ.get(t) in cycle]
        if not pool:
            if partial:
                continue
            return ["Status: stuck", "Kill: none", "Rows lost: 0", "Locks freed: none"]
        order = list(threads)
        key = {"id": lambda t: (threads[t].rollback_cost, t),
               "file": lambda t: (threads[t].rollback_cost, order.index(t))}[tie]
        victims.append(min(pool, key=key))
    victims.sort()
    if freed == "all":
        locks = sorted(lock for v in victims for lock in threads[v].held_locks)
    else:  # only the locks someone in a cycle waits for
        wanted = {threads[t].waiting_for for c in cycles for t in c}
        locks = sorted(lock for v in victims for lock in threads[v].held_locks if lock in wanted)
    return ["Status: deadlock", f"Kill: {', '.join(victims)}",
            f"Rows lost: {sum(threads[v].rollback_cost for v in victims)}", f"Locks freed: {', '.join(locks)}"]


assert all(answer(case) == MODULES[case].EXPECTED for case in CASES), "the rewritten solver differs"


def mistake(name, **options):
    changed = [case for case in CASES if answer(case, **options) != MODULES[case].EXPECTED]
    print(f"{name}: changes {changed or 'NOTHING'}")
    return bool(changed)


results = [
    mistake("protected services killed too", ignore_protection=True),
    mistake("a cheap session blocked behind a deadlock killed", bystanders=True),
    mistake("a partial plan when one deadlock cannot be broken", partial=True),
    mistake("a tie broken by the order in the export", tie="file"),
    mistake("only the contested locks counted as freed", freed="contested"),
    mistake("a wait chain without a cycle treated as a deadlock", chain_head=True),
]
print("ALL CHANGE AN ANSWER" if all(results) else "SOME MISTAKE CHANGES NOTHING")
