"""The account portal, driven from the command line: `python portal.py look` shows the page you are on and its links,
and `python portal.py click "<link>"` clicks the link of that name on it. Run it from the folder that holds the
portal's session, .portal/session.bin.

The site is the student's simulated website (src/plugin/site.py: build_site), built from the session's seed alone."""

import hashlib
import json
import sys
import zlib
from dataclasses import dataclass
from itertools import pairwise
from pathlib import Path

SESSION = Path(".portal/session.bin")
START = "p00"
MOVED, BROKEN = "moved", "broken"
TITLES = (
    "Account Overview", "Activity Log", "Billing History", "Data Export", "Device List", "Help Center",
    "Invoice Archive", "Message Inbox", "Notification Rules", "Order Status", "Payment Methods",
    "Plan Upgrade", "Privacy Center", "Project Board", "Report Builder", "Saved Searches", "Security Keys",
    "Shipping Details", "Support Ticket", "Team Members", "Usage Summary", "Workspace Settings",
)
TARGETS = ("Export Complete", "Ticket Submitted", "Upgrade Confirmed", "Report Ready", "Key Revoked")
TRAPS = (("Special Offers", "Offer Details"), ("Partner Deals", "Deal Terms"), ("Community Forum", "Forum Thread"))
BROKEN_LABELS = ("Quick Checkout", "Skip Ahead", "Fast Track", "One-Click Finish", "Express Lane")


@dataclass(frozen=True)
class Edge:
    label: str
    outcome: str
    target: str


@dataclass(frozen=True)
class Site:
    start: str
    target: str
    titles: dict
    actions: dict  # page -> its links, in the order the page shows them
    tried: tuple  # (page, link index, "broken" or "dead_end"): the failures the person remembers


class Draws:
    """A deterministic stream of choices from the seed: SHA-256 of the seed and a counter."""

    def __init__(self, seed):
        self.seed, self.count = seed, 0

    def below(self, bound):
        digest = hashlib.sha256(f"dead-end-escape:{self.seed}:{self.count}".encode()).digest()
        self.count += 1
        return int.from_bytes(digest[:8], "big") % bound

    def shuffled(self, items):
        items = list(items)
        for index in range(len(items) - 1, 0, -1):
            other = self.below(index + 1)
            items[index], items[other] = items[other], items[index]
        return items


def build_site(seed):
    draws = Draws(seed)
    main_count = 5 + draws.below(3)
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

    edges = {page: [] for page in pages}

    def link(source, target, label=None):
        edge = Edge(label or f"Open {titles[target]}", MOVED, target)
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

    loop_entry = main[draws.below(main_count - 2)]
    link(loop_entry, loop_pages[0])
    link(loop_pages[0], loop_pages[1])
    link(loop_pages[1], loop_pages[0], f"Back to {titles[loop_pages[0]]}")
    link(loop_pages[1], loop_entry, f"Return to {titles[loop_entry]}")
    dead_entry = main[draws.below(main_count - 2)]
    dead_in = link(dead_entry, dead_pages[0])
    link(dead_pages[0], dead_pages[1])
    link(dead_pages[1], dead_pages[0], f"Back to {titles[dead_pages[0]]}")

    broken = []
    for page, label in zip(draws.shuffled(main[:-1])[:3], draws.shuffled(BROKEN_LABELS)):
        edge = Edge(label, BROKEN, page)
        edges[page].append(edge)
        broken.append((page, edge))

    actions = {page: tuple(draws.shuffled(found)) for page, found in edges.items()}
    remembered = [(page, actions[page].index(edge), "broken") for page, edge in broken[1:]]
    remembered.append((dead_entry, actions[dead_entry].index(dead_in), "dead_end"))
    return Site(START, main[-1], titles, actions, tuple(sorted(remembered)))


def load(path=SESSION):
    """The session: {"seed", "page": the page you are on, "clicks": every click, [page, link name]}."""
    return json.loads(zlib.decompress(Path(path).read_bytes()))


def save(session, path=SESSION):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_bytes(zlib.compress(json.dumps(session, sort_keys=True).encode()))


def click(session, label):
    """The session after clicking the link named label on the current page, and what the portal shows."""
    site = build_site(session["seed"])
    page = session["page"]
    found = [edge for edge in site.actions[page] if edge.label == label]
    if not found:
        raise ValueError(f"there is no link {label!r} on {site.titles[page]}")
    edge = found[0]
    session = {**session, "clicks": [*session["clicks"], [page, label]]}
    if edge.outcome == BROKEN:
        return session, f"The page could not be loaded (error 500). You are still on {site.titles[page]}."
    return {**session, "page": edge.target}, ""


def view(session):
    site = build_site(session["seed"])
    page = session["page"]
    lines = [f"Page: {site.titles[page]}", "Links:"]
    lines += [f"  {edge.label}" for edge in site.actions[page]]
    return "\n".join(lines)


def main(arguments):
    session = load()
    if arguments == ["look"]:
        print(view(session))
    elif len(arguments) == 2 and arguments[0] == "click":
        try:
            session, message = click(session, arguments[1])
        except ValueError as error:
            sys.exit(f"{error}\n\n{view(session)}")
        save(session)
        if message:
            print(message)
        print(view(session))
    else:
        sys.exit('usage: python portal.py look | python portal.py click "<link name>"')


if __name__ == "__main__":
    main(sys.argv[1:])
