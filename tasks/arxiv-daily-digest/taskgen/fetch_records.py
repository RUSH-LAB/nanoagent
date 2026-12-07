"""Run once, when the task is built, never by a verifier (it lives outside the repo; it imports the task's verifiers/digest.py from
the main checkout). It writes use-cases/files/NNN/arxiv_records.xml, the arXiv records a case
starts with, from which the agent and the verifier both work: for every family name on the case's watchlist, the arXiv API's author
query is run for papers first submitted from the day before the case's date to the day after, and for papers last updated on the
date, and each paper is kept once, as an Atom entry with the API's id, dates, title, authors and categories. Then it writes
verifiers/first_versions.json: for each digest paper, the title and authors its version 1 abstract page shows.
"""

from pathlib import Path
import datetime
import sys
import html
import json
import re
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "verifiers"))
from digest import ARXIV, ATOM, TASK, chosen, entries, name_tokens, watchlist

DATES = {"001": "2024-03-19", "002": "2024-03-12", "003": "2024-05-28", "004": "2024-02-08", "005": "2024-07-02"}
SEARCH = "{http://a9.com/-/spec/opensearch/1.1/}"


def query(search):
    records, start = [], 0
    while True:
        url = "https://export.arxiv.org/api/query?" + urllib.parse.urlencode({"search_query": search, "start": start, "max_results": 500})
        root = ET.fromstring(urllib.request.urlopen(url, timeout=120).read())
        time.sleep(3)
        found = entries(root)
        records += found
        start += len(found)
        if not found or start >= int(root.find(SEARCH + "totalResults").text):
            return records


def write_feed(path, records):
    """The records as an Atom feed in the API's own elements, sorted by id."""
    ET.register_namespace("", ATOM[1:-1])
    ET.register_namespace("arxiv", ARXIV[1:-1])
    feed = ET.Element(ATOM + "feed")
    for r in sorted(records, key=lambda r: r["id"]):
        entry = ET.SubElement(feed, ATOM + "entry")
        ET.SubElement(entry, ATOM + "id").text = f"http://arxiv.org/abs/{r['id']}v{r['version']}"
        ET.SubElement(entry, ATOM + "updated").text = r["updated"]
        ET.SubElement(entry, ATOM + "published").text = r["published"]
        ET.SubElement(entry, ATOM + "title").text = r["title"]
        for name in r["authors"]:
            ET.SubElement(ET.SubElement(entry, ATOM + "author"), ATOM + "name").text = name
        ET.SubElement(entry, ARXIV + "primary_category", term=r["primary"])
        for term in r["categories"]:
            ET.SubElement(entry, ATOM + "category", term=term)
    ET.indent(feed)
    ET.ElementTree(feed).write(path, encoding="utf-8", xml_declaration=True)


def fetch(case, date):
    day = datetime.date.fromisoformat(date)
    before, after, on = ((day + datetime.timedelta(days)).strftime("%Y%m%d") for days in (-1, 1, 0))
    records = {}
    for family in sorted({name_tokens(name)[-1] for name, _ in watchlist(TASK / f"use-cases/files/{case}/watchlist.csv")}):
        for search in (f"au:{family} AND submittedDate:[{before}0000 TO {after}2359]", f"au:{family} AND lastUpdatedDate:[{on}0000 TO {on}2359]"):
            for record in query(search):
                records[record["id"]] = record
    write_feed(TASK / f"verifiers/records/{case}.xml", records.values())


def first_version(arxiv_id):
    """{title, authors} as https://arxiv.org/abs/<id>v1 shows them."""
    page = urllib.request.urlopen(f"https://arxiv.org/abs/{arxiv_id}v1", timeout=120).read().decode("utf-8")
    time.sleep(3)
    title = re.search(r'<h1 class="title mathjax"><span class="descriptor">Title:</span>(.*?)</h1>', page, re.S).group(1)
    authors = re.search(r'<div class="authors"><span class="descriptor">Authors:</span>(.*?)</div>', page, re.S).group(1)
    return {"title": " ".join(html.unescape(title).split()), "authors": [html.unescape(name) for name in re.findall(r"<a [^>]*>(.*?)</a>", authors)]}


if __name__ == "__main__":
    for case, date in DATES.items():
        fetch(case, date)
    first = {r["id"]: first_version(r["id"]) for case, date in DATES.items() for r in chosen(case, date)}
    (TASK / "verifiers/first_versions.json").write_text(json.dumps(dict(sorted(first.items())), indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
