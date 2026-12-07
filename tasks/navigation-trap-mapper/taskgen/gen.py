"""Builds tasks/navigation-trap-mapper from the student's site generator. Run from the worktree: python3 gen.py

Each case is one of the student's seeded sites, written as a crawler's outlinks export (all_outlinks.csv: Source,
Destination, Anchor Text, full URLs, Home first and then in crawl order) and graded with the student's
verifier/checks.py, copied unchanged. One thing is added to each site: two old pages still in the sitemap that link
only to each other and that nothing links to, so that a page which cannot reach the target but cannot be reached from
Home either is in every case (the student's unreachable pages all link into the site and so reach the target)."""

import csv
import importlib
import importlib.util
import json
import re
import shutil
import sys
from collections import deque
from pathlib import Path

HERE = Path(__file__).resolve().parent
SUB = Path.cwd() / "submissions/navigation-trap-mapper"
OUT = Path.cwd() / "tasks/navigation-trap-mapper"
spec = importlib.util.spec_from_file_location("trapsite", SUB / "src/plugin/site.py")
trapsite = importlib.util.module_from_spec(spec)
sys.modules["trapsite"] = trapsite
spec.loader.exec_module(trapsite)

CASES = {
    "001": {"seed": 2, "host": "https://app.ledgerloft.io",
            "prompt": "I ran a crawl of our web app and exported every internal link, it's attached. Which pages can "
                      "a user get to from the home page but then have no way at all to reach the Support Ticket "
                      "page? Those are the dead ends I need to fix before the support relaunch."},
    "002": {"seed": 12, "host": "https://console.vaultbridge.dev",
            "prompt": "Security review asked us to make sure people can always find the Security Keys page. Here's "
                      "the outlinks export from our crawler. List every page you can land on from Home that never "
                      "leads to Security Keys, however many clicks you take."},
    "003": {"seed": 15, "host": "https://dash.pipewell.com",
            "prompt": "Developers keep telling us they get stuck and can't find API Tokens in the dashboard. Attached "
                      "is the full link export from a crawl. Which pages reachable from the home page have no path "
                      "onward to API Tokens?"},
    "004": {"seed": 27, "host": "https://app.crewnote.co",
            "prompt": "Before we redesign navigation I want a list of the pages that strand people: you can reach "
                      "them from Home, but from there you can never get to Team Members. The crawler's outlinks "
                      "export is attached."},
    "005": {"seed": 30, "host": "https://www.shelfscout.com",
            "prompt": "Our crawl export is attached. Which pages can a visitor reach from the home page but never "
                      "get from there to Saved Searches? I'm checking whether the new saved-search feature is "
                      "reachable from everywhere it should be."},
}
VERIFIER = '''"""Use case {n} of navigation-trap-mapper: pages reachable from Home that never reach {title}."""

from navmap import check as check_answer
from navmap import solve

START = "{start}"
# The page the message names.
TARGET = "{target}"
EXPECTED = solve("{n}", START, TARGET)


def check(run):
    return check_answer(run, EXPECTED)
'''


def slug(title):
    return re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")


shutil.rmtree(OUT / "use-cases", ignore_errors=True)
(OUT / "verifiers").mkdir(parents=True, exist_ok=True)
shutil.copy(SUB / "verifier/checks.py", OUT / "verifiers/checks.py")
shutil.copy(HERE / "navmap.py", OUT / "verifiers/navmap.py")
sys.path.insert(0, str(OUT / "verifiers"))
graphs = {}
for n, case in CASES.items():
    site = trapsite.build_site(case["seed"])
    titles = {page: title.removeprefix("Goal: ") for page, title in site.titles.items()}
    links = {page: list(found) for page, found in site.links.items()}
    orphans = [title for title in trapsite.TITLES if title not in titles.values()][:2]
    links["p90"], links["p91"] = ["p91"], ["p90"]
    titles["p90"], titles["p91"] = orphans
    url = {page: case["host"] + ("/" if page == site.start else "/" + slug(title)) for page, title in titles.items()}
    # Crawl order: Home, then breadth first along links, then pages found only in the sitemap.
    order, queue = [site.start], deque([site.start])
    while queue:
        for there in links[queue.popleft()]:
            if there not in order:
                order.append(there)
                queue.append(there)
    order += sorted(set(links) - set(order))
    folder = OUT / "use-cases/files" / n
    folder.mkdir(parents=True)
    with open(folder / "all_outlinks.csv", "w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["Source", "Destination", "Anchor Text"])
        for page in order:
            for there in links[page]:
                writer.writerow([url[page], url[there], titles[there]])
    (OUT / f"verifiers/verifier_{n}.py").write_text(VERIFIER.format(
        n=n, title=titles[site.target], start=url[site.start], target=url[site.target]), encoding="utf-8")
    (OUT / f"use-cases/{n}.json").write_text(json.dumps({
        "prompt": case["prompt"], "verifier": f"verifiers/verifier_{n}.py",
        "files": {"all_outlinks.csv": f"use-cases/files/{n}/all_outlinks.csv"}}, indent=2) + "\n", encoding="utf-8")
    expected = importlib.import_module(f"verifier_{n}").EXPECTED
    # The added pages are not reachable from Home, so the traps are the student's own.
    assert expected == sorted(url[page] for page in trapsite.trap_pages(site)), n
    assert titles[site.target] in case["prompt"], n
    graphs[n] = (url[site.start], url[site.target], {url[p]: [url[q] for q in found] for p, found in links.items()})
    print(n, titles[site.target], len(expected), "traps")


# The plausible mistakes; each must change some case's answer.
def reach(start, links):
    seen, queue = {start}, deque([start])
    while queue:
        for there in links.get(queue.popleft(), []):
            if there not in seen:
                seen.add(there)
                queue.append(there)
    return seen


def backward(links):
    back = {page: [] for page in links}
    for page, found in links.items():
        for there in found:
            back[there].append(page)
    return back


def undirected(start, target, links):
    both = {page: found + backward(links)[page] for page, found in links.items()}
    return reach(start, both) - reach(target, both)


def no_links_only(start, target, links):
    return {page for page in reach(start, links) if not links[page]}


def ignoring_home(start, target, links):
    return set(links) - reach(target, backward(links))


def cycles_and_dead_ends_only(start, target, links):
    """Trap pages on a loop of their own or with no links; a page whose links only lead into a loop is missed."""
    traps = reach(start, links) - reach(target, backward(links))
    return {page for page in traps if not links[page] or page in reach_after(page, links)}


def reach_after(page, links):
    return set().union(*(reach(there, links) for there in links[page])) if links[page] else set()


MISTAKES = {"links followed both ways": undirected, "only pages with no links": no_links_only,
            "pages not reachable from Home counted": ignoring_home,
            "a page leading only into a loop missed": cycles_and_dead_ends_only}
for mistake, wrong in MISTAKES.items():
    caught = [n for n, (start, target, links) in graphs.items()
              if sorted(wrong(start, target, links)) != importlib.import_module(f"verifier_{n}").EXPECTED]
    print(f"{mistake}: {caught}")
    assert caught, mistake
for cache in (OUT / "verifiers").glob("__pycache__"):
    shutil.rmtree(cache)
