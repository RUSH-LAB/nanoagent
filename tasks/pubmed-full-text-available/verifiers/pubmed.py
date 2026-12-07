"""PubMed's answers to the E-utilities searches selection.select_papers makes for the five cases, saved on
2026-12-06 from the live service by ~/Code/nanoagent-taskgen/pubmed-full-text-available/gen.py: each
search term with its hit count and PMIDs. The agent queries PubMed itself; the verifier replays these."""

ESEARCH_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
ESUMMARY_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi"
TOOL_NAME = "pubmed-full-text-available"
SEARCHES = {
    '"10.1001/jama.2016.17216"[doi]': (1, ['27898976']),
    '"10.1016/S0140-6736(16)30272-0"[doi]': (1, ['27116918']),
    '"10.1016/S0140-6736(20)30183-5"[doi]': (1, ['31986264']),
    '"10.1038/nature21056"[doi]': (1, ['28117445']),
    '"10.1038/s41591-018-0300-7"[doi]': (1, ['30617339']),
    '"10.1038/s41746-018-0029-1"[doi]': (1, ['31304302']),
    '"10.1056/NEJMoa1001286"[doi]': (1, ['20228401']),
    '"10.1056/NEJMoa1411587"[doi]': (1, ['25517348']),
    '"10.1056/NEJMoa1415061"[doi]': (1, ['25882376']),
    '"10.1056/NEJMoa1503780"[doi]': (1, ['25882510']),
    '"10.1056/NEJMoa1600177"[doi]': (1, ['27039945']),
    '"10.1056/NEJMoa1808779"[doi]': (1, ['30699054']),
    '"10.1056/NEJMoa2001017"[doi]': (1, ['31978945']),
    '"10.1056/NEJMoa2111437"[doi]': (1, ['34491661']),
    '"10.1109/CVPR.2016.90"[doi]': (0, []),
    '"10.1136/bmj.m806"[doi]': (1, ['32111656']),
    '"10.1161/STROKEAHA.116.015166"[doi]': (1, ['28008095']),
    '"10.1177/0047237918762104"[doi]': (1, ['29534595']),
    '(25517348[uid] OR 25671798[uid] OR 25671797[uid] OR 25882376[uid] OR 25882510[uid] OR 26898852[uid] OR 28008095[uid]) AND free full text[sb]': (5, ['25882510', '25882376', '25671798', '25671797', '25517348']),
    '(25517706[uid] OR 30699054[uid] OR 29534595[uid] OR 27116918[uid]) AND free full text[sb]': (3, ['30699054', '27116918', '25517706']),
    '(26551272[uid] OR 20228401[uid] OR 27039945[uid] OR 34491661[uid]) AND free full text[sb]': (3, ['27039945', '26551272', '20228401']),
    '(28117445[uid] OR 27898976[uid] OR 31304302[uid] OR 30617339[uid]) AND free full text[sb]': (2, ['31304302', '28117445']),
    '(31995857[uid] OR 31978945[uid] OR 32111656[uid] OR 31986264[uid] OR 32108495[uid]) AND free full text[sb]': (3, ['31995857', '31986264', '31978945']),
    '25517706[uid]': (1, ['25517706']),
    '25671797[uid]': (1, ['25671797']),
    '25671798[uid]': (1, ['25671798']),
    '26551272[uid]': (1, ['26551272']),
    '26898852[uid]': (1, ['26898852']),
    '31995857[uid]': (1, ['31995857']),
    '32108495[uid]': (1, ['32108495']),
    '34491661[uid]': (1, ['34491661']),
}


class Saved:
    """The student's E-utilities client, answering from SEARCHES."""

    def get_json(self, url, params):
        if url != ESEARCH_URL or params["term"] not in SEARCHES:
            raise KeyError(f"no saved answer to {url} {params.get('term')}")
        count, ids = SEARCHES[params["term"]]
        return {"esearchresult": {"count": str(count), "idlist": ids}}
