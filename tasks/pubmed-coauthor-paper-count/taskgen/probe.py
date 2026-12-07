"""Prints what PubMed's ESummary gives for candidate papers, through the student's own byline loader. Run from the
repo root with .venv/bin/python."""

import sys

sys.path[:0] = ["submissions/pubmed-coauthor-paper-count/src", "submissions/pubmed-coauthor-paper-count"]
from plugin.authors import load_byline  # noqa: E402
from plugin.client import HttpxClient  # noqa: E402

client = HttpxClient()
for pmid in sys.argv[1:]:
    byline = load_byline(client, pmid)
    kinds = [row["authtype"] for row in byline]
    print(pmid, "Author", kinds.count("Author"), "Collective", [r["name"] for r in byline if r["authtype"] != "Author"],
          "names", [r["name"] for r in byline][:4], "...", len(byline), "rows", "dupes",
          len(byline) - len({r["name"] for r in byline}))
