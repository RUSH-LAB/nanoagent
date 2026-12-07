"""Writes each dead-end-escape-route case's .portal/session.bin: the portal's pages and links (the site itself, so the
skill's tool holds no generator), the page it is on and no clicks. Sites start from the student's simulated website
(src/plugin/site.py: build_site) on a seed; cases 003 and 005 are then shaped by hand. Prints each case's target and
what the person remembers, for the prompt and the verifier's facts. Run from the repo root."""

import importlib.util
import sys
from pathlib import Path

REPO = Path.cwd()
SUB = REPO / "submissions/dead-end-escape-route"
TASK = REPO / "tasks/dead-end-escape-route"
sys.path[:0] = [str(SUB / "src"), str(SUB)]
from plugin.site import build_site  # noqa: E402

CASES = {"001": 42, "002": 7, "003": 1234, "004": 90210, "005": 555}


def plain(seed):
    """The student's site as {titles, links: page -> [[label, outcome, target]]}, start, target and the remembered
    failures as (page, label, kind)."""
    site = build_site(seed)
    links = {page: [[e.label, e.outcome.value, e.target] for e in edges] for page, edges in site.actions.items()}
    remembered = [(page, links[page][int(a[1:])][0], kind.value) for page, a, kind in site.tried]
    return {"titles": dict(site.titles), "links": links}, site.start, site.target, remembered


def page_of(site, title):
    return next(page for page, name in site["titles"].items() if name == title)


def rename(site, old, new):
    """Retitle a page, and every link label that names it."""
    site["titles"][page_of(site, old)] = new
    for links in site["links"].values():
        for link in links:
            link[0] = link[0].replace(old, new)


def unlink(site, title, label):
    links = site["links"][page_of(site, title)]
    links.remove(next(link for link in links if link[0] == label))


def shape_003(site, remembered):
    """The target behind the loop: Export Complete is reached only from the two pages that link to each other off
    Home (retitled Data Export and Export Options), not from the end of the long run of pages."""
    rename(site, "Special Offers", "Data Export")
    rename(site, "Offer Details", "Export Options")
    unlink(site, "Order Status", "Open Export Complete")
    unlink(site, "Message Inbox", "Open Export Complete")
    site["links"][page_of(site, "Export Options")].insert(1, ["Open Export Complete", "moved", page_of(site, "Export Complete")])
    return remembered


def shape_005(site, remembered):
    """A link that works now but that the person remembers erroring lies on the shortest way: Open Usage Summary on
    Billing History. Shipping Details is entered from Device List instead of Billing History, so every allowed way
    takes one click more. The person no longer mentions Fast Track on Billing History."""
    unlink(site, "Billing History", "Open Shipping Details")
    site["links"][page_of(site, "Device List")].insert(1, ["Open Shipping Details", "moved", page_of(site, "Shipping Details")])
    billing = page_of(site, "Billing History")
    return [item for item in remembered if item[:2] != (billing, "Fast Track")] + [(billing, "Open Usage Summary", "broken")]


SHAPE = {"003": shape_003, "005": shape_005}


def show(case, site, start, target, remembered):
    print(case, "start", site["titles"][start], "target", site["titles"][target])
    for page, links in site["links"].items():
        print("  ", site["titles"][page], "->", [(label, outcome[0], site["titles"][to]) for label, outcome, to in links])
    print("   remembered", [(site["titles"][p], label, kind) for p, label, kind in remembered])


if __name__ == "__main__":
    if sys.argv[1:] == ["show"]:
        for case, seed in CASES.items():
            show(case, *plain(seed))
        sys.exit()
    spec = importlib.util.spec_from_file_location("portal", TASK / "skill/use-portal/tools/portal.py")
    portal = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(portal)
    for case, seed in CASES.items():
        site, start, target, remembered = plain(seed)
        if case in SHAPE:
            remembered = SHAPE[case](site, remembered)
        for links in site["links"].values():
            assert len({link[0] for link in links}) == len(links)
        portal.save({"site": site, "page": start, "clicks": []}, TASK / f"use-cases/files/{case}/.portal/session.bin")
        show(case, site, start, target, remembered)
        print(f"   TARGET = {site['titles'][target]!r}")
        print(f"   REMEMBERED = {[(site['titles'][p], label) for p, label, _ in remembered]!r}")
