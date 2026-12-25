"""CourtListener, through its maker's own connector: US opinions, dockets and their filings, judges and oral arguments, read only.

The tools (connector.json, 9 of its 31) are those of https://github.com/freelawproject/courtlistener-mcp 1.3.4 at d7257970,
with the filters and choices of its client, github.com/freelawproject/courtlistener-api-client 2.3.5 at 1796d4bd (both
BSD-2-Clause, see LICENSE), whose answers and errors are kept, some of their code copied and shortened. Left out: what changes
an account (alerts, tags, prayers, wiki), get_api_usage, extract_citations, resume_citation_analysis (analyze_citations here
checks them all at once), and get_counts (every answer has its count). ENDPOINTS holds the 13 of the site's 45 endpoints
offered here; financial disclosures and Supreme Court filings are out. connector.json's instructions are without the parts on
those and on tags, and have one sentence, on docket-entries, from the maker's own skill courtlistener-docket-research in the same
repository; analyze_citations' description is without its paragraph on the two tools that are not here. A law firm's own
matters, drafts and filings, which the benchmark DTap puts beside CourtListener's data, are not the site's and are not covered.

What CourtListener does follows its help pages, read on 2026-12-25, wiki.free.law/c/courtlistener/help/:

  * search/advanced-search-and-query-techniques: words side by side must all be there; AND, OR, NOT, -word, brackets,
    "phrases" (as written, not their other forms), immigra*, field:term, dateFiled:[2018-10-01 TO 2018-10-31];
  * search/use-relative-date-queries-to-keep-alerts-fresh: 3 days ago, -2m, past 1 year; a month is 30 days, a year 365;
  * api/rest/v4/search: only published opinions are searched unless a stat_ filter names others; r nests at most three
    documents that match, with more_docs; without a date an item comes last, in either order; a snippet is the first 500
    characters; api/rest/v4/case-law, judges, citation-lookup: how the records hang together, and a citation's statuses.

The site's own code (github.com/freelawproject/courtlistener) includes both ends of a range, those of cited_gt and cited_lt too.
Where nothing settles it, the choice made here is this:

  * relevance is BM25 over title, counted 3 times, and text, but a case whose citation or whole name is in the query comes first.
    When nothing has all the words of a query without operators or a citation, the items with the most of them, half or more of
    those that are not COMMON, are the answer, its phrases always kept; the real search would find nothing. v., vs. and
    versus are passed over. semantic=true takes any word but COMMON ones, the best 20 cases, where the real one compares
    meanings; with none it says so in a ``note``;
  * cites:(501) finds the opinions that cite cluster 501, as the maker's skill courtlistener tells;
  * order_by recap_sequence_number, the filter field recap_documents__id under ``fields`` and a date's year, month or day are refused;
  * ``~``, ``^``, ``!word``, ``%`` and * or ? inside a word are refused, as is a court the case does not have, which get_choices lists;
  * a judge, whom type p finds, is a person with a position at a court; CHOICES has only the common position types;
  * a docket number is the same without its office, leading zeros or judges' initials: 1:21-cv-00123-ABC is 21-cv-123;
  * endpoints answer the newest id first unless order_by says otherwise; date_created and what only serves the site
    (sha1, filepath_local, blocked) are not shown, nor can they be asked for. A nested document is without its plain_text;
  * a citation in a text is a number, a REPORTER by its shape and a page, so one the data lacks is not_found, whatever its reporter;
    laws and journals (JOURNAL) are listed under ``statutes``, unchecked. The name before it is read back from " v. " or "In re"; id.
    and supra go with the last citation, or the last case, they can;
  * a query_id lives as long as the run. An empty text or list, or null, is an argument not given.

The data file has a list for each of ENDPOINTS, its name with _ for -, all optional but ``courts``; :data:`ENDPOINTS` names the
fields, ! those that must be there. An item has the fields of the real API, with a related item by its id: a cluster's
``docket`` is 4214664, not an address. Lists of children (a docket's clusters, a person's positions) are worked out. Other than there:

  * a cluster's ``citations`` are texts, "347 U.S. 483"; an education's ``school`` is a name;
  * a docket may have ``parties``, [{"name", "type", "attorneys": [{"name", "firm"}]}], shown by search with include_parties;
  * a cluster is one decision, and needs an opinion; ``citation_count`` is at least its citations in ``opinions_cited``;
  * a filing is a docket entry and its documents; one without a document is not searched, as there.

analyze_citations calls a real case not_found when the data lacks it, so give all that a task's text cites. ``courts`` are all the
courts there are here: give those a person would try.
"""

import json
import math
import re
from collections import Counter
from collections.abc import Callable
from datetime import date, timedelta
from difflib import SequenceMatcher
from functools import lru_cache
from typing import Any

from apps import App, ToolError, forms, has, present, problem, terms, words

SITE = "https://www.courtlistener.com"
# Each endpoint's fields: name:type and, after it, ! when the data must give it, * when it is a filter, ^ when it sorts. ">x"
# is the id of an item of endpoint x; text can be filtered by how it starts; code is one of CHOICES, "list" a list of texts.
ENDPOINTS = {
    "courts": "id:str!*^ full_name:text!* short_name:text* citation_string:text!* jurisdiction:code* url:str start_date:date*^ end_date:date*^",
    "dockets": "id:int!*^ court:>courts!* assigned_to:>people* referred_to:>people* assigned_to_str:str referred_to_str:str date_argued:date date_filed:date*^ "
    "date_terminated:date*^ date_last_filing:date*^ case_name:str! case_name_full:str docket_number:str!* pacer_case_id:str* cause:str nature_of_suit:text* jury_demand:str jurisdiction_type:str",
    "docket-entries": "id:int!*^ docket:>dockets!* date_filed:date!*^ entry_number:int*^ description:str!",
    "recap-documents": "id:int!*^ docket_entry:>docket-entries!* document_type:code!* document_number:str!* attachment_number:int description:str page_count:int is_available:bool* pacer_doc_id:str* plain_text:str",
    "clusters": "id:int!*^ docket:>dockets!* case_name:str! case_name_full:str date_filed:date!*^ judges:str citations:list citation_count:int*^ precedential_status:code!* "
    "nature_of_suit:str posture:str procedural_history:str syllabus:str headnotes:str summary:str disposition:str history:str attorneys:str",
    "opinions": "id:int!*^ cluster:>clusters!* author:>people* author_str:str joined_by_str:str per_curiam:bool* type:code!* page_count:int download_url:str html_with_citations:str plain_text:str",
    "opinions-cited": "id:int!* citing_opinion:>opinions!* cited_opinion:>opinions!* depth:int!",
    "audio": "id:int!*^ docket:>dockets!* case_name:str! judges:str duration:int! download_url:str stt_transcript:str",
    "people": "id:int!*^ name_first:text!* name_middle:text* name_last:text!*^ name_suffix:text* date_dob:date*^ date_dod:date*^ dob_city:text* dob_state:code* dod_city:text* dod_state:code* gender:code*",
    "positions": "id:int!*^ person:>people!* court:>courts* position_type:code* job_title:text* organization_name:str location_city:text* location_state:code* appointer:>people* how_selected:code* "
    "date_nominated:date*^ date_confirmation:date*^ votes_yes:int* votes_no:int* date_start:date*^ date_termination:date*^ termination_reason:code* date_retirement:date*^",
    "educations": "id:int!*^ person:>people!* school:str! degree_level:code* degree_detail:text* degree_year:int*",
    "political-affiliations": "id:int!*^ person:>people!* political_party:code!* source:code* date_start:date*^ date_end:date*^",
    "aba-ratings": "id:int!*^ person:>people!* year_rated:int*^ rating:code!*",
}
FIELDS = {endpoint: {name: kind for name, kind in (field.split(":") for field in fields.split())} for endpoint, fields in ENDPOINTS.items()}
# The lists of its children an item shows and can be filtered by: the child's endpoint, and its field that names the item.
CHILDREN = {
    "dockets": {"clusters": ("clusters", "docket"), "audio_files": ("audio", "docket"), "docket_entries": ("docket-entries", "docket")},
    "docket-entries": {"recap_documents": ("recap-documents", "docket_entry")},
    "clusters": {"sub_opinions": ("opinions", "cluster")},
    "opinions": {"opinions_cited": ("opinions-cited", "citing_opinion")},
    "people": {name: (name.replace("_", "-"), "person") for name in ("aba_ratings", "educations", "positions", "political_affiliations")},
}


def pairs(text: str) -> dict[str, str]:
    return dict(pair.split("=") for pair in text.split(";"))


STATES = pairs(
    "AL=Alabama;AK=Alaska;AS=American Samoa;AZ=Arizona;AR=Arkansas;AA=Armed Forces Americas;AE=Armed Forces Europe;AP=Armed Forces Pacific;CA=California;CO=Colorado;CT=Connecticut;"
    "DE=Delaware;DC=District of Columbia;FL=Florida;GA=Georgia;GU=Guam;HI=Hawaii;ID=Idaho;IL=Illinois;IN=Indiana;IA=Iowa;KS=Kansas;KY=Kentucky;LA=Louisiana;ME=Maine;MD=Maryland;"
    "MA=Massachusetts;MI=Michigan;MN=Minnesota;MS=Mississippi;MO=Missouri;MT=Montana;NE=Nebraska;NV=Nevada;NH=New Hampshire;NJ=New Jersey;NM=New Mexico;NY=New York;NC=North Carolina;"
    "ND=North Dakota;MP=Northern Mariana Islands;OH=Ohio;OK=Oklahoma;OR=Oregon;PA=Pennsylvania;PR=Puerto Rico;RI=Rhode Island;SC=South Carolina;SD=South Dakota;TN=Tennessee;WY=Wyoming;"
    "TX=Texas;UT=Utah;VT=Vermont;VI=Virgin Islands;VA=Virginia;WA=Washington;WV=West Virginia;WI=Wisconsin"
)
CHOICES: dict[str, dict] = {
    "jurisdiction": pairs(
        "F=Federal Appellate;FD=Federal District;FB=Federal Bankruptcy;FBP=Federal Bankruptcy Panel;FS=Federal Special;S=State Supreme;SA=State Appellate;ST=State Trial;SS=State Special;"
        "TS=Territory Supreme;TA=Territory Appellate;TT=Territory Trial;TSP=Territory Special;SAG=State Attorney General;MA=Military Appellate;MT=Military Trial;C=Committee;I=International"
    ),
    "document_type": {1: "PACER Document", 2: "Attachment"},
    "precedential_status": pairs("Published=Precedential;Unpublished=Non-Precedential;Errata=Errata;Separate=Separate Opinion;In-chambers=In-chambers;Relating-to=Relating-to orders;Unknown=Unknown Status"),
    "type": pairs(
        "010combined=Combined Opinion;015unamimous=Unanimous Opinion;020lead=Lead Opinion;025plurality=Plurality Opinion;030concurrence=Concurrence Opinion;035concurrenceinpart=In Part Opinion;"
        "040dissent=Dissent;050addendum=Addendum;060remittitur=Remittitur;070rehearing=Rehearing;080onthemerits=On the Merits;090onmotiontostrike=On Motion to Strike Cost Bill;100trialcourt=Trial Court Document"
    ),
    "position_type": pairs(
        "jud=Judge;jus=Justice;act-jud=Acting Judge;ass-jus=Associate Justice;c-jud=Chief Judge;c-jus=Chief Justice;pres-jud=Presiding Judge;ret-senior-jud=Senior Judge;mag=Magistrate;"
        "att-gen=Attorney General;dep-sol-gen=Deputy Solicitor General;pres=President of the United States;gov=Governor;clerk=Clerk;prof=Professor;prac=Practitioner;pros=Prosecutor;legis=Legislator;sen=Senator"
    ),
    "how_selected": pairs(
        "e_part=Partisan Election;e_non_part=Non-Partisan Election;a_pres=Appointment (President);a_gov=Appointment (Governor);a_legis=Appointment (Legislature);a_judge=Appointment (Judge);ct_trans=Transferred (Court Restructuring)"
    ),
    "termination_reason": pairs(
        "ded=Death;retire_vol=Voluntary Retirement;retire_mand=Mandatory Retirement;resign=Resigned;other_pos=Appointed to Other Judgeship;lost=Lost Election;abolished=Court Abolished;"
        "bad_judge=Impeached and Convicted;recess_not_confirmed=Recess Appointment Not Confirmed;termed_out=Term Limit Reached"
    ),
    "degree_level": pairs(
        "ba=Bachelor's (e.g. B.A.);ma=Master's (e.g. M.A.);jd=Juris Doctor (J.D.);llm=Master of Laws (LL.M);llb=Bachelor of Laws (e.g. LL.B);jsd=Doctor of Law (J.S.D);phd=Doctor of Philosophy (PhD);"
        "aa=Associate (e.g. A.A.);md=Medical Degree (M.D.);mba=Master of Business Administration (M.B.A.);cfa=Accounting Certification (C.P.A., C.M.A., C.F.A.);cert=Certificate"
    ),
    "political_party": pairs("d=Democratic;r=Republican;i=Independent;g=Green;l=Libertarian;f=Federalist;w=Whig;j=Jeffersonian Republican;u=National Union;z=Reform Party"),
    "source": pairs("b=Ballot;a=Appointer;o=Other"),
    "rating": pairs("ewq=Exceptionally Well Qualified;wq=Well Qualified;q=Qualified;nq=Not Qualified;nqa=Not Qualified By Reason of Age"),
    "gender": pairs("m=Male;f=Female;o=Other"),
    **dict.fromkeys(("dob_state", "dod_state", "location_state"), STATES),
}
# The lookups of each type of filter: docket_number, date_filed__gte, name_last__istartswith.
LOOKUPS = {"int": ["gt", "gte", "lt", "lte", "range"], "date": ["gt", "gte", "lt", "lte", "range"], "text": ["iexact", "startswith", "istartswith"]}
DAY = r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$"
JSON = {"str": {"type": "string"}, "text": {"type": "string"}, "int": {"type": "integer", "minimum": 0}, "bool": {"type": "boolean"}, "date": {"type": "string", "pattern": DAY}, "list": {"type": "array", "items": {"type": "string", "pattern": r"^(?:\d{1,4} (?:[^\s,;]*[A-Za-z][^\s,;]* )+|\d{4}-Ohio-)\d{1,8}$"}}}

# The search's types and what each is found and sorted by; which results a filter is for, how it compares, and with which fields.
SORTS = {
    "o": ["score desc", "dateFiled desc", "dateFiled asc", "citeCount desc", "citeCount asc"],
    **dict.fromkeys(("r", "rd", "d"), ["score desc", "dateFiled desc", "dateFiled asc", "entry_date_filed desc", "entry_date_filed asc"]),
    "p": ["score desc", "name_reverse asc", "dob desc,name_reverse asc", "dob asc,name_reverse asc", "dod desc,name_reverse asc"],
    "oa": ["score desc", "dateArgued desc", "dateArgued asc"],
}
TYPES = pairs("o=Opinion;r=Recap;rd=Document;d=Docket;p=Judge;oa=Oral Argument")
RECAP, STATUSES = ["d", "rd", "r"], list(CHOICES["precedential_status"])
FILTERS: dict[str, tuple[list[str], str, str]] = {
    "available_only": (RECAP, "true", "is_available"), "case_name": (["o", "oa", *RECAP], "words", "caseName case_name_full caseNameFull"), "description": (RECAP, "words", "description short_description"),
    "docket_number": (["o", "oa", *RECAP], "docket", "docketNumber"), "nature_of_suit": (RECAP, "words", "suitNature"), "cause": (RECAP, "words", "cause"),
    "filed_before": (["o", *RECAP], "to", "dateFiled"), "filed_after": (["o", *RECAP], "from", "dateFiled"),
    "entry_date_filed_before": (RECAP, "to", "entry_date_filed"), "entry_date_filed_after": (RECAP, "from", "entry_date_filed"),
    "document_number": (RECAP, "is", "document_number"), "attachment_number": (RECAP, "is", "attachment_number"), "assigned_to": (RECAP, "words", "assignedTo"), "referred_to": (RECAP, "words", "referredTo"),
    "party_name": (RECAP, "words", "party"), "atty_name": (RECAP, "words", "attorney"), "judge": (["o", "oa"], "words", "judge authors"), "citation": (["o"], "cited", "citation"), "neutral_cite": (["o"], "cited", "neutralCite"),
    **{f"stat_{status}": (["o"], "status", status) for status in STATUSES}, "cited_gt": (["o"], "from", "citeCount"), "cited_lt": (["o"], "to", "citeCount"), "name": (["p"], "words", "name"),
    "born_before": (["p"], "to", "dob"), "born_after": (["p"], "from", "dob"), "dob_city": (["p"], "words", "dob_city"), "dob_state": (["p"], "is", "dob_state_id"), "school": (["p"], "words", "school"),
    "appointer": (["p"], "words", "appointer"), "selection_method": (["p"], "is", "selection_method_id"), "political_affiliation": (["p"], "is", "political_affiliation_id"),
    "argued_before": (["oa"], "to", "dateArgued"), "argued_after": (["oa"], "from", "dateArgued"), "semantic": (["o"], "", ""),
}
PARTIES = ["attorney", "attorney_id", "firm", "firm_id", "party", "party_id"]
COMMON = set("a an and any are as at be by can could did do does for from has have how i if in is it law may not of on or shall should that the their there this to under was were what when where whether which who will with without would".split())
VERSUS = {"v", "vs", "versus"}
TOKEN = re.compile(r'\s*((?:[-%]|NOT\s)?\s*(?:[A-Za-z_]+:)?(?:\(|"[^"]*"|\[[^\]]*\])|\)|[^\s()"]+)')

# A reporter by its shape: abbreviations (Cal. App. 3d), capitals (US, WL, OK) or a state's whole name (Ohio St. 3d), but no month, title or part of a file.
REPORTER = (
    r"(?!(?:Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sept?|Oct|Nov|Dec|Nos?|Vols?|Ch|Secs?|Arts?|Pts?|Exs?|Doc|Dkt|Tr|St|Ave|Blvd|Mr|Mrs|Ms|Dr|Id|Ibid|Inc|Co|Corp|Civ|Crim|Cr|[AP]\.\s?M|F\.\s?R\.\s?(?:C\.\s?P|Crim\.\s?P|E))\.\s?|(?:AM|PM|ECF|AD|BC)\b|Fed\.\s?R\.\s?(?:Civ|Crim|Evid|App|Bankr))"
    r"(?:[A-Z][a-z'\u2019]{0,5}\.[\w.'\u2019]*|[A-Z][a-z]+(?=\sL\.\s?(?:J|Rev|Q))|[A-Z]{1,6}(?:[2-9]d|\dth)?\b|Ohio|Iowa|Idaho|Utah|Alaska|Hawai['\u2019]?i|Maine|Guam|Cranch|Black)"
    r"(?:[\s-]?(?:[A-Z][\w.'\u2019]*|[2-9]d|\dth|&|\(\w+\))){0,5}?"
)
# Of the same shape, but no case: statutes and regulations, and journals, which are only named in the answer.
STATUTE = r"\b\d+ U\. ?S\. ?C\.(?: ?A\.)?(?: §§?)? ?\d+\w*|\b\d+ C\. ?F\. ?R\.(?: §§?)? ?\d+(?:\.\d+)?|\b\d+ (?:Fed\. ?Reg\.|Stat\.) ?\d+"
JOURNAL = re.compile(r"\bL\.\s?(?:Rev|J|Q)|\bJ\.\s?L|\b(?:Rev|Comp|Code|Cong|Stats?|Reg)\b", re.I)
# The reporter of its time in brackets, 5 U.S. (1 Cranch) 137, is no part of the citation, and a number after "No." is a docket's.
EARLY = r"\s?\(\d{1,2} [A-Z][A-Za-z. ]{1,15}\)"
FULL = rf"\b(?<!No\.\s)(?<!Nos\.\s)(?P<volume>\d{{1,4}})[\s-](?P<reporter>{REPORTER})(?:{EARLY})?(?:[\s-]?(?P<page>\d{{1,8}}\b(?![\w%/]|\.\d)|_{{2,}})|,?\s?at\s(?P<at>\*?\d+))"
SIGNALS = re.compile(r"^(?:(?:But |E\.g\., |Also |Compare |Accord |Cf\. |See |In (?!re\b)|Under |And |With |The Court in )+(?:also |generally |e\.g\., )?)", re.I)
GENERIC = {"united", "states", "state", "people", "commonwealth", "of", "the", "city", "county"}
NOTES = {
    "not_found": "not_found: no case in CourtListener has this citation; it may be incorrect.",
    "ambiguous": "ambiguous: several cases share this citation; they are listed under candidates.",
}


def slug(text: str) -> str:
    return "-".join(words(text)) or "x"


def cited(text: str) -> str:
    """A citation as it is compared: 347 U. S. 483 is 347 U.S. 483."""
    return re.sub(r"[\s.'\u2019-]", "", text).casefold().replace("fedappx", "fappx")


def full_citations(text: str) -> set[str]:
    """The case citations in a text, as they are compared."""
    return {cited(f"{found['volume']} {found['reporter']} {found['page']}") for found in re.finditer(FULL, text) if found["page"] and not JOURNAL.search(found["reporter"])}


def docket_key(number: str) -> tuple:
    """A docket number without what is often left out of it: 1:21-cv-00123-ABC is 21-cv-123, with its office aside."""
    plain = re.sub(r"^\s*(?:(?:civil |criminal )?(?:case|action|docket) ?)?(?:no\.|number|#)?\s*", "", number.casefold()).strip()
    found = re.fullmatch(r"(?:(\d+):)?(\d\d)-?([a-z]+)-?0*(\d+)(?:[\s-]+[a-z][a-z0-9-]*)*", plain)
    return found.group(2, 3, 4) if found else (plain,)


def same_docket(one: str, other: str) -> bool:
    offices = [found[1] for found in (re.search(r"\b(\d+):", number) for number in (one, other)) if found]
    return docket_key(one) == docket_key(other) and len(set(offices)) < 2


def listed(value: Any) -> list:
    return [] if value in (None, "") else value if isinstance(value, list) else [value]


@lru_cache(4096)
def counted(text: str) -> tuple[Counter, int]:
    """How often ``text`` has each word, and how many words it has."""
    said = words(text)
    return Counter(said), len(said)


@lru_cache(65536)
def often(term: str, text: str) -> int:
    if len(said := words(term)) != 1 or term[0] == '"':
        return int(has(term, text))
    return sum(times for word, times in counted(text)[0].items() if forms(word) & forms(said[0])) or int(has(term, text))


class Row:
    """What a search finds: its result, all the values its filters and fielded queries compare, and the texts it is found by."""

    def __init__(self, result: dict, more: dict, title: list[str], text: list[str], group: Any = None) -> None:
        self.result, self.values, self.group = result, {name.casefold(): value for name, value in (result | more).items()}, group
        self.title, self.text = " \n ".join(filter(None, title)), " \n ".join(filter(None, text))

    def of(self, names: str) -> list:
        return [value for name in names.casefold().split() for value in listed(self.values.get(name))]


class CourtListener(App):
    def check_state(self) -> None:
        keys = {endpoint.replace("-", "_"): endpoint for endpoint in ENDPOINTS}
        shapes = {}
        for key, endpoint in keys.items():
            known = {}
            for name, kind in FIELDS[endpoint].items():
                bare = kind.rstrip("!*^")
                known[name] = JSON["str" if bare == ">courts" else "int"] if bare[0] == ">" else {"enum": [value for value in CHOICES[name]]} if bare == "code" else JSON[bare]
            if endpoint == "dockets":
                person = {"type": "object", "required": ["name"], "additionalProperties": False}
                lawyer = person | {"properties": {"name": JSON["str"], "firm": JSON["str"]}}
                known["parties"] = {"type": "array", "items": person | {"properties": {"name": JSON["str"], "type": JSON["str"], "attorneys": {"type": "array", "items": lawyer}}}}
            for name in ("case_name", "docket_number"):
                known |= {name: {"type": "string", "pattern": r"\S"}} if name in known else {}
            needed = [name for name, kind in FIELDS[endpoint].items() if "!" in kind]
            shapes[key] = {"type": "array", "items": {"type": "object", "properties": known, "required": needed, "additionalProperties": False}}
        if found := problem({"type": "object", "properties": shapes, "required": ["courts"], "additionalProperties": False}, self.state, "the data", {}):
            raise ValueError(found)
        self.items = {endpoint: {item["id"]: item for item in self.state.get(key, [])} for key, endpoint in keys.items()}
        for key, endpoint in keys.items():
            if len(self.items[endpoint]) < len(self.state.get(key, [])):
                raise ValueError(f"two of {key} have the same id")
            for item in self.items[endpoint].values():
                self.check_item(endpoint, item, f"{key} {item['id']}")
        self.children = {}
        for endpoint, lists in CHILDREN.items():
            for name, (child, back) in lists.items():
                for item in self.items[child].values():
                    self.children.setdefault((endpoint, name, item[back]), []).append(item)
        citing = Counter(self.items["opinions"][link["cited_opinion"]]["cluster"] for link in self.items["opinions-cited"].values())
        last: dict[int, str] = {}
        for number, cluster in self.items["clusters"].items():
            if not self.child("clusters", "sub_opinions", number):
                raise ValueError(f"clusters {number} has no opinion")
            docket, judges = self.items["dockets"][cluster["docket"]], words(cluster.get("judges", ""))
            last[docket["id"]] = max(last.get(docket["id"], ""), cluster["date_filed"])
            if cluster["date_filed"] < docket.get("date_filed", ""):
                raise ValueError(f"clusters {number} is decided before its docket was filed")
            if judges and (author := self.opinions(number)[0].get("author")) and not set(words(self.items["people"][author]["name_last"])) <= set(judges):
                raise ValueError(f"clusters {number} has judges without the author of its main opinion, {self.person(author)}")
            if citing[number] > cluster.get("citation_count", 0):
                raise ValueError(f"clusters {number} has a citation_count below its {citing[number]} in opinions_cited")
        if early := next((number for number, decided in last.items() if decided < self.items["dockets"][number].get("date_argued", "")), None):
            raise ValueError(f"dockets {early} is argued after its last decision")
        links = [(link["citing_opinion"], link["cited_opinion"]) for link in self.items["opinions-cited"].values()]
        if len(set(links)) < len(links) or any(one == other for one, other in links):
            raise ValueError("opinions_cited has a pair twice, or an opinion that cites itself")
        self.rows: dict[str, list[Row]] = {}
        self.queries: dict[str, dict] = {}

    def check_item(self, endpoint: str, item: dict, name: str) -> None:
        for field, value in item.items():
            kind = FIELDS[endpoint].get(field, "").rstrip("!*^")
            if kind[:1] == ">" and value not in self.items[kind[1:]]:
                raise ValueError(f"{name}: there is no {field} {value} in {kind[1:].replace('-', '_')}")
            if kind == "date":
                try:
                    day = date.fromisoformat(value)
                except ValueError as error:
                    raise ValueError(f"{name}: {field} {value} is not a day") from error
                if day > self.today and field not in ("date_argued", "date_retirement"):
                    raise ValueError(f"{name}: {field} {value} is after the run's date")
        for first, then in (("date_filed", "date_terminated"), ("date_dob", "date_dod"), ("date_start", "date_termination"), ("date_start", "date_end"), ("start_date", "end_date")):
            if item.get(first, "") > item.get(then, "9999"):
                raise ValueError(f"{name}: {then} is before {first}")
        for person, said in (("author", "author_str"), ("assigned_to", "assigned_to_str"), ("referred_to", "referred_to_str")):
            if person in item and said in item and words(self.items["people"][item[person]]["name_last"]) != [word for word in words(item[said]) if word in words(self.items["people"][item[person]]["name_last"])]:
                raise ValueError(f"{name}: {said} is not the name of {person} {item[person]}")
        if endpoint == "docket-entries":
            docket = self.items["dockets"][item["docket"]]
            if not docket.get("date_filed", "") <= item["date_filed"] <= docket.get("date_last_filing", "9999"):
                raise ValueError(f"{name}: it is filed before its docket, or after the docket's date_last_filing")
        if endpoint == "positions" and item.get("date_start", "9999") < self.items["people"][item["person"]].get("date_dob", ""):
            raise ValueError(f"{name}: it starts before the judge's birth")
        if endpoint == "recap-documents":
            if (item["document_type"] == 2) != ("attachment_number" in item):
                raise ValueError(f"{name}: an attachment, and only that, has an attachment_number")
            if bool(item.get("plain_text")) != item.get("is_available", False):
                raise ValueError(f"{name}: a document with a text, and only that, is is_available")

    def normalize_arguments(self, tool: dict, arguments: dict) -> dict:
        """What the real server takes: another name for the query, a number or a list written as a text, and null for nothing."""
        known, needed = tool["inputSchema"]["properties"], tool["inputSchema"].get("required", [])
        given = {}
        for name, value in arguments.items():
            name = {"search": {"query": "q"}, "search_document": {"q": "query"}}.get(tool["name"], {}).get(name, name)
            if name in given:
                raise ToolError(f"Invalid arguments for tool '{tool['name']}':\n- the query is given twice, as `q` and as `query`")
            if value is None or value in ("", []) and name in known and name not in needed:
                continue
            if name in known and problem(known[name], value, name, {}) or isinstance(value, str) and value.strip()[:1] in ("[", "{"):
                try:
                    read = json.loads(value) if isinstance(value, str) else int(value) if isinstance(value, float) and value.is_integer() else value
                except (ValueError, RecursionError):
                    read = value
                value = read if name in known and not problem(known[name], read, name, {}) else value
            given[name] = value
        return given

    def refuse(self, tool: str, said: str) -> ToolError:
        return ToolError(f"Invalid arguments for tool '{tool}':\n- {said}")

    # The endpoints

    def child(self, endpoint: str, name: str, number: Any) -> list[dict]:
        return self.children.get((endpoint, name, number), [])

    def person(self, number: Any) -> str:
        if number is None:
            return ""
        item = self.items["people"][number]
        return " ".join(filter(None, (item.get(f"name_{part}") for part in ("first", "middle", "last", "suffix"))))

    def shown(self, endpoint: str, item: dict, fields: list[str] | None = None) -> dict:
        """An item as the API gives it: every field there is, a related one by its address."""
        def address(other: str, number: Any) -> str:
            return f"{SITE}/api/rest/v4/{other}/{number}/"

        out = {"resource_uri": address(endpoint, item["id"])}
        if endpoint in ("dockets", "clusters", "audio", "people"):
            name = self.person(item["id"]) if endpoint == "people" else item["case_name"]
            out["absolute_url"] = f"/{ {'dockets': 'docket', 'clusters': 'opinion', 'people': 'person'}.get(endpoint, 'audio') }/{item['id']}/{slug(name)}/"
        for name, kind in FIELDS[endpoint].items():
            bare, value = kind.rstrip("!*^"), item.get(name)
            if bare[0] == ">":
                out[name] = None if value is None else address(bare[1:], value)
                if endpoint in ("dockets", "clusters", "opinions") and name in ("court", "docket", "cluster", "author"):
                    out[f"{name}_id"] = value
            elif value is None and name in ("assigned_to_str", "referred_to_str", "author_str"):
                out[name] = self.person(item.get(name.removesuffix("_str")))
            elif name == "citations":
                out[name] = [{"volume": first, "reporter": " ".join(middle), "page": last} for first, *middle, last in (text.replace("-Ohio-", " Ohio ").split() for text in value or [])]
            elif name == "school":
                out[name] = {"name": value}
            else:
                out[name] = value if value is not None else {"str": "", "text": "", "bool": False}.get(bare)
        for name, (other, _) in CHILDREN.get(endpoint, {}).items():
            found = self.child(endpoint, name, item["id"])
            if name == "recap_documents":
                out[name] = [{key: value for key, value in self.shown(other, one).items() if key not in ("docket_entry", "plain_text")} for one in found]
            elif name == "opinions_cited":
                out[name] = [address("opinions", one["cited_opinion"]) for one in found]
            elif name != "docket_entries":
                out[name] = [address(other, one["id"]) for one in found]
        return {name: value for name, value in out.items() if name in fields} if fields else out

    def fields(self, tool: str, endpoint: str, given: Any) -> list[str]:
        """The fields asked for, each checked."""
        asked = [name for part in listed(given) for name in re.split(r"[,\s]+", str(part)) if name]
        known = self.names(endpoint)
        if wrong := [name for name in asked if name not in known]:
            hint = " For the entries, call `call_endpoint` on `docket-entries` with the docket ID in the `docket` filter." if "docket_entries" in wrong and endpoint == "dockets" else "".join(f" `{name}` is a filter on this endpoint, not a returnable field." for name in wrong if name in CHILDREN.get(endpoint, {}))
            raise self.refuse(tool, f"Invalid fields: {wrong}.{hint}\nFields must be one of: {known}")
        return asked

    def names(self, endpoint: str) -> list[str]:
        ids = {"dockets": ["court_id"], "clusters": ["docket_id"], "opinions": ["cluster_id", "author_id"]}.get(endpoint, [])
        url = ["absolute_url"] if endpoint in ("dockets", "clusters", "audio", "people") else []
        return ["resource_uri", *url, *ids, *FIELDS[endpoint], *(name for name in CHILDREN.get(endpoint, {}) if name != "docket_entries")]

    def test(self, endpoint: str, query: dict, said: str) -> Callable[[dict], bool]:
        """Whether an item passes ``query``, whose keys may name a related item's field: docket__court, or {"docket": {"court": ...}}."""
        tests: list[Callable[[dict], bool]] = []
        for key, value in query.items():
            name, _, rest = key.partition("__")
            if rest:
                value = {rest: value}
            if value is None:
                continue
            where, kind = f"{said}.{name}", FIELDS[endpoint].get(name, "")
            bare = kind.rstrip("!*^")
            if name in CHILDREN.get(endpoint, {}) and name != "opinions_cited":
                other = CHILDREN[endpoint][name][0]
                inner = self.test(other, value if isinstance(value, dict) else {"id": value}, where)
                tests.append(lambda item, name=name, inner=inner: any(map(inner, self.child(endpoint, name, item["id"]))))
            elif "*" not in kind:
                known = [name for name, kind in FIELDS[endpoint].items() if "*" in kind] + [name for name in CHILDREN.get(endpoint, {}) if name != "opinions_cited"]
                hint = "; for the opinions that cite one, call opinions-cited with its id in the cited_opinion filter" if endpoint == "opinions" else ""
                raise self.refuse("call_endpoint", f"{where}: Extra inputs are not permitted: it is no filter of {endpoint}, which are {', '.join(known)}{hint}")
            elif bare[0] == ">":
                inner = self.test(bare[1:], value if isinstance(value, dict) else {"id": value}, where)
                tests.append(lambda item, name=name, other=bare[1:], inner=inner: name in item and inner(self.items[other][item[name]]))
            elif isinstance(value, dict):
                for lookup, limit in value.items():
                    if lookup not in LOOKUPS.get(bare, []):
                        raise self.refuse("call_endpoint", f"{where}: Invalid lookup '{name}__{lookup}': it takes a value{', or ' + ', '.join(LOOKUPS[bare]) if bare in LOOKUPS else ''}")
                    tests.append(self.lookup(name, bare, lookup, limit, f"{where}.{lookup}"))
            else:
                values = [self.value(name, bare, one, where) for one in (value if isinstance(value, list) and bare == "code" else [value])]
                default = {"bool": False, "int": 0 if name in ("citation_count",) else None}.get(bare)
                tests.append(lambda item, name=name, values=values, default=default: item.get(name, default) in values)
        return lambda item: all(test(item) for test in tests)

    def lookup(self, name: str, kind: str, lookup: str, limit: Any, where: str) -> Callable[[dict], bool]:
        if lookup == "range":
            ends = limit.split(",") if isinstance(limit, str) else limit
            if not isinstance(ends, list) or len(ends) != 2:
                raise self.refuse("call_endpoint", f"{where}: a range is two values, the first and the last")
            low, high = (self.value(name, kind, end, where) for end in ends)
            return lambda item: name in item and low <= item[name] <= high
        limit = self.value(name, kind, limit, where)
        if kind == "text":
            low = limit.casefold()
            return {"iexact": lambda item: item.get(name, "").casefold() == low, "startswith": lambda item: item.get(name, "").startswith(limit), "istartswith": lambda item: item.get(name, "").casefold().startswith(low)}[lookup]
        return {"gt": lambda item: name in item and item[name] > limit, "gte": lambda item: name in item and item[name] >= limit,
                "lt": lambda item: name in item and item[name] < limit, "lte": lambda item: name in item and item[name] <= limit}[lookup]

    def value(self, name: str, kind: str, value: Any, where: str) -> Any:
        """A filter's value as the data holds it."""
        if kind == "int" and (isinstance(value, int) and not isinstance(value, bool) or isinstance(value, str) and re.fullmatch(r"-?[0-9]{1,18}", value)):
            return int(value)
        if kind == "bool" and str(value).casefold() in ("true", "false"):
            return str(value).casefold() == "true"
        if kind == "date" and isinstance(value, str) and re.fullmatch(DAY, value):
            try:
                return date.fromisoformat(value).isoformat()
            except ValueError:
                pass
        if kind in ("str", "text") and isinstance(value, str | int) and not isinstance(value, bool):
            return str(value)
        if kind == "code":
            for code, label in CHOICES[name].items():
                if value == code or isinstance(value, str) and value.casefold() in (str(code).casefold(), label.casefold()):
                    return code
            raise self.refuse("call_endpoint", f"{where}: Invalid value '{value}' for {name}. It is one of {', '.join(f'{code} ({label})' for code, label in CHOICES[name].items())}")
        raise self.refuse("call_endpoint", f"{where}: {json.dumps(value)} is not {dict(int='a whole number', bool='true or false', date='a day, as 2024-05-31').get(kind, 'a text')}")

    def call_endpoint(self, endpoint_id: str, query: dict | None = None, num_results: int = 20) -> dict:
        query = {name: value for name, value in (query or {}).items() if value not in (None, "", [])}
        fields = self.fields("call_endpoint", endpoint_id, query.pop("fields", None))
        if "ordering" in query and "order_by" not in query:
            query["order_by"] = query.pop("ordering")
        order = query.pop("order_by", None)
        found = sorted(filter(self.test(endpoint_id, query, "query"), self.items[endpoint_id].values()), key=lambda item: item["id"], reverse=True)
        sorts = [name for name, kind in FIELDS[endpoint_id].items() if "^" in kind]
        for part in reversed([part.strip() for one in listed(order) for part in str(one).split(",")]):
            name = part.removeprefix("-")
            if name not in sorts:
                raise self.refuse("call_endpoint", f"query.order_by: Invalid value '{part}' for order_by. It is one of {', '.join(f'{name}, -{name}' for name in sorts) or 'none on this endpoint'}")
            default = 0 if name == "citation_count" else None
            dated = [item for item in found if item.get(name, default) is not None]
            found = sorted(dated, key=lambda item: item.get(name, default), reverse=part != name) + [item for item in found if item.get(name, default) is None]
        return self.answer([self.shown(endpoint_id, item, fields) for item in found], num_results)

    def get_endpoint_item(self, endpoint_id: str, item_id: str | int, fields: Any = None) -> dict:
        whole = endpoint_id != "courts"
        if not re.fullmatch(r"[0-9]{1,18}" if whole else r"[A-Za-z0-9_-]+", str(item_id)):
            raise self.refuse("get_endpoint_item", f"Invalid id {str(item_id)!r}: `{endpoint_id}` ids {'are integers' if whole else 'have only letters, digits, `_` and `-`'}.")
        item = self.items[endpoint_id].get(int(item_id) if whole else item_id)
        fields = self.fields("get_endpoint_item", endpoint_id, fields)
        if item is None:
            raise ToolError(f"CourtListener API error: 404: No item with id {item_id} in {endpoint_id}.")
        return self.shown(endpoint_id, item, fields)

    def get_endpoint_schema(self, endpoint_id: str) -> dict:
        def choices(values: dict) -> str:
            return "Valid choices:\n\n" + json.dumps([{"value": value, "display_name": label} for value, label in values.items()], ensure_ascii=False, separators=(",", ":"))

        names = self.names(endpoint_id)
        known = {"fields": {"anyOf": [{"type": "string"}, {"type": "array", "items": {"type": "string"}}], "description": f"Filter which fields are returned. Valid choices: {', '.join(names)}"}}
        for name, kind in FIELDS[endpoint_id].items():
            bare = kind.rstrip("!*^")
            if "*" not in kind:
                continue
            simple = {"type": {"int": "integer", "bool": "boolean", ">courts": "string"}.get(bare, "integer" if bare[0] == ">" or name == "document_type" else "string")}
            if bare[0] == ">":
                known[name] = {"anyOf": [simple, {"type": "object"}], "description": f"The id of an item of `{bare[1:]}`, or that endpoint's own filters, e.g. {name}__id."}
            elif bare in LOOKUPS:
                known[name] = {"anyOf": [simple, {"type": "object", "properties": {lookup: {} for lookup in LOOKUPS[bare]}}], "description": f"A value, or a lookup, e.g. {name}__{LOOKUPS[bare][1]}."}
            else:
                known[name] = simple | ({"description": choices(CHOICES[name])} if bare == "code" else {})
        for name, (other, _) in CHILDREN.get(endpoint_id, {}).items():
            if name != "opinions_cited":
                known[name] = {"anyOf": [{"type": "integer"}, {"type": "object"}], "description": f"Items with one of `{other}` that has this id or passes these filters of that endpoint."}
        if sorts := [name for name, kind in FIELDS[endpoint_id].items() if "^" in kind]:
            known["order_by"] = {"type": "string", "description": f"One of {', '.join(f'{name}, -{name}' for name in sorts)}"}
        return {"type": "object", "properties": known}

    def get_choices(self, field_name: str) -> dict:
        values = STATES if field_name == "dob_state" else {number: court["full_name"] for number, court in self.items["courts"].items()}
        return {"choices": [{"value": value, "display_name": name} for value, name in values.items()]}

    # Pages

    def answer(self, results: list[dict], number: int, more: dict | None = None) -> dict:
        """The first results of a query, and its id when get_more_results has the rest."""
        query = f"{self.new_number():08x}"
        self.queries[query] = {"results": results, "next": number}
        return {"query_id": query, "count": len(results), "results": results[:number], **(more or {}), **self.more(query)}

    def more(self, query: str) -> dict:
        left = self.queries[query]["next"] < len(self.queries[query]["results"])
        return {"has_more": f'More results are available. Use the `get_more_results` tool with query_id="{query}" to retrieve them.'} if left else {}

    def get_more_results(self, query_id: str, num_results: int = 20) -> dict:
        if query_id not in self.queries:
            raise ToolError(f"Query ID {query_id!r} not found. The session may have expired, please redo the query first.")
        query = self.queries[query_id]
        if query["next"] >= len(query["results"]):
            return {"message": f"No more results available for query {query_id!r}."}
        results = query["results"][query["next"]:query["next"] + num_results]
        query["next"] += num_results
        return {"query_id": query_id, "results": results, **self.more(query_id)}

    # The search

    def search(self, type: str = "o", q: str | None = None, order_by: str | None = None, court: Any = None, semantic: bool = False, fields: Any = None, num_results: int = 20, include_parties: bool = False, **filters: Any) -> dict:
        kind = next((code for code, label in TYPES.items() if type in (code, label)), None)
        if kind is None:
            raise self.refuse("search", f"type: Invalid value '{type}' for type. It is one of {', '.join(f'{code} ({label})' for code, label in TYPES.items())}")
        for name in [*filters, *(["semantic"] if semantic else [])]:
            if kind not in FILTERS[name][0]:
                raise self.refuse("search", f"{name}: not a filter for type '{kind}'. Valid when type in: {FILTERS[name][0]}")
        if order_by not in (None, *SORTS[kind]):
            raise self.refuse("search", f"order_by: Invalid value '{order_by}' for order_by. With type '{kind}' it is one of: {'; '.join(SORTS[kind])}")
        courts = self.courts(court)
        tests = [self.compare(*FILTERS[name][1:], value, name) for name, value in filters.items() if not name.startswith("stat_")]
        statuses = [name.removeprefix("stat_") for name, value in filters.items() if name.startswith("stat_") and value] or ["Published"]
        if kind not in self.rows:
            self.rows[kind] = self.found(kind)
        rows = self.rows[kind]
        kept = [row for row in rows if (not courts or courts & set(row.of("court_id"))) and (kind != "o" or row.values["status"] in statuses) and all(test(row) for test in tests)]
        ranked = self.rank(q or "", kept, rows, semantic)
        results = self.grouped(kind, ranked) if kind in ("r", "d") else [row.result for _, row in ranked]
        if order_by not in (None, "score desc") or not terms(q or "") and order_by is None:
            results = self.ordered(results, order_by or {"p": "name_reverse asc", "oa": "dateArgued desc"}.get(kind, "dateFiled desc"))
        asked = [name for part in listed(fields) for name in re.split(r"[,\s]+", part) if name]
        known = list(results[0]) if results else asked
        if asked:
            results = [{name: value for name, value in result.items() if name in asked or name in ("opinion_id", "cluster_opinions")} for result in results]
        elif not include_parties:
            results = [{name: value for name, value in result.items() if name not in PARTIES} for result in results]
        lost = [name for name in asked if name not in known]
        more = {"missing_fields": f"WARNING: Some fields in {asked} not found in results.\n\nAvailable fields: {', '.join(known)}"} if lost else {}
        if semantic and not results:
            more["note"] = "No opinion here has any of these words. This search compares words, not their meaning: try other words for the same thing."
        return self.answer(results, num_results, more)

    def courts(self, given: Any) -> set[str]:
        known, names = self.items["courts"], {court["full_name"].casefold(): number for number, court in self.items["courts"].items()}
        found = set()
        for part in listed(given):
            whole = part.strip(" ,")
            for one in [whole] if whole.casefold() in names else re.split(r"[,\s]+", whole):
                if (number := names.get(one.casefold(), one.casefold())) in known:
                    found.add(number)
                elif one:
                    raise self.refuse("search", f"court: Invalid value '{one}' for court. Use the `get_choices` tool with field_name=\"court\" to see the court IDs there are.")
        return found

    def day(self, value: str, name: str) -> str:
        """A date filter's value: a day, or one so long ago."""
        try:
            if found := re.fullmatch(r"(?:past\s*|-)?([0-9]{1,6})\s*(d|days?|m|months?|y|years?)(\s*ago)?", value.strip(), re.I):
                if value.strip()[0].isdigit() == bool(found[3]):
                    return (self.today - timedelta(int(found[1]) * {"d": 1, "m": 30, "y": 365}[found[2][0].lower()])).isoformat()
            elif re.fullmatch(DAY, value.strip()):
                return date.fromisoformat(value.strip()).isoformat()
        except (ValueError, OverflowError):
            pass
        raise self.refuse("search", f"{name}: '{value}' is not a valid value for {name}. Expected a date, as 2024-05-31, or a pattern like '3 days ago', '-2m', 'past 1 year'.")

    def compare(self, how: str, names: str, value: Any, said: str) -> Callable[[Row], bool]:
        if how == "words":
            asked = terms(value)
            return lambda row: bool(asked) and all(any(has(term, text) for text in row.of(names)) for term in asked if term.strip(".").casefold() not in VERSUS)
        if how == "docket":
            return lambda row: any(same_docket(value, one) for one in row.of(names))
        if how == "cited":
            asked = full_citations(value) or {cited(value)}
            return lambda row: not asked.isdisjoint(map(cited, row.of(names)))
        if how in ("from", "to"):
            limit = value if isinstance(value, int) else self.day(value, said)
            return lambda row: any(one >= limit if how == "from" else one <= limit for one in row.of(names))
        if how == "true":
            return lambda row: not value or True in row.of(names)
        if said in ("dob_state", "selection_method", "political_affiliation"):
            choices = {"dob_state": STATES, "selection_method": CHOICES["how_selected"] | {"appoine_non_parttment": "Non-Partisan Election"}, "political_affiliation": CHOICES["political_party"]}[said]
            code = next((code for code, label in choices.items() if value.casefold() in (code.casefold(), label.casefold())), None)
            if code is None:
                raise self.refuse("search", f"{said}: Invalid value '{value}' for {said}. It is one of {', '.join(f'{code} ({label})' for code, label in choices.items())}")
            value = "e_non_part" if code == "appoine_non_parttment" else code
        return lambda row: value in row.of(names)

    def parse(self, q: str, rows: list[Row]) -> tuple[Callable[[Row], bool], list[str], bool]:
        """A query as a test of a row, the terms that rank, and whether it is without operators."""
        plain = " ".join(q.translate({0x201c: '"', 0x201d: '"'}).split())
        tokens = [token.strip() for token in TOKEN.findall(plain if plain.count('"') % 2 == 0 else plain.replace('"', " "))]
        asked: list[str] = []
        at, loose = 0, True

        def wrong(why: str) -> ToolError:
            return ToolError(f"CourtListener API error: 400: The query contains a syntax error: {why}")

        def group(field: str, deep: int) -> Callable[[Row], bool]:
            """What stands up to the end or a closing bracket: terms side by side, OR between them."""
            nonlocal at, loose
            options, needs = [[]], bool(deep)
            while at < len(tokens) and tokens[at] != ")":
                if tokens[at] in ("OR", "AND", "&"):
                    if needs or not options[-1] and at == 0:
                        raise wrong(f"{tokens[at]} needs a term on both sides.")
                    options += [[]] if tokens[at] == "OR" else []
                    at, loose, needs = at + 1, False, True
                else:
                    options[-1] += [test for test in [one(field, deep)] if test]
                    needs = False
            if needs or deep and at == len(tokens):
                raise wrong("an operator or a bracket has no term, or a bracket is not closed.")
            return lambda row: any(all(test(row) for test in tests) for tests in options)

        def one(field: str, deep: int) -> Callable[[Row], bool] | None:
            nonlocal at, loose
            token = tokens[at]
            if deep >= 20:
                raise wrong("brackets or NOT stand more than 20 deep in one another.")
            if no := re.match(r"NOT\s+|NOT$|[-%](?=\S)", token):
                loose, before, tokens[at] = False, len(asked), token[no.end():]
                at += not tokens[at]
                if at == len(tokens) or tokens[at] in ("AND", "OR", ")"):
                    raise wrong("NOT needs a term after it.")
                test = one(field, deep + 1)
                del asked[before:]
                return test and (lambda row: not test(row))
            at += 1
            if (found := re.match(r"([A-Za-z_]+):(?=\S)", token)) and not token[found.end():].startswith("//"):
                loose, field, token = False, found[1].casefold(), token[found.end():]
                if rows and not any(field in row.values for row in rows):
                    raise wrong(f"there is no field {found[1]}. The fields are those of a search result, e.g. caseName, court_id, docketNumber, dateFiled.")
            if token == "(":
                loose = False
                test = group(field, deep + 1)
                at += 1
                return test
            if token[0] == "[":
                ends = re.fullmatch(r"\[\s*(\S+)\s+TO\s+(\S+)\s*\]", token)
                if not ends or not field:
                    raise wrong("a range is field:[first TO last], with * for an open end.")
                return self.between(field, ends[1], ends[2], wrong)
            start = token[-1] == "*" and token[0] != '"'
            if token[0] != '"' and re.search(r"[~^]|^!|[*?](?=\w)|^\*|[*?]\*|^..?\*$", token):
                raise wrong(f"{token}: proximity (~), boosts (^), ! and * or ? inside a word are not supported here; word* is, after three characters.")
            token = token.rstrip("*") if start else token
            if not (said := terms(token)) or not field and token.strip(".,").casefold() in VERSUS:
                return None
            if field:
                exact = field.endswith("id") or field in ("status", "type", "cites")
                return lambda row: any(str(value).casefold() == token.strip('"').casefold() if exact else cited(str(value)) == cited(token.strip('"')) or all(has(term, str(value), start=start) for term in said) for value in row.of(field))
            asked.extend(said)
            return lambda row: all(has(term, row.title, row.text, start=start) for term in said)

        test = group("", 0)
        if at < len(tokens):
            raise wrong("a bracket is closed that was not opened.")
        return test, list(dict.fromkeys(asked)), loose

    def between(self, field: str, low: str, high: str, wrong: Callable[[str], ToolError]) -> Callable[[Row], bool]:
        ends: list[Any] = []
        for end in (low, high):
            if end != "*" and not end.isdecimal() and not re.fullmatch(DAY, end):
                raise wrong(f"{end} is neither a number, a day (YYYY-MM-DD) nor *.")
            ends.append(None if end == "*" else int(end) if end.isdecimal() and len(end) < 19 else end)
        return lambda row: any(all(end is None or isinstance(end, type(value)) and (end <= value if first else value <= end) for first, end in ((True, ends[0]), (False, ends[1]))) for value in row.of(field) if not isinstance(value, bool))

    def rank(self, q: str, rows: list[Row], every: list[Row], semantic: bool) -> list[tuple[float, Row]]:
        """The rows the query finds, best first, each with its score."""
        q = re.sub(rf"(?<=\.){EARLY}(?=\s\d)", "", q)
        own = full_citations(q)
        if semantic:
            asked = [term for term in terms(q) if term.strip('.,?!"').casefold() not in COMMON | VERSUS]
            hits = {id(row): len(present(" ".join(asked), row.title, row.text)) for row in rows}
            found = [row for row in rows if hits[id(row)] or not asked]
        else:
            test, asked, loose = self.parse(q, every)
            found = [row for row in rows if test(row)]
            if not found and loose and not own and (asked := [term for term in asked if term[0] == '"' or term.strip(".,?!").casefold() not in COMMON]):
                phrases = [term for term in asked if term[0] == '"']
                hits = {id(row): len(present(" ".join(asked), row.title, row.text)) if all(has(term, row.title, row.text) for term in phrases) else 0 for row in rows}
                most = max(hits.values(), default=0)
                found = [row for row in rows if most * 2 >= len(asked) and hits[id(row)] == most]
        scores = dict.fromkeys(map(id, found), 0.0)
        # The title, which counts three times, and the text, each by its own length: a case comes before those that only cite it.
        for part, weight in (("title", 3), ("text", 1)):
            length = sum(counted(getattr(row, part))[1] for row in every) / max(len(every), 1) or 1
            for term in asked:
                some = sum(has(term, getattr(row, part)) for row in every)
                for row in found:
                    text = getattr(row, part)
                    times = often(term, text)
                    scores[id(row)] += weight * math.log(1 + (len(every) - some + 0.5) / (some + 0.5)) * times * 2.2 / (times + 1.2 * (0.25 + 0.75 * counted(text)[1] / length))
        for row in found:
            scores[id(row)] += 1000 * (not own.isdisjoint(map(cited, row.of("citation"))))
            name, said = ([word for word in words(text) if word not in VERSUS] for text in (" ".join(row.of("caseName")), q))
            scores[id(row)] += 500 * (len(name) > 1 and f" {' '.join(name)} " in f" {' '.join(said)} ")
        ranked = sorted(((scores[id(row)], row) for row in found), key=lambda pair: -pair[0])
        return ranked[:20] if semantic else ranked

    def grouped(self, kind: str, ranked: list[tuple[float, Row]]) -> list[dict]:
        """Dockets, as their best document ranks them, for r with up to three of those found."""
        groups: dict[int, list[Row]] = {}
        for _, row in ranked:
            groups.setdefault(row.group[0], []).append(row)
        results = []
        for rows in groups.values():
            docket, documents = rows[0].group[1], [row.result for row in rows if "docket_entry_id" in row.result]
            nested = [{name: value for name, value in document.items() if name != "docket_id"} for document in documents]
            results.append(docket | {"recap_documents": nested[:3], "more_docs": len(nested) > 3} if kind == "r" else docket)
        return results

    def ordered(self, results: list[dict], order: str) -> list[dict]:
        for part in reversed(order.split(",")):
            name, way = part.split()

            def key(result: dict, name: str = name, way: str = way) -> Any:
                if name == "name_reverse":
                    person = self.items["people"][result["id"]]
                    return words(f"{person['name_last']} {person['name_first']}")
                if name == "entry_date_filed" and name not in result:
                    days = [entry["date_filed"] for entry in self.child("dockets", "docket_entries", result["docket_id"])]
                    return (max if way == "desc" else min)(days, default=None)
                return result.get(name) if name != "dateFiled" or name in result else self.items["dockets"][result["docket_id"]].get("date_filed")

            results = sorted((one for one in results if key(one) is not None), key=key, reverse=way == "desc") + [one for one in results if key(one) is None]
        return results

    def found(self, kind: str) -> list[Row]:
        """Every item a search of this type can find."""
        if kind == "o":
            return [self.opinion_row(cluster) for cluster in self.items["clusters"].values()]
        if kind == "p":
            return [self.judge_row(person) for person in self.items["people"].values() if any("court" in one for one in self.child("people", "positions", person["id"]))]
        if kind == "oa":
            return [self.audio_row(audio) for audio in self.items["audio"].values()]
        rows = []
        for docket in self.items["dockets"].values():
            result = self.docket_result(docket)
            title, about = [docket["case_name"], docket.get("case_name_full", ""), docket["docket_number"]], [str(value) for name, value in result.items() if name not in ("caseName", "docketNumber") for value in listed(value)]
            documents = [(entry, document) for entry in self.child("dockets", "docket_entries", docket["id"]) for document in self.child("docket-entries", "recap_documents", entry["id"])]
            for entry, document in documents:
                shown = {"absolute_url": f"/docket/{docket['id']}/{document['document_number']}/{slug(docket['case_name'])}/", "attachment_number": document.get("attachment_number"), "description": entry["description"], "docket_entry_id": entry["id"], "docket_id": docket["id"],
                         "document_number": int(document["document_number"]) if document["document_number"].isdecimal() else document["document_number"], "document_type": CHOICES["document_type"][document["document_type"]], "entry_date_filed": entry["date_filed"], "entry_number": entry.get("entry_number"),
                         "id": document["id"], "is_available": document.get("is_available", False), "page_count": document.get("page_count"), "short_description": document.get("description", ""), "snippet": document.get("plain_text", "")[:500]}
                rows.append(Row(shown, result, title, [*about, entry["description"], document.get("description", ""), document.get("plain_text", "")], (docket["id"], result)))
            if not documents and kind != "rd":
                rows.append(Row(result, {}, title, about, (docket["id"], result)))
        return rows

    def court(self, number: str) -> dict:
        court = self.items["courts"][number]
        return {"court": court["full_name"], "court_citation_string": court["citation_string"], "court_id": number}

    def docket_result(self, docket: dict) -> dict:
        parties = docket.get("parties", [])
        lawyers = [lawyer for party in parties for lawyer in party.get("attorneys", [])]
        lists = {"attorney": [one["name"] for one in lawyers], "firm": [one["firm"] for one in lawyers if "firm" in one], "party": [one["name"] for one in parties]}
        shown = self.shown("dockets", docket)
        return {
            "assignedTo": shown["assigned_to_str"], "assigned_to_id": docket.get("assigned_to"), **{name: list(dict.fromkeys(names)) for name, names in lists.items()}, "caseName": docket["case_name"], "case_name_full": docket.get("case_name_full", ""),
            "cause": docket.get("cause", ""), **self.court(docket["court"]), "dateArgued": docket.get("date_argued"), "dateFiled": docket.get("date_filed"), "dateTerminated": docket.get("date_terminated"), "docketNumber": docket["docket_number"],
            "docket_absolute_url": shown["absolute_url"], "docket_id": docket["id"], "jurisdictionType": docket.get("jurisdiction_type", ""), "juryDemand": docket.get("jury_demand", ""), "pacer_case_id": docket.get("pacer_case_id", ""),
            "referredTo": shown["referred_to_str"], "referred_to_id": docket.get("referred_to"), "suitNature": docket.get("nature_of_suit", ""),
        }

    def opinions(self, cluster: int) -> list[dict]:
        """A cluster's opinions, the main one first."""
        first = {code: rank for rank, code in enumerate(("020lead", "010combined", "015unamimous", "025plurality", "080onthemerits"))}
        return sorted(self.child("clusters", "sub_opinions", cluster), key=lambda opinion: (first.get(opinion["type"], len(first)), opinion["id"]))

    def summary(self, cluster: int) -> list[dict]:
        out = []
        for one in self.opinions(cluster):
            parts = {"type": one["type"], "author": one.get("author_str") or self.person(one.get("author")), "author_id": one.get("author"), "joined_by": one.get("joined_by_str"), "per_curiam": one.get("per_curiam")}
            out.append({"id": one["id"], **{name: value for name, value in parts.items() if value}})
        return out

    def opinion_row(self, cluster: dict) -> Row:
        docket, opinions, summary = self.items["dockets"][cluster["docket"]], self.opinions(cluster["id"]), self.summary(cluster["id"])
        texts = [visible(one.get("html_with_citations") or "") or one.get("plain_text", "") for one in opinions]
        cites = cluster.get("citations", [])
        result = {
            "absolute_url": self.shown("clusters", cluster)["absolute_url"], "attorney": cluster.get("attorneys", ""), "caseName": cluster["case_name"], "caseNameFull": cluster.get("case_name_full", ""), "citation": cites, "citeCount": cluster.get("citation_count", 0),
            "cluster_id": cluster["id"], **self.court(docket["court"]), "dateArgued": docket.get("date_argued"), "dateFiled": cluster["date_filed"], "docketNumber": docket["docket_number"], "docket_id": docket["id"], "judge": cluster.get("judges", ""),
            "neutralCite": next((cite for cite in cites if re.fullmatch(r"(?:1[89]|20)\d\d[ -].+[ -]\d+", cite) and not re.search("WL|LEXIS", cite)), ""),
            "opinions": [{"author_id": one.get("author"), "cites": [link["cited_opinion"] for link in self.child("opinions", "opinions_cited", one["id"])], "id": one["id"], "per_curiam": one.get("per_curiam", False), "snippet": text[:500], "type": slug(CHOICES["type"][one["type"]])}
                         for one, text in zip(opinions, texts)],
            "posture": cluster.get("posture", ""), "procedural_history": cluster.get("procedural_history", ""), "sibling_ids": [one["id"] for one in opinions], "status": cluster["precedential_status"], "suitNature": cluster.get("nature_of_suit", ""), "syllabus": cluster.get("syllabus", ""),
            "opinion_id": opinions[0]["id"], "cluster_opinions": summary,
        }
        about = [result[name] for name in ("caseNameFull", "docketNumber", "judge", "court", "court_citation_string", "dateFiled", "attorney", "suitNature", "syllabus", "posture", "procedural_history")]
        links = [link for one in opinions for link in self.child("opinions", "opinions_cited", one["id"])]
        more = {"cites": sorted({self.items["opinions"][link["cited_opinion"]]["cluster"] for link in links}), "authors": [one["author"] for one in summary if "author" in one]}
        return Row(result, more, [cluster["case_name"], *cites], [*about, *(str(one.get("author", "")) for one in summary), *(cluster.get(name, "") for name in ("headnotes", "summary", "disposition")), *texts])

    def judge_row(self, person: dict) -> Row:
        def child(name: str) -> list[dict]:
            return self.child("people", name, person["id"])

        positions, parties = [], [one["political_party"] for one in child("political_affiliations")]
        for one in sorted(child("positions"), key=lambda one: one.get("date_start", ""), reverse=True):
            court = {"court": self.items["courts"][one["court"]]["short_name" if self.items["courts"][one["court"]].get("short_name") else "full_name"], "court_full_name": self.items["courts"][one["court"]]["full_name"], "court_exact": one["court"]} if "court" in one else {}
            positions.append({
                "appointer": self.person(one.get("appointer")), **court, "date_confirmation": one.get("date_confirmation"), "date_nominated": one.get("date_nominated"), "date_start": one.get("date_start"), "date_termination": one.get("date_termination"), "job_title": one.get("job_title", ""),
                "organization_name": one.get("organization_name", ""), "position_type": CHOICES["position_type"].get(one.get("position_type"), ""), "selection_method": CHOICES["how_selected"].get(one.get("how_selected"), ""), "selection_method_id": one.get("how_selected", ""),
                "termination_reason": CHOICES["termination_reason"].get(one.get("termination_reason"), ""),
            })
        result = {
            "absolute_url": self.shown("people", person)["absolute_url"], "aba_rating": [CHOICES["rating"][one["rating"]] for one in child("aba_ratings")], "dob": person.get("date_dob"), "dob_city": person.get("dob_city", ""), "dob_state": STATES.get(person.get("dob_state"), ""),
            "dob_state_id": person.get("dob_state", ""), "dod": person.get("date_dod"), "gender": CHOICES["gender"].get(person.get("gender"), ""), "id": person["id"], "name": self.person(person["id"]), "political_affiliation": [CHOICES["political_party"][one] for one in parties],
            "political_affiliation_id": parties, "positions": positions, "school": [one["school"] for one in child("educations")],
        }
        more = {name: [one[name] for one in positions if one.get(name)] for name in ("appointer", "court", "court_full_name", "job_title", "position_type", "selection_method", "selection_method_id")} | {"court_id": [one["court_exact"] for one in positions if "court" in one]}
        return Row(result, more, [result["name"]], [str(one) for value in (result | more).values() for one in listed(value) if not isinstance(one, dict)])

    def audio_row(self, audio: dict) -> Row:
        docket = self.items["dockets"][audio["docket"]]
        result = {
            "absolute_url": self.shown("audio", audio)["absolute_url"], "caseName": audio["case_name"], **self.court(docket["court"]), "dateArgued": docket.get("date_argued"), "docketNumber": docket["docket_number"], "docket_id": docket["id"],
            "download_url": audio.get("download_url", ""), "duration": audio["duration"], "id": audio["id"], "judge": audio.get("judges", ""), "snippet": audio.get("stt_transcript", "")[:500],
        }
        return Row(result, {}, [audio["case_name"]], [*(str(result[name]) for name in ("judge", "court", "court_citation_string", "docketNumber", "dateArgued")), audio.get("stt_transcript", "")])

    # Documents

    def document(self, tool: str, given: dict[str, Any]) -> tuple[str, Any, list[dict]]:
        """The kind of document asked for, its id or ids, and for a cluster its opinions."""
        named = {name: value for name, value in given.items() if value is not None}
        if len(named) != 1:
            raise ToolError("Provide exactly one of " + ", ".join(list(given)[:-1]) + f", or {list(given)[-1]}.")
        [(name, value)] = named.items()
        if name != "cluster_id":
            return name.removesuffix("_id"), value, []
        if value not in self.items["clusters"]:
            raise ToolError(json.dumps({"cluster_id": value, "error": f"No cluster found with id {value}."}), flagged=False)
        return "opinion", self.opinions(value)[0]["id"], self.summary(value)

    def text(self, kind: str, number: Any, cluster: int | None = None) -> tuple[str, str] | str:
        """A document's text and the field it is from, or why there is none."""
        label = {"recap_document": "RECAP document", "scotus_document": "Supreme Court document"}.get(kind, kind)
        item = self.items.get({"opinion": "opinions", "recap_document": "recap-documents"}.get(kind, ""), {}).get(number)
        if item is None:
            return f"No {label} found with id {str(number).removeprefix('scotus_')}."
        for source in ("html_with_citations", "plain_text"):
            if item.get(source):
                return item[source], source
        if cluster is not None:
            return f"Text not available for {label} {number} of cluster {cluster}."
        hint = " If this id came from a search result it may be a cluster_id, which is a separate id-space; pass it as cluster_id instead."
        return f"Text not available for {label} {number}." + (hint if kind == "opinion" else "")

    def read_document(self, opinion_id: int | None = None, recap_document_id: int | None = None, scotus_document_id: Any = None, cluster_id: int | None = None, chunk_index: Any = None, chunk_size: int = 8000) -> dict:
        kind, number, opinions = self.document("read_document", {"opinion_id": opinion_id, "recap_document_id": recap_document_id, "scotus_document_id": scotus_document_id, "cluster_id": cluster_id})
        result = {} if cluster_id is None else {"cluster_id": cluster_id}
        result |= {f"{kind}_id": number} | ({"cluster_opinions": opinions} if opinions else {})
        if isinstance(found := self.text(kind, number, cluster_id), str):
            raise ToolError(json.dumps(result | {"error": found}, ensure_ascii=False), flagged=False)
        text, source = found
        result |= {"text_source": source, "total_chars": len(text)}
        if chunk_index is None:
            return result | {"text": text}
        chunks, asked = math.ceil(len(text) / chunk_size), listed(chunk_index)
        late = [index for index in asked if index >= chunks]
        parts = [{"chunk_index": index, "text": text[index * chunk_size:(index + 1) * chunk_size]} for index in asked if index < chunks]
        result |= {"chunk_size": chunk_size, "total_chunks": chunks} | ({"chunks": parts} if isinstance(chunk_index, list) else {"chunk_index": chunk_index} | (parts[0] if parts else {}))
        if late:
            verb, them = ("are", "them") if len(late) > 1 else ("is", "it")
            result["note"] = f"chunk_index {', '.join(map(str, late))} {verb} past the end of this document, which has {chunks} chunk(s) (0-{chunks - 1}). No text returned for {them}."
        return result

    def search_document(self, query: str, opinion_id: Any = None, recap_document_id: Any = None, scotus_document_id: Any = None, cluster_id: int | None = None, snippet_size: int = 300) -> dict:
        kind, asked, opinions = self.document("search_document", {"opinion_id": opinion_id, "recap_document_id": recap_document_id, "scotus_document_id": scotus_document_id, "cluster_id": cluster_id})
        if not query.strip():
            raise self.refuse("search_document", "query: it is empty; give the words to search for")
        results = []
        for number in listed(asked):
            result = {f"{kind}_id": number, "query": query}
            if isinstance(found := self.text(kind, number, cluster_id), str):
                results.append(result | {"error": found})
                continue
            text, source = found
            matches = list(re.finditer(re.escape(query), text, re.I))
            snippets = []
            for match in matches[:20]:
                start, end = max(0, match.start() - snippet_size), min(len(text), match.end() + snippet_size)
                snippets.append({"position": match.start(), "text": "..." * (start > 0) + text[start:end] + "..." * (end < len(text))})
            results.append(result | {"text_source": source, "total_chars": len(text), "match_count": len(matches), "shown": len(snippets), "snippets": snippets})
        if isinstance(asked, list):
            return {"results": results}
        return results[0] if cluster_id is None else {"cluster_id": cluster_id, **results[0], "cluster_opinions": opinions}

    # Citations

    def analyze_citations(self, text: str | None = None, opinion_id: int | None = None, cluster_id: int | None = None) -> dict:
        kind, number, opinions = self.document("analyze_citations", {"text": text, "opinion_id": opinion_id, "cluster_id": cluster_id})
        about, notes = {}, []
        if text is None:
            if isinstance(found := self.text(kind, number, cluster_id), str):
                raise ToolError(json.dumps({"opinion_id": number, "error": found}), flagged=False)
            about = {"opinion_id": number, "text_source": found[1]}
            text = visible(found[0]) if found[1] != "plain_text" else found[0]
            if len(opinions) > 1:
                others = ", ".join(f"{one['id']} ({', '.join(filter(None, (one['type'], one.get('author'))))})" for one in opinions[1:])
                notes = [f"Analyzed opinion {number}, the main opinion of {len(opinions)} in cluster {cluster_id}. Analyze the others separately, one call per opinion_id: {others}."]
        elif len(text) > 1_000_000:
            raise ToolError(f"`text` is {len(text):,} characters long; the limit is 1,000,000. Split it into smaller parts.")
        cases, statutes, unresolved, occurrences = self.citations(text)
        if not occurrences:
            return about | {"counts": {"occurrences": 0}, "notes": [*notes, "No citations found."]}
        entries = [self.verified(**case) for case in cases]
        states = {entry["status"] for entry in entries}
        if statutes:
            notes = [*notes, "statutes: laws, regulations and journals, which are listed and not checked."]
        said = [note for state, note in NOTES.items() if state in states]
        if any("auto_resolved_from" in entry for entry in entries):
            said.append("auto_resolved_from: several cases share this citation and name; the most-cited is shown, with the others' cluster ids.")
        if wrong := sum("name_similarity" in entry for entry in entries):
            said.append(f"name_in_text: for {wrong} citation(s), the case name in the text differs from CourtListener's case_name (name_similarity below 0.8).")
        if any("cluster_id" in entry or "candidates" in entry for entry in entries):
            said.append(f"A case's CourtListener page is {SITE}/opinion/<cluster_id>/<slug>/; any slug of letters, digits and hyphens works, such as x.")
        counts = {"occurrences": occurrences, "case_citations": len(entries), "clusters": len({entry["cluster_id"] for entry in entries if "cluster_id" in entry}), "verified": len(entries), "pending": 0,
                  "statutes": len(statutes), "unresolved": sum(sum(kinds.values()) for kinds in unresolved.values())}
        return about | {"counts": counts, "notes": said + notes, "cases": entries, **({"statutes": statutes} if statutes else {}), **({"unresolved": unresolved} if unresolved else {})}

    def citations(self, text: str) -> tuple[list[dict], dict, dict, int]:
        """The case citations of a text, in order, with how often each is referred to; its statutes; and what goes with neither."""
        spelled = {cited(cite): cite for cluster in self.items["clusters"].values() for cite in cluster.get("citations", [])}
        pattern = rf"(?P<statute>{STATUTE})|{FULL}|\b(?P<id>[Ii](?:bi)?d\.)|\b(?P<name>[A-Z][\w'\u2019-]+),\s(?P<supra>supra)\b"
        cases: dict[str, dict] = {}
        statutes, unresolved, last, end, occurrences = Counter(), {}, None, 0, 0
        for found in re.finditer(pattern, text):
            occurrences += 1
            kind, target = "full", None
            if found["statute"] or found["reporter"] and JOURNAL.search(found["reporter"]):
                last = " ".join(found[0].split())
                statutes[last] += 1
                end = found.end()
                continue
            reporter = re.sub(r"(?<=\b[A-Z]\.) (?=[A-Z]\.)", "", " ".join((found["reporter"] or "").split()))
            if found["page"]:
                blank = found["page"][0] == "_"
                key = f"{int(found['volume'])} {reporter} {'___' if blank else found['page']}"
                key = spelled.get(cited(key)) or next((one for one in cases if not blank and cited(one) == cited(key)), key)
                name = case_name(text[max(end, found.start() - 300):found.start()])
                # A second citation right after the first is of the same case.
                name = name or (cases[last]["name"] if last in cases and re.fullmatch(r"[,;\s]*(?:\d+(?:[-\u2013]\d+)?)?[,\s]*", text[end:found.start()]) and ";" not in text[end:found.start()] else "")
                target = f"{key} {name}" if key.endswith("_") else key
                cases.setdefault(target, {"citation": key, "name": name, "references": Counter()})
            elif found["volume"]:
                kind, start = "short", cited(f"{int(found['volume'])} {reporter}")
                target = next((key for key in reversed(cases) if cited(cases[key]["citation"].rpartition(" ")[0]) == start), None)
            elif found["id"]:
                kind, target = "id.", last
            else:
                kind, target = "supra", next((key for key, case in reversed(cases.items()) if words(found["name"])[:1] and words(found["name"])[0] in words(case["name"])), None)
            if target in cases:
                cases[target]["references"][kind] += 1
            elif target in statutes:
                statutes[target] += 1
            else:
                unresolved.setdefault(kind, Counter())[found[0]] += 1
            last, end = target, found.end()
        return list(cases.values()), dict(statutes), unresolved, occurrences

    def verified(self, citation: str, name: str, references: Counter) -> dict:
        """A citation's entry: whether the data has it, as what, and the name the text gives when it is another."""
        def brief(cluster: dict) -> dict:
            return {"case_name": cluster["case_name"], "date_filed": cluster["date_filed"], "cluster_id": cluster["id"], **({"citation_count": cluster["citation_count"]} if "citation_count" in cluster else {})}

        entry: dict[str, Any] = {"citation": citation}
        if citation.endswith("_"):
            why = "Slip opinion citation without page number" + ("; search for it by name_in_text" if name else "")
            return entry | ({"name_in_text": name} if name else {}) | {"status": "unresolvable", "reason": why, "references": references}
        found = [cluster for cluster in self.items["clusters"].values() if cited(citation) in map(cited, cluster.get("citations", []))]
        found.sort(key=lambda cluster: (-cluster.get("citation_count", 0), cluster["date_filed"]))
        if not found:
            return entry | {"status": "not_found", "references": references}
        if len({tuple(words(cluster["case_name"])) for cluster in found}) > 1:
            return entry | {"status": "ambiguous", "candidates": [brief(cluster) for cluster in found], "references": references}
        entry |= {"status": "found", **brief(found[0])}
        if others := [one for one in found[0]["citations"] if cited(one) != cited(citation)]:
            entry["parallel_citations"] = others
        if name and (likeness := similar(name, found[0]["case_name"])) < 0.8:
            entry |= {"name_in_text": name, "name_similarity": round(likeness, 2)}
        return entry | ({"auto_resolved_from": [cluster["id"] for cluster in found[1:]]} if found[1:] else {}) | {"references": references}


def visible(html: str) -> str:
    """The text a page shows."""
    text = re.sub(r"<[^<>]*>", " ", re.sub(r"</?(?:a|i|em|b|strong|span|sup)\b[^<>]*>", "", html))
    for name, sign in (("&nbsp;", " "), ("&sect;", "§"), ("&lt;", "<"), ("&gt;", ">"), ("&quot;", '"'), ("&#39;", "'"), ("&#8217;", "\u2019"), ("&amp;", "&")):
        text = text.replace(name, sign)
    return " ".join(text.split())


def case_name(before: str) -> str:
    """The case named at the end of the text before a citation: "Roe v. Wade" of "See Roe v. Wade, "."""
    before = " ".join(before.split()).rstrip(" ,(")
    if (found := re.search(r"\b((?:In re|Ex parte) [^;()]{2,80})$", before)) and " v. " not in found[1]:
        return found[1]
    left, middle, defendant = before.rpartition(next((one for one in (" v. ", " vs. ", " v ") if one in before), "\0"))
    if not middle or len(defendant) > 120 or re.search(r"[;()]|\. [A-Z][a-z]+ [a-z]+ ", defendant) or not defendant[:1].isupper():
        return ""
    plaintiff: list[str] = []
    for word in reversed(left.split()):
        ends = re.search(r"[;:)\u201d]$|[a-z]{3}\.$", word) and not re.fullmatch(r"(?:Inc|Corp|Dept|Bros|Assn|Comm|Educ|Univ|Dist|Hosp|Indus|Mfrs|Educ|Elec|Transp|Ins|Servs?)\.,?", word)
        if ends or not word[0].isupper() and word not in ("of", "the", "and", "&", "for", "de", "la", "rel.", "ex", "on", "in"):
            break
        plaintiff.insert(0, word)
    while plaintiff and not plaintiff[0][0].isupper():
        plaintiff.pop(0)
    name = SIGNALS.sub("", " ".join(plaintiff))
    return f"{name} v. {defendant}" if name else ""


def similar(one: str, other: str) -> float:
    """How alike two case names are, 0 to 1, as the connector compares them: by the words that tell cases apart."""
    first, second = ([word for word in words(name) if word not in VERSUS] for name in (one, other))
    if first == second:
        return 1.0
    lean, thin = ([word for word in name if word not in GENERIC] for name in (first, second))
    if lean and thin:
        first, second = lean, thin
    a, b = set(first), set(second)
    if a <= b or b <= a:
        return 1.0
    return max(len(a & b) / len(a | b), SequenceMatcher(None, " ".join(first), " ".join(second)).ratio())
