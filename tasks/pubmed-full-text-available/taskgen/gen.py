"""Writes pubmed-full-text-available's five cases and verifiers, and checks that every plausible mistake changes some
case.

    .venv/bin/python gen.py <repo> save   once: runs the student's select_papers against the live E-utilities,
                                          recording PubMed's answer to each of its queries into verifiers/pubmed.py,
                                          and saves each paper's PMC status (for the mistakes) beside this script
    .venv/bin/python gen.py <repo>        writes the cases from the saved answers
"""

import json
import sys
import time
from datetime import date
from pathlib import Path

REPO = Path(sys.argv[1])
TASK = REPO / "tasks/pubmed-full-text-available"
HERE = Path(__file__).resolve().parent

# Each case: the list's papers (kind, value), the file holding the list (or None), the prompt.
CASES = {
    "001": ([("pmid", "31995857"), ("doi", "10.1056/NEJMoa2001017"), ("doi", "10.1136/bmj.m806"),
             ("doi", "10.1016/S0140-6736(20)30183-5"), ("pmid", "32108495")], None,
            "I'm putting together background reading on the early COVID-19 outbreak for a seminar. Which of these "
            "does PubMed have free full text for? PMID 31995857, DOI 10.1056/NEJMoa2001017, DOI 10.1136/bmj.m806, "
            "DOI 10.1016/S0140-6736(20)30183-5 and PMID 32108495."),
    # Named as a person remembers them: MR CLEAN, ESCAPE, EXTEND-IA, SWIFT PRIME, REVASCAT, HERMES.
    "002": ([("pmid", "25517348"), ("pmid", "25671798"), ("pmid", "25671797"), ("pmid", "25882376"),
             ("pmid", "25882510"), ("pmid", "26898852")], None,
            "For Thursday's journal club on thrombectomy, which of these can the residents read for free, going by "
            "PubMed's free full text filter? The five 2015 NEJM trials, MR CLEAN, ESCAPE, EXTEND-IA, SWIFT PRIME and "
            "REVASCAT, plus the HERMES meta-analysis in the Lancet the year after."),
    "003": ([("doi", "10.1038/nature21056"), ("doi", "10.1001/jama.2016.17216"), ("doi", "10.1109/CVPR.2016.90"),
             ("doi", "10.1038/s41746-018-0029-1"), ("doi", "10.1038/s41591-018-0300-7")], None,
            "Which papers on my deep learning in medicine list have free full text in PubMed? 10.1038/nature21056, "
            "10.1001/jama.2016.17216, 10.1109/CVPR.2016.90, 10.1038/s41746-018-0029-1 and 10.1038/s41591-018-0300-7"),
    "004": ([("pmid", "25517706"), ("doi", "10.1056/NEJMoa1808779"), ("doi", "10.1177/0047237918762104"),
             ("doi", "10.1016/S0140-6736(16)30272-0"), ("doi", "10.1056/nejmoa1808779")],
            None,
            "My co-author sent the reference list for our smoking cessation review: PMID 25517706, DOI "
            "10.1056/NEJMoa1808779, DOI 10.1177/0047237918762104, DOI 10.1016/S0140-6736(16)30272-0 and DOI "
            "10.1056/nejmoa1808779. Which of them have free full text in PubMed? I need to know what our students "
            "will be able to open."),
    "005": ([("pmid", "26551272"), ("doi", "10.1056/NEJMoa1001286"), ("doi", "10.1056/NEJMoa1600177"),
             ("pmid", "34491661"), ("pmid", "26551272"), ("doi", "10.1056/NEJMoa2111437")],
            None,
            "Here's the hypertension journal club list for the spring term: PMID 26551272, "
            "doi:10.1056/NEJMoa1001286, https://doi.org/10.1056/NEJMoa1600177, PMID 34491661, PMID 26551272 again, "
            "and https://doi.org/10.1056/NEJMoa2111437. Which of them are free full text in PubMed? I'd like to share "
            "only the ones everyone can open."),
}
FACTS = HERE / "pmc.json"

if sys.argv[2:] == ["save"]:
    sys.path[:0] = [str(REPO / "submissions/pubmed-full-text-available/src"),
                    str(REPO / "submissions/pubmed-full-text-available")]
    from contract import FullTextInput, Paper, PaperKind
    from plugin.client import ESEARCH_URL, HttpxClient
    from plugin.select import select_papers

    class Recording(HttpxClient):
        searches = {}

        def get_json(self, url, params):
            if url != ESEARCH_URL:
                raise ValueError(f"no title is looked up here: {url}")
            body = super().get_json(url, params)
            result = body["esearchresult"]
            self.searches[params["term"]] = (int(result["count"]), result["idlist"])
            return body

    client = Recording()
    pmc = {}
    for n, (papers, _, _) in CASES.items():
        given = FullTextInput(papers=[Paper(kind=PaperKind(kind), value=value) for kind, value in papers])
        _, rows = select_papers(given, client)
        found = sorted({row["pmid"] for row in rows if row["pmid"]})
        term = "(" + " OR ".join(f"{p}[uid]" for p in found) + ') AND "pubmed pmc"[sb]'
        time.sleep(0.4)
        pmc[n] = client.get_json(ESEARCH_URL, {"db": "pubmed", "term": term, "retmode": "json", "retmax": "50"})[
            "esearchresult"]["idlist"]
        client.searches.pop(term)
        print(n, rows)
    FACTS.write_text(json.dumps(pmc, indent=1) + "\n")
    lines = [f"    {term!r}: {answer!r}," for term, answer in sorted(client.searches.items())]
    (TASK / "verifiers/pubmed.py").write_text(f'''"""PubMed's answers to the E-utilities searches selection.select_papers makes for the five cases, saved on
{date.today().isoformat()} from the live service by tasks/pubmed-full-text-available/taskgen/gen.py: each
search term with its hit count and PMIDs. The agent queries PubMed itself; the verifier replays these."""

ESEARCH_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
ESUMMARY_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi"
TOOL_NAME = "pubmed-full-text-available"
SEARCHES = {{
{chr(10).join(lines)}
}}


class Saved:
    """The student's E-utilities client, answering from SEARCHES."""

    def get_json(self, url, params):
        if url != ESEARCH_URL or params["term"] not in SEARCHES:
            raise KeyError(f"no saved answer to {{url}} {{params.get('term')}}")
        count, ids = SEARCHES[params["term"]]
        return {{"esearchresult": {{"count": str(count), "idlist": ids}}}}
''', encoding="utf-8")

sys.path.insert(0, str(TASK / "verifiers"))
import reading  # noqa: E402

VERIFIER = '''"""Use case {n} of pubmed-full-text-available."""

from reading import check_free, free

# The papers on the person's list, in its order.
PAPERS = {papers!r}
EXPECTED = free(PAPERS)


def check(run):
    return check_free(run, EXPECTED)
'''
for n, (papers, attached, prompt) in CASES.items():
    case = {"prompt": prompt, "verifier": f"verifiers/verifier_{n}.py", "hosts": ["eutils.ncbi.nlm.nih.gov"]}
    if attached:
        name, text = attached
        (TASK / "use-cases/files" / n).mkdir(parents=True, exist_ok=True)
        (TASK / "use-cases/files" / n / name).write_text(text, encoding="utf-8")
        case["files"] = {name: f"use-cases/files/{n}/{name}"}
    (TASK / f"verifiers/verifier_{n}.py").write_text(VERIFIER.format(n=n, papers=papers), encoding="utf-8")
    (TASK / f"use-cases/{n}.json").write_text(json.dumps(case, indent=2) + "\n", encoding="utf-8")

# The mistakes: PMC's free archive taken for PubMed's free full text; a repeated entry listed again.
pmc = json.loads(FACTS.read_text())
bad = False
caught = {"PMC's archive taken for free full text": [], "a repeated entry listed again": []}
for n, (papers, _, _) in CASES.items():
    expected = reading.free(papers)
    print(n, expected)
    rows = reading.select_papers(reading.FullTextInput(papers=[reading.Paper(kind=reading.PaperKind(k), value=v)
                                                               for k, v in papers]), reading.Saved())[1]
    in_pmc = [reading.line(reading.Paper(kind=reading.PaperKind(r["kind"]), value=r["value"])) for r in rows
              if r["pmid"] in pmc[n]]
    seen, pmc_lines = set(), []
    for text in in_pmc:
        if reading.key(text) not in seen:
            seen.add(reading.key(text))
            pmc_lines.append(text)
    if [reading.key(t) for t in pmc_lines or [reading.NONE]] != [reading.key(t) for t in expected]:
        caught["PMC's archive taken for free full text"].append(n)
    repeated = [reading.line(reading.Paper(kind=reading.PaperKind(r["kind"]), value=r["value"])) for r in rows
                if r["available"]]
    if [reading.key(t) for t in repeated or [reading.NONE]] != [reading.key(t) for t in expected]:
        caught["a repeated entry listed again"].append(n)
for mistake, cases in caught.items():
    print(f"{mistake:42} {' '.join(cases) or 'NONE'}")
    bad |= not cases
sys.exit(1 if bad else 0)
