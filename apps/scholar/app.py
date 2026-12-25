"""Scholarly search: papers, their citations, authors, institutions and journals, through OpenAlex's own connector, read only.

The tools (connector.json, 7 of its 17) are those of https://github.com/ourresearch/openalex-mcp-server 0.5.0 at 7b1a6f63
(MIT, see LICENSE), whose answers, filters and errors are kept, some of its code copied and shortened. It is the maker's, and
has what other connectors have not: github.com/adityak74/mcp-scholarly gives only title, abstract and address for a keyword.
Left out: OQL, OpenAlex's query language (calculate_works, check_oql, read_docs, the ``oql`` argument and the query in OQL
that answers repeat), analyze_works (group_works answers its questions one by one), read_reviews and min_reviews, the reranker
and random previews, and what corrects one's own profile. The sentences that speak of these are cut from connector.json's
descriptions and instructions; nothing is reworded.

What OpenAlex does follows its help, help.openalex.org, read on 2026-12-25:

  * api/searching: words side by side must all be there, whatever their endings; AND, OR and NOT in capitals, NOT before AND
    before OR; brackets; "phrases"; common words are passed over; a minus excludes nothing; citations raise a work's relevance
    by at most half, and another's by 1 + the root of its citations;
  * api/filtering: ``raw_filter`` is field:value, a comma for and, | for or, ! for not, > and <, 2020-2024, null; ids, never
    names;
  * api/grouping: the most first, without the works that have no value; a work counts once in each of its groups;
  * data/works/pulled: retracted, withdrawn and removed works are left out unless asked for, or found by id;
  * data/works/attributes: cited_by_count counts all of OpenAlex, so more than list_citations gives; data/work-types: which
    types are traditional; data/authors: the last known institutions are those of the latest year; data/institutions: lineage.

Where nothing settles it, the choice made here is this:

  * relevance is the rarity of each word found, 3 times as much in the title, twice that when the query is the title. When no
    work has all the words of a query without operators, those with the most of them, at least half, are the answer, its
    "phrases" always kept, where OpenAlex finds nothing: the answer's ``note`` says so and names the words no work has, and
    group_works never counts such works. An author or another thing by name
    must have all the words; one letter is an initial. mode semantic is any word, the best 50;
  * a ? at a word's end is punctuation. ``~``, the wildcards * and ?, and ! together with |, are refused, and so is a field
    that is not one of FILTERS, or a value OpenAlex does not have (type:journal-article, language:english);
  * a reference in free text is compared with every title by rules like the real ones, not the same: ``title_overlap`` is the
    share of the words of its title-like part that the title has. Its answers are exact, likely, uncertain and none, with the
    real thresholds. A title without its subtitle is a title. A verifier must not rest on likely and uncertain;
  * a DOI alone decides, as in the connector: a reference whose DOI is another paper's is ``exact`` with that paper, to which a
    ``note`` of ours is added when the title in the text does not fit it, and one whose DOI the data lacks is ``none``, though the
    data may have its title, so give a work its ``doi``;
  * an author's works_in_topic adds up the topics asked for, so a work on two of them counts twice, as in the connector;
  * the top 10% and 1% are a citation_percentile of 0.9 and 0.99; countries and languages are named by their codes; equal
    items go by citations, then id; an empty text or list is an argument not given.

The data file has the lists ``works`` (required), ``authors``, ``institutions``, ``sources``, ``topics``, ``funders`` and
``publishers``; :data:`FIELDS` names the fields of each, ! those that must be there. An id has its real form (W2741809807),
and an item names another by its id, which the data must have. Topics are the primary one first. ``authors`` of a work are
[{"author": "A1", "institutions": ["I1"], "is_corresponding": true}], or {"name": ...} for one without a profile. A subfield,
a field and a domain are {"id": 17, "name": "Computer Science"}. Counts (cited_by_count, works_count, h_index...) are those of
all OpenAlex, and may not be less than what the data itself holds, which is what they are when left out. An author's
institutions, years and topics are worked out from the works, and those the data adds. ``abstract`` is plain text.

resolve_references calls a real work ``none`` when the data lacks it, so give all that a task's text cites.
"""

import json
import math
import re
from collections import Counter
from datetime import date
from typing import Any

from apps import App, ToolError, forms, has, problem, terms, words

TYPES = (
    "article review preprint book book-chapter book-review dissertation dataset data-paper software software-paper conference-paper conference-abstract report "
    "editorial letter erratum retraction paratext reference-entry peer-review standard supplementary-materials study-registration other"
).split()
PLACES = "education healthcare company archive nonprofit government facility other funder".split()
SOURCES = ["journal", "repository", "conference", "ebook platform", "book series", "metadata", "other"]
STATUSES = "gold green hybrid bronze diamond closed".split()
TRADITIONAL = "article book book-chapter book-review conference-paper data-paper dissertation editorial erratum letter preprint retraction review software-paper".split()
SDGS = (
    "No poverty|Zero hunger|Good health and well-being|Quality education|Gender equality|Clean water and sanitation|Affordable and clean energy|Decent work and economic growth|"
    "Industry, innovation and infrastructure|Reduced inequalities|Sustainable cities and communities|Responsible consumption and production|Climate action|Life below water|"
    "Life on land|Peace, justice, and strong institutions|Partnerships for the goals"
).split("|")
KINDS = {"works": "W", "authors": "A", "institutions": "I", "sources": "S", "topics": "T", "funders": "F", "publishers": "P"}

# The data's fields: name:type, a list of them with *, and ! when it must be there. A capital is an item's id.
COUNTS = "works_count:count cited_by_count:count counts_by_year:years"
FIELDS = {
    "works": "id:W! title:title! publication_date:date! type:type! authors:byline abstract:long fulltext:text doi:doi pmid:number pmcid:number arxiv:text language:code source:S source_name:text "
    "volume:text issue:text first_page:text last_page:text oa_status:status! oa_url:text pdf_url:text landing_page_url:text license:text topics:T* keywords:text* funders:F* awards:awards "
    "referenced_works:W* referenced_works_count:count related_works:W* cited_by_count:count counts_by_year:years fwci:real citation_percentile:share sdgs:sdg* is_retracted:flag is_pulled:flag",
    "authors": f"id:A! name:text! alternate_names:text* orcid:orcid type:text affiliations:affiliations topics:counted h_index:count i10_index:count {COUNTS}",
    "institutions": f"id:I! name:text! alternate_names:text* acronyms:text* ror:text country:country! type:text! city:text homepage:text parents:I* topics:counted h_index:count {COUNTS}",
    "sources": f"id:S! name:text! alternate_names:text* type:text! issn_l:issn issn:issn* publisher:P is_oa:flag! is_in_doaj:flag is_core:flag two_year_mean_citedness:real apc_usd:count country:country "
    f"homepage:text topics:counted h_index:count {COUNTS}",
    "topics": f"id:T! name:text! description:text subfield:named! field:named! domain:named! keywords:text* {COUNTS}",
    "funders": f"id:F! name:text! alternate_names:text* country:country description:text homepage:text awards_count:count h_index:count {COUNTS}",
    "publishers": f"id:P! name:text! alternate_names:text* parent:P countries:country* homepage:text h_index:count {COUNTS}",
}
COUNT, YEAR = {"type": "integer", "minimum": 0}, {"type": "integer", "minimum": 1000, "maximum": 2100}


def text_of(pattern: str) -> dict[str, Any]:
    return {"type": "string", "pattern": pattern}


def record(properties: dict[str, Any], *required: str) -> dict[str, Any]:
    return {"type": "object", "properties": properties, "required": list(required), "additionalProperties": False}


FORMS = {kind: text_of(f"^{kind}[1-9][0-9]*$") for kind in KINDS.values()} | {
    "text": text_of(r"\S"), "title": text_of(r"\S") | {"maxLength": 500}, "long": text_of(r"\S") | {"maxLength": 20000}, "count": COUNT, "flag": {"type": "boolean"}, "real": {"type": "number", "minimum": 0},
    "share": {"type": "number", "minimum": 0, "maximum": 1}, "type": {"enum": TYPES}, "status": {"enum": STATUSES}, "sdg": {"type": "integer", "minimum": 1, "maximum": 17},
    "date": text_of(r"^\d{4}-\d\d-\d\d$"), "doi": text_of(r"^10\.\d{4,9}/[^\sA-Z]+$"), "number": text_of(r"^\d+$"), "code": text_of("^[a-z]{2}$"), "country": text_of("^[A-Z]{2}$"),
    "orcid": text_of(r"^\d{4}-\d{4}-\d{4}-\d{3}[\dX]$"), "issn": text_of(r"^\d{4}-\d{3}[\dX]$"), "named": record({"id": COUNT, "name": text_of(r"\S")}, "id", "name"),
}  # fmt: skip
FORMS |= {
    "byline": {"type": "array", "items": record({"author": FORMS["A"], "name": FORMS["text"], "institutions": {"type": "array", "items": FORMS["I"]}, "is_corresponding": FORMS["flag"]}), "maxItems": 100},
    "awards": {"type": "array", "items": record({"funder": FORMS["F"], "award_id": FORMS["text"]}, "funder")},
    "affiliations": {"type": "array", "items": record({"institution": FORMS["I"], "years": {"type": "array", "items": YEAR, "minItems": 1}}, "institution", "years")},
    "counted": {"type": "array", "items": record({"topic": FORMS["T"], "count": COUNT}, "topic", "count")},
    "years": {"type": "array", "items": record({"year": YEAR, "works": COUNT, "citations": COUNT}, "year", "citations")},
}


def shape(fields: str) -> dict[str, Any]:
    split = [re.fullmatch(r"(\w+):(\w+)(\*?)(!?)", field).groups() for field in fields.split()]
    return record({name: {"type": "array", "items": FORMS[form]} if many else FORMS[form] for name, form, many, _ in split}, *(name for name, _, _, must in split if must))


DATA = record({kind: {"type": "array", "items": shape(fields)} for kind, fields in FIELDS.items()}, "works")

# What raw_filter and the tools' own arguments can ask of each kind: a capital is an id, "number" one that > and < compare, "id" a vocabulary's.
# What a filter may ask for, by its field or by the kind of thing and its field.
VALUES = {
    "works type": TYPES, "institutions type": PLACES, "sources type": SOURCES, "open_access.oa_status": STATUSES, "authorships.institutions.type": PLACES, "authorships.author.type": ["human", "organization", "software-agent"],
    "primary_location.source.type": SOURCES,
}  # fmt: skip
FILTERS = {
    "works": {
        **dict.fromkeys(("openalex", "ids.openalex", "cites", "cited_by", "related_to", "referenced_works"), "W"), "authorships.author.id": "A", "authorships.institutions.id": "I",
        "authorships.institutions.lineage": "I", "primary_location.source.id": "S", "primary_location.source.host_organization_lineage": "P", "primary_topic.id": "T", "topics.id": "T", "funders.id": "F",
        **dict.fromkeys(("primary_topic.subfield.id", "primary_topic.field.id", "primary_topic.domain.id", "topics.subfield.id", "topics.field.id", "topics.domain.id", "keywords.id", "sustainable_development_goals.id"), "id"),
        **dict.fromkeys(("publication_year", "cited_by_count", "fwci", "countries_distinct_count", "authors_count", "referenced_works_count"), "number"),
        **dict.fromkeys(("is_oa", "is_traditional", "is_retracted", "is_pulled", "has_abstract", "has_doi", "has_fulltext", "primary_location.source.is_core", "primary_location.source.is_oa",
                         "primary_location.source.is_in_doaj", "citation_normalized_percentile.is_in_top_10_percent", "citation_normalized_percentile.is_in_top_1_percent"), "flag"),
        **dict.fromkeys(("type", "open_access.oa_status", "authorships.institutions.country_code", "authorships.countries", "authorships.institutions.type", "authorships.author.type", "language", "doi",
                         "primary_location.source.type", "primary_location.source.country_code", "publication_date"), "text"),
        "from_publication_date": "from", "to_publication_date": "to",
    },
    "authors": {"last_known_institutions.id": "I", "last_known_institutions.lineage": "I", "last_known_institutions.country_code": "text", "topics.id": "T", "has_orcid": "flag"},
    "institutions": {"lineage": "I", "country_code": "text", "type": "text"},
    "sources": {"host_organization_lineage": "P", "country_code": "text", "type": "text", "is_oa": "flag", "is_in_doaj": "flag", "is_core": "flag", "apc_usd": "number"},
    "topics": {"subfield.id": "id", "field.id": "id", "domain.id": "id"},
    "funders": {"country_code": "text"},
    "publishers": {"lineage": "P", "country_codes": "text"},
}  # fmt: skip
for others in list(FILTERS)[1:]:
    FILTERS[others] |= {"works_count": "number", "cited_by_count": "number"} | ({"summary_stats.h_index": "number"} if others != "topics" else {})

GROUPS = {
    "author": "authorships.author.id", "institution": "authorships.institutions.lineage", "institution_type": "authorships.institutions.type", "country": "authorships.countries", "source": "primary_location.source.id",
    "publisher": "primary_location.source.host_organization_lineage", "funder": "funders.id", "year": "publication_year", "type": "type", "is_traditional": "is_traditional", "topic": "primary_topic.id",
    "subfield": "primary_topic.subfield.id", "field": "primary_topic.field.id", "domain": "primary_topic.domain.id", "keyword": "keywords.id", "oa_status": "open_access.oa_status", "is_oa": "is_oa",
    "top_10_percent": "citation_normalized_percentile.is_in_top_10_percent", "top_1_percent": "citation_normalized_percentile.is_in_top_1_percent", "language": "language", "sdg": "sustainable_development_goals.id",
}  # fmt: skip

RETRACTED = "This work has been RETRACTED. Do not present it as valid evidence; if you mention it, say it was retracted."
PULLED = "This work was WITHDRAWN or REMOVED by its publisher, host or authors (is_pulled). Do not present it as valid evidence; if you mention it, say it was withdrawn."
STOP = set("a an and are as at be but by for if in into is it no not of on or such that the their then there these they this to was will with".split())
ARXIV = re.compile(r"(?:arxiv:\s*|(?:https?://)?(?:www\.|export\.)?arxiv\.org/(?:abs|pdf)/)?(\d{4}\.\d{4,5}|[a-z-]+(?:\.[a-z]{2})?/\d{7})(?:v\d+)?(?:\.pdf)?/?", re.IGNORECASE | re.ASCII)
TITLE_ONLY = {"review": 0.0, "paratext": 0.6, "book-review": 0.3, "peer-review": 0.3, "erratum": 0.3}
FORM = {
    "authors": "an OpenAlex author ID (A5067184382) or an ORCID", "institutions": "an OpenAlex institution ID (I27837315) or a ROR", "sources": "an OpenAlex source ID (S137773608) or an ISSN",
    "topics": "an OpenAlex topic ID (T10102)", "funders": "an OpenAlex funder ID (F…)", "publishers": "an OpenAlex publisher ID (P…)",
}  # fmt: skip


def failure(message: str) -> ToolError:
    return ToolError(json.dumps({"error": message}, ensure_ascii=False))


def rejected(message: str) -> ToolError:
    return failure(f"OpenAlex rejected the query: {message}")


def compact(**fields: Any) -> dict[str, Any]:
    return {key: value for key, value in fields.items() if value is not None and value != "" and value != []}


def short(identifier: str) -> str:
    """W123 for https://openalex.org/W123 and w123."""
    bare = re.sub(r"^(openalex:|https?://openalex\.org/((works|authors|institutions|sources|topics|funders|publishers)/)?)", "", identifier.strip(), flags=re.IGNORECASE)
    return bare.upper() if re.fullmatch(r"[wasitpf]\d+", bare, re.IGNORECASE | re.ASCII) else bare


def ids(given: list[str] | None) -> list[str]:
    return [short(one) for text in given or [] for one in re.split(r"[,\s]+", text) if one]


def slug(keyword: str) -> str:
    return "-".join(keyword.lower().split())


def clipped(text: str | None, most: int) -> str | None:
    if not text or len(text) <= most:
        return text
    space = text.rfind(" ", 0, most)
    return text[: space if space > most * 0.6 else most] + "…"


def answer(payload: dict[str, Any]) -> str:
    return json.dumps(payload, ensure_ascii=False, separators=(",", ":"))


def parsed(query: str, exact: bool) -> Any:
    """The query as a tree: ("or", [("and", parts), ...]), ("not", part) or ("term", what apps.has takes)."""
    tokens = re.findall(r'"[^"]*"(?:~\d*)?|[()]|[^\s()"]+|"', re.sub("[\u201c\u201d]", '"', query))
    kept: list[Any] = []
    for token in tokens:
        if token == '"':
            raise rejected('the query has a double quote (") without its pair.')
        if token in ("(", ")", "AND", "OR", "NOT"):
            kept.append(token)
        elif re.search(r"~\d*$|[*?](?=\w)|\*", token):
            raise rejected(f"{clipped(token, 80)}: ~ (words near each other, other spellings) and the wildcards * and ? are not offered here; use OR.")
        else:
            kept += [("term", f'"{" ".join(words(term))}"' if exact else term) for term in terms(token)]
    said = [token for token in kept if isinstance(token, tuple)]
    if not said:
        raise rejected("the query has no word to look for.")
    if not all(is_common(term) for _, term in said):  # Of common words alone, all count.
        kept = [token for token in kept if not isinstance(token, tuple) or not is_common(token[1])]
    at = 0

    def group(deep: int) -> Any:
        """What stands up to the end or a closing bracket: parts side by side, OR between them."""
        nonlocal at
        options: list[tuple[str, list[Any]]] = [("and", [])]
        while at < len(kept) and kept[at] != ")":
            token = kept[at]
            at += 1
            if token in ("AND", "OR"):
                if not options[-1][1] or at == len(kept) or kept[at] in ("AND", "OR", ")"):
                    raise rejected(f"{token} stands without a word on both sides.")
                options += [("and", [])] if token == "OR" else []
            else:
                options[-1][1].append(part(token, deep))
        if not options[-1][1]:
            raise rejected("a bracket has no word in it.")
        return ("or", options) if len(options) > 1 else options[0]

    def part(token: Any, deep: int) -> Any:
        nonlocal at
        if deep > 20:
            raise rejected("the query is nested more than 20 deep.")
        if token == "NOT":
            if at == len(kept) or kept[at] in ("AND", "OR", ")"):
                raise rejected("NOT stands without a word after it.")
            at += 1
            return ("not", part(kept[at - 1], deep + 1))
        if token == "(":
            inside = group(deep + 1)
            if at == len(kept):
                raise rejected("the query has a ( without its ).")
            at += 1
            return inside
        return token

    tree = group(0)
    if at < len(kept):
        raise rejected("the query has a ) without its (.")
    return tree


def is_common(term: str) -> bool:
    return term.strip('"').casefold() in STOP


def leaves(tree: Any) -> list[str]:
    """The terms looked for, without those after NOT."""
    return [tree[1]] if tree[0] == "term" else [] if tree[0] == "not" else [term for part in tree[1] for term in leaves(part)]


def content(text: str) -> list[str]:
    """The words of a title that tell it from others."""
    return [word for word in words(text) if word not in STOP]


def share(some: list[str], of: list[str]) -> float:
    others = {form for word in some for form in forms(word)}
    return sum(bool(forms(word) & others) for word in of) / len(of) if of else 0.0


class Scholar(App):
    def check_state(self) -> None:
        if wrong := problem(DATA, self.state, "the data", {}):
            raise ValueError(wrong)
        self.rows = {kind: {} for kind in KINDS}
        for kind, rows in self.rows.items():
            for item in self.state.get(kind, []):
                if item["id"] in rows:
                    raise ValueError(f"{kind}: {item['id']} is there twice")
                rows[item["id"]] = item
        self.names = {id: item["name"] for kind in list(KINDS)[1:] for id, item in self.rows[kind].items()}
        for kind, rows in self.rows.items():
            for item in rows.values():
                self.check_links(kind, item)
        for topic in self.rows["topics"].values():
            for level in ("subfield", "field", "domain"):
                if self.names.setdefault(f"{level}s/{topic[level]['id']}", topic[level]["name"]) != topic[level]["name"]:
                    raise ValueError(f"{level} {topic[level]['id']} has two names")
        self.citing = {id: [] for id in self.rows["works"]}
        for work in self.rows["works"].values():
            for cited in work.get("referenced_works", []):
                self.citing[cited].append(work["id"])
        self.counts = {id: work.get("cited_by_count", len(self.citing[id])) for id, work in self.rows["works"].items()}
        self.facts = {id: self.work_facts(work) for id, work in self.rows["works"].items()}
        self.stats = {}
        for kind, field in list(zip(list(KINDS)[1:], ("authorships.author.id", "authorships.institutions.lineage", "primary_location.source.id", "primary_topic.id", "funders.id", "primary_location.source.host_organization_lineage"), strict=True)):
            own = {id: [] for id in self.rows[kind]}
            for id, facts in self.facts.items():
                for one in facts[field]:
                    own[one].append(id)
            for id, works in own.items():
                self.stats[id] = self.numbers(kind, self.rows[kind][id], works)
        for id, work in self.rows["works"].items():
            years = Counter(self.facts[citing]["publication_year"][0] for citing in self.citing[id])
            self.check_counts(id, work, {"cited_by_count": len(self.citing[id]), "referenced_works_count": len(work.get("referenced_works", []))}, {}, years)
        self.entity_facts = {kind: {id: self.facts_of(kind, item) for id, item in self.rows[kind].items()} for kind in list(KINDS)[1:]}

    def check_links(self, kind: str, item: dict[str, Any]) -> None:
        def wrong(what: str) -> ValueError:
            return ValueError(f"{item['id']}: {what}")

        linked = [one for field in ("source", "publisher", "parent") if (one := item.get(field))]
        linked += [one for field in ("funders", "referenced_works", "related_works", "parents") for one in item.get(field, [])]
        linked += [one for field in ("authors", "awards", "affiliations", "topics") for part in item.get(field, []) for one in ([part] if isinstance(part, str) else [*part.get("institutions", []), *(part[key] for key in ("author", "funder", "institution", "topic") if key in part)])]
        for one in linked:
            if one not in self.rows[next(kind for kind, letter in KINDS.items() if letter == one[0])]:
                raise wrong(f"the data has no {one}, which it names")
        if item["id"] in linked:
            raise wrong("names itself")
        for field, value in item.items():
            if isinstance(value, list) and value and isinstance(value[0], str | int) and len(set(value)) < len(value):
                raise wrong(f"{field} has the same twice")
        for field, key in (("affiliations", "institution"), ("topics", "topic"), ("counts_by_year", "year"), ("authors", "author")):
            keys = [part[key] for part in item.get(field, []) if isinstance(part, dict) and key in part]
            if len(set(keys)) < len(keys):
                raise wrong(f"{field} has the same {key} twice")
        if any(row["year"] > self.today.year or ("works" in row) == (kind == "works") for row in item.get("counts_by_year", [])):
            raise wrong("a year in counts_by_year has citations, and works unless it is a work's, and is not in the future")
        if kind in ("institutions", "publishers"):
            self.lineage(item["id"])
        if any(year > self.today.year for one in item.get("affiliations", []) for year in one["years"]):
            raise wrong("an affiliation is in the future")
        if kind != "works":
            return
        try:
            day = date.fromisoformat(item["publication_date"])
        except ValueError as error:
            raise wrong(f"publication_date: {error}") from error
        if day > self.today:
            raise wrong(f"it is published on {day}, after the run's date")
        if any("author" not in one and "name" not in one for one in item.get("authors", [])):
            raise wrong("an author has neither an id nor a name")
        if item["oa_status"] == "closed" and "oa_url" in item:
            raise wrong("it is closed, yet has an oa_url")
        if not {award["funder"] for award in item.get("awards", [])} <= set(item.get("funders", [])):
            raise wrong("an award's funder is not among its funders")
        for field in ("doi", "pmid", "pmcid", "arxiv"):
            if field in item and [work.get(field) for work in self.rows["works"].values()].count(item[field]) > 1:
                raise wrong(f"another work has the same {field}")

    def check_counts(self, id: str, item: dict[str, Any], least: dict[str, int], works: Counter[int], citations: Counter[int]) -> None:
        for field, number in least.items():
            if item.get(field, number) < number:
                raise ValueError(f"{id}: {field} is {item[field]}, but the data itself has {number}")
        for field, held in (("works", works), ("citations", citations)):
            given = {row["year"]: row.get(field, 0) for row in item.get("counts_by_year", [])}
            if any(year in given and given[year] < number for year, number in held.items()):
                raise ValueError(f"{id}: counts_by_year has fewer {field} in a year than the data itself")
            if sum(given.values()) > (total := item.get("works_count" if field == "works" else "cited_by_count", sum(given.values()))):
                raise ValueError(f"{id}: counts_by_year has more {field} than the {total} there are")

    def lineage(self, id: str) -> list[str]:
        """The institution or publisher and all above it."""
        found = [id]
        for one in found:
            item = self.rows["publishers" if one[0] == "P" else "institutions"][one]
            above = item.get("parents", []) + ([item["parent"]] if "parent" in item else [])
            if id in above:
                raise ValueError(f"{id}: is above itself")
            found += [one for one in above if one not in found]
        return found

    def work_facts(self, work: dict[str, Any]) -> dict[str, list[Any]]:
        """What each of FILTERS sees of the work."""
        byline = work.get("authors", [])
        institutions = [self.rows["institutions"][id] for id in dict.fromkeys(id for one in byline for id in one.get("institutions", []))]
        lineage = list(dict.fromkeys(above for one in institutions for above in self.lineage(one["id"])))
        source = self.rows["sources"].get(work.get("source"), {})
        topics = [self.rows["topics"][id] for id in work.get("topics", [])]
        countries = sorted({one["country"] for one in institutions})
        share = work.get("citation_percentile")
        return {
            "openalex": [work["id"]], "ids.openalex": [work["id"]], "cites": work.get("referenced_works", []), "referenced_works": work.get("referenced_works", []), "cited_by": self.citing[work["id"]],
            "related_to": [other["id"] for other in self.rows["works"].values() if work["id"] in other.get("related_works", [])], "authorships.author.id": [one["author"] for one in byline if "author" in one],
            "authorships.institutions.id": [one["id"] for one in institutions], "authorships.institutions.lineage": lineage, "primary_location.source.id": [source["id"]] if source else [],
            "primary_location.source.host_organization_lineage": self.lineage(source["publisher"]) if "publisher" in source else [], "primary_topic.id": work.get("topics", [])[:1], "topics.id": work.get("topics", []),
            "funders.id": work.get("funders", []), "keywords.id": [slug(keyword) for keyword in work.get("keywords", [])], "sustainable_development_goals.id": [str(goal) for goal in work.get("sdgs", [])],
            **{f"{which}.{level}.id": list(dict.fromkeys(f"{level}s/{topic[level]['id']}" for topic in some)) for which, some in (("primary_topic", topics[:1]), ("topics", topics)) for level in ("subfield", "field", "domain")},
            "publication_year": [int(work["publication_date"][:4])], "cited_by_count": [self.counts[work["id"]]], "fwci": [work["fwci"]] if "fwci" in work else [], "countries_distinct_count": [len(countries)],
            "authors_count": [len(byline)], "referenced_works_count": [work.get("referenced_works_count", len(work.get("referenced_works", [])))],
            "is_oa": [work["oa_status"] != "closed"], "is_traditional": [work["type"] in TRADITIONAL], "is_retracted": [work.get("is_retracted", False)], "is_pulled": [work.get("is_pulled", work.get("is_retracted", False))],
            "has_abstract": ["abstract" in work], "has_doi": ["doi" in work], "has_fulltext": ["fulltext" in work], **{f"primary_location.source.{flag}": [source.get(flag, False)] for flag in ("is_core", "is_oa", "is_in_doaj")},
            "citation_normalized_percentile.is_in_top_10_percent": [] if share is None else [share >= 0.9], "citation_normalized_percentile.is_in_top_1_percent": [] if share is None else [share >= 0.99],
            "type": [work["type"]], "open_access.oa_status": [work["oa_status"]], "authorships.institutions.country_code": countries, "authorships.countries": countries,
            "authorships.institutions.type": sorted({one["type"] for one in institutions}), "language": [work["language"]] if "language" in work else [], "doi": [work["doi"]] if "doi" in work else [],
            "authorships.author.type": sorted({kind for one in byline if "author" in one and (kind := self.rows["authors"][one["author"]].get("type"))}),
            "primary_location.source.type": [source["type"]] if source else [], "primary_location.source.country_code": [source["country"]] if "country" in source else [],
            **dict.fromkeys(("publication_date", "from_publication_date", "to_publication_date"), [work["publication_date"]]),
        }  # fmt: skip

    def numbers(self, kind: str, item: dict[str, Any], works: list[str]) -> dict[str, Any]:
        """The item's counts, those the data gives or, without them, those of its works here; its topics and an author's institutions."""
        cited = sorted((self.counts[id] for id in works), reverse=True)
        held = {"works_count": len(works), "cited_by_count": sum(cited), "h_index": sum(count > at for at, count in enumerate(cited)), "i10_index": sum(count >= 10 for count in cited)}
        years = Counter(self.facts[id]["publication_year"][0] for id in works)
        self.check_counts(item["id"], item, held, years, Counter())
        stats = {field: item.get(field, number) for field, number in held.items()}
        if stats["h_index"] ** 2 > stats["cited_by_count"] or stats["h_index"] > stats["works_count"]:
            raise ValueError(f"{item['id']}: an h_index of {stats['h_index']} needs as many works, each cited so often")
        topics = Counter(topic for id in works for topic in self.facts[id]["topics.id"])
        if kind != "topics":
            for one in item.get("topics", []):
                if not topics[one["topic"]] <= one["count"] <= stats["works_count"]:
                    raise ValueError(f"{item['id']}: {one['count']} works on {one['topic']}, where the data has {topics[one['topic']]} and it has {stats['works_count']} works")
                topics[one["topic"]] = one["count"]
        stats["topics"] = sorted(topics.items(), key=lambda pair: (-pair[1], pair[0]))
        if kind == "authors":
            seen = {one["institution"]: set(one["years"]) for one in item.get("affiliations", [])}
            for id in works:
                for own in (one for one in self.rows["works"][id]["authors"] if one.get("author") == item["id"]):
                    for institution in own.get("institutions", []):
                        seen.setdefault(institution, set()).update(self.facts[id]["publication_year"])
            stats["affiliations"] = sorted(seen.items(), key=lambda pair: (-max(pair[1]), pair[0]))
            stats["institutions"] = [id for id, when in stats["affiliations"] if max(when) == max(map(max, seen.values()))]
        return stats

    def facts_of(self, kind: str, item: dict[str, Any]) -> dict[str, list[Any]]:
        """What each of FILTERS sees of an item that is no work."""
        stats, country = self.stats[item["id"]], [item["country"]] if "country" in item else []
        facts = {"works_count": [stats["works_count"]], "cited_by_count": [stats["cited_by_count"]], "summary_stats.h_index": [stats["h_index"]], "country_code": country, "type": [item["type"]] if "type" in item else []}
        if kind == "authors":
            now = stats["institutions"]
            facts |= {"last_known_institutions.id": now, "last_known_institutions.lineage": [above for id in now for above in self.lineage(id)], "topics.id": [topic for topic, _ in stats["topics"]]}
            facts |= {"last_known_institutions.country_code": [self.rows["institutions"][id]["country"] for id in now], "has_orcid": ["orcid" in item]}
        elif kind in ("institutions", "publishers"):
            facts |= {"lineage": self.lineage(item["id"]), "country_codes": item.get("countries", [])}
        elif kind == "sources":
            facts |= {"host_organization_lineage": self.lineage(item["publisher"]) if "publisher" in item else [], "apc_usd": [item["apc_usd"]] if "apc_usd" in item else []}
            facts |= {flag: [item.get(flag, False)] for flag in ("is_oa", "is_in_doaj", "is_core")}
        elif kind == "topics":
            facts |= {f"{level}.id": [f"{level}s/{item[level]['id']}"] for level in ("subfield", "field", "domain")}
        return facts

    # Filters and search

    def test(self, kind: str, clause: str) -> Any:
        """One field:value of a filter as a function of an item's facts."""
        field, colon, value = (part.strip() for part in clause.partition(":"))
        field = {"oa_status": "open_access.oa_status", "open_access.is_oa": "is_oa", "author.id": "authorships.author.id", "institutions.id": "authorships.institutions.id"}.get(field, field) if kind == "works" else field
        form = FILTERS[kind].get(field)
        if not colon or not value:
            raise rejected(f'"{clipped(clause, 80)}" is not a filter: write field:value, a comma between two filters.')
        if form is None:
            instead = "; search for words with query and search_in" if "search" in field else ""
            raise rejected(f"{clipped(field, 80)} is not a valid field for {kind}{instead}. Valid fields are: {', '.join(FILTERS[kind])}.")
        turned, options = value[0] == "!", value.removeprefix("!").split("|")
        if turned and len(options) > 1:
            raise rejected(f"{field}: ! and | do not go together; write {field}:!a,{field}:!b.")
        if len(options) > 100:
            raise rejected(f"{field}: at most 100 values can be joined with |.")
        allowed = VALUES.get(field) or VALUES.get(f"{kind} {field}")
        for option in (option.strip().lower().replace("types/", "") for option in options):
            if option != "null" and allowed and option not in allowed:
                raise rejected(f"'{clipped(option, 80)}' is not a valid value for {field}. Valid values are: {', '.join(allowed)}.")
            if option != "null" and ("countr" in field and form == "text" and not re.fullmatch("[a-z]{2}", option) or field == "language" and not re.fullmatch("[a-z]{2}(-[a-z]{2})?", option)):
                raise rejected(f"'{clipped(option, 80)}' is not a {'language' if field == 'language' else 'country'} code: two letters, such as {'en' if field == 'language' else 'US'}.")
        checks = [self.value(field, form, option.strip()) for option in options]
        return lambda facts: any(check(facts[field]) for check in checks) != turned

    def value(self, field: str, form: str, text: str) -> Any:
        if text.lower() == "null" and form not in ("flag", "from", "to"):
            return lambda values: not values
        if form in KINDS.values():
            if not re.fullmatch(form + r"\d+", wanted := short(text), re.ASCII):
                raise rejected(f"'{clipped(text, 80)}' is not a valid OpenAlex ID for {field}, which takes ids like {form}123. Look up a name's id first.")
        elif form == "flag":
            if text.lower() not in ("true", "false"):
                raise rejected(f"{field} is true or false, not '{clipped(text, 80)}'.")
            wanted = text.lower() == "true"
        elif form == "number":
            if not (numbers := re.fullmatch(r"([<>])?(\d{1,12}(?:\.\d{1,9})?)?(?:(-)(\d{1,12}(?:\.\d{1,9})?)?)?", text, re.ASCII)) or numbers[1] and (numbers[3] or not numbers[2]) or not numbers[2] and not numbers[4]:
                raise rejected(f"{field} takes a number: 5, >5, <5, 5-9, 5- or -9, not '{clipped(text, 80)}'.")
            low, high = float(numbers[2] or 0), float(numbers[4] or ("inf" if numbers[3] else numbers[2]))
            return lambda values: any(value > low if numbers[1] == ">" else value < low if numbers[1] else low <= value <= high for value in values)
        elif form in ("from", "to") or field == "publication_date":
            side, text = (text[0], text[1:]) if field == "publication_date" and text[0] in "<>" else ("", text)
            try:
                wanted = date.fromisoformat(text).isoformat()
            except ValueError as error:
                raise rejected(f"{field} takes a day, 2026-01-31, not '{clipped(text, 80)}'.") from error
            if form in ("from", "to"):
                return lambda values: values[0] >= wanted if form == "from" else values[0] <= wanted
            if side:
                return lambda values: values[0] > wanted if side == ">" else values[0] < wanted
        elif form == "id":
            wanted = re.sub(r"^https?://openalex\.org/", "", text.lower())
            level = field.split(".")[-2] + "s"
            wanted = wanted.removeprefix("keywords/").removeprefix("sdgs/") if level not in ("subfields", "fields", "domains") else f"{level}/{wanted.removeprefix(level + '/')}"
        else:
            wanted = re.sub(r"^https?://(dx\.)?doi\.org/", "", text.lower()).replace("types/", "")
        return lambda values: any((value.lower() if form == "text" else value) == wanted for value in values)

    def tests(self, kind: str, filters: list[str]) -> Any:
        checks = [self.test(kind, clause) for text in filters for clause in text.split(",")]
        return lambda facts: all(check(facts) for check in checks)

    def filters(self, given: dict[str, Any]) -> list[str]:
        """The works tools' own arguments as OpenAlex filters, as the connector writes them."""
        first, last = given.get("from_year"), given.get("to_year")
        if first is not None and last is not None and first > last:
            raise failure(f"from_year ({first}) is after to_year ({last}).")
        years = f"{first}-{last}" if first is not None and last is not None and first != last else first if first == last else f">{first - 1}" if last is None else f"<{last + 1}"
        joined = [
            ("publication_year", None if years is None else str(years)), ("type", "|".join(given.get("types") or [])), ("is_oa", "true" if given.get("open_access_only") else None),
            ("is_traditional", None if given.get("is_traditional") is None else str(given["is_traditional"]).lower()), ("open_access.oa_status", "|".join(given.get("oa_status") or [])),
            ("cited_by_count", f">{given['min_citations'] - 1}" if given.get("min_citations") else None), ("authorships.author.id", "|".join(ids(given.get("author_ids")))),
            ("authorships.institutions.lineage", "|".join(ids(given.get("institution_ids")))), ("primary_location.source.id", "|".join(ids(given.get("source_ids")))),
            ("primary_topic.id", "|".join(ids(given.get("topic_ids")))), ("topics.id", "|".join(ids(given.get("any_topic_ids")))),
            ("keywords.id", "|".join(slug(re.sub(r"^(https?://openalex\.org/)?keywords/", "", one.strip())) for one in given.get("keyword_ids") or [] if one.strip())), ("funders.id", "|".join(ids(given.get("funder_ids")))),
            ("primary_location.source.host_organization_lineage", "|".join(ids(given.get("publisher_ids")))), ("authorships.institutions.country_code", "|".join(given.get("countries") or []).upper()),
            ("language", (given.get("language") or "").lower()), ("primary_location.source.is_core", "true" if given.get("core_sources_only") else None),
            ("authorships.author.type", "!software-agent" if given.get("exclude_ai_authors") else None),
        ]  # fmt: skip
        raw = (given.get("raw_filter") or "").strip()
        return [f"{field}:{value}" for field, value in joined if value] + ([raw] if raw else [])

    def texts(self, id: str, where: str) -> list[str]:
        work = self.rows["works"][id]
        return [work["title"]] + ([work.get("abstract", "")] if where != "title" else []) + ([work.get("fulltext", "")] if where == "fulltext" else [])

    def search(self, query: str, mode: str, where: str, among: list[str], closest: bool) -> tuple[dict[str, float], str | None]:
        """The works that the query finds, each with its relevance, and what to say when none has all its words and these are the ``closest``."""
        tree = parsed(query, mode == "exact")
        looked = list(dict.fromkeys(leaves(tree)))
        if mode == "semantic":
            tree = ("or", [("term", term) for term in looked]) if looked else tree
        # A run of the query's words that names a keyword stands for the works that have it.
        flat = [(word, term) for term in looked for word in words(term)]
        named: dict[str, set[str]] = {}
        if where in ("title_abstract_keywords", "fulltext") or mode == "semantic":
            for keyword in {keyword for work in self.rows["works"].values() for keyword in work.get("keywords", [])}:
                said = words(keyword)
                for at in range(len(flat) - len(said) + 1):
                    if said and all(forms(one) & forms(other) for one, (other, _) in zip(said, flat[at:], strict=False)):
                        for _, term in flat[at : at + len(said)]:
                            named.setdefault(term, set()).add(slug(keyword))

        def finds(id: str, term: str) -> bool:
            return has(term, *self.texts(id, where)) or not named.get(term, set()).isdisjoint(self.facts[id]["keywords.id"])

        def fits(id: str, tree: Any) -> bool:
            kind, inside = tree
            return finds(id, inside) if kind == "term" else not fits(id, inside) if kind == "not" else (all if kind == "and" else any)(fits(id, part) for part in inside)

        found, note = [id for id in among if fits(id, tree)], None
        if closest and not found and mode != "semantic" and tree[0] == "and" and all(part[0] == "term" for part in tree[1]):
            count = {id: sum(finds(id, term) for term in looked) for id in among if all(finds(id, term) for term in looked if mode != "exact" and term[0] == '"')}
            found = [id for id, number in count.items() if number * 2 >= len(looked) and number == max(count.values())]
            if found:
                missing = [term for term in looked if not any(finds(id, term) for id in found)]
                note = f"No work has all the words of the query. These have {count[found[0]]} of its {len(looked)} words" + (f"; none has {', '.join(missing)}." if missing else ".")
        weight = {term: math.log(1 + len(self.facts) / (1 + sum(finds(id, term) for id in self.facts))) for term in looked}
        scores = {}
        for id in found:
            text = sum(rare * (3 if has(term, self.rows["works"][id]["title"]) else 1) for term, rare in weight.items() if finds(id, term))
            text *= 2 if content(self.rows["works"][id]["title"]) == content(query) else 1
            scores[id] = round(text * (1 + 0.5 * self.counts[id] / (self.counts[id] + 100)), 3)
        return dict(sorted(scores.items(), key=lambda pair: (-pair[1], -self.counts[pair[0]], pair[0]))[: 50 if mode == "semantic" else None]), note

    def select(self, given: dict[str, Any], anchor: str | None = None, closest: bool = True) -> tuple[list[str], dict[str, float], dict[str, Any]]:
        """The works a tool's arguments ask for, the most relevant first, their relevance, and what the answer says of the search."""
        query, mode, where = " ".join((given.get("query") or "").split()), given.get("mode") or "keyword", given.get("search_in") or "title_abstract_keywords"
        if mode == "semantic":
            if not query:
                raise failure("Semantic search needs a query.")
            if given.get("sort") not in (None, "relevance"):
                raise failure(f"sort={given['sort']} is not supported with semantic search, which always lists the closest matches by meaning first. Use keyword mode to sort by {given['sort']}.")
            for field, why in (("min_citations", ", or drop the citation floor and sort afterwards"), ("countries", ", or filter by institution_ids instead"), ("exclude_ai_authors", " to leave out works with known AI authors")):
                if given.get(field):
                    raise failure(f"{field} is not supported with semantic search. Use keyword mode{why}.")
        filters = ([anchor] if anchor else []) + self.filters(given)
        fits, included = self.tests("works", filters), bool(given.get("include_pulled") or given.get("include_retracted"))
        own = any(re.match(r"\s*is_(retracted|pulled)\s*:", clause) for text in filters for clause in text.split(","))
        by_id = any(re.match(r"\s*(ids\.)?openalex\s*:\s*[^!\s]", clause) for text in filters for clause in text.split(","))
        among = [id for id, facts in self.facts.items() if fits(facts) and (included or own or by_id or not facts["is_pulled"][0])]
        scores, note = self.search(query, mode, where, among, closest) if query else ({}, None)
        field = {"title": "title.search", "title_and_abstract": "title_and_abstract.search", "title_abstract_keywords": "title_abstract_keywords.search"}.get(where)
        if query and mode != "semantic" and field:
            filters.insert(0, f"{field}{'.exact' if mode == 'exact' else ''}:{' '.join(query.replace(',', ' ').split())}")
        pulled = (
            "as filtered by the query's own retracted or pulled clause (naming one brings pulled works back, so only that clause filters them)" if own
            else "included; pulled rows carry is_pulled: true" if included or by_id
            else "excluded by default (retracted, withdrawn or removed works); set include_pulled=true to include them"
        )  # fmt: skip
        said = {"note": note, "query": query or None, "mode": mode if query else None, "search_in": where if query and mode != "semantic" else None, "filter": ",".join(filters) or None, "pulled_works": pulled}
        return list(scores) if query else among, scores, said

    def ordered(self, works: list[str], sort: str) -> list[str]:
        """Works by a field, the most first and those without it last; by relevance they are already."""
        if sort == "relevance":
            return works
        key = {"cited_by_count": lambda id: self.counts[id], "publication_date": lambda id: self.rows["works"][id]["publication_date"], "fwci": lambda id: self.rows["works"][id].get("fwci", -1)}[sort]
        return sorted(sorted(works, key=lambda id: (-self.counts[id], id)), key=key, reverse=True)

    # Records

    def brief(self, id: str, abstract: int = 0, authors: int = 5, score: float | None = None, full: bool = False) -> dict[str, Any]:
        work, facts = self.rows["works"][id], self.facts[id]
        source = self.rows["sources"].get(work.get("source"), {})
        flags = {"is_retracted": True} if facts["is_retracted"][0] else {}
        flags |= {"is_pulled": True} if facts["is_pulled"][0] else {}
        flags |= {"warning": RETRACTED if "is_retracted" in flags else PULLED} if full and flags else {}
        base = flags | compact(
            id=id, doi=work.get("doi"), title=work["title"], year=facts["publication_year"][0], type=work["type"], is_traditional=facts["is_traditional"][0], venue=source.get("name") or work.get("source_name"),
            venue_id=source.get("id"), cited_by_count=self.counts[id], fwci=round(work["fwci"], 2) if "fwci" in work else None, is_oa=facts["is_oa"][0], oa_url=work.get("oa_url"), relevance_score=score,
            openalex_url=f"https://openalex.org/{id}",
        )  # fmt: skip
        byline = work.get("authors", [])
        if full:
            return base | self.whole(work, byline)
        lines = []
        for one in byline[:authors]:
            place = one.get("institutions")
            lines.append(self.person(one) + (f" ({self.names[place[0]]})" if place else ""))
        more = [f"+{len(byline) - authors} more"] if len(byline) > authors else []
        return base | compact(authors=lines + more, primary_topic=self.names[work["topics"][0]] if work.get("topics") else None, abstract=clipped(work.get("abstract"), abstract) if abstract else None)

    def person(self, one: dict[str, Any]) -> str:
        return self.names[one["author"]] if "author" in one else one["name"]

    def whole(self, work: dict[str, Any], byline: list[dict[str, Any]]) -> dict[str, Any]:
        topics = [self.rows["topics"][id] for id in work.get("topics", [])]
        people = []
        for at, one in enumerate(byline):
            profile = self.rows["authors"].get(one.get("author"), {})
            position = "first" if at == 0 else "last" if at == len(byline) - 1 else "middle"
            people.append(compact(name=self.person(one), id=profile.get("id"), type=profile.get("type"), orcid=profile.get("orcid"), position=position,
                                  is_corresponding=one.get("is_corresponding") or None, institutions=[self.names[id] for id in one.get("institutions", [])]))  # fmt: skip
        first = topics[0] if topics else None
        pages = [work[field] for field in ("first_page", "last_page") if field in work]
        return compact(
            publication_date=work["publication_date"], language=work.get("language"), authors=people, abstract=work.get("abstract"),
            primary_topic=first and {"id": first["id"], "name": first["name"], **{level: first[level]["name"] for level in ("subfield", "field", "domain")}},
            topics=[topic["name"] for topic in topics[:5]], keywords=work.get("keywords", [])[:10], oa_status=work["oa_status"], license=work.get("license"), landing_page_url=work.get("landing_page_url"),
            pdf_url=work.get("pdf_url"), volume=work.get("volume"), issue=work.get("issue"), pages="-".join(pages) if "first_page" in work else None,
            referenced_works_count=self.facts[work["id"]]["referenced_works_count"][0], citation_percentile=work.get("citation_percentile"), funders=[self.names[id] for id in work.get("funders", [])],
            awards=[compact(funder=self.names[award["funder"]], award_id=award.get("award_id")) for award in work.get("awards", [])[:10]], sustainable_development_goals=[SDGS[goal - 1] for goal in work.get("sdgs", [])[:3]],
            citations_by_year=[{"year": row["year"], "citations": row["citations"]} for row in work.get("counts_by_year", [])], related_works=work.get("related_works", [])[:5], pmid=work.get("pmid"), pmcid=work.get("pmcid"),
            arxiv=work.get("arxiv"), has_fulltext="fulltext" in work or None,
        )  # fmt: skip

    def profile(self, kind: str, id: str, full: bool = False, wanted: list[str] | None = None, on_topic: int | None = None, score: float | None = None) -> dict[str, Any]:
        item, stats = self.rows[kind][id], self.stats[id]
        base = compact(id=id, name=item["name"], works_count=stats["works_count"], cited_by_count=stats["cited_by_count"], relevance_score=score, openalex_url=f"https://openalex.org/{id}")
        whole = {field: item.get(field) for field in ("homepage", "counts_by_year")} | {"alternate_names": item.get("alternate_names", [])[:5]} if full else {}
        topics = [f"{self.names[topic]} ({count})" for topic, count in stats["topics"][: 10 if full else 3]]
        if kind == "authors":
            past = [compact(institution=self.names[one], id=one, country=self.rows["institutions"][one]["country"], years=f"{min(years)}-{max(years)}") for one, years in stats["affiliations"]]
            more = {"orcid": item.get("orcid"), "h_index": stats["h_index"], "i10_index": stats["i10_index"] if full else None, "current_institutions": [self.names[one] for one in stats["institutions"]]}
            more |= {"affiliation_history": past if full else None, "works_in_topic": sum(count for topic, count in stats["topics"] if topic in wanted) if wanted else None, "topics": topics}
        elif kind == "institutions":
            more = {"works_in_topic": on_topic, "ror": item.get("ror"), "country": item["country"], "type": item["type"]}
            more |= {"city": item.get("city"), "h_index": stats["h_index"], "acronyms": item.get("acronyms"), "parent_institutions": [self.names[one] for one in item.get("parents", [])], "topics": topics} if full else {}
        elif kind == "sources":
            more = {"works_in_topic": on_topic, "type": item["type"], "issn_l": item.get("issn_l"), "publisher": self.names.get(item.get("publisher")), "is_oa": item["is_oa"], "is_in_doaj": item.get("is_in_doaj") or None}
            more |= {"is_core": item.get("is_core"), "h_index": stats["h_index"], "two_year_mean_citedness": item.get("two_year_mean_citedness"), "apc_usd": item.get("apc_usd"), "country": item.get("country")}
            more |= {"topics": topics} if full else {}
        elif kind == "topics":
            more = {"description": clipped(item.get("description"), 600 if full else 200), **{level: item[level]["name"] for level in ("subfield", "field", "domain")}}
            if full:
                beside = [{"id": other["id"], "name": other["name"]} for other in self.rows["topics"].values() if other is not item and other["subfield"] == item["subfield"]]
                more |= {"keywords": item.get("keywords", [])[:15], "siblings": beside[:8]}
        elif kind == "funders":
            more = {"country": item.get("country"), "description": clipped(item.get("description"), 200), "awards_count": item.get("awards_count")}
        else:
            more = {"parent_publisher": self.names.get(item.get("parent")), "countries": item.get("countries"), "hierarchy_level": len(self.lineage(id)) - 1 if full else None}
        return base | compact(**(more | whole))

    def work(self, given: str) -> str | None:
        """The id of the work that an id of any form names, or None when OpenAlex does not have it."""
        text = short(given)
        if re.fullmatch(r"W\d+", text, re.ASCII):
            return text if text in self.facts else None
        arxiv, doi = ARXIV.fullmatch(text), re.search(r"10\.\d{4,9}/\S+", text, re.ASCII)
        if doi:
            field, value = "doi", doi[0].lower()
        elif arxiv:
            field, value = "arxiv", re.sub(r"\.[a-z]{2}/", "/", arxiv[1].lower())
        elif number := re.fullmatch(r"(?:(pmid:\s*)?|(pmc(?:id)?:\s*(?:pmc)?|pmc))(\d+)", text, re.IGNORECASE | re.ASCII):
            field, value = "pmcid" if number[2] else "pmid", number[3]
        else:
            raise failure(f'"{clipped(given, 80)}" is not a work ID OpenAlex can look up: use an OpenAlex work ID (W2741809807), a DOI, an arXiv id, a PMID or a PMCID.')
        if value.startswith("10.48550/arxiv."):
            field, value = "arxiv", value.removeprefix("10.48550/arxiv.")
        return next((id for id, work in self.rows["works"].items() if re.sub(r"\.[a-z]{2}/", "/", work.get(field, "").lower()) == value or field == "arxiv" and work.get("doi") == f"10.48550/arxiv.{value}"), None)

    # Tools

    def page(self, found: list[str], limit: int, page: int) -> tuple[list[str], dict[str, Any]]:
        shown = found[(page - 1) * limit : page * limit]
        return shown, compact(total_results=len(found), page=page, returned=len(shown), next_page=page + 1 if page * limit < len(found) else None)

    def search_works(self, preview: bool = False, preview_limit: int = 10, sort: str | None = None, limit: int = 15, page: int = 1, include_abstracts: bool = True, **given: Any) -> str:
        found, scores, said = self.select(given | {"sort": sort})
        sort = sort or ("relevance" if said["query"] else "cited_by_count")
        order = "cited_by_count" if sort == "relevance" and not said["query"] else sort
        shown, paging = self.page(self.ordered(found, order), preview_limit if preview else limit, page)
        results = [self.brief(id, 500 if include_abstracts and not preview else 0, 1 if preview else 5, scores.get(id)) for id in shown]
        basis = f"top {len(shown)} by {sort}" if preview else None
        return answer(compact(preview=preview or None, sample_basis=basis, **paging, **said, sort=f"{'relevance_score' if order == 'relevance' else order}:desc", results=results))

    def get_work(self, id: str) -> str:
        if not (found := self.work(id)):
            raise failure("Not found in OpenAlex. Check the ID or DOI.")
        return answer(self.brief(found, full=True))

    def list_citations(self, work_id: str, direction: str = "citing", sort: str = "cited_by_count", limit: int = 15, page: int = 1, include_abstracts: bool = False, **given: Any) -> str:
        if not (anchor := self.work(work_id)):
            raise failure("Not found in OpenAlex. Check the ID or DOI.")
        found, _, said = self.select(given, f"{ {'citing': 'cites', 'references': 'cited_by', 'related': 'related_to'}[direction]}:{anchor}")
        shown, paging = self.page(self.ordered(found, sort), limit, page)
        return answer(compact(work_id=anchor, direction=direction, note=said["note"], pulled_works=said["pulled_works"], **paging, results=[self.brief(id, 400 if include_abstracts else 0) for id in shown]))

    def groups(self, works: list[str], field: str, most: int) -> list[dict[str, Any]]:
        """How many of the works have each value of the field, the most first."""
        count = Counter(value for id in works for value in self.facts[id][field])
        names = {slug(keyword): keyword for work in self.rows["works"].values() for keyword in work.get("keywords", [])} if field == "keywords.id" else self.names
        rows = []
        for value, number in sorted(count.items(), key=lambda pair: (-pair[1], str(pair[0])))[:most]:
            key = str(value).lower() if isinstance(value, bool) else str(value)
            rows.append({"id": key, "name": SDGS[int(key) - 1] if field == "sustainable_development_goals.id" else names.get(key, key), "count": number})
        return rows

    def group_works(self, group_by: str, limit: int = 25, **given: Any) -> str:
        found, _, said = self.select(given, closest=False)
        groups = self.groups(found, GROUPS[group_by], limit)
        if group_by == "year":
            groups.sort(key=lambda group: int(group["id"]))
        basis = f"the {len(found)} most semantically relevant works (OpenAlex cannot aggregate semantic search over the full corpus)" if said["mode"] == "semantic" else None
        shown = {key: said[key] for key in ("query", "filter", "pulled_works")}
        return answer(compact(group_by=group_by, **shown, mode="semantic" if basis else None, basis=basis, total_works=len(found), groups_returned=len(groups), groups=groups))

    def search_entities(self, entity_type: str, query: str = "", sort: str | None = None, limit: int = 10, page: int = 1, raw_filter: str = "", **given: Any) -> str:
        kind, query, raw_filter = entity_type, " ".join(query.split()), raw_filter.strip()
        topics, country = ids(given.get("topic_ids")), (given.get("country") or "").upper()
        # argument: the kinds it applies to and its filter there.
        applies = {
            "institution_ids": {"authors": "last_known_institutions.lineage", "institutions": "lineage"}, "topic_ids": {"authors": "topics.id", "institutions": "", "sources": ""},
            "country": {"authors": "last_known_institutions.country_code", "publishers": "country_codes", **dict.fromkeys(("institutions", "sources", "funders"), "country_code")},
            "type": dict.fromkeys(("institutions", "sources"), "type"), "has_orcid": {"authors": "has_orcid"}, "is_oa": {"sources": "is_oa"}, "is_in_doaj": {"sources": "is_in_doaj"}, "max_apc_usd": {"sources": "apc_usd"},
            "min_works_count": dict.fromkeys(FILTERS, "works_count"), "min_h_index": dict.fromkeys(set(FILTERS) - {"topics"}, "summary_stats.h_index"),
        }  # fmt: skip
        filters = []
        for argument, where in applies.items():
            value = given.get(argument)
            if value in (None, "", []) or argument.startswith("min") and not value:
                continue
            if kind not in where:
                raise failure(f"{argument} applies to {' and '.join(where) if len(where) < 4 else 'other kinds'}, not {kind}.")
            text = "|".join(ids(value)) if isinstance(value, list) else country if argument == "country" else str(value).strip().lower() if argument == "type" else str(value).lower()
            text = f">{value - 1}" if argument.startswith("min") else f"<{value + 1}" if argument == "max_apc_usd" else text
            filters += [f"{where[kind]}:{text}"] if where[kind] and text else []
        filters += [raw_filter] if raw_filter else []
        ranked = bool(topics) and kind != "authors"
        if not query and not filters and not ranked:
            raise failure("Provide a query or at least one filter.")
        fits = self.tests(kind, filters)
        found = {id: 0.0 for id, facts in self.entity_facts[kind].items() if fits(facts)}
        if query:
            found = {id: score for id in found if (score := self.named(kind, id, query))}
        on_topic: Counter[str] = Counter()
        said = None
        if ranked:
            field = GROUPS["institution" if kind == "institutions" else "source"]
            works = f"topics.id:{'|'.join(topics)}"
            covers = self.tests("works", [works])
            on_topic.update(one for facts in self.facts.values() if covers(facts) and not facts["is_pulled"][0] for one in facts[field])
            found = {id: score for id, score in found.items() if on_topic[id]}
        sort = sort if sort and (query or sort != "relevance") else "relevance" if query else "works_count"
        if ranked:
            order = "works on the topic (works_in_topic), most first" if sort == "works_count" else "name match" if sort == "relevance" else f"{sort}, among the {kind} found with works on the topic"
            said = {"order": order, "works_filter": works, "group_by": field}
        keys = {id: score if sort == "relevance" else on_topic[id] if ranked and sort == "works_count" else self.stats[id][sort] for id, score in found.items()}
        shown, paging = self.page(sorted(found, key=lambda id: (-keys[id], -self.stats[id]["cited_by_count"], id)), limit, page)
        results = [self.profile(kind, id, False, topics, on_topic[id] if ranked else None, found[id] or None) for id in shown]
        return answer(compact(entity_type=kind, query=query, filter=",".join(filters), ranked_by=said, **paging, results=results))

    def named(self, kind: str, id: str, query: str) -> float:
        """How well the item's names have the query's words, 0 when one is missing."""
        item = self.rows[kind][id]
        names = [item["name"], *item.get("alternate_names", []), *item.get("acronyms", [])] + ([item.get("description", ""), *item.get("keywords", [])] if kind == "topics" else [])
        asked = [term for term in terms(query) if not is_common(term)] or terms(query)
        if not asked:
            raise rejected("the query has no word to look for.")

        def finds(term: str, name: str) -> bool:
            letter = words(term)[0]
            return has(term, name) or kind == "authors" and len(letter) == 1 and any(word[0] == letter for word in words(name))

        best = max((min(1.0, len(asked) / len(content(name) or [name])) for name in names if all(finds(term, name) for term in asked)), default=0.0)
        return round(best * (1 + math.sqrt(self.stats[id]["cited_by_count"])), 1)

    def get_entity(self, entity_type: str, id: str) -> str:
        text = short(id)
        orcid, ror = re.search(r"\d{4}-\d{4}-\d{4}-\d{3}[\dX]", text, re.IGNORECASE | re.ASCII), re.fullmatch(r"(?:.*ror\.org/|ror:)?(0[0-9a-z]{8})/?", text, re.IGNORECASE | re.ASCII)
        issn = re.fullmatch(r"(?:issn(?:_l)?:)?(\d{4}-\d{3}[\dX])", text, re.IGNORECASE | re.ASCII)
        rows = self.rows[entity_type]
        if re.fullmatch(KINDS[entity_type] + r"\d+", text, re.ASCII):
            found = text if text in rows else None
        elif entity_type == "authors" and orcid:
            found = next((one for one, item in rows.items() if item.get("orcid") == orcid[0].upper()), None)
        elif entity_type == "institutions" and ror:
            found = next((one for one, item in rows.items() if item.get("ror") == ror[1].lower()), None)
        elif entity_type == "sources" and issn:
            found = next((one for one, item in rows.items() if issn[1].upper() in [item.get("issn_l"), *item.get("issn", [])]), None)
        else:
            raise failure(f'"{clipped(id, 80)}" is not an ID OpenAlex can look up for {entity_type}: use {FORM[entity_type]}.')
        if not found:
            raise failure("Not found in OpenAlex. Check the ID or DOI.")
        return answer(self.profile(entity_type, found, True))

    def resolve_references(self, references: list[str]) -> str:
        results = [self.resolved(reference.strip()) for reference in references]
        count = Counter(result["match"] for result in results)
        gone, pulled = sum("retracted" in result for result in results), sum("pulled" in result for result in results)
        summary = {label: count[label] for label in ("exact", "likely", "uncertain", "none")} | {"retracted": gone} | ({"pulled": pulled} if pulled else {})
        flags = [f"{number} reference{'' if number == 1 else 's'} resolve{'s' if number == 1 else ''} to a {what} work" for number, what in ((gone, "RETRACTED"), (pulled, "WITHDRAWN or removed")) if number]
        return answer(compact(summary=summary, note=f"{'; '.join(flags)}; tell the user." if flags else None, results=results))

    def resolved(self, reference: str) -> dict[str, Any]:
        doi = re.search(r"\b10\.\d{4,9}/[^\s\"']+", reference, re.ASCII)
        if doi or re.fullmatch(r"W\d+|(pmid:|pmcid:|pmc)?\d{5,9}", short(reference), re.IGNORECASE | re.ASCII) or ARXIV.fullmatch(reference):
            # An old DOI may have < and > in it, which may as well stand around one.
            found = next(filter(None, (self.work(re.sub(r"[.,;:)\]>]+$", "", one)) for one in ((doi[0], doi[0].split("<")[0].split(">")[0]) if doi else (reference,)))), None)
            if not found:
                return {"input": reference, "match": "none", "note": "No OpenAlex work has this identifier."}
            said = {"match": "exact", "matched_on": "doi" if doi else "id"}
            title, rest = content(self.rows["works"][found]["title"]), re.sub(r"https?://\S+|\b10\.\S+", " ", reference)
            if doi and share(content(rest), title) < 0.5 and max(len(content(part)) for part in re.split(r"[.?!]\s|,|[\"“”]", rest)) > 3:
                said["note"] = "This DOI is of another title than the text gives: the reference may be wrong. Compare the two titles."
        else:
            found, said = self.cited(reference)
        facts = self.facts.get(found)
        if facts and facts["is_retracted"][0]:
            said = {"match": said["match"], "retracted": True, "retraction_warning": RETRACTED} | said
        elif facts and facts["is_pulled"][0]:
            said = {"match": said["match"], "pulled": True, "pulled_warning": PULLED} | said
        return {"input": reference} | said | ({"work": self.brief(found)} if found else {})

    def cited(self, reference: str) -> tuple[str | None, dict[str, Any]]:
        """The work that a citation in free text means, and how sure that is."""
        chunks = [chunk.strip(" ,.;:\"'“”‘’()[]") for chunk in re.split(r"(?<=[.?!])\s+|;\s+|\bet al\b\.?|\(?\b(?:1[89]|20)\d\d[a-z]?\b\)?(?=\s*(?:[.;,)]|$|[\"“]))\.?|\((?:1[89]|20)\d\d[a-z]?\)|https?://\S+|[\"“”]", reference)]
        said_years = [int(year) for year in re.findall(r"\b(?:1[89]|20)\d\d\b", reference, re.ASCII)]
        whole, best = content(reference), None
        for id, work in self.rows["works"].items():
            title, main = content(work["title"]), content(re.split(r"[:?\u2013\u2014]|\s-\s", work["title"])[0])
            recall = share(whole, title)
            if recall < 0.4 and share(whole, main) < 1:
                continue
            options = self.pieces(chunks, work["title"])
            fit, chunk = max(((self.fit(piece, title), piece) for piece in options), key=lambda pair: pair[0], default=(0.0, ""))
            # Cited without its subtitle.
            if fit < 0.85 and (own := next((piece for piece in options if content(piece) == main), "")):
                fit, chunk = 1.0, own
            if recall < 0.4 and content(chunk) != main:
                continue
            years = [year for year in said_years if str(year) not in work["title"]]
            year = self.facts[id]["publication_year"][0]
            year_fits = any(abs(one - year) <= 1 for one in years) if years else None
            surnames = {words(name)[-1] for one in work.get("authors", []) if words(name := self.person(one))}
            head = reference[: reference.find(chunk)] if chunk else ""
            others = [word for word in re.findall(r"[^\W\d_][\w'’-]{2,}", head) if word[0].isupper()]
            author_fits = True if surnames & set(words(reference.replace(chunk, " ") if chunk else reference)) else False if surnames and others else None
            penalty = TITLE_ONLY.get(work["type"], 0) + (0.2 if work["type"] == "preprint" and not re.search("arxiv|preprint|rxiv|ssrn", reference, re.IGNORECASE) else 0)
            score = fit + 0.5 * recall + 0.3 * (year_fits is True) + 0.05 * (year in years) + 0.3 * (author_fits is True) - penalty + 0.01 * math.log10(1 + self.counts[id])
            if best is None or score > best[0]:
                best = (score, id, fit, recall, year_fits, author_fits, len(title), work["type"])
        if best is None:
            return None, {"match": "none", "note": "No work in OpenAlex has a similar title."}
        _, id, fit, recall, year_fits, author_fits, length, kind = best
        sure, against = True in (year_fits, author_fits), False in (year_fits, author_fits)
        label = "none"
        if kind == "paratext" or fit < 0.6 and recall < 0.95:
            pass
        elif fit >= 0.9 and recall >= 0.9 and not against:
            label = "exact"
        elif fit >= 0.85 and sure and not against or recall >= 0.95 and length >= 3 and year_fits and author_fits:
            label = "likely"
        elif fit >= 0.6 and recall >= 0.5 and not (year_fits is False and author_fits is False):
            label = "uncertain"
        notes = {
            "none": "Closest title in OpenAlex is not a convincing match: the work may be missing from OpenAlex (a famous book is sometimes held only as reviews of it), or the reference garbled or fabricated.",
            "uncertain": "Partial title match; check the author list and year before trusting it.",
        }
        said = compact(match=label, matcher="heuristic", matched_on="title", title_overlap=round(fit, 2), year_consistent=year_fits, author_consistent=author_fits, note=notes.get(label))
        return id if label != "none" else None, said

    def fit(self, piece: str, title: list[str]) -> float:
        """How much of a piece of a citation the title has."""
        said = [word for word in content(piece) if not word.isdigit() or word in title]
        return share(title, said) if len(said) > 1 or said == title else 0.0

    def pieces(self, chunks: list[str], title: str) -> list[str]:
        """The parts of a citation that may be its title: each chunk, without names before it or a venue after it."""
        found = []
        for chunk in chunks:
            parts = chunk.split(",")[:60]
            outside = [not (rest := re.findall(r"[^\W\d_]{4,}", part)) or all(word[0].isupper() for word in rest) for part in parts]
            commas = title.count(",") + 1
            for first in range(len(parts)):
                if all(outside[:first]):
                    ends = [last for last in range(first + 1, len(parts) + 1) if all(outside[last:]) and last - first >= min(commas, len(parts) - first)]
                    found += [",".join(parts[first:last]).strip(" ,.;:\"'“”‘’()[]") for last in ends]
        return [piece for piece in found if piece]
