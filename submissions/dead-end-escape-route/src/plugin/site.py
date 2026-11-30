"""The simulated website: built from a seed alone, so every run of a seed sees the same site.

A site has a main chain of pages from the start (``p00``) to the target, detour pages that rejoin
the chain, broken links that error and leave the agent where it is, and two trap clusters: a pair
of pages that only link to each other and back out (a loop), and a pair with no way out at all
(a dead end). The already-tried memory lists some of the failing actions, never all of them.
"""

from __future__ import annotations

import hashlib
from collections import deque
from dataclasses import dataclass
from itertools import pairwise

from contract import Failure, Outcome

START = "p00"
MAX_SEED = 1_000_000
MAX_ACTIONS = 20  # the most actions one take_action call tries
TITLES = (
    "Account Overview", "Activity Log", "Billing History", "Data Export", "Device List", "Help Center",
    "Invoice Archive", "Message Inbox", "Notification Rules", "Order Status", "Payment Methods",
    "Plan Upgrade", "Privacy Center", "Project Board", "Report Builder", "Saved Searches", "Security Keys",
    "Shipping Details", "Support Ticket", "Team Members", "Usage Summary", "Workspace Settings",
)
TARGETS = ("Export Complete", "Ticket Submitted", "Upgrade Confirmed", "Report Ready", "Key Revoked")
TRAPS = (("Special Offers", "Offer Details"), ("Partner Deals", "Deal Terms"), ("Community Forum", "Forum Thread"))
BROKEN = ("Quick Checkout", "Skip Ahead", "Fast Track", "One-Click Finish", "Express Lane")


@dataclass(frozen=True)
class Edge:
    label: str
    outcome: Outcome
    target: str


@dataclass(frozen=True)
class Site:
    start: str
    target: str
    titles: dict[str, str]
    actions: dict[str, tuple[Edge, ...]]  # page -> its actions; an action's id is a<index>
    tried: tuple[tuple[str, str, Failure], ...]  # (page, action, failure), the already-tried memory

    def page(self, page_id: str) -> tuple[Edge, ...]:
        if page_id not in self.actions:
            raise ValueError(f"no page {page_id} on this site")
        return self.actions[page_id]

    def edge(self, page_id: str, action_id: str) -> Edge:
        edges = self.page(page_id)
        ids = [action(index) for index in range(len(edges))]
        if action_id not in ids:
            raise ValueError(f"page {page_id} has no action {action_id}")
        return edges[ids.index(action_id)]


def action(index: int) -> str:
    return f"a{index}"


class Draws:
    """A deterministic stream of choices from the seed: SHA-256 of the seed and a counter."""

    def __init__(self, seed: int) -> None:
        self.seed, self.count = seed, 0

    def below(self, bound: int) -> int:
        digest = hashlib.sha256(f"dead-end-escape:{self.seed}:{self.count}".encode()).digest()
        self.count += 1
        return int.from_bytes(digest[:8], "big") % bound

    def shuffled(self, items):
        items = list(items)
        for index in range(len(items) - 1, 0, -1):
            other = self.below(index + 1)
            items[index], items[other] = items[other], items[index]
        return items


def build_site(seed: int) -> Site:
    if not 0 <= seed <= MAX_SEED:
        raise ValueError(f"seed must be between 0 and {MAX_SEED}")
    draws = Draws(seed)
    main_count = 5 + draws.below(3)  # 5 to 7 pages: 4 to 6 steps on the main chain
    detours = 3
    loop, dead = draws.shuffled(TRAPS)[:2]
    pages = [START] + draws.shuffled(f"p{number:02d}" for number in range(1, main_count + detours + 4))
    main, rest = pages[:main_count], pages[main_count:]
    detour_pages, loop_pages, dead_pages = rest[:3], rest[3:5], rest[5:7]

    names = draws.shuffled(TITLES)
    titles = dict(zip(main[1:-1], names)) | dict(zip(detour_pages, names[main_count:]))
    titles[main[0]] = "Home"
    titles[main[-1]] = TARGETS[draws.below(len(TARGETS))]
    titles |= dict(zip(loop_pages, loop)) | dict(zip(dead_pages, dead))

    edges: dict[str, list[Edge]] = {page: [] for page in pages}

    def link(source: str, target: str, label: str | None = None) -> Edge:
        edge = Edge(label or f"Open {titles[target]}", Outcome.MOVED, target)
        edges[source].append(edge)
        return edge

    for here, there in pairwise(main):
        link(here, there)
    for page in main[1:] + detour_pages:
        link(page, START, "Back to Home")
    for detour in detour_pages:
        entry = draws.below(main_count - 2)
        link(main[entry], detour)
        link(detour, main[entry + 1 + draws.below(2)])

    # The loop: two pages that only reach each other, and a way back to where the agent came from.
    loop_entry = main[draws.below(main_count - 2)]
    link(loop_entry, loop_pages[0])
    link(loop_pages[0], loop_pages[1])
    link(loop_pages[1], loop_pages[0], f"Back to {titles[loop_pages[0]]}")
    link(loop_pages[1], loop_entry, f"Return to {titles[loop_entry]}")
    # The dead end: two pages that only reach each other, with no way out.
    dead_entry = main[draws.below(main_count - 2)]
    dead_in = link(dead_entry, dead_pages[0])
    link(dead_pages[0], dead_pages[1])
    link(dead_pages[1], dead_pages[0], f"Back to {titles[dead_pages[0]]}")

    broken: list[tuple[str, Edge]] = []
    for page, label in zip(draws.shuffled(main[:-1])[:3], draws.shuffled(BROKEN)):
        edge = Edge(label, Outcome.BROKEN, page)
        edges[page].append(edge)
        broken.append((page, edge))

    actions = {page: tuple(draws.shuffled(found)) for page, found in edges.items()}

    def key(page: str, edge: Edge) -> tuple[str, str]:
        return page, action(actions[page].index(edge))

    # The memory knows every broken link but one, and the dead end's entrance; the loop it never saw.
    remembered = [(*key(page, edge), Failure.BROKEN) for page, edge in broken[1:]]
    remembered.append((*key(dead_entry, dead_in), Failure.DEAD_END))
    return Site(START, main[-1], titles, actions, tuple(sorted(remembered, key=lambda item: item[:2])))


def shortest_steps(site: Site) -> int:
    """The fewest moved actions from start to target that avoid every tried action."""
    tried = {(page, action_id) for page, action_id, _ in site.tried}
    seen, queue = {site.start: 0}, deque([site.start])
    while queue:
        page = queue.popleft()
        for index, edge in enumerate(site.actions[page]):
            if edge.outcome is Outcome.MOVED and (page, action(index)) not in tried and edge.target not in seen:
                seen[edge.target] = seen[page] + 1
                queue.append(edge.target)
    if site.target not in seen:
        raise RuntimeError("the target cannot be reached: the site is malformed")
    return seen[site.target]
