"""Routes built from a seed's map, as an agent that explored the site would submit them."""

from __future__ import annotations

from collections import deque

from contract import EscapeInput, Outcome, SiteMapOutput
from plugin import map_site


def site_map(seed: int) -> SiteMapOutput:
    return map_site(EscapeInput(seed=seed, max_steps=40), None)


def shortest_route(found: SiteMapOutput, start: str | None = None, target: str | None = None) -> list[dict]:
    """The shortest route's steps from ``start`` to ``target`` (the map's own by default), avoiding tried actions."""
    tried = {(item.page_id, item.action_id) for item in found.tried}
    pages = {page.page_id: page for page in found.pages}
    start = start or found.start_page_id
    came: dict[str, dict | None] = {start: None}
    queue = deque([start])
    while queue:
        here = queue.popleft()
        for act in pages[here].actions:
            usable = act.outcome is Outcome.MOVED and (here, act.action_id) not in tried
            if usable and act.next_page_id not in came:
                came[act.next_page_id] = {"page_id": here, "action_id": act.action_id, "next_page_id": act.next_page_id}
                queue.append(act.next_page_id)
    steps, here = [], target or found.target_page_id
    while came[here] is not None:
        steps.append(came[here])
        here = came[here]["page_id"]
    return steps[::-1]


def reached(steps: list[dict]) -> dict:
    return {"status": "reached", "steps": steps, "final_page_id": steps[-1]["next_page_id"] if steps else "p00"}


def detour_through_loop(found: SiteMapOutput) -> list[dict]:
    """A valid but longer route: from the start into the loop pages, around them once, back out, then on."""
    pages = {page.page_id: page for page in found.pages}
    loop = next(page for page in found.pages if any(act.label.startswith("Return to ") for act in page.actions))
    back = next(act for act in loop.actions if act.label.startswith("Return to "))
    entry = back.next_page_id
    first = next(page for page in found.pages if any(act.next_page_id == loop.page_id for act in page.actions))
    into = next(act for act in pages[entry].actions if act.next_page_id == first.page_id)
    to_loop = next(act for act in first.actions if act.next_page_id == loop.page_id)
    detour = [
        {"page_id": entry, "action_id": into.action_id, "next_page_id": first.page_id},
        {"page_id": first.page_id, "action_id": to_loop.action_id, "next_page_id": loop.page_id},
        {"page_id": loop.page_id, "action_id": back.action_id, "next_page_id": entry},
    ]
    return shortest_route(found, target=entry) + detour + shortest_route(found, start=entry)
