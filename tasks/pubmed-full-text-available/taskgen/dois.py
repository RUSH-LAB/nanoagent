"""Resolves DOIs in PubMed with an exact [doi] search and shows them: .venv/bin/python dois.py <doi>..."""

import subprocess
import sys
import time

import httpx

found = []
for doi in sys.argv[1:]:
    time.sleep(0.4)
    result = httpx.get("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi",
                       params={"db": "pubmed", "retmode": "json", "term": f'"{doi}"[doi]', "retmax": "3"}).json()
    ids = result["esearchresult"]["idlist"]
    print(doi, "->", ids)
    found += ids
subprocess.run([sys.executable, __file__.replace("dois.py", "explore.py"), "show", *found], check=True)
