"""For each case's digest papers with several versions, fetch arxiv.org/abs/<id>v1 and compare its title/authors with the records."""
from pathlib import Path
import html
import os
import re
import subprocess
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "verifiers"))
import digest as D
from fetch_records import DATES

os.makedirs("abs", exist_ok=True)


def page(arxiv_id):
    path = f"abs/{arxiv_id}v1.html"
    if not os.path.exists(path):
        subprocess.run(["curl", "-sSfL", "-o", path, f"https://arxiv.org/abs/{arxiv_id}v1"], check=True)
        time.sleep(3)
    return open(path, encoding="utf-8").read()


def parse(text):
    title = re.search(r'<h1 class="title mathjax"><span class="descriptor">Title:</span>(.*?)</h1>', text, re.S).group(1)
    authors_div = re.search(r'<div class="authors"><span class="descriptor">Authors:</span>(.*?)</div>', text, re.S).group(1)
    authors = [html.unescape(a) for a in re.findall(r"<a [^>]*>(.*?)</a>", authors_div)]
    meta = [html.unescape(m) for m in re.findall(r'<meta name="citation_title" content="(.*?)"', text)]
    return " ".join(html.unescape(title).split()), authors, meta


for case, date in DATES.items():
    recs = {r["id"]: r for r in D.records(D.TASK / f"use-cases/files/{case}/arxiv_records.xml")}
    ids = [p.split("/")[3].removesuffix("v1.pdf") for p in D.solve(case, date)["files"]]
    for i in ids:
        r = recs[i]
        t, a, meta = parse(page(i))
        same_t, same_a = t == D.title_line(r["title"]), a == r["authors"]
        print(case, i, f"v{r['version']}", "title" if not same_t else "     ", "authors" if not same_a else "       ")
        if not same_t:
            print("    latest:", D.title_line(r["title"]))
            print("    v1    :", t, "| meta:", meta)
        if not same_a:
            print("    latest:", r["authors"][:12])
            print("    v1    :", a[:12])
