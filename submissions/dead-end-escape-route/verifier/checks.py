"""Checks shared by the tool verifiers. Pure functions of their arguments."""

import re
from collections import deque

from contract import Outcome

PAGE_ID = re.compile(r"^p\d{2}$")
ACTION_ID = re.compile(r"^a\d$")
START = "p00"
MAX_SEED = 1_000_000
MAX_STEPS = 40
MAX_ACTIONS = 20


def result(valid, message, *, score=None, **details):
    return {
        "valid": valid,
        "score": float(valid) if score is None else score,
        "message": message,
        "details": details,
    }


def seed_problem(seed):
    if not 0 <= seed <= MAX_SEED:
        return f"seed must be between 0 and {MAX_SEED}"
    return None


def ids_problem(page_id=None, action_id=None):
    if page_id is not None and not PAGE_ID.fullmatch(page_id):
        return f"{page_id!r} is not a page id like p00"
    if action_id is not None and not ACTION_ID.fullmatch(action_id):
        return f"{action_id!r} is not an action id like a0"
    return None


def actions_in_order(actions):
    """Whether the actions are numbered a0, a1, ... in order."""
    return [found.action_id for found in actions] == [f"a{index}" for index in range(len(actions))]


def shortest_route(site_map):
    """The fewest moved actions from start to target in a contract SiteMapOutput, avoiding its tried
    actions; None when the target cannot be reached."""
    tried = {(found.page_id, found.action_id) for found in site_map.tried}
    edges = {page.page_id: page.actions for page in site_map.pages}
    seen, queue = {site_map.start_page_id: 0}, deque([site_map.start_page_id])
    while queue:
        page = queue.popleft()
        for found in edges.get(page, []):
            usable = found.outcome is Outcome.MOVED and (page, found.action_id) not in tried
            if usable and found.next_page_id not in seen:
                seen[found.next_page_id] = seen[page] + 1
                queue.append(found.next_page_id)
    return seen.get(site_map.target_page_id)
