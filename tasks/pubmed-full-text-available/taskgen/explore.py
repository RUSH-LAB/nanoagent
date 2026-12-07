"""Looks papers up in PubMed: .venv/bin/python explore.py search <term> | explore.py show <pmid>..."""

import sys
import time

import httpx

EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
http = httpx.Client(timeout=30)


def get(name, **params):
    time.sleep(0.4)
    return http.get(EUTILS + name, params={"retmode": "json", "db": "pubmed", **params}).json()


def ids(term, retmax=8):
    result = get("esearch.fcgi", term=term, retmax=str(retmax))["esearchresult"]
    return result["count"], result["idlist"]


if sys.argv[1] == "search":
    print(ids(sys.argv[2]))
else:
    pmids = sys.argv[2:]
    summary = get("esummary.fcgi", id=",".join(pmids))["result"]
    free = set(ids("(" + " OR ".join(f"{p}[uid]" for p in pmids) + ") AND free full text[sb]", 50)[1])
    pmc = set(ids("(" + " OR ".join(f"{p}[uid]" for p in pmids) + ") AND \"pubmed pmc\"[sb]", 50)[1])
    for p in pmids:
        r = summary[p]
        doi = next((a["value"] for a in r.get("articleids", []) if a["idtype"] == "doi"), "")
        print(p, "FREE" if p in free else "----", "PMC" if p in pmc else "---", r["pubdate"][:4], r["source"], doi,
              "|", r["title"])
