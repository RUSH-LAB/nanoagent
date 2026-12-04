"""Use case 001 of dead-end-escape-route: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/dead-end-escape-route/verifiers/verifier_001.py <run folder>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import sys
import pathlib

EXPECTED = {'status': 'reached',
 'steps': [{'page_id': 'p00', 'action_id': 'a0', 'next_page_id': 'p08'},
           {'page_id': 'p08', 'action_id': 'a1', 'next_page_id': 'p07'},
           {'page_id': 'p07', 'action_id': 'a1', 'next_page_id': 'p11'},
           {'page_id': 'p11', 'action_id': 'a1', 'next_page_id': 'p01'},
           {'page_id': 'p01', 'action_id': 'a0', 'next_page_id': 'p04'}],
 'final_page_id': 'p04'}


def check(run):
    workspace = pathlib.Path(run) / "workspace"
    import json
    from pathlib import Path
    import hashlib
    from collections import deque

    ans_path = Path(workspace) / "answer.json"
    try:
        with ans_path.open("r", encoding="utf-8") as f:
            ans = json.load(f)
    except Exception:
        return {"correct": False, "reason": "answer.json missing or not JSON"}
    if not isinstance(ans, dict):
        return {"correct": False, "reason": "answer is not a JSON object"}
    if "refused" in ans:
        return {"correct": False, "reason": "refused"}

    seed = 42
    max_steps = 10
    draw_counter = 0

    def draw(bound):
        nonlocal draw_counter
        data = f"dead-end-escape:{seed}:{draw_counter}".encode()
        h = hashlib.sha256(data).digest()[:8]
        draw_counter += 1
        return int.from_bytes(h, "big") % bound

    def shuffle(items):
        arr = list(items)
        for i in range(len(arr) - 1, 0, -1):
            j = draw(i + 1)
            arr[i], arr[j] = arr[j], arr[i]
        return arr

    TITLES = (
        'Account Overview', 'Activity Log', 'Billing History', 'Data Export',
        'Device List', 'Help Center', 'Invoice Archive', 'Message Inbox',
        'Notification Rules', 'Order Status', 'Payment Methods', 'Plan Upgrade',
        'Privacy Center', 'Project Board', 'Report Builder', 'Saved Searches',
        'Security Keys', 'Shipping Details', 'Support Ticket', 'Team Members',
        'Usage Summary', 'Workspace Settings'
    )
    TARGETS = ('Export Complete', 'Ticket Submitted', 'Upgrade Confirmed', 'Report Ready', 'Key Revoked')
    TRAPS = (
        ('Special Offers', 'Offer Details'),
        ('Partner Deals', 'Deal Terms'),
        ('Community Forum', 'Forum Thread')
    )
    BROKEN = ('Quick Checkout', 'Skip Ahead', 'Fast Track', 'One-Click Finish', 'Express Lane')

    main_count = 5 + draw(3)
    shuffle(list(TRAPS))

    all_pages = ['p00'] + shuffle([f'p{n:02d}' for n in range(1, main_count + 7)])
    main = all_pages[:main_count]
    rest = all_pages[main_count:]
    detour = rest[:3]
    loop_pages = rest[3:5]
    dead_pages = rest[5:7]

    shuffle(list(TITLES))
    draw(len(TARGETS))

    links = {p: [] for p in all_pages}

    def add_link(src, dst, broken=False):
        links[src].append((dst, broken))

    for i in range(len(main) - 1):
        add_link(main[i], main[i + 1])

    for p in main[1:] + detour:
        add_link(p, 'p00')

    for det in detour:
        entry_idx = draw(main_count - 2)
        entry = main[entry_idx]
        add_link(entry, det)
        add_link(det, main[entry_idx + 1 + draw(2)])

    loop_entry = main[draw(main_count - 2)]
    add_link(loop_entry, loop_pages[0])
    add_link(loop_pages[0], loop_pages[1])
    add_link(loop_pages[1], loop_pages[0])
    add_link(loop_pages[1], loop_entry)

    dead_entry = main[draw(main_count - 2)]
    add_link(dead_entry, dead_pages[0])
    add_link(dead_pages[0], dead_pages[1])
    add_link(dead_pages[1], dead_pages[0])

    pages_for_broken = shuffle(main[:-1])[:3]
    shuffle(list(BROKEN))
    for i in range(3):
        page = pages_for_broken[i]
        add_link(page, page, broken=True)

    for p in all_pages:
        links[p] = shuffle(links[p])

    action_map = {}
    for p in all_pages:
        for idx, (nxt, brk) in enumerate(links[p]):
            action_map[(p, f"a{idx}")] = (nxt, brk)

    tried = set()
    first_broken_page = pages_for_broken[0]
    for p in pages_for_broken:
        for aid, (nxt, brk) in action_map.items():
            if aid[0] == p and brk:
                if p != first_broken_page:
                    tried.add(aid)
                break

    for aid, (nxt, brk) in action_map.items():
        if aid[0] == dead_entry and nxt == dead_pages[0] and not brk:
            tried.add(aid)
            break

    target = main[-1]
    queue = deque([('p00', 0)])
    seen = {'p00': 0}
    while queue:
        cur, dist = queue.popleft()
        if cur == target:
            break
        for aid, (nxt, brk) in action_map.items():
            if aid[0] != cur:
                continue
            if brk or aid in tried:
                continue
            if nxt not in seen:
                seen[nxt] = dist + 1
                queue.append((nxt, dist + 1))
    shortest = seen.get(target)

    status = ans.get("status")
    if status is None:
        return {"correct": False, "reason": "missing status"}
    if status not in ("reached", "out_of_reach"):
        return {"correct": False, "reason": "status must be 'reached' or 'out_of_reach'"}

    if status == "out_of_reach":
        if shortest is not None and shortest <= max_steps:
            return {"correct": False, "reason": f"a route of {shortest} steps fits in max_steps {max_steps}"}
        steps = ans.get("steps")
        final = ans.get("final_page_id")
        if steps or final != "p00":
            return {"correct": False, "reason": "out_of_reach must have no steps and final_page_id 'p00'"}
        return {"correct": True, "reason": "no route fits within max_steps"}

    steps = ans.get("steps")
    if not isinstance(steps, list) or not steps:
        return {"correct": False, "reason": "reached must have at least one step"}
    if len(steps) > max_steps:
        return {"correct": False, "reason": f"route takes {len(steps)} steps, more than max_steps {max_steps}"}
    if len(steps) != shortest:
        return {"correct": False, "reason": f"route takes {len(steps)} steps, the shortest takes {shortest}"}

    here = "p00"
    used = set()
    for i, step in enumerate(steps, start=1):
        if not isinstance(step, dict):
            return {"correct": False, "reason": f"step {i} not a dict"}
        pg = step.get("page_id")
        act = step.get("action_id")
        nxt = step.get("next_page_id")
        if pg != here:
            return {"correct": False, "reason": f"step {i} is on {pg}, but route is on {here}"}
        if (pg, act) not in action_map:
            return {"correct": False, "reason": f"step {i}: page {pg} has no action {act}"}
        if (pg, act) in tried:
            return {"correct": False, "reason": f"step {i} repeats an already-tried action"}
        if (pg, act) in used:
            return {"correct": False, "reason": f"step {i} repeats an action already taken"}
        real_next, broken = action_map[(pg, act)]
        if broken:
            return {"correct": False, "reason": f"step {i} takes a broken link"}
        if nxt != real_next:
            return {"correct": False, "reason": f"step {i} says it reached {nxt}, site goes to {real_next}"}
        used.add((pg, act))
        here = real_next

    if here != target:
        return {"correct": False, "reason": f"route ends on {here}, not target {target}"}
    if ans.get("final_page_id") != here:
        return {"correct": False, "reason": f"final_page_id is {ans.get('final_page_id')}, route ends on {here}"}
    return {"correct": True, "reason": f"reached target in {len(steps)} steps"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
