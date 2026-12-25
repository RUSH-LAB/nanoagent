"""Medical information: drugs, their safety, trials, health statistics, papers and guidelines, through medical-mcp, read only.

The tools (connector.json, 9 of its 17) are those of https://github.com/JamesANZ/medical-mcp 2.1.0 at 9e98f2e (MIT, see LICENSE),
whose answers are kept, some of its code copied and shortened. Left out: search-google-scholar, search-medical-journals,
search-pediatric-literature and search-pediatric-guidelines, which search papers again; the reranker, a paid model, with the
sentence about it in search-medical-literature's description; list-sources, get-cache-stats and health-check, which are about the server. The
answers say nothing of the cache, and statistics and guidelines are not sorted into categories.

What the sources do follows their own pages, read on 2026-12-25:

  * lhncbc.nlm.nih.gov/RxNav, getDrugs: a name may be an ingredient or a brand; what comes back are the drugs and packs that contain
    it (SCD, SBD, GPCK, BPCK), never the ingredient;
  * open.fda.gov/fields: the classes of a recall and the marketing statuses. open.fda.gov/apis/drug/event: reports of reactions prove
    no cause and no rate;
  * pubmed.ncbi.nlm.nih.gov/help: untagged words are joined by AND; AND, OR and NOT are read from left to right, brackets first; a
    phrase stands in double quotes;
  * who.int/data/gho/info/gho-odata-api: an indicator is found by the text of its name. ClinicalTrials.gov's page showed no text
    without a browser, so its statuses are known from its data, and its queries are read as PubMed's.

The connector's own rules: search-medical-literature takes the best matches among reviews, meta-analyses and trials, and the best of
all, then sorts by evidence and date; get-health-statistics takes 3 indicators and of each the latest year the question has; trials of
unknown status come last; a full text ends after 8,000 characters and a trial's summary after 280, so no answer may lie behind them.

Where nothing settles it, the choice made here is this:

  * when a query without operators has no item with all its words, the items with the most of them, at least half, are the answer.
    PubMed's tags ([ti]) and * are refused;
  * a list that ``limit`` cuts says so ("Recalls: 10 of 15. Raise limit for more"), where the connector gives the cut number as the
    whole;
  * a drug's name must be there with all its words, but for strengths and forms (500 mg, tablet), which only search-drug-nomenclature
    looks at; a number without its unit is a part of the name, as in Tylenol 3, so "metformin 500" finds nothing. HCl is hydrochloride,
    and ER, XR and XL are extended release. That Ozempic is semaglutide is known in trials, from the
    connector's list of 12 drugs, and elsewhere only from the data: a product's ingredients. A recall is found by its product's text alone;
  * a status in a question for trials (recruiting) puts the trials that have it first;
  * a guideline is a paper of such a publication type, or with such a word in its title; its organization is looked for in the data's
    organization, the title and the journal, by its name or initials;
  * reactions of several drugs that fit the name are added up; dates are written 2026-02-11; a country is its WHO code.

The data file has any of the lists in :data:`FIELDS`, ! a field that must be there. ``products`` are those of the national registers,
``labels`` the FDA's labels for search-pediatric-drugs, ``concepts`` RxNorm's. ``reactions`` holds a drug's names and how many reports name
each reaction. Without a country, get-health-statistics shows of each indicator only the newest year that any country has, so give the
countries to be compared the same year. ``pmc_id`` is the number alone, and ``full_text`` needs it.
"""

import re
from datetime import date
from typing import Any
from urllib.parse import quote

from apps import SMALL, App, ToolError, has, hits, problem, terms

COUNTRIES = {"FDA": "US", "DailyMed": "US", "TGA": "AU", "Health Canada": "CA", "EMA": "EU"}
STATUSES = "RECRUITING NOT_YET_RECRUITING ENROLLING_BY_INVITATION ACTIVE_NOT_RECRUITING COMPLETED SUSPENDED TERMINATED WITHDRAWN UNKNOWN".split()
SEXES = ["Both sexes", "Female", "Male"]
FIELDS = {
    "products": "source:source! name:text! ingredients:texts! status:text identifier:identifier sponsor:text dosage_form:text route:text url:text",
    "labels": "brand:text generic:text! substance:text manufacturer:text ndc:text dosage_form:text effective:date! purpose:text dosage:text warnings:text pediatric_use:text indications:text",
    "concepts": "rxcui:number! name:text! tty:tty! synonym:text",
    "reactions": "drugs:texts! counts:counts!",
    "recalls": "number:text! product:text! classification:class! reason:text! firm:text! date:date!",
    "shortages": "brand:text generic:text! status:text! availability:text reason:text company:text presentation:text updated:date! url:text",
    "trials": "id:nct! title:text! acronym:text status:status! sponsor:text start_date:when summary:text conditions:texts interventions:texts",
    "indicators": "code:text! name:text! values:values!",
    "articles": "pmid:number! title:text! authors:texts! journal:text! date:when! abstract:text publication_types:texts organization:text doi:text pmc_id:number full_text:text",
}


def record(properties: dict[str, Any], *required: str) -> dict[str, Any]:
    return {"type": "object", "properties": properties, "required": list(required), "additionalProperties": False}


def pattern(form: str) -> dict[str, Any]:
    return {"type": "string", "pattern": form}


TEXT, NUMBER = pattern(r"\S"), {"type": "number", "minimum": -1e15, "maximum": 1e15}
FORMS = {
    "text": TEXT, "texts": {"type": "array", "items": TEXT, "minItems": 1}, "date": pattern(r"^\d{4}-\d\d-\d\d$"), "when": pattern(r"^\d{4}(-\d\d){0,2}$"),
    "number": pattern(r"^[1-9]\d{0,9}$"), "nct": pattern(r"^NCT\d{8}$"), "source": {"enum": list(COUNTRIES)}, "status": {"enum": STATUSES},
    "tty": {"enum": ["SCD", "SBD", "GPCK", "BPCK"]}, "class": {"enum": ["Class I", "Class II", "Class III"]},
    "identifier": record({"type": TEXT, "value": TEXT}, "type", "value"), "counts": {"type": "object", "additionalProperties": {"type": "integer", "minimum": 1}},
    "values": {"type": "array", "items": record({"country": pattern("^[A-Z][A-Z_]{2,}$"), "year": {"type": "integer", "minimum": 1900, "maximum": 2100}, "value": NUMBER, "low": NUMBER, "high": NUMBER,
                                                "sex": {"enum": SEXES}, "age_group": TEXT, "unit": TEXT}, "country", "year", "value")},
}  # fmt: skip
DATA = record({kind: {"type": "array", "items": record({(pair := field.strip("!").split(":"))[0]: FORMS[pair[1]] for field in fields.split()}, *(field.split(":")[0] for field in fields.split() if field[-1] == "!"))}
               for kind, fields in FIELDS.items()})  # fmt: skip

# Words that name no subject: in any query, and in one for guidelines, where they are the connector's.
COMMON = SMALL | {"with", "from", "about", "between", "among", "versus", "vs", "using"}
OF_GUIDELINES = COMMON | set("adult adults clinical practice guideline guidelines management treatment update updated recommendation recommendations".split())
OF_TRIALS = COMMON | {"clinical", "trial", "trials", "study", "studies"}
# A strength such as 500 mg or 100 units/mL, and a form: they name no drug, but the G of penicillin G and the 3 of Tylenol 3 do.
STRENGTH = re.compile(r"\d[\d.,]*\s*(?:(?:mg|mcg|g|ml|iu|units?)\b|%)(?:\s*/\s*(?:\d[\d.,]*\s*)?(?:mg|g|ml|h|hr|day)\b)?|\b(?:tablets?|capsules?|pills?|injections?|oral|drugs?|medications?|medicines?)\b", re.I)
SPELLINGS = {r"\bhcl\b": "hydrochloride", r"\b(?:er|xr|xl)\b|\bextended[- ]release\b": "extended release"}
# The connector's names of one drug, which it knows in trials alone, its other names of a health indicator, and its organizations.
NAMES = [names.split() for names in (
    "semaglutide ozempic wegovy rybelsus", "tirzepatide mounjaro zepbound", "liraglutide victoza saxenda", "nirsevimab beyfortus", "palivizumab synagis", "metformin glucophage", "atorvastatin lipitor",
    "warfarin coumadin", "apixaban eliquis", "rivaroxaban xarelto", "dabigatran pradaxa", "edoxaban lixiana savaysa",
)]  # fmt: skip
INDICATORS = {
    "birth rate": ["fertility"], "death rate": ["mortality"], "population": ["demographics"], "health expenditure": ["spending"], "immunization": ["vaccination", "vaccine"], "malnutrition": ["nutrition", "undernutrition"],
    "diabetes": ["diabetic"], "hypertension": ["blood pressure"], "cancer": ["neoplasm", "tumor"], "hiv": ["aids"], "tuberculosis": ["tb"], "obesity": ["overweight"],
}  # fmt: skip
ORGANIZATIONS = {
    "AAP": "American Academy of Pediatrics", "WHO": "World Health Organization", "CDC": "Centers for Disease Control and Prevention", "AHA": "American Heart Association", "ACC": "American College of Cardiology",
    "ADA": "American Diabetes Association", "ACP": "American College of Physicians", "ISH": "International Society of Hypertension", "ISTH": "International Society on Thrombosis and Haemostasis",
    "ESC": "European Society of Cardiology", "HRS": "Heart Rhythm Society", "CHRS": "Canadian Heart Rhythm Society", "STS": "Society of Thoracic Surgeons", "NICE": "National Institute for Health and Care Excellence",
}  # fmt: skip
# The connector's own rules for a paper's evidence, the first that fits: the study, its grade, its place in the order.
EVIDENCE = [(study, grade, place, re.compile(found)) for study, grade, place, found in (
    ("Study Protocol", "N/A", 0, r"(?i)\bstudy\s+protocol\b|\bprotocol\s+for\s+a\b|\btrial\s+protocol\b|\bprotocol\s+paper\b"),
    ("Systematic Review / Meta-Analysis", "I", 1, r"(?i)\bmeta[\s-]?analysis\b|\bsystematic\s+review\b|\bcochrane\s+(?:review|database)\b|\bprisma\b|\bumbrella\s+review\b"),
    ("Narrative Review", "V", 6, r"(?i)^[^\n]*(?::\s*a\s+review\b|\b(?:narrative|literature|scoping)\s+review\b|\bstate[\s-]?of[\s-]?the[\s-]?art\s+review\b|\ba\s+review\s*\n)"),
    ("Randomized Controlled Trial", "II", 2, r"(?i:\brandomi[sz]ed\s+controlled\s+trial\b|\brandomi[sz]ed\s+(?:clinical\s+)?trial\b|\bthis\s+randomi[sz]ed\b|\bwe\s+(?:conducted|performed|undertook)\s+a\s+randomi[sz]ed\b|\bdouble[\s-]?blind\b|\bplacebo[\s-]?controlled\b)|\bRCT\b"),
    ("Cohort Study", "III", 3, r"(?i)\b(?:cohort|prospective|retrospective|longitudinal|observational|population[\s-]?based)\s+stud"),
    ("Case-Control Study", "III", 4, r"(?i)\b(?:case|matched)[\s-]?control\b"),
    ("Case Report / Case Series", "IV", 5, r"(?i)\bcase\s+(?:report|series|presentation)\b|\bclinical\s+case\b"),
    ("Expert Opinion / Editorial", "V", 6, r"(?i)\beditorial\b|\bexpert\s+(?:opinion|consensus)\b|\bcommentary\b|\bletter\s+to\s+the\s+editor\b|\bperspective\b|\bviewpoint\b"),
    ("Narrative Review", "V", 6, r"(?i)\breview\b|\bstate[\s-]?of[\s-]?the[\s-]?art\b"),
)]  # fmt: skip
STRONG = {"systematic review", "meta-analysis", "randomized controlled trial", "clinical trial, phase iii"}
GUIDING = {"practice guideline", "guideline", "consensus development conference", "consensus development conference, nih", "technical report"}
CHILDREN = re.compile(r"\b(?:pa?ediatric|child|children|infants?|neonat(?:e|es|al)|newborns?|adolescents?)\b", re.I)


def evidence(article: dict[str, Any]) -> tuple[str, str, int]:
    text = f"{article['title']} \n{article.get('abstract', '')}"
    return next(((study, grade, place) for study, grade, place, found in EVIDENCE if found.search(text)), ("Unknown", "N/A", 99))


def holds(query: str, common: set[str], *texts: str) -> bool:
    """Whether the texts fit a query with AND, OR, NOT and brackets, which are read from left to right, two words side by side as AND."""
    tokens = re.findall(r'"[^"]*"|[()]|[^\s()"]+', query)

    def group(at: int, depth: int) -> tuple[bool, int]:
        so_far, joined, start = True, "AND", at
        while at < len(tokens) and tokens[at] != ")":
            token = tokens[at]
            if token in ("AND", "OR", "NOT"):
                if at + 1 == len(tokens) or tokens[at + 1] in ("AND", "OR", ")") or at == start and token != "NOT" or tokens[at + 1] == "NOT" and token != "AND":
                    raise ToolError(f"The {token} in the query must stand between two words or brackets")
                joined, at = token, at + 1
                continue
            if token == "(":
                if depth == 20:
                    raise ToolError("The query has more than 20 brackets in one another")
                fits, at = group(at + 1, depth + 1)
                if at == len(tokens):
                    raise ToolError("The query opens a bracket that it does not close")
            else:
                fits = all(has(term, *texts) for term in terms(token) if term.casefold() not in common)
            so_far = so_far or fits if joined == "OR" else so_far and not fits if joined == "NOT" else so_far and fits
            joined, at = "AND", at + 1
        if at == start:
            raise ToolError("The query has brackets with nothing in them")
        return so_far, at

    fits, end = group(0, 0)
    if end < len(tokens):
        raise ToolError("The query closes a bracket that it does not open")
    return fits


def find(query: str, rows: list[dict[str, Any]], title: str, *fields: str, common: set[str] = COMMON) -> list[dict[str, Any]]:
    """The rows that fit ``query``, the best first: a word counts 3 times as much in the ``title``."""
    if re.search(r"\w\*|\[[^\]]*\]", query):
        raise ToolError("Search tags such as [ti] and the wildcard * are not supported here: give the words alone")
    asked = [term for term in terms(query) if term.casefold() not in common | {"and", "or", "not"}]
    texts = [[row[title], *(" ; ".join(value) if isinstance(value := row[field], list) else value for field in fields if field in row)] for row in rows]
    counts = [hits(" ".join(asked), *text) for text in texts]
    if re.search(r"(?<!\S)\(*(?:AND|OR|NOT)(?!\w)", query):
        kept = [at for at, text in enumerate(texts) if holds(query, common, *text)]
    else:
        kept = [at for at, count in enumerate(counts) if count and count == max(counts) and count * 2 >= len(asked)]
    return [rows[at] for at in sorted(kept, key=lambda at: -counts[at] - 3 * hits(" ".join(asked), texts[at][0]))]


def named(query: str, *names: str) -> bool:
    """Whether a drug of these names is the one asked for."""
    asked = [term for term in terms(STRENGTH.sub(" ", spelled(query))) if term.casefold() not in COMMON]
    text = spelled(" ; ".join(names))
    # An aspirin-free product is none of aspirin.
    text = text if "free" in query.casefold() else re.sub(r"(?i)\b\w+[- ]free\b", " ", text)
    return bool(asked) and hits(" ".join(asked), text) == len(asked)


def spelled(text: str) -> str:
    """The name of a drug with its salt and release written one way."""
    for found, one in SPELLINGS.items():
        text = re.sub(found, one, text, flags=re.I)
    return text


def of(shown: int, held: int) -> str:
    return f"{shown} of {held}" if held > shown else str(shown)


def lines(number: int, title: str, *facts: tuple[str, Any]) -> str:
    """An item of a list, with those of its facts that it has."""
    return "\n".join([f"{number}. **{title}**", *(f"   {name}{': ' if name else ''}{value}" for name, value in facts if value)]) + "\n\n"


def for_children(text: str) -> str | None:
    """The first sentence about children."""
    sentence = next((one for one in re.split(r"(?<=[.!?])\s+", " ".join(text.split())) if CHILDREN.search(one) and re.match(r'[A-Z("]', one)), None)
    return sentence if sentence is None or len(sentence) <= 400 else sentence[:397].rstrip() + "..."


def more(shown: int, held: int, how: str = "raise limit") -> str:
    return f"; {how} for more" if held > shown else ""


def plain(value: float) -> str:
    return f"{value:.2f}".rstrip("0").rstrip(".")


class MedicalInformation(App):
    def check_state(self) -> None:
        if wrong := problem(DATA, self.state, "the data", {}):
            raise ValueError(wrong)
        self.rows = {kind: self.state.get(kind, []) for kind in FIELDS}
        for kind, key in (("concepts", "rxcui"), ("recalls", "number"), ("trials", "id"), ("indicators", "code"), ("articles", "pmid"), ("articles", "doi"), ("articles", "pmc_id"), ("reactions", "drugs")):
            if len(ids := [str(row[key]).casefold() for row in self.rows[kind] if key in row]) != len(set(ids)):
                raise ValueError(f"{kind}: two have the same {key}")
        for kind, key in (("labels", "effective"), ("recalls", "date"), ("shortages", "updated"), ("articles", "date"), ("trials", "start_date")):
            for row in self.rows[kind]:
                if key in row and date.fromisoformat((row[key] + "-01-01")[:10]) > self.today and kind != "trials":
                    raise ValueError(f"{kind}: {row[key]} is after the run's date")
        if any(row in self.rows["shortages"][:at] for at, row in enumerate(self.rows["shortages"])):
            raise ValueError("shortages: two are the same")
        for trial in self.rows["trials"]:
            if trial["status"] not in ("NOT_YET_RECRUITING", "WITHDRAWN", "UNKNOWN") and date.fromisoformat((trial.get("start_date", "1000") + "-01-01")[:10]) > self.today:
                raise ValueError(f"trials: {trial['id']} is {trial['status']} and starts after the run's date")
        for article in self.rows["articles"]:
            if "full_text" in article and "pmc_id" not in article:
                raise ValueError(f"articles: {article['pmid']} has a full_text and no pmc_id")
        for indicator in self.rows["indicators"]:
            for value in indicator["values"]:
                if not value.get("low", value["value"]) <= value["value"] <= value.get("high", value["value"]) or ("low" in value) != ("high" in value):
                    raise ValueError(f"indicators: {indicator['code']} has a value that is not between a low and a high")
            if any(value["year"] > self.today.year or value["value"] and not float(plain(value["value"])) for value in indicator["values"]):
                raise ValueError(f"indicators: {indicator['code']} has a value after the run's year, or one so small that it would be shown as 0")
            if len(seen := [(value["country"], value["year"], value.get("sex"), value.get("age_group")) for value in indicator["values"]]) != len(set(seen)):
                raise ValueError(f"indicators: {indicator['code']} has two values for the same people and year")

    def search_drugs(self, query: str, limit: int, countries: list[str] | None = None) -> str:
        chosen = [country.upper() for country in countries or COUNTRIES.values()]
        if odd := [country for country in chosen if country not in COUNTRIES.values()]:
            raise ToolError(f"Error searching drugs: Unsupported country code(s): {', '.join(odd)}. Supported codes: US, AU, CA, EU.")
        found, total, held = "", 0, 0
        for source, country in COUNTRIES.items():
            rows = [row for row in self.rows["products"] if row["source"] == source and country in chosen and named(query, row["name"], *row["ingredients"])]
            # The drug alone comes before its combinations with others, and the one of that very name first.
            rows = sorted(rows, key=lambda row: (len(row["ingredients"]) > 1, row["name"].casefold() != query.strip().casefold()))
            held += len(rows)
            rows = rows[:limit]
            total += len(rows)
            found += f"\n## {country} — {source}\n\n" if rows else ""
            for number, row in enumerate(rows, 1):
                own = row.get("identifier", {"type": "", "value": None})
                found += lines(number, row["name"], ("Ingredients", ", ".join(row["ingredients"])), ("Status", row.get("status")), (own["type"], own["value"]), ("Sponsor", row.get("sponsor")),
                               ("Form", row.get("dosage_form")), ("Route", row.get("route")), ("URL", row.get("url")))  # fmt: skip
        if not total:
            return f'No regulatory products found for "{query}" in the selected countries.'
        return f'**International drug search for "{query}"**\n\nFound {of(total, held)} product(s) across {len(set(re.findall("(?m)^## (..)", found)))} jurisdiction(s){more(total, held)}.\n{found}'

    def search_drug_safety(self, query: str, limit: int) -> str:
        counts: dict[str, int] = {}
        for row in self.rows["reactions"]:
            if named(query, *row["drugs"]):
                for reaction, count in row["counts"].items():
                    counts[reaction] = counts.get(reaction, 0) + count
        reactions = sorted(counts.items(), key=lambda pair: (-pair[1], pair[0]))
        recalls = sorted((row for row in self.rows["recalls"] if named(query, row["product"])), key=lambda row: row["date"], reverse=True)
        shortages = sorted((row for row in self.rows["shortages"] if named(query, row.get("brand", ""), row["generic"])), key=lambda row: row["updated"], reverse=True)
        if not reactions + recalls + shortages:
            return f'No safety records found for "{query}".'
        held = [len(rows) for rows in (reactions, recalls, shortages)]
        text = f'**Drug safety results for "{query}"**\n\n' + " ".join(f"{name}: {of(min(limit, all_of), all_of)}." for name, all_of in zip(("Adverse events", "Recalls", "Shortages"), held, strict=True))
        text += (" Raise limit for more." if max(held) > limit else "") + "\n"
        reactions, recalls, shortages = reactions[:limit], recalls[:limit], shortages[:limit]
        text += "FAERS figures are report counts, not incidence, and do not prove causation.\n" if reactions else ""
        text += "\n" if shortages else "No shortage records were returned for this query.\n\n"
        items = [(f"[adverse_event] {reaction}", ("Source", "FDA FAERS (US)"), ("", f"{count:,} FAERS reports named this reaction. Counts are not incidence and do not prove causation.")) for reaction, count in reactions]
        items += [(f"[recall] {row['product']}", ("Source", "FDA Recalls (US)"), ("Report ID", row["number"]), ("Date", row["date"]), ("", f"{row['classification']} — {row['reason']} — {row['firm']}"),
                   ("URL", f'https://api.fda.gov/drug/enforcement.json?search=recall_number:"{quote(row["number"], safe="")}"&limit=1')) for row in recalls]  # fmt: skip
        items += [(f"[shortage] {row.get('brand', row['generic'])}", ("Source", "FDA Shortages (US)"), ("Date", row["updated"]),
                   ("", " — ".join(row[field] for field in ("status", "availability", "reason", "company", "presentation") if field in row)), ("URL", row.get("url"))) for row in shortages]  # fmt: skip
        return text + "".join(lines(number, *item) for number, item in enumerate(items, 1))

    def search_clinical_trials(self, query: str, limit: int) -> str:
        asked, wanted = query, None
        # A status in the query prefers the trials that have it.
        if not re.search(r"\b(?:AND|OR|NOT)\b", query) and (said := re.search(r"(?i)\b(?:%s)\b" % "|".join(sorted((status.replace("_", "[ _]") for status in STATUSES), key=len, reverse=True)), query)):
            wanted, rest = re.sub(" ", "_", said[0]).upper(), query.replace(said[0], " ")
            asked = rest if any(term.casefold() not in OF_TRIALS for term in terms(rest)) else query
        rows = []
        for trial in self.rows["trials"]:
            text = " ".join([trial["title"], trial.get("summary", ""), *trial.get("interventions", [])])
            same = [name for names in NAMES if any(has(name, text) for name in names) for name in names]
            rows.append(trial | {"names": " ".join([*(same if "NOT" not in query else []), trial["status"] if "_" not in trial["status"] else ""])})
        held = find(asked, rows, "title", "id", "acronym", "sponsor", "summary", "conditions", "interventions", "names", common=OF_TRIALS)
        found = sorted(held, key=lambda trial: (trial["status"] != wanted, trial["status"] == "UNKNOWN"))[:limit]
        if not found:
            return f'No clinical trials found for "{query}".'
        cut = f"Showing {of(len(found), len(held))} trial(s){more(len(found), len(held))}.\n\n" if len(held) > len(found) else ""
        return f'**Clinical trials for "{query}"**\n\n{cut}' + "".join(
            lines(number, row["title"], ("Source", "ClinicalTrials.gov"), ("ID", row["id"]), ("Status", row["status"]), ("Sponsor", row.get("sponsor")), ("Start", row.get("start_date")),
                  ("", (summary := row.get("summary", ""))[:280] + "..." * (len(summary) > 280)), ("URL", f"https://clinicaltrials.gov/study/{row['id']}"))
            for number, row in enumerate(found, 1))  # fmt: skip

    def get_health_statistics(self, indicator: str, limit: int, country: str | None = None) -> str:
        code = (country or "").strip().upper()
        if code and not re.fullmatch("[A-Z]{3}", code) and not any(value["country"] == code for row in self.rows["indicators"] for value in row["values"]):
            raise ToolError(f"Error fetching health statistics: {country} is not a country code. Use the 3 letters of the WHO, e.g. USA or GBR.")
        found = []
        others = [other for name, names in INDICATORS.items() if name in indicator.casefold() for other in names]
        rows = next(filter(None, (find(asked, self.rows["indicators"], "name", "code") for asked in [indicator, *others])), [])
        for row in rows[:3]:
            values = [value for value in row["values"] if code in ("", value["country"])]
            latest = [value for value in values if value["year"] == max(one["year"] for one in values)]
            found += [(row, value) for value in sorted(latest, key=lambda value: (SEXES.index(value["sex"]) if "sex" in value else 3, -value["value"]))]
        if not found:
            return f'No health indicators found for "{indicator}"{f" in {code}" if code else ""}. Try a different search term.'
        text = f"**Health Statistics: {indicator}**\n\n" + (f"Country Filter: {code}\n" if code else "")
        text += f"These are 3 of {len(rows)} indicators that fit: {'; '.join(row['name'] for row in rows[3:13])} not shown. Ask for one by its name.\n" if len(rows) > 3 else ""
        text += f"Showing {limit} of {len(found)} data point(s)\n\n" if len(found) > limit else f"Found {len(found)} data point(s)\n\n"
        for number, (row, value) in enumerate(found[:limit], 1):
            text += lines(number, row["name"], ("Country", value["country"]), ("Value", f"**{' '.join([plain(value['value']), value.get('unit', '')]).strip()}**"), ("Sex", value.get("sex")), ("Age Group", value.get("age_group")),
                          ("Range", "low" in value and f"{plain(value['low'])} - {plain(value['high'])}"), ("Year", value["year"]), ("Indicator Code", row["code"]),
                          ("Source", f"https://www.who.int/data/gho/data/indicators/indicator-details/GHO/{quote(row['code'], safe='')}"))  # fmt: skip
        return text

    def search_medical_literature(self, query: str, max_results: int) -> str:
        best = find(query, self.rows["articles"], "title", "abstract", "authors", "journal", "publication_types")
        strong = [row for row in best if STRONG & {kind.casefold() for kind in row.get("publication_types", [])}]
        found = {row["pmid"]: row for row in strong[:max_results] + best[:max_results]}.values()
        found = sorted(sorted(found, key=lambda row: row["date"], reverse=True), key=lambda row: evidence(row)[2])[:max_results]
        held = len(best)
        if not found:
            return f'No medical articles found for "{query}". Try different search terms or check the spelling.'
        text = f'**Medical Literature Search: "{query}"**\n\nFound {of(len(found), held)} article(s){more(len(found), held, "raise max_results")}\n\n'
        for number, row in enumerate(found, 1):
            study, grade, _ = evidence(row)
            abstract, pmc = row.get("abstract", "No abstract available"), row.get("pmc_id")
            text += lines(number, row["title"], ("Evidence", study != "Unknown" and f"[{study} • tool grade {grade}]"), ("Authors", ", ".join(row["authors"])), ("Journal", row["journal"]), ("Publication Date", row["date"]),
                          ("PMID", row["pmid"]), ("PMC ID", pmc and f"{pmc} (Full text available)"), ("Abstract", abstract[:300] + "..." * (len(abstract) > 300)), ("URL", f"https://pubmed.ncbi.nlm.nih.gov/{row['pmid']}/"),
                          ("Full Text", pmc and f"https://www.ncbi.nlm.nih.gov/pmc/articles/PMC{pmc}/"))  # fmt: skip
        return text + "\nEvidence tags are automatic labels from the title and abstract, not independently checked grades.\n"

    def get_article_details(self, pmid: str) -> str:
        if not re.fullmatch("[0-9]{1,10}", pmid.strip()):
            raise ToolError(f'Error fetching article details: Invalid PMID "{pmid}". A PMID must be 1–10 digits, e.g. 42742671.')
        row = next((row for row in self.rows["articles"] if row["pmid"] == pmid.strip()), None)
        if not row:
            return f"No article found with PMID: {pmid}"
        text = f"**Article Details for PMID: {row['pmid']}**\n\n**Title:** {row['title']}\n\n**Authors:** {', '.join(row['authors'])}\n\n**Journal:** {row['journal']}\n**Publication Date:** {row['date']}\n"
        text += f"**DOI:** {row['doi']}\n" if "doi" in row else ""
        if "pmc_id" in row:
            text += f"**PMC ID:** {row['pmc_id']}\n**Full Text Available:** Yes\n**Full Text URL:** https://www.ncbi.nlm.nih.gov/pmc/articles/PMC{row['pmc_id']}/\n\n"
        text += f"\n**Abstract:**\n{row.get('abstract', 'No abstract available')}\n\n"
        if "full_text" in row:
            whole = re.sub(r"[\w.%+-]+@[\w.-]+\.[A-Za-z]{2,}", "[email removed]", row["full_text"])
            cut = "**Note:** Full text truncated at 8000 characters. Visit the PMC URL above for the complete article.\n\n"
            return f"{text}**Full Text:**\n{whole[:8000].rstrip()}\n\n{cut * (len(whole) > 8000)}"
        if "pmc_id" in row:
            return text + "**Note:** Full text is available but could not be automatically retrieved. Please visit the PMC URL above to access the complete article.\n\n"
        return text + "**Note:** Full text is not available in PubMed Central. You may need institutional access or subscription to view the complete article.\n\n"

    def search_drug_nomenclature(self, query: str, limit: int) -> str:
        def spaced(text: str) -> str:
            return re.sub(r"(?i)(\d)(mg|mcg|g|ml)\b", r"\1 \2", spelled(text))

        def order(row: dict[str, Any]) -> tuple[Any, ...]:
            strength = re.search(r"(?i)(\d+(?:\.\d+)?)\s*(?:mg|mcg|g|ml)\b", row["name"])
            return FORMS["tty"]["enum"].index(row["tty"]), " / " in row["name"], float(strength[1]) if strength else float("inf"), row["name"]

        asked = terms(spaced(query))
        found = sorted((row for row in self.rows["concepts"] if asked and all(has(term, spaced(row["name"]), spaced(row.get("synonym", ""))) for term in asked)), key=order)
        held, found = len(found), found[:limit]
        if not found:
            return f'No drugs found in RxNorm database for "{query}". Try a different search term.'
        return f'**RxNorm Drug Search: "{query}"**\n\nFound {of(len(found), held)} drug(s){more(len(found), held)}\n\n' + "".join(
            lines(number, row["name"], ("RxCUI", row["rxcui"]), ("Term Type", row["tty"]), ("Language", "ENG"), ("Synonyms", row.get("synonym"))) for number, row in enumerate(found, 1))  # fmt: skip

    def search_clinical_guidelines(self, query: str, organization: str | None = None) -> str:
        def issued(row: dict[str, Any]) -> bool:
            own, asked = row.get("organization", ""), (organization or "").strip()
            initials = "".join(word if word.isupper() else word[0] for word in re.findall(r"\b[A-Z]\w*", own))
            wanted = [asked, *(name for pair in ORGANIZATIONS.items() if asked.casefold() in (pair[0].casefold(), pair[1].casefold()) for name in pair)]
            text = f"{own} ; {row['title']} ; {row.get('journal', '')}"
            # WHO and NICE in capitals alone, as in the connector.
            said = any(re.search(rf"\b{re.escape(name)}\b", text) if name in ORGANIZATIONS else re.search(rf"(?i)(?<!\w){re.escape(name)}(?!\w)", text) and name.upper() not in ORGANIZATIONS for name in wanted)
            return not asked or said or hits(asked, own) == len(terms(asked)) > 0 or initials.casefold() == asked.casefold()

        def guiding(row: dict[str, Any]) -> bool:
            return bool(GUIDING & {kind.casefold() for kind in row.get("publication_types", [])}) or bool(re.search(r"(?i)\bguidelines?\b|\brecommendations?\b|\bconsensus\b|\bposition statement\b|\bstandards? of care\b", row["title"]))

        found = [row for row in find(query, [row for row in self.rows["articles"] if guiding(row) and issued(row)], "title", "abstract", common=OF_GUIDELINES)]
        held, found = len(found), found[:15]
        if not found:
            return f'No clinical guidelines found for "{query}"{f" from {organization}" if organization else ""}. Try a different search term or check if the condition has established guidelines.'
        text = f'**Clinical Guidelines Search: "{query}"**\n\n' + (f"Organization Filter: {organization}\n" if organization else "") + f"Found {of(len(found), held)} guideline(s){more(len(found), held, "narrow the query")}\n\n"
        for number, row in enumerate(found, 1):
            said = f"{row['title']} {row.get('abstract', '')}".casefold()
            level = "Meta-analysis" if "meta-analysis" in said else "Systematic Review" if "systematic review" in said else "Systematic Review/Consensus"
            text += lines(number, row["title"], ("Organization", row.get("organization", "Unknown Organization")), ("Year", row["date"][:4]), ("Evidence Level", level),
                          ("Description", "abstract" in row and row["abstract"][:200] + "..." * (len(row["abstract"]) > 200)), ("URL", f"https://pubmed.ncbi.nlm.nih.gov/{row['pmid']}/"))  # fmt: skip
        return text

    def search_pediatric_drugs(self, query: str, limit: int) -> str:
        labels = [row for row in self.rows["labels"] if named(query, row.get("brand", ""), row["generic"], row.get("substance", ""))]
        found = [row for row in labels if any(CHILDREN.search(row.get(field, "")) for field in ("purpose", "warnings", "dosage", "pediatric_use", "indications"))]
        if not (mixed := re.compile(r"(?i)\sand\s|\s&\s|[/,]")).search(query.strip()):
            # The drug alone comes before its combinations.
            found.sort(key=lambda row: any(mixed.search(row.get(field, "")) for field in ("brand", "generic", "substance")))
        held, found = len(found), found[:limit]
        if not labels:
            return f'No FDA labels were retrieved for "{query}". It is not evidence that the drug is unapproved or unlabeled for pediatric use.'
        if not found:
            return (f'Retrieved {len(labels)} FDA label(s) for "{query}", but none mentioned pediatric use in the label sections checked (pediatric use, dosing, indications, warnings, purpose). '
                    "That is a search/filter outcome, not evidence that the drug lacks pediatric approval.")  # fmt: skip
        text = f'**Pediatric Drug Search: "{query}"**\n\nFound {of(len(found), held)} drug(s) with pediatric labeling{more(len(found), held)}\n\n'
        for number, row in enumerate(found, 1):
            ndc = row.get("ndc")
            text += lines(number, f"{row['brand']} ({row['generic']})" if "brand" in row else row["generic"], ("Purpose", row.get("purpose")), ("Pediatric Dosing", for_children(row.get("dosage", ""))),
                          ("Pediatric Warnings", for_children(row.get("warnings", ""))), ("Manufacturer", row.get("manufacturer")), ("NDC", ndc),
                          ("URL", ndc and f"https://dailymed.nlm.nih.gov/dailymed/search.cfm?searchterm={quote(ndc, safe='')}"), ("Substance", row.get("substance")), ("Form", row.get("dosage_form")),
                          ("Effective Time", row["effective"]))  # fmt: skip
        return text + "\n**NEVER rely solely on this information for clinical decisions.**"
