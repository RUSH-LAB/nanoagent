"""Run once, when the task is built, never by a verifier: writes verifiers/facts/NNN.json, the arXiv records each case's digest is
computed from. For every family name on the case's watchlist, the arXiv API's author query is run for papers first submitted from
the day before the case's date to the day after, and for papers updated on the date; each record keeps what the digest needs.
"""

import datetime
import json
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

from digest import TASK, name_tokens, watchlist

DATES = {"001": "2024-03-19", "002": "2024-03-12", "003": "2024-05-28", "004": "2024-02-08", "005": "2024-07-02"}
ATOM, ARXIV, SEARCH = "{http://www.w3.org/2005/Atom}", "{http://arxiv.org/schemas/atom}", "{http://a9.com/-/spec/opensearch/1.1/}"


def query(search):
    records, start = [], 0
    while True:
        url = "https://export.arxiv.org/api/query?" + urllib.parse.urlencode({"search_query": search, "start": start, "max_results": 500})
        root = ET.fromstring(urllib.request.urlopen(url, timeout=120).read())
        time.sleep(3)
        entries = root.findall(ATOM + "entry")
        for entry in entries:
            arxiv_id, version = entry.find(ATOM + "id").text.rsplit("/", 1)[1].split("v")
            records.append(
                {
                    "id": arxiv_id,
                    "version": int(version),
                    "published": entry.find(ATOM + "published").text,
                    "updated": entry.find(ATOM + "updated").text,
                    "title": entry.find(ATOM + "title").text,
                    "authors": [author.find(ATOM + "name").text for author in entry.findall(ATOM + "author")],
                    "primary": entry.find(ARXIV + "primary_category").get("term"),
                    "categories": [category.get("term") for category in entry.findall(ATOM + "category")],
                }
            )
        start += len(entries)
        if not entries or start >= int(root.find(SEARCH + "totalResults").text):
            return records


def fetch(case, date):
    day = datetime.date.fromisoformat(date)
    before, after, on = ((day + datetime.timedelta(days)).strftime("%Y%m%d") for days in (-1, 1, 0))
    records = {}
    for family in sorted({name_tokens(name)[-1] for name, _ in watchlist(TASK / f"use-cases/files/{case}/watchlist.csv")}):
        for search in (f"au:{family} AND submittedDate:[{before}0000 TO {after}2359]", f"au:{family} AND lastUpdatedDate:[{on}0000 TO {on}2359]"):
            for record in query(search):
                records[record["id"]] = record
    path = TASK / f"verifiers/facts/{case}.json"
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(sorted(records.values(), key=lambda r: r["id"]), indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    for case, date in DATES.items():
        fetch(case, date)
