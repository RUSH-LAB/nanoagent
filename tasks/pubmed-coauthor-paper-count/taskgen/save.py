"""Writes pubmed-coauthor-paper-count's cases: each use case (the agent asks PubMed itself) and its verifier holding
the byline PubMed's ESummary gave, asked once through the student's own loader (src/plugin/authors.py and its
client). Run from the repo root with .venv/bin/python."""

import json
import sys
from pathlib import Path

sys.path[:0] = ["submissions/pubmed-coauthor-paper-count/src", "submissions/pubmed-coauthor-paper-count"]
from plugin.authors import load_byline  # noqa: E402
from plugin.client import HttpxClient  # noqa: E402

TASK = Path("tasks/pubmed-coauthor-paper-count")
sys.path.insert(0, str(TASK / "verifiers"))
from byline import answer  # noqa: E402

# case: (PMID, what it tests, prompt)
CASES = {
    "001": ("9486653", "a small byline, the paper named by its DOI",
            "For our journal club slides: how many authors does PubMed list on the Fire et al. RNAi paper, "
            "doi 10.1038/35888?"),
    "002": ("22955616", "the byline is only the ENCODE Project Consortium, so no personal author at all, the paper named as the person remembers it",
            "I'm building a co-author network from PubMed and the 2012 ENCODE paper in Nature, the integrated encyclopedia of DNA elements one, looks odd in my data. How many authors does PubMed actually list on it?"),
    "003": ("32678530", "a collective group name heads the byline and is not a person",
            "I'm filling in our citation database and the field is 'number of authors' as PubMed lists them. What do "
            "I put for the RECOVERY dexamethasone paper, PMID 32678530?"),
    "004": ("33301246", "a trial group closes the byline and is not a person, the paper named as the person remembers it",
            "How many people are on the author list of Polack's 2020 NEJM paper on the Pfizer BNT162b2 vaccine, as PubMed has it? A reviewer asked us to report it."),
    "005": ("11237011", "a long byline with two names that appear twice, each appearance counted, plus a consortium, the paper named as the person remembers it",
            "My PI bet me the 2001 Nature human genome paper, the Lander one, has over 250 authors on PubMed. What's the exact number?"),
}
VERIFIER = '''"""Use case {case} of pubmed-coauthor-paper-count: PMID {pmid}, {what}."""

from byline import answer, check_answer

# PubMed ESummary's byline for PMID {pmid}, as (name, authtype), saved once by the taskgen script.
BYLINE = [{{"name": name, "authtype": kind}} for name, kind in [
{rows}
]]
EXPECTED = answer(BYLINE)


def check(run):
    return check_answer(run, EXPECTED)
'''

client = HttpxClient()
for case, (pmid, what, prompt) in CASES.items():
    byline = load_byline(client, pmid)
    rows = "\n".join(f"    ({json.dumps(r['name'], ensure_ascii=False)}, {json.dumps(r['authtype'])})," for r in byline)
    (TASK / "verifiers" / f"verifier_{case}.py").write_text(
        VERIFIER.format(case=case, pmid=pmid, what=what, rows=rows), encoding="utf-8")
    body = {"prompt": prompt, "verifier": f"verifiers/verifier_{case}.py", "hosts": ["eutils.ncbi.nlm.nih.gov"]}
    (TASK / "use-cases" / f"{case}.json").write_text(json.dumps(body, indent=2) + "\n", encoding="utf-8")
    distinct = len({r["name"] for r in byline if r["authtype"] == "Author"})
    print(case, pmid, answer(byline), "| all rows", len(byline), "| distinct people", distinct)
