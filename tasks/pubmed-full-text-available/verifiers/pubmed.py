"""PubMed's answers to the E-utilities searches selection.select_papers makes, saved from the live
service: each search term with its hit count and PMIDs. Cases 001-005 were saved on 2026-12-06.
Cases 006-010 were saved on 2026-12-09. The agent queries PubMed itself; the verifier replays these."""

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
    '"10.1056/NEJMoa1600177"[doi]': (1, ['27039945']),
    '"10.1056/NEJMoa1808779"[doi]': (1, ['30699054']),
    '"10.1056/NEJMoa2001017"[doi]': (1, ['31978945']),
    '"10.1056/NEJMoa2111437"[doi]': (1, ['34491661']),
    '"10.1109/CVPR.2016.90"[doi]': (0, []),
    '"10.1136/bmj.m806"[doi]': (1, ['32111656']),
    '"10.1177/0047237918762104"[doi]': (1, ['29534595']),
    '(25517348[uid] OR 25671798[uid] OR 25671797[uid] OR 25882376[uid] OR 25882510[uid] OR 26898852[uid]) AND free full text[sb]': (5, ['25882510', '25882376', '25671798', '25671797', '25517348']),
    '(25517706[uid] OR 30699054[uid] OR 29534595[uid] OR 27116918[uid]) AND free full text[sb]': (3, ['30699054', '27116918', '25517706']),
    '(26551272[uid] OR 20228401[uid] OR 27039945[uid] OR 34491661[uid]) AND free full text[sb]': (3, ['27039945', '26551272', '20228401']),
    '(28117445[uid] OR 27898976[uid] OR 31304302[uid] OR 30617339[uid]) AND free full text[sb]': (2, ['31304302', '28117445']),
    '(31995857[uid] OR 31978945[uid] OR 32111656[uid] OR 31986264[uid] OR 32108495[uid]) AND free full text[sb]': (3, ['31995857', '31986264', '31978945']),
    '25517348[uid]': (1, ['25517348']),
    '25517706[uid]': (1, ['25517706']),
    '25671797[uid]': (1, ['25671797']),
    '25671798[uid]': (1, ['25671798']),
    '25882376[uid]': (1, ['25882376']),
    '25882510[uid]': (1, ['25882510']),
    '26551272[uid]': (1, ['26551272']),
    '26898852[uid]': (1, ['26898852']),
    '31995857[uid]': (1, ['31995857']),
    '32108495[uid]': (1, ['32108495']),
    '34491661[uid]': (1, ['34491661']),
    '"10.1038/227680a0"[doi]': (1, ['5432063']),
    '"10.1126/science.1225829"[doi]': (1, ['22745249']),
    '1234567[uid]': (1, ['1234567']),
    '13054692[uid]': (1, ['13054692']),
    '26017442[uid]': (1, ['26017442']),
    '28117445[uid]': (1, ['28117445']),
    '29595935[uid]': (1, ['29595935']),
    '29927566[uid]': (1, ['29927566']),
    '5432063[uid]': (1, ['5432063']),
    '9486653[uid]': (1, ['9486653']),
    '99999999[uid]': (0, []),
    '(1234567[uid] OR 31995857[uid]) AND free full text[sb]': (1, ['31995857']),
    '(13054692[uid] OR 9486653[uid] OR 5432063[uid]) AND free full text[sb]': (0, []),
    '(26017442[uid] OR 28117445[uid]) AND free full text[sb]': (1, ['28117445']),
    '(29595935[uid] OR 1234567[uid] OR 29927566[uid]) AND free full text[sb]': (2, ['29595935', '29927566']),
    '(5432063[uid] OR 22745249[uid]) AND free full text[sb]': (1, ['22745249']),
}


class Saved:
    """The student's E-utilities client, answering from SEARCHES."""

    def get_json(self, url, params):
        if url != ESEARCH_URL or params["term"] not in SEARCHES:
            raise KeyError(f"no saved answer to {url} {params.get('term')}")
        count, ids = SEARCHES[params["term"]]
        return {"esearchresult": {"count": str(count), "idlist": ids}}
