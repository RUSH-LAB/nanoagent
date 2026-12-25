"""Salesforce, through Salesforce's own MCP server for records.

The tools and their arguments (connector.json, all 11) are those of the server ``platform/sobject-all`` that Salesforce
hosts (https://api.salesforce.com/platform/mcp/v1/platform/sobject-all; github.com/forcedotcom/mcp-hosted). Its tools/list
needs an account, so names and arguments are as two places publish them: the capture in github.com/troystaylor/SharingIsCaring
at 32fedd8d (Copilot Plugins/Salesforce SObject All), and avnishyadav.com's list of 2026-10-09. Neither has a licence: every
description here is our own, and no text or code is copied. There is no tool that converts a lead, merges or exports.

What Salesforce does follows its guides, version 68.0 (Winter '27), under
https://resources.docs.salesforce.com/latest/latest/en-us/sfdc/pdf/:

  * salesforce_soql_sosl.pdf: SOQL, SOSL, the date literals, the limits; comparisons and sorting ignore case; nulls sort
    first; AND and OR are not mixed without parentheses; a word of a search is a whole word unless it ends in ``*``;
  * api_rest.pdf: the form of answers and errors; relationships walked at most five parents up or one child down;
  * object_reference.pdf: the objects, their fields, types, lengths and which can be set; what a stage, a status and an
    amount imply; a converted lead is read only, and no change of its status converts one; a task on a lead has no WhatId;
  * apex_api.pdf: deleting an account deletes its contacts and opportunities, and fails when it has cases, opportunities of
    another owner or won ones; texts are trimmed; the error codes.

Those guides settle no more than that. The choice made here for the rest is this:

  * the hosted server returns what the REST API does; a change returns {"id", "success", "errors"}; getObjectSchema,
    getUserInfo and listRecentSobjectRecords have a form of our own; errors' words are ours after Salesforce's codes;
  * the objects are Account, Contact, Lead, Opportunity, Case, Task and User (read only), with FIELDS and the case's custom
    fields; there are no events, notes, products, campaigns, queues, record types, assignment or duplicate rules;
  * the person may read and change every record there is: what they may not see is left out of the data;
  * every picklist is restricted: a value that is not in it is refused. PICKLISTS are the values Salesforce's article gives
    (help.salesforce.com/HTViewSolution?id=000004221, 2026-07-01), the stages' names and forecasts those of its own repo
    (github.com/SalesforceFoundation/NPSP at f5072b44), a task's as in the object reference. A case's default priority, an
    account's sources and that Completed closes a task are our choice. The article does not say which statuses convert a lead or
    close a case, so the data gives them;
  * now is midnight at the start of the run's date, in the person's time zone; a week starts on Sunday, a year in January;
  * ``!=`` and ``NOT IN`` hold for an empty field, ``<``, ``>`` and LIKE do not; GROUP BY and COUNT_DISTINCT tell upper from
    lower case; without ORDER BY, records come by Id; over 2,000 records in one answer are refused, as no tool reads on;
  * FIELDS(ALL) and FIELDS(CUSTOM) work without the LIMIT 200 or list of Ids that the guide asks for; Who.Email is the
    contact's or lead's, though the reference speaks only of users and groups;
  * a subquery is refused inside an OR or NOT, and not when they are elsewhere in the WHERE; Ids compare and sort as text;
  * a search ignores accents, finds texts and not picklists, and puts records whose name matches first; its LIMIT takes the first
    objects' records first;
  * a case made for a contact without an account gets the contact's; a contact with cases cannot be deleted; a deleted
    record's tasks go with it, but a task about another record only loses its contact; other references to it are emptied;
  * an amount is rounded to cents and a probability to a whole number; an emptied probability is its stage's again; a record cannot be its own ancestor;
  * making or changing a record counts as viewing it.

Refused by name: TYPEOF, USING SCOPE, WITH, FOR, UPDATE, ROLLUP, CUBE, SQL functions but the aggregates, fiscal date literals,
<>, DISTINCT, subqueries within subqueries; in a search AND NOT, parentheses, OFFSET and IN any but ALL FIELDS.

The data file: ``user``, the Id of the person whose account it is; maybe their ``profile`` and ``role``; ``records``, for each
object a list of records by Salesforce's field names, without what is implied (FIELDS' ``=``): empty fields are left out. Ids are
Salesforce's 18 characters, times UTC (2026-02-03T15:00:00Z), and every record but a user has OwnerId and CreatedDate; a closed
case has ClosedDate, a completed task CompletedDateTime. ``picklists``, {"Case.Status": [{"value": "New", "default": true},
{"value": "Closed", "closed": true}]}, must give Lead.Status (its ``converted`` ones too) for leads and Case.Status for cases, and
may replace any of PICKLISTS; and ``custom_fields``, {"Account": [{"name": "Tier__c",
"type": "picklist", "values": ["Gold"]}]}, of the types CUSTOM, maybe with a ``label``. The state loads again after any call.
"""

import json
import math
import re
import unicodedata
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, date, datetime, time, timedelta
from decimal import ROUND_HALF_UP, Decimal
from typing import Any
from zoneinfo import ZoneInfo

from apps import App, ToolError, problem

VERSION = "v68.0"
PREFIXES = {"Account": "001", "Contact": "003", "Lead": "00Q", "Opportunity": "006", "Case": "500", "Task": "00T", "User": "005"}
PLURALS = {"Opportunity": "Opportunities"}
NUMBERS = ("int", "double", "currency", "percent")
TEXTS = ("string", "textarea", "email", "phone", "url", "picklist")
CUSTOM = ("string", "textarea", "email", "phone", "url", "picklist", "double", "currency", "percent", "date", "boolean")
AGGREGATES = ("COUNT", "COUNT_DISTINCT", "SUM", "AVG", "MIN", "MAX")
MOST, DEEPEST, FARTHEST = 2000, 50, 2000
LONGEST = 32000


def address(prefix: str) -> str:
    return f"{prefix}Street:textarea:255 {prefix}City:string:40 {prefix}State:string:80 {prefix}PostalCode:string:20 {prefix}Country:string:80"


# name:type[:length, or the objects a reference may name>its relationship], then ! required, + set only when made, ~ set by
# Salesforce and kept in the data, = implied by the others and never in the data.
RECORD = (
    "Id:id~ IsDeleted:boolean= OwnerId:reference:User>Owner CreatedDate:datetime~ CreatedById:reference:User>CreatedBy~ LastModifiedDate:datetime~ "
    "LastModifiedById:reference:User>LastModifiedBy~ SystemModstamp:datetime="
)
VIEWED = " LastActivityDate:date= LastViewedDate:datetime~"
PERSON = "FirstName:string:40 LastName:string:80! Name:string=" + " Salutation:picklist Title:string:128 Email:email:80 Phone:phone:40 MobilePhone:phone:40 Fax:phone:40"
FIELDS = {
    "Account": f"{RECORD}{VIEWED} Name:string:255! AccountNumber:string:40 ParentId:reference:Account>Parent Type:picklist Industry:picklist Rating:picklist AccountSource:picklist "
    f"AnnualRevenue:currency NumberOfEmployees:int Phone:phone:40 Fax:phone:40 Website:url:255 Site:string:80 {address('Billing')} {address('Shipping')} Description:textarea:{LONGEST}",
    "Contact": f"{RECORD}{VIEWED} {PERSON} AccountId:reference:Account>Account ReportsToId:reference:Contact>ReportsTo Department:string:80 HomePhone:phone:40 AssistantName:string:40 "
    f"AssistantPhone:phone:40 Birthdate:date LeadSource:picklist DoNotCall:boolean HasOptedOutOfEmail:boolean {address('Mailing')} {address('Other')} Description:textarea:{LONGEST}",
    "Lead": f"{RECORD}{VIEWED} {PERSON} Company:string:255! Status:picklist! LeadSource:picklist Industry:picklist Rating:picklist AnnualRevenue:currency NumberOfEmployees:int "
    f"Website:url:255 DoNotCall:boolean HasOptedOutOfEmail:boolean {address('')} Description:textarea:{LONGEST} IsConverted:boolean~ ConvertedDate:date~ "
    "ConvertedAccountId:reference:Account>ConvertedAccount~ ConvertedContactId:reference:Contact>ConvertedContact~ ConvertedOpportunityId:reference:Opportunity>ConvertedOpportunity~",
    "Opportunity": f"{RECORD}{VIEWED} Name:string:120! AccountId:reference:Account>Account StageName:picklist! CloseDate:date! Amount:currency Probability:percent ExpectedRevenue:currency= "
    f"ForecastCategoryName:picklist IsClosed:boolean= IsWon:boolean= Type:picklist LeadSource:picklist NextStep:string:255 Description:textarea:{LONGEST}",
    "Case": f"{RECORD}{VIEWED} CaseNumber:string~ Subject:string:255 Status:picklist! Priority:picklist Origin:picklist Type:picklist Reason:picklist AccountId:reference:Account>Account "
    "ContactId:reference:Contact>Contact ParentId:reference:Case>Parent ContactEmail:email= ContactPhone:phone= SuppliedName:string:80 SuppliedEmail:email:80 SuppliedPhone:string:40 "
    f"SuppliedCompany:string:80 IsEscalated:boolean IsClosed:boolean= ClosedDate:datetime~ Description:textarea:{LONGEST}",
    "Task": f"{RECORD} Subject:string:255 Status:picklist! Priority:picklist! ActivityDate:date WhoId:reference:Contact,Lead>Who WhatId:reference:Account,Opportunity,Case>What "
    "AccountId:reference:Account>Account= TaskSubtype:picklist+ CallType:picklist CallDurationInSeconds:int CallDisposition:string:255 IsHighPriority:boolean= IsClosed:boolean= "
    f"CompletedDateTime:datetime~ Description:textarea:{LONGEST}",
    "User": "Id:id~ Username:string:80! FirstName:string:40 LastName:string:80! Name:string= Email:email:128! IsActive:boolean Title:string:80 Department:string:80 Phone:phone:40 "
    "MobilePhone:phone:40 ManagerId:reference:User>Manager TimeZoneSidKey:string!",
    # What a query sees of a record that may be of several objects: Task's Who and What.
    "Name": "Id:id~ Name:string= Type:string= FirstName:string= LastName:string= Email:email=",
}
# The relationships from a parent to its children: the children's object, and their field that names the parent.
CHILDREN = {
    "Account": {"Contacts": ("Contact", "AccountId"), "Opportunities": ("Opportunity", "AccountId"), "Cases": ("Case", "AccountId"), "Tasks": ("Task", "WhatId"), "ChildAccounts": ("Account", "ParentId")},
    "Contact": {"Cases": ("Case", "ContactId"), "Tasks": ("Task", "WhoId")},
    "Lead": {"Tasks": ("Task", "WhoId")},
    "Opportunity": {"Tasks": ("Task", "WhatId")},
    "Case": {"Cases": ("Case", "ParentId"), "Tasks": ("Task", "WhatId")},
    "Task": {},
    "User": {},
}
# The field that says what a record is.
TITLE = dict.fromkeys(PREFIXES, "Name") | {"Case": "CaseNumber", "Task": "Subject"}


def entries(*values: str, default: str | None = None) -> list[dict]:
    return [{"value": value} | ({"default": True} if value == default else {}) for value in values]


def stage(value: str, probability: int, forecast: str = "Pipeline", **what: bool) -> dict:
    return {"value": value, "probability": probability, "forecast": forecast, **what}


SOURCES = entries("Advertisement", "Employee Referral", "External Referral", "Partner", "Public Relations", "Seminar Internal", "Seminar Partner", "Trade Show", "Web", "Word of mouth", "Other")
INDUSTRIES = entries(
    *("Agriculture", "Apparel", "Banking", "Biotechnology", "Chemicals", "Communications", "Construction", "Consulting", "Education", "Electronics", "Energy", "Engineering", "Entertainment", "Environmental"),
    *("Finance", "Food & Beverage", "Government", "Healthcare", "Hospitality", "Insurance", "Machinery", "Manufacturing", "Media", "Not for Profit", "Recreation", "Retail", "Shipping", "Technology"),
    *("Telecommunications", "Transportation", "Utilities", "Other"),
)
RATINGS, SALUTATIONS = entries("Hot", "Warm", "Cold"), ("Mr.", "Ms.", "Mrs.", "Dr.", "Prof.")
PICKLISTS = {
    "Account.Type": entries("Analyst", "Press", "Competitor", "Prospect", "Customer", "Reseller", "Integrator", "Investor", "Partner", "Other", "Consulting"),
    "Account.Industry": INDUSTRIES, "Account.Rating": RATINGS, "Account.AccountSource": SOURCES,
    "Contact.Salutation": entries(*SALUTATIONS, "Colonel", "Attn:"), "Contact.LeadSource": SOURCES,
    "Lead.Salutation": entries(*SALUTATIONS), "Lead.LeadSource": SOURCES, "Lead.Industry": INDUSTRIES, "Lead.Rating": RATINGS,
    "Opportunity.StageName": [
        stage("Prospecting", 10), stage("Qualification", 10), stage("Needs Analysis", 20), stage("Value Proposition", 50), stage("Id. Decision Makers", 60), stage("Perception Analysis", 70),
        stage("Proposal/Price Quote", 75), stage("Negotiation/Review", 90), stage("Closed Won", 100, "Closed", closed=True, won=True), stage("Closed Lost", 0, "Omitted", closed=True),
    ],
    "Opportunity.ForecastCategoryName": entries("Omitted", "Pipeline", "Best Case", "Most Likely", "Commit", "Closed"),
    "Opportunity.Type": entries("Existing Business", "New Business"), "Opportunity.LeadSource": SOURCES,
    "Case.Priority": entries("High", "Medium", "Low", default="Medium"), "Case.Origin": entries("Phone", "Email", "Web", "Fax"),
    "Case.Type": entries("Problem", "Question", "Feature Request", "Duplicate"),
    "Case.Reason": entries("User didn't attend training", "Instructions not clear", "Complex functionality", "Existing problem", "New problem"),
    "Task.Status": [*entries("Not Started", "In Progress", default="Not Started"), {"value": "Completed", "closed": True}, *entries("Waiting on someone else", "Deferred")],
    "Task.Priority": [{"value": "High", "high": True}, *entries("Low", "Normal", default="Normal")],
    "Task.TaskSubtype": entries("Task", "Email", "Call", default="Task"), "Task.CallType": entries("Internal", "Inbound", "Outbound"),
}
# The statuses a case gives when it has leads or cases, as no text of Salesforce's says which of them convert or close.
GIVEN = ("Lead.Status", "Case.Status")
# What a value of these picklists may say besides that it is the default.
SAYS = {"Opportunity.StageName": {"probability", "forecast", "closed", "won"}, "Lead.Status": {"converted"}, "Case.Status": {"closed"}, "Task.Status": {"closed"}, "Task.Priority": {"high"}}

TEXT, FLAG = {"type": "string"}, {"type": "boolean"}


def shape(needed: dict, maybe: dict) -> dict:
    return {"type": "object", "properties": needed | maybe, "required": list(needed), "additionalProperties": False}


def rows(item: dict) -> dict:
    return {"type": "array", "items": item}


ENTRY = shape({"value": TEXT}, {"probability": {"type": "integer", "minimum": 0, "maximum": 100}, "forecast": TEXT, **dict.fromkeys(("default", "closed", "won", "converted", "high"), FLAG)})
DATA = shape(
    {"user": TEXT, "records": shape({"User": rows({"type": "object"})}, {name: rows({"type": "object"}) for name in PREFIXES if name != "User"})},
    {
        "profile": TEXT, "role": TEXT, "picklists": shape({}, dict.fromkeys((*PICKLISTS, *GIVEN), rows(ENTRY))),
        "custom_fields": shape({}, {name: rows(shape({"name": TEXT, "type": {"type": "string", "enum": list(CUSTOM)}}, {"label": TEXT, "values": rows(TEXT)})) for name in PREFIXES if name != "User"}),
    },
)


def fault(code: str, message: str, *fields: str) -> ToolError:
    """An error in the REST API's form."""
    return ToolError(json.dumps([{"message": message, "errorCode": code, **({"fields": list(fields)} if fields else {})}], ensure_ascii=False))


@dataclass(frozen=True)
class Field:
    name: str
    type: str
    length: int = 255
    # The objects a reference may name, and its relationship's name.
    refers: tuple[str, ...] = ()
    relation: str = ""
    mark: str = ""
    label: str = ""
    # A picklist's values, in their order.
    values: tuple[str, ...] = ()

    @property
    def nameable(self) -> str:
        """The object a query sees at the end of a reference."""
        return self.refers[0] if len(self.refers) == 1 else "Name"


Item = tuple[str, dict[str, Any]]  # An object's name and one of its records.
Getter = Callable[[Any], Any]


def standard(text: str) -> Field:
    mark = text[-1] if text[-1] in "!+~=" else ""
    name, kind, *more = text.removesuffix(mark).split(":")
    if kind == "reference":
        refers, relation = more[0].split(">")
        return Field(name, kind, refers=tuple(refers.split(",")), relation=relation, mark=mark)
    return Field(name, kind, int(more[0]) if more else 255, mark=mark)


def full(text: str) -> str | None:
    """A record Id's 18 characters, of its 15 or 18; None for a text that is no Id. The last three tell the others' case."""
    if not re.fullmatch(r"[A-Za-z0-9]{15}([A-Za-z0-9]{3})?", text):
        return None
    ends = "".join("ABCDEFGHIJKLMNOPQRSTUVWXYZ012345"[sum(1 << at for at, letter in enumerate(text[start:start + 5]) if "A" <= letter <= "Z")] for start in (0, 5, 10))
    return text[:15] + ends if text[15:].upper() in ("", ends) else None


def day_of(text: str) -> date | None:
    try:
        day = date.fromisoformat(text) if re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", text) else None
    except ValueError:
        return None
    return day if day and 1700 <= day.year <= 4000 else None


def zulu(at: datetime) -> str:
    return f"{at.astimezone(UTC):%Y-%m-%dT%H:%M:%SZ}"


def rounded(value: float, places: str) -> float:
    if not math.isfinite(value) or abs(value) >= 1e16:
        raise OverflowError
    exact = Decimal(str(value))
    near = exact.quantize(Decimal(places), ROUND_HALF_UP)
    return value if near == exact else float(near)


def fold(text: str) -> str:
    """A text as searches compare it: without case or accents."""
    return "".join(letter for letter in unicodedata.normalize("NFKD", text).casefold() if not unicodedata.combining(letter))


def distinct(values: list[str], where: str) -> None:
    if not values or len({value.casefold() for value in values}) < len(values) or any(value != value.strip() or not value for value in values):
        raise ValueError(f"{where} is empty, or has an empty value, or one twice but for its case")


ANY, ONE = object(), object()


def glob(pattern: list, text: str) -> bool:
    """Whether the whole of ``text`` fits a pattern of letters, ANY (any letters or none) and ONE (any one letter)."""
    at = read = 0
    star = back = -1
    while read < len(text):
        if at < len(pattern) and pattern[at] is ANY:
            star, back, at = at, read, at + 1
        elif at < len(pattern) and (pattern[at] is ONE or pattern[at] == text[read]):
            at, read = at + 1, read + 1
        elif star >= 0:
            back += 1
            at, read = star + 1, back
        else:
            return False
    return all(part is ANY for part in pattern[at:])


@dataclass
class Path:
    """A field as a query names it: the references to follow, and the field at their end."""

    steps: list[Field]
    field: Field

    @property
    def label(self) -> str:
        return ".".join([*(step.relation for step in self.steps), self.field.name])


@dataclass
class Range:
    """A date literal's days or times, from ``start`` to before ``end``."""

    start: str
    end: str


@dataclass
class Column:
    """What a query selects: a field, an aggregate (``function``) under ``name``, or the children ``query`` finds."""

    path: Path | None = None
    function: str = ""
    name: str = ""
    query: Any = None


@dataclass
class Query:
    object: str
    columns: list[Column]
    where: Getter = lambda item: True
    # For children: their relationship, and their field that names the parent.
    relation: str = ""
    link: str = ""
    # Whether it answers with groups; without ``group``, one of all the records.
    grouped: bool = False
    group: tuple[Path, ...] = ()
    having: Getter | None = None
    order: tuple[tuple[Getter, Field, bool, bool], ...] = ()
    limit: int | None = None
    offset: int = 0


TOKEN = re.compile(
    r"(?P<space>\s+)|(?P<string>'(?:[^'\\]|\\.)*')|(?P<datetime>\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d{1,3})?(?:Z|[+-]\d\d:?\d\d))|(?P<date>\d{4}-\d\d-\d\d)"
    r"|(?P<number>[+-]?\d{1,18}(?:\.\d{1,18})?(?![\w.]))|(?P<word>[A-Za-z_]\w*(?:\.[A-Za-z_]\w*)*(?::\d{1,9}(?!\w))?)|(?P<op><=|>=|!=|<>|[=<>(),])",
    re.ASCII | re.DOTALL,
)
ESCAPES = {"n": "\n", "r": "\r", "t": "\t", "b": "\b", "f": "\f", '"': '"', "'": "'", "\\": "\\"}
CLAUSES = ("FROM", "WHERE", "GROUP", "HAVING", "ORDER", "LIMIT", "OFFSET")
REFUSED = {
    "TYPEOF": "TYPEOF", "USING": "USING", "WITH": "WITH", "FOR": "FOR VIEW, FOR REFERENCE and FOR UPDATE", "UPDATE": "UPDATE", "SET": "SET OPTIONS", "ROLLUP": "GROUP BY ROLLUP", "CUBE": "GROUP BY CUBE",
    "INCLUDES": "INCLUDES (there are no multi-select picklists)", "EXCLUDES": "EXCLUDES (there are no multi-select picklists)",
}


class Parser:
    """Reads SOQL, and the clauses SOSL shares with it, into a Query."""

    def __init__(self, org: "Salesforce", text: str, code: str = "MALFORMED_QUERY") -> None:
        self.org, self.code, self.at = org, code, 0
        self.alias: set[str] = set()
        # The subqueries read so far in the WHERE being read.
        self.joins = 0
        self.tokens: list[tuple[str, str]] = []
        if len(text) > 100_000:
            raise fault(code, "the query is longer than 100,000 characters")
        read = 0
        while read < len(text):
            found = TOKEN.match(text, read)
            if not found:
                counted = text[read] == "*" and self.tokens[-1:] == [("op", "(")]
                hint = "; count records with COUNT(Id)" if counted else "; a text goes in single quotes, with \\' for a quote inside it" if text[read] in "'\"\\" else "; FIELDS(ALL) selects every field" if text[read] == "*" else ""
                raise fault(code, f"unexpected character at column {read + 1}, before {text[read:read + 20]!r}{hint}")
            if found.lastgroup != "space":
                self.tokens.append((found.lastgroup, found[0]))
            read = found.end()
        self.tokens.append(("end", "the end of the query"))

    # Tokens.

    def wrong(self, expected: str) -> ToolError:
        kind, text = self.tokens[self.at]
        if kind == "word" and text.upper() in REFUSED:
            return fault(self.code, f"{REFUSED[text.upper()]} is not supported here: leave it out")
        return fault(self.code, f"unexpected token: {text!r}, where {expected} should be")

    def peek(self, *words: str) -> bool:
        kind, text = self.tokens[self.at]
        return kind in ("word", "op") and text.upper() in words

    def take(self, *words: str) -> bool:
        """Reads ``words``, one after the other, if they come next."""
        coming = self.tokens[self.at:self.at + len(words)]
        if [(kind in ("word", "op"), text.upper()) for kind, text in coming] != [(True, word) for word in words]:
            return False
        self.at += len(words)
        return True

    def need(self, *words: str) -> None:
        if not self.take(*words):
            raise self.wrong(" ".join(words))

    def word(self, what: str) -> str:
        if self.tokens[self.at][0] != "word" or self.peek(*CLAUSES, *REFUSED):
            raise self.wrong(what)
        self.at += 1
        return self.tokens[self.at - 1][1]

    def named(self) -> str:
        """The alias that comes next, or nothing."""
        if self.peek("AS"):
            raise fault(self.code, "leave out AS: an alias follows directly, as in COUNT(Id) total")
        return self.word("an alias") if self.tokens[self.at][0] == "word" and not self.peek(*CLAUSES, *REFUSED) else ""

    def count(self) -> int:
        kind, text = self.tokens[self.at]
        if kind != "number" or not text.isdigit():
            raise self.wrong("a whole number")
        self.at += 1
        return int(text)

    # Clauses.

    def query(self, parent: str = "") -> Query:
        """A SELECT; with ``parent``, one of its children, in the outer query's field list."""
        self.need("SELECT")
        if self.peek("DISTINCT"):
            raise fault(self.code, "SELECT DISTINCT is not supported: use GROUP BY, as in SELECT Industry FROM Account GROUP BY Industry")
        start, depth = self.at, 0
        while depth or not self.peek("FROM"):
            depth += self.peek("(") - self.peek(")")
            if self.tokens[self.at][0] == "end" or depth < 0:
                raise self.wrong("FROM")
            self.at += 1
        ends = self.at
        self.at += 1
        source = self.word("an object's name")
        if parent:
            name = source.split(".")[-1]
            relation = next((key for key in CHILDREN[parent] if key.lower() == name.lower()), None)
            if not relation:
                raise fault("INVALID_TYPE", f"Didn't understand relationship '{name}' in FROM part of query call. {parent} has: {', '.join(CHILDREN[parent]) or 'none'}.")
            query = Query(CHILDREN[parent][relation][0], [], relation=relation, link=CHILDREN[parent][relation][1])
        else:
            query = Query(self.org.object(source), [])
        self.alias = alias = {query.object.lower(), source.lower(), self.named().lower()}
        if self.peek(","):
            raise fault(self.code, "FROM takes one object here: name a parent's fields as Account.Name")
        rest, self.at = self.at, start
        while True:
            query.columns += self.column(query.object, parent)
            self.alias = alias
            if not self.take(","):
                break
        if self.at != ends:
            raise self.wrong("a comma or FROM")
        if not query.columns:
            raise fault(self.code, f"FIELDS(CUSTOM) must result in at least one field, and {query.object} has no custom fields: name its fields, or use FIELDS(ALL)")
        self.at = rest
        self.tail(query, grouping=not parent)
        self.whole(query, parent)
        return query

    def column(self, name: str, parent: str) -> list[Column]:
        if self.take("("):
            if parent:
                raise fault(self.code, "a subquery inside a subquery is not supported here: query the child object itself")
            query = self.query(name)
            self.need(")")
            return [Column(query=query)]
        text = self.word("a field")
        if not self.take("("):
            return [Column(self.path(name, text), name=self.named())]
        function = text.upper()
        if function == "FIELDS":
            which = self.word("ALL, STANDARD or CUSTOM").upper()
            if which not in ("ALL", "STANDARD", "CUSTOM"):
                raise fault(self.code, f"FIELDS() takes ALL, STANDARD or CUSTOM, not {which}")
            self.need(")")
            return [Column(Path([], field)) for field in self.org.fields[name].values() if which == "ALL" or field.name.endswith("__c") == (which == "CUSTOM")]
        if function == "COUNT" and self.take(")"):
            return [Column(function="COUNT()")]
        path = self.aggregated(name, function)
        return [Column(path, function, self.named())]

    def aggregated(self, name: str, function: str) -> Path:
        """What an aggregate is of, its ( already read."""
        if function not in AGGREGATES:
            raise fault(self.code, f"the function {function}() is not supported here, only {', '.join(AGGREGATES)} and FIELDS(). Filter dates with literals such as THIS_MONTH, or with >= and <.")
        if self.peek("DISTINCT"):
            raise fault(self.code, "DISTINCT is not supported: use COUNT_DISTINCT(Industry)")
        path = self.path(name, self.word("a field"))
        self.need(")")
        if path.field.type == "boolean" or path.field.length == LONGEST or function in ("SUM", "AVG") and path.field.type not in NUMBERS:
            raise fault(self.code, f"field {path.label} does not support aggregate operator {function}")
        return path

    def tail(self, query: Query, grouping: bool = True) -> None:
        """WHERE and what follows it."""
        if self.take("WHERE"):
            outer, self.joins = self.joins, 0
            query.where = self.condition(query)
            self.joins = outer
        query.grouped = any(column.function and column.function != "COUNT()" for column in query.columns)
        if grouping and self.take("GROUP", "BY"):
            query.grouped = True
            while True:
                path = self.path(query.object, self.word("a field"))
                if self.take("("):
                    raise fault(self.code, f"the function {path.label}() is not supported here")
                if path.field.type in ("currency", "double", "percent", "datetime") or path.field.length == LONGEST:
                    raise fault(self.code, f"field '{path.label}' can not be grouped in a query call")
                query.group += (path,)
                if not self.take(","):
                    break
            if self.take("HAVING"):
                query.having = self.condition(query, grouped=True)
        if self.take("ORDER", "BY"):
            while True:
                getter, field = self.operand(query, query.grouped)
                if field.length == LONGEST:
                    raise fault(self.code, f"field '{field.name}' can not be sorted in a query call")
                down = self.take("DESC")
                if not down:
                    self.take("ASC")
                last = self.take("NULLS", "LAST")
                if not last:
                    self.take("NULLS", "FIRST")
                # NULLS LAST does nothing for a reference.
                query.order += ((getter, field, down, last and field.type != "reference"),)
                if not self.take(","):
                    break
        if self.take("LIMIT"):
            query.limit = self.count()
        if self.peek("OFFSET") and self.code == "MALFORMED_SEARCH":
            raise fault(self.code, "OFFSET is not supported in a search: use LIMIT, or WHERE in RETURNING")
        if self.take("OFFSET"):
            query.offset = self.count()
            if query.offset > FARTHEST:
                raise fault("NUMBER_OUTSIDE_VALID_RANGE", f"Maximum SOQL offset allowed is {FARTHEST}")

    def whole(self, query: Query, parent: str) -> None:
        """Refuses clauses that do not go together, and names the aggregates that have no alias."""
        names = [column.query.relation if column.query else column.path.label for column in query.columns if not column.function]
        if twice := next((name for name in names if names.count(name) > 1), None):
            raise fault("INVALID_FIELD", f"duplicate field selected: {twice}")
        if any(column.function == "COUNT()" for column in query.columns) and (len(query.columns) > 1 or query.grouped or query.order or parent):
            raise fault(self.code, "COUNT() must be the only element in the SELECT list, without GROUP BY or ORDER BY: use COUNT(Id)")
        if not query.grouped:
            if named := next((column.name for column in query.columns if column.name), None):
                raise fault(self.code, f"unexpected token: {named!r}. A field has an alias only with GROUP BY; a comma goes between fields.")
            return
        if parent or any(column.query for column in query.columns):
            raise fault(self.code, "aggregates and GROUP BY cannot be used with a subquery of child records: query the child object itself")
        if query.limit is not None and not query.group:
            raise fault(self.code, "LIMIT cannot be used with an aggregate without GROUP BY: leave LIMIT out")
        unnamed = 0
        for column in query.columns:
            if not column.function:
                self.group_field(query, column.path)
                column.name = column.name or column.path.field.name
            elif not column.name:
                column.name, unnamed = f"expr{unnamed}", unnamed + 1
        if len({column.name.lower() for column in query.columns}) < len(query.columns):
            raise fault(self.code, "duplicate alias: give each column a different alias")

    def group_field(self, query: Query, path: Path) -> None:
        if path.label not in [group.label for group in query.group]:
            raise fault(self.code, f"Field must be grouped or aggregated: {path.label}")

    # Fields and conditions.

    def path(self, name: str, text: str) -> Path:
        *parts, last = text.split(".")
        if parts and parts[0].lower() in self.alias:
            parts = parts[1:]
        if len(parts) > 5:
            raise fault(self.code, f"{text}: no more than five parents can be followed")
        steps = []
        for part in parts:
            steps.append(self.org.relation(name, part))
            name = steps[-1].nameable
        return Path(steps, self.org.field(name, last))

    def operand(self, query: Query, grouped: bool = False) -> tuple[Getter, Field]:
        """A field a condition or an order names, or, of groups, also an aggregate."""
        text = self.word("a field")
        if self.take("("):
            if not grouped:
                raise fault(self.code, f"{text}() cannot be used here: filter dates with literals such as THIS_MONTH, and aggregates in HAVING")
            if text.upper() == "COUNT" and self.take(")"):
                return len, Field("COUNT()", "int")
            path = self.aggregated(query.object, text.upper())
            kind = "int" if text.upper().startswith("COUNT") else "double" if text.upper() == "AVG" else path.field.type
            return lambda group: self.org.aggregate(text.upper(), path, group), Field(path.label, kind, values=path.field.values)
        if grouped:
            named = next((column for column in query.columns if column.function and column.name.lower() == text.lower()), None)
            if named:
                return lambda group: self.org.aggregate(named.function, named.path, group), Field(text, "int" if named.function.startswith("COUNT") else "double" if named.function == "AVG" else named.path.field.type, values=named.path.field.values)
        path = self.path(query.object, text)
        if grouped:
            self.group_field(query, path)
            return lambda group: self.org.follow(group[0], path), path.field
        return lambda item: self.org.follow(item, path), path.field

    def condition(self, query: Query, grouped: bool = False, depth: int = 0) -> Getter:
        if depth > DEEPEST:
            raise fault(self.code, f"conditions are nested more than {DEEPEST} deep")
        parts, joined, denied, joins = [], "", False, self.joins
        while True:
            if self.take("NOT"):
                denied = True
                parts.append(self.negated(query, grouped, depth))
            else:
                parts.append(self.term(query, grouped, depth))
            for joiner in ("AND", "OR"):
                if self.peek(joiner) and joined not in ("", joiner):
                    raise fault(self.code, f"unexpected token: {joiner}. Put parentheses round each part when AND and OR are mixed.")
            if not self.peek("AND", "OR"):
                break
            joined = self.word("AND or OR").upper()
        if denied and joined:
            raise fault(self.code, "put parentheses round NOT and its condition when it is beside AND or OR: (NOT Name LIKE 'A%')")
        if self.joins > joins and (denied or joined == "OR"):
            raise fault(self.code, "a subquery cannot be inside NOT, or beside OR: write NOT IN (SELECT ...), or run two queries")
        return (lambda item: any(part(item) for part in parts)) if joined == "OR" else (lambda item: all(part(item) for part in parts))

    def negated(self, query: Query, grouped: bool, depth: int) -> Getter:
        inner = self.term(query, grouped, depth)
        return lambda item: not inner(item)

    def term(self, query: Query, grouped: bool, depth: int) -> Getter:
        if self.take("("):
            inner = self.condition(query, grouped, depth + 1)
            self.need(")")
            return inner
        named = self.tokens[self.at][1]
        getter, field = self.operand(query, grouped)
        if field.length == LONGEST:
            raise fault("INVALID_FIELD", f"field '{field.name}' can not be filtered in a query call: use the find tool to search it")
        if self.take("LIKE"):
            kind, text = self.tokens[self.at]
            if field.type not in TEXTS or kind != "string":
                raise fault("INVALID_QUERY_FILTER_OPERATOR", f"LIKE takes a field that is a text, and a text in single quotes: {field.name} is of type {field.type}")
            self.at += 1
            pattern = [letter.lower() if isinstance(letter, str) else letter for letter in self.letters(text, like=True)]
            return lambda item: (value := getter(item)) is not None and glob(pattern, value.lower())
        denied = self.take("NOT", "IN")
        if denied or self.take("IN"):
            self.need("(")
            if self.peek("SELECT"):
                values = self.subquery(self.left(query, grouped, named, field))
            else:
                values = {self.literal(field)}
                while self.take(","):
                    values.add(self.literal(field))
            self.need(")")
            return lambda item: (self.plain(field, getter(item)) in values) != denied
        for sign in ("=", "!=", "<=", "<", ">=", ">"):
            if self.take(sign):
                return self.compare(getter, field, sign, self.literal(field, ranges=True))
        if self.peek("<>"):
            raise fault(self.code, "<> is not supported: use !=")
        raise self.wrong("one of = != < <= > >= LIKE IN NOT IN")

    def compare(self, getter: Getter, field: Field, sign: str, literal: Any) -> Getter:
        if sign not in ("=", "!=") and (literal is None or field.type == "boolean"):
            raise fault("INVALID_QUERY_FILTER_OPERATOR", f"{sign} cannot be used on {field.name}: only = and != can, with {'null' if literal is None else 'type ' + field.type}")
        start, end = (literal.start, literal.end) if isinstance(literal, Range) else (literal, None)

        def holds(item: Any) -> bool:
            value = self.plain(field, getter(item))
            if sign in ("=", "!="):
                same = value == start if end is None else value is not None and start <= value < end
                return same == (sign == "=")
            if value is None:
                return False
            if sign in ("<", ">="):
                return (value < start) == (sign == "<")
            # After a range is from its end on.
            return (value > start if end is None else value >= end) == (sign == ">")

        return holds

    def plain(self, field: Field, value: Any) -> Any:
        """A value as conditions compare it."""
        return value.casefold() if isinstance(value, str) and field.type in TEXTS else value

    def left(self, query: Query, grouped: bool, text: str, field: Field) -> tuple[str, ...]:
        """The objects the field before IN (SELECT ...) refers to."""
        if grouped or field.type not in ("id", "reference") or self.path(query.object, text).steps:
            raise fault(self.code, "IN takes a subquery only in WHERE, for an Id field of the object itself, without a dot: AccountId, not Account.Id")
        return field.refers or (query.object,)

    def subquery(self, about: tuple[str, ...]) -> set[str | None]:
        """The Ids that (SELECT field FROM object WHERE ...) finds, a field that refers to one of the objects ``about``."""
        self.joins += 1
        joins, alias = self.joins, self.alias
        if joins > 2:
            raise fault(self.code, "a WHERE can have at most two subqueries, and a subquery none of its own")
        self.need("SELECT")
        text = self.word("an Id field")
        self.need("FROM")
        name = self.org.object(self.word("an object's name"))
        self.alias = {name.lower(), self.named().lower()}
        path = self.path(name, text)
        if name == "Task" or name.lower() in alias:
            raise fault(self.code, f"{name} cannot be queried in this subquery: run it as a query of its own and list the Ids")
        if path.steps or path.field.type not in ("id", "reference"):
            raise fault(self.code, f"The selected field in the subquery must be an Id of the object itself, without a dot, not {text}")
        if not set(path.field.refers or (name,)) & set(about):
            raise fault(self.code, f"The selected field in the subquery must refer to {' or '.join(about)}, as the field before IN does: {text} of {name} refers to {' or '.join(path.field.refers or (name,))}")
        query = Query(name, [])
        if self.peek("WHERE"):
            self.at += 1
            self.joins = 2
            query.where = self.condition(query)
            self.joins = joins
        self.alias = alias
        return {self.org.follow(item, path) for item in self.org.found(query)} - {None}

    def letters(self, text: str, like: bool = False) -> list:
        """The letters of a quoted text; of a pattern (``like``), ANY for % and ONE for _."""
        found, at = [], 1
        while at < len(text) - 1:
            letter = text[at]
            if letter == "\\":
                at += 1
                letter = text[at]
                if not (like and letter in "%_"):
                    if letter.lower() not in ESCAPES:
                        raise fault(self.code, f"invalid escape sequence \\{letter}: a backslash is written \\\\, and any other letter as itself")
                    letter = ESCAPES[letter.lower()]
            elif like and letter in "%_":
                letter = ANY if letter == "%" else ONE
            found.append(letter)
            at += 1
        return found

    def literal(self, field: Field, ranges: bool = False) -> Any:
        """The value a field is compared with, as ``plain`` gives them."""
        kind, text = self.tokens[self.at]
        self.at += 1
        if kind == "word" and text.upper() == "NULL":
            return False if field.type == "boolean" else None
        if kind == "string" and field.type in TEXTS:
            return "".join(self.letters(text)).casefold()
        if kind == "string" and field.type in ("id", "reference"):
            if not (known := full("".join(self.letters(text)))):
                raise fault("INVALID_QUERY_FILTER_OPERATOR", f"invalid ID field: {text}. An Id has 15 or 18 letters and digits.")
            return known
        if kind == "number" and field.type in NUMBERS:
            return float(text) if "." in text else int(text)
        if kind == "word" and field.type == "boolean" and text.upper() in ("TRUE", "FALSE"):
            return text.upper() == "TRUE"
        if kind == "date" and field.type == "date" and day_of(text):
            return text
        if kind == "datetime" and field.type == "datetime" and day_of(text[:10]):
            try:
                return zulu(datetime.fromisoformat(text))
            except (ValueError, OverflowError):
                pass
        if kind == "word" and field.type in ("date", "datetime"):
            if not ranges:
                raise fault(self.code, f"{text} cannot be used in IN: use = or OR")
            if span := self.org.range(text.upper(), field.type):
                return span
        expected = {
            **dict.fromkeys(("id", "reference", *TEXTS), "a text in single quotes"), **dict.fromkeys(NUMBERS, "a number, without quotes"), "boolean": "TRUE or FALSE, without quotes",
            "date": "a date such as 2026-01-31 or a literal such as THIS_MONTH, without quotes", "datetime": "a time such as 2026-01-31T00:00:00Z or a literal such as THIS_MONTH, without quotes",
        }
        raise fault("INVALID_FIELD", f"value of filter criterion for field '{field.name}' must be of type {field.type}: {expected[field.type]}, not {text}")


class Search:
    """What stands between the braces of FIND {...}: ``ways``, each a list of terms a record must all have. A term is the
    patterns that must follow one another."""

    def __init__(self, text: str) -> None:
        if len(text) > 4000:
            raise self.wrong("the search is longer than 4,000 characters")
        self.ways: list[list[list[list]]] = [[]]
        at, joiner = 0, "OR"
        while at < len(text):
            if text[at].isspace():
                at += 1
                continue
            quoted = text[at] == '"'
            at += quoted
            letters: list = []
            while at < len(text) and (text[at] != '"' if quoted else not (text[at].isspace() or text[at] == '"')):
                if text[at] == "\\" and at + 1 < len(text):
                    at += 1
                    letters.append(text[at])
                elif text[at] in "*?":
                    letters.append(ANY if text[at] == "*" else ONE)
                elif text[at] in "()":
                    raise self.wrong("parentheses are not supported here: make one search for each part, or write \\( for the character")
                elif text[at] in "&|!{}[]^~:\\'+-":
                    raise self.wrong(f"{text[at]} is a reserved character: write \\{text[at]}")
                else:
                    letters.append(text[at])
                at += 1
            if quoted and at == len(text):
                raise self.wrong('a phrase has no closing "')
            at += quoted
            word = "".join(part for part in letters if isinstance(part, str)).upper()
            if quoted or word not in ("AND", "OR", "NOT") or len(word) < len(letters):
                self.ways[-1].append(self.patterns(letters))
                joiner = ""
            elif word == "NOT":
                raise self.wrong("AND NOT is not supported here: leave the others out with WHERE in RETURNING")
            elif joiner:
                break
            else:
                joiner = word
                if word == "OR":
                    self.ways.append([])
        if joiner:
            raise self.wrong("a term is missing: put a word that is itself AND, OR or NOT in double quotes")
        self.terms = [term for way in self.ways for term in way]

    def wrong(self, message: str) -> ToolError:
        return fault("MALFORMED_SEARCH", message)

    def patterns(self, letters: list) -> list[list]:
        words: list[list] = [[]]
        for letter in letters:
            for part in fold(letter) if isinstance(letter, str) else [letter]:
                if isinstance(part, str) and not part.isalnum():
                    words.append([])
                else:
                    words[-1].append(part)
        words = [word for word in words if word]
        if not words or any(word[0] in (ANY, ONE) for word in words) or len(words) == len(words[0]) == 1:
            raise self.wrong("each term must have at least two letters or digits, and wildcards only in its middle or at its end")
        return words


def within(term: list[list], text: str, digits: bool) -> bool:
    """Whether ``text`` has the words of ``term``, one after the other. A phone number is also its digits together."""
    words = re.sub(r"[^\w]|_", " ", fold(text)).split()
    if any(all(glob(pattern, word) for pattern, word in zip(term, words[at:], strict=False)) for at in range(len(words) - len(term) + 1)):
        return True
    joined = "".join(letter for letter in text if letter.isdigit())
    return digits and len(term) == 1 and (glob(term[0], joined) or len(joined) > 10 and glob(term[0], joined[-10:]))


class Salesforce(App):
    def check_state(self) -> None:
        if found := problem(DATA, self.state, "the data", {}):
            raise ValueError(found)
        try:
            self.build()
            for item in self.index.values():
                self.check_values(item)
            self.derive()
            for item in self.index.values():
                self.check_record(item)
        except ToolError as error:
            raise ValueError(f"the data: {error}") from error

    def build(self) -> None:
        """What is derived from ``state``: the fields, the picklists, the records by Id, now."""
        lists, custom = PICKLISTS | self.state.get("picklists", {}), self.state.get("custom_fields", {})
        self.lists: dict[tuple[str, str], dict[str, dict]] = {}
        for key, values in lists.items():
            self.lists[tuple(key.split("."))] = {entry["value"]: entry for entry in values}
            distinct([entry["value"] for entry in values], f"the picklist {key}")
            if extra := {what for entry in values for what in entry} - {"value", "default"} - SAYS.get(key, set()):
                raise ValueError(f"a value of the picklist {key} has no {', '.join(sorted(extra))}")
            defaults = [entry for entry in values if entry.get("default")]
            if len(defaults) > 1 or key in (*GIVEN, "Task.Status", "Task.Priority") and not defaults or any(entry.get("converted") for entry in defaults):
                raise ValueError(f"the picklist {key} must have one default, and not a converted status")
        for key in GIVEN:
            if key not in lists and self.state["records"].get(key.split(".")[0]):
                raise ValueError(f"the data has records of {key.split('.')[0]}, so its picklists must give {key}")
        forecasts = self.lists["Opportunity", "ForecastCategoryName"]
        for value, entry in self.lists["Opportunity", "StageName"].items():
            if "probability" not in entry or entry.get("forecast") not in forecasts or entry.get("won") and not entry.get("closed"):
                raise ValueError(f"the stage {value} needs a probability and a forecast category, and closed when it is won")
        self.fields: dict[str, dict[str, Field]] = {}
        for name, text in FIELDS.items():
            fields = [standard(part) for part in text.split()]
            fields = [Field(**{**vars(field), "values": tuple(self.lists.get((name, field.name), ()))}) if field.type == "picklist" else field for field in fields]
            for extra in custom.get(name, []):
                if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*__c", extra["name"], re.ASCII) or bool(extra.get("values")) != (extra["type"] == "picklist"):
                    raise ValueError(f"{name}'s custom field {extra['name']}: its name must end in __c, and a picklist, and nothing else, has values")
                if extra["type"] == "picklist":
                    distinct(extra["values"], f"the picklist {name}.{extra['name']}")
                fields.append(Field(extra["name"], extra["type"], label=extra.get("label", ""), values=tuple(extra.get("values", []))))
            self.fields[name] = {field.name.lower(): field for field in fields}
            if len(self.fields[name]) < len(fields):
                raise ValueError(f"{name} has a custom field twice")
        self.index: dict[str, Item] = {}
        for name, records in self.state["records"].items():
            for record in records:
                known = record.get("Id")
                if not isinstance(known, str) or full(known) != known or known[:3] != PREFIXES[name]:
                    raise ValueError(f"{known!r} is not the Id of a record of {name}: 18 letters and digits from {PREFIXES[name]}, the last three as the others' case says{f' ({full(known[:15])})' if isinstance(known, str) and full(known[:15]) else ''}")
                if known in self.index:
                    raise ValueError(f"two records have the Id {known}")
                self.index[known] = (name, record)
        if self.index.get(self.state["user"], ("",))[0] != "User" or not self.index[self.state["user"]][1].get("IsActive", True):
            raise ValueError("user is not the Id of an active User")
        names = [str(record.get("Username")).lower() for record in self.state["records"]["User"]]
        if len(set(names)) < len(names):
            raise ValueError("two users have one Username")
        for record in self.state["records"]["User"]:
            try:
                ZoneInfo(record.get("TimeZoneSidKey"))
            except (KeyError, ValueError, OSError, TypeError, AttributeError) as error:
                raise ValueError(f"the user {record['Id']}'s TimeZoneSidKey is not an IANA time zone") from error
        self.zone = ZoneInfo(self.index[self.state["user"]][1]["TimeZoneSidKey"])
        self.now = zulu(datetime.combine(self.today, time(), self.zone))

    def derive(self) -> None:
        """The due date of the last closed task about each record."""
        self.activity: dict[str, str] = {}
        for _, task in [item for item in self.index.values() if item[0] == "Task"]:
            if "ActivityDate" in task and self.lists["Task", "Status"].get(task.get("Status"), {}).get("closed"):
                for about in {task.get("WhoId"), task.get("WhatId"), self.get(("Task", task), "AccountId")} - {None}:
                    self.activity[about] = max(self.activity.get(about, ""), task["ActivityDate"])

    def check_values(self, item: Item) -> None:
        """A fault when a record of the data has a field it cannot have, or a value the field would not keep."""
        name, record = item
        where = f"{name} {record['Id']}"
        for key, value in record.items():
            field = self.fields[name].get(key.lower())
            if not field or field.name != key or field.mark == "=" or value is None:
                raise ValueError(f"{where} has {key}, which the data cannot give a record of {name}, or which is empty")
            if (cleaned := self.clean(name, field, value)) != value or isinstance(cleaned, bool) != isinstance(value, bool):
                raise ValueError(f"{where}: {key} would be kept as {cleaned!r}, not {value!r}")
        self.check_rules(item)

    def check_record(self, item: Item) -> None:
        """A fault when a record's fields, each a good one, are not together as the tools could leave them."""
        name, record = item
        where = f"{name} {record['Id']}"
        times = [record.get(key, record.get("CreatedDate", "")) for key in ("CreatedDate", "ClosedDate", "CompletedDateTime", "LastModifiedDate")]
        if name != "User" and ("OwnerId" not in record or "CreatedDate" not in record) or min(times) < times[0] or max(times[-1], times[1], times[2], record.get("LastViewedDate", "")) > self.now:
            raise ValueError(f"{where} needs an OwnerId and a CreatedDate, no other time before that, and none after {self.now}")
        if name == "Case":
            numbers = [other.get("CaseNumber") for other in self.state["records"]["Case"]]
            if not re.fullmatch(r"[0-9]{8}", record.get("CaseNumber", "")) or numbers.count(record["CaseNumber"]) > 1:
                raise ValueError(f"{where} needs a CaseNumber of 8 digits of its own")
        for key, kind in (("ClosedDate", "Case"), ("CompletedDateTime", "Task")):
            if name == kind and (key in record) != self.get(item, "IsClosed"):
                raise ValueError(f"{where} must have a {key} if its status is a closed one, and only then")
        if name == "Lead":
            converted = self.lists["Lead", "Status"][record["Status"]].get("converted", False)
            if converted != record.get("IsConverted", False) or converted != ("ConvertedDate" in record) or not converted and any(key.startswith("Converted") for key in record):
                raise ValueError(f"{where} must have a converted Status, IsConverted and ConvertedDate together, or none of the Converted fields")
            if record.get("ConvertedDate", "") > self.today.isoformat():
                raise ValueError(f"{where} was converted after today")

    def check_rules(self, item: Item) -> None:
        """A fault when a record, of the data or as a call would leave it, breaks a rule between its fields."""
        name, record = item
        if missing := [field.name for field in self.fields[name].values() if field.mark == "!" and field.name not in record]:
            raise fault("REQUIRED_FIELD_MISSING", f"Required fields are missing: [{', '.join(missing)}]", *missing)
        if name == "Task" and "WhatId" in record and record.get("WhoId", "").startswith(PREFIXES["Lead"]):
            raise fault("FIELD_INTEGRITY_EXCEPTION", "Related To ID: a task whose WhoId is a lead cannot have a WhatId", "WhatId")
        for field in self.fields[name].values():
            if name not in field.refers:
                continue
            above, seen = record.get(field.name), set()
            while above and above not in seen:
                if above == record["Id"]:
                    raise fault("CIRCULAR_DEPENDENCY", f"{field.name}: {record['Id']} would be its own ancestor", field.name)
                seen.add(above)
                above = self.index[above][1].get(field.name)

    def clean(self, name: str, field: Field, value: Any) -> Any:
        """A field's value as Salesforce keeps it, None for an empty one, or a fault."""

        def wrong(expected: str) -> ToolError:
            return fault("INVALID_TYPE_ON_FIELD_IN_RECORD", f"{field.name}: must be {expected}, not {json.dumps(value, ensure_ascii=False)[:100]}", field.name)

        if field.type == "boolean":
            if not isinstance(value, bool):
                raise wrong("true or false")
            return value
        if value is None:
            return None
        if field.type in NUMBERS:
            if isinstance(value, bool) or not isinstance(value, int | float):
                raise wrong("a number, without quotes, commas or signs of a currency")
            try:
                kept = value if field.type == "double" and math.isfinite(value) and abs(value) < 1e16 else rounded(value, "0.01" if field.type == "currency" else "1")
            except OverflowError:
                raise fault("NUMBER_OUTSIDE_VALID_RANGE", f"{field.name}: value outside of valid range on numeric field", field.name) from None
            if field.type == "int" and kept != value:
                raise wrong("a whole number")
            if field.type == "int" and not 0 <= kept <= 99_999_999 or field.name == "Probability" and not 0 <= kept <= 100:
                raise fault("NUMBER_OUTSIDE_VALID_RANGE", f"{field.name}: value outside of valid range on numeric field: {value}", field.name)
            return int(kept) if field.type == "int" else kept
        if not isinstance(value, str):
            raise wrong("a text")
        value = value.strip()
        if not value:
            return None
        if field.type == "date":
            if not day_of(value):
                raise wrong("a date such as 2026-01-31")
        elif field.type == "datetime":
            if not re.fullmatch(r"[0-9-]{10}T([01][0-9]|2[0-3]):[0-5][0-9]:[0-5][0-9]Z", value) or not day_of(value[:10]):
                raise wrong("a time such as 2026-01-31T09:30:00Z")
        elif field.type in ("id", "reference"):
            known = full(value)
            if not known or field.refers and known[:3] not in [PREFIXES[other] for other in field.refers]:
                raise fault("MALFORMED_ID", f"{field.name}: id value of incorrect type: {value[:100]}. It takes the Id of a record of {' or '.join(field.refers) or name}.", field.name)
            if known not in self.index:
                raise fault("INVALID_CROSS_REFERENCE_KEY", f"{field.name}: there is no record {known}: invalid cross reference id", field.name)
            return known
        elif field.type == "picklist":
            if value not in field.values:
                raise fault("INVALID_OR_NULL_FOR_RESTRICTED_PICKLIST", f"{field.name}: bad value for restricted picklist field: {value[:100]}. It takes one of: {'; '.join(field.values)}", field.name)
        elif len(value) > field.length:
            raise fault("STRING_TOO_LONG", f"{field.name}: data value too large: {len(value)} characters (max length={field.length})", field.name)
        elif field.type == "email" and not re.fullmatch(r"[^\s@<>(),;:\"\[\]\\]+@[^\s@<>(),;:\"\[\]\\.]+(\.[^\s@<>(),;:\"\[\]\\.]+)+", value):
            raise fault("INVALID_EMAIL_ADDRESS", f"{field.name}: invalid email address: {value}", field.name)
        return value

    # Reading.

    def object(self, name: str) -> str:
        found = next((known for known in PREFIXES if known.lower() == name.lower()), None)
        if not found:
            raise fault("INVALID_TYPE", f"sObject type '{name[:100]}' is not supported. There are: {', '.join(PREFIXES)}.")
        return found

    def field(self, name: str, text: str) -> Field:
        if not (found := self.fields[name].get(text.lower())):
            about = f"A task's Who or What has {', '.join(field.name for field in self.fields[name].values())}: query the object itself for more" if name == "Name" else f"getObjectSchema with object-name {name} lists its fields"
            raise fault("INVALID_FIELD", f"No such column '{text[:100]}' on entity '{name}'. {about}.")
        return found

    def relation(self, name: str, text: str) -> Field:
        found = next((field for field in self.fields[name].values() if field.relation and field.relation.lower() == text.lower()), None)
        if not found:
            known = ", ".join(field.relation for field in self.fields[name].values() if field.relation)
            raise fault("INVALID_FIELD", f"Didn't understand relationship '{text[:100]}' in field path. From {name} to a parent there are: {known or 'none'}.")
        return found

    def record(self, name: str, text: str) -> Item:
        """The record of the object ``name`` with the Id ``text``."""
        known = full(text.strip())
        if not known or known[:3] != PREFIXES[name]:
            raise fault("MALFORMED_ID", f"{name} ID: id value of incorrect type: {text[:100]}", "Id")
        if known not in self.index:
            raise fault("NOT_FOUND", f"There is no {name} with the Id {known}: it may have been deleted")
        return self.index[known]

    def get(self, item: Item, field: str) -> Any:
        """A field's value, also when it is implied; None when it is empty."""
        name, record = item
        if field in record:
            return record[field]
        if field in ("SystemModstamp", "LastModifiedDate"):
            return record.get("LastModifiedDate", record.get("CreatedDate"))
        if field == "LastModifiedById":
            return self.get(item, "CreatedById")
        if field == "CreatedById":
            return record.get("OwnerId")
        if field == "LastActivityDate":
            return self.activity.get(record["Id"])
        if field == "Name":
            return " ".join(record[part] for part in ("FirstName", "LastName") if part in record)
        if field == "IsActive":
            return True
        if name == "Opportunity":
            entry = self.lists[name, "StageName"][record["StageName"]]
            if field in ("IsClosed", "IsWon"):
                return entry.get(field[2:].lower(), False)
            if field == "Probability":
                return entry["probability"]
            if field == "ForecastCategoryName":
                return entry["forecast"]
            if field == "ExpectedRevenue" and "Amount" in record:
                return rounded(float(Decimal(str(record["Amount"])) * Decimal(str(self.get(item, "Probability"))) / 100), "0.01")
        if name in ("Case", "Task") and field == "IsClosed":
            return self.lists[name, "Status"][record["Status"]].get("closed", False)
        if field == "IsHighPriority":
            return self.lists[name, "Priority"][record["Priority"]].get("high", False)
        if field in ("ContactEmail", "ContactPhone") and "ContactId" in record:
            return self.index[record["ContactId"]][1].get(field.removeprefix("Contact"))
        if name == "Task" and field == "AccountId":
            what, who = self.index.get(record.get("WhatId")), self.index.get(record.get("WhoId"))
            if what and what[0] != "Case":
                return what[1]["Id"] if what[0] == "Account" else what[1].get("AccountId")
            return who[1].get("AccountId") if who else None
        return False if self.fields[name][field.lower()].type == "boolean" else None

    def follow(self, item: Item, path: Path) -> Any:
        for step in path.steps:
            item = self.index.get(self.get(item, step.name))
            if not item:
                return False if path.field.type == "boolean" else None
            if step.nameable == "Name":
                if path.field.name in ("Name", "Type"):
                    return item[0] if path.field.name == "Type" else self.get(item, TITLE[item[0]])
                return item[1].get(path.field.name)
        return self.get(item, path.field.name)

    def range(self, text: str, kind: str) -> Range | None:
        """The days or times a date literal names, or None for a text that is no literal."""
        name, _, number = text.partition(":")
        count = int(number) if number else 0
        found = re.fullmatch(r"(LAST|NEXT|THIS)_(WEEK|MONTH|QUARTER|YEAR)|(LAST|NEXT)_N_(DAY|WEEK|MONTH|QUARTER|YEAR)S|N_(DAY|WEEK|MONTH|QUARTER|YEAR)S_AGO", name)
        if "FISCAL" in name:
            raise fault("MALFORMED_QUERY", f"fiscal date literals are not supported here: use the calendar's, such as {name.replace('FISCAL_', '')}")
        fixed = {"YESTERDAY": (-1, 0), "TODAY": (0, 1), "TOMORROW": (1, 2), "LAST_90_DAYS": (-90, 1), "NEXT_90_DAYS": (1, 91)}
        if not number and name in fixed:
            unit, (first, last) = "DAY", fixed[name]
        elif not found or bool(number) != ("N_" in name):
            return None
        elif unit := found[2]:
            first = {"LAST": -1, "THIS": 0, "NEXT": 1}[found[1]]
            last = first + 1
        elif unit := found[4]:
            # LAST_N_DAYS has today in it, the other units not the current one.
            first, last = (1, count + 1) if found[3] == "NEXT" else (-count, int(unit == "DAY"))
        else:
            unit, first, last = found[5], -count, 1 - count
        try:
            start, end = self.unit(unit, first), self.unit(unit, last)
            if kind == "date":
                return Range(start.isoformat(), end.isoformat())
            return Range(*(zulu(datetime.combine(day, time(), self.zone)) for day in (start, end)))
        except (ValueError, OverflowError):
            raise fault("INVALID_QUERY_FILTER_OPERATOR", f"{text} is out of the range of dates, 1700 to 4000") from None

    def unit(self, unit: str, steps: int) -> date:
        """The first day of the week, month, quarter or year ``steps`` after the one today is in."""
        if unit in ("DAY", "WEEK"):
            day = self.today - timedelta(days=(self.today.weekday() + 1) % 7 if unit == "WEEK" else 0) + timedelta(days=steps * (7 if unit == "WEEK" else 1))
        else:
            size = {"MONTH": 1, "QUARTER": 3, "YEAR": 12}[unit]
            months = ((self.today.year * 12 + self.today.month - 1) // size + steps) * size
            day = date(months // 12, months % 12 + 1, 1)
        if not 1700 <= day.year <= 4000:
            raise ValueError
        return day

    def aggregate(self, function: str, path: Path, group: list[Item]) -> Any:
        values = [value for item in group if (value := self.follow(item, path)) is not None]
        if function == "COUNT":
            return len(values)
        if function == "COUNT_DISTINCT":
            return len(set(values))
        if not values:
            return None
        if function in ("MIN", "MAX"):
            return (min if function == "MIN" else max)(values, key=lambda value: self.rank(path.field, value))
        total = sum((Decimal(str(value)) for value in values), Decimal(0))
        return float(total / len(values)) if function == "AVG" else int(total) if path.field.type == "int" else float(total)

    def rank(self, field: Field, value: Any) -> Any:
        """What a value sorts by."""
        return field.values.index(value) if value in field.values else value.upper() if field.type in TEXTS else value

    def found(self, query: Query, among: list[Item] | None = None) -> list[Any]:
        """The records a query finds, or its groups, in order, before LIMIT and OFFSET."""
        records = sorted((item for item in self.index.values() if item[0] == query.object), key=lambda item: item[1]["Id"]) if among is None else among
        records = [item for item in records if query.where(item)]
        if query.grouped:
            groups: dict[tuple, list[Item]] = {} if query.group else {(): []}
            for item in records:
                groups.setdefault(tuple(self.follow(item, path) for path in query.group), []).append(item)
            keys = sorted(groups, key=lambda key: [(value is not None, 0 if value is None else self.rank(path.field, value)) for path, value in zip(query.group, key, strict=True)])
            records = [groups[key] for key in keys if not query.having or query.having(groups[key])]
        for getter, field, down, last in reversed(query.order):
            valued = [(value, record) for record in records if (value := getter(record)) is not None]
            empty = [record for record in records if getter(record) is None]
            valued.sort(key=lambda pair: self.rank(field, pair[0]), reverse=down)
            records = [record for _, record in valued] + empty if last else empty + [record for _, record in valued]
        return records

    def cut(self, query: Query, records: list) -> list:
        records = records[query.offset:][:query.limit]
        if len(records) > MOST:
            raise fault("OPERATION_TOO_LARGE", f"{len(records)} records match, more than the {MOST} of one answer: add a WHERE, or LIMIT and OFFSET")
        return records

    # Answers.

    def attributes(self, item: Item) -> dict:
        return {"attributes": {"type": item[0], "url": f"/services/data/{VERSION}/sobjects/{item[0]}/{item[1]['Id']}"}}

    def show(self, field: Field, value: Any) -> Any:
        """A value as the REST API writes it."""
        if value is None:
            return None
        return value.replace("Z", ".000+0000") if field.type == "datetime" else float(value) if field.type in ("currency", "double", "percent") else value

    def answer(self, query: Query, records: list) -> list[dict]:
        if query.grouped:
            return [{"attributes": {"type": "AggregateResult"}} | {column.name: self.cell(column, group) for column in query.columns} for group in records]
        answers = []
        for item in records:
            shown = self.attributes(item)
            for column in query.columns:
                if column.query:
                    children = [child for child in self.found(column.query) if child[1].get(column.query.link) == item[1]["Id"]]
                    shown[column.query.relation] = self.page(self.answer(column.query, self.cut(column.query, children))) if children else None
                    continue
                node, at = shown, item
                for step in column.path.steps:
                    at = self.index.get(self.get(at, step.name))
                    if not at:
                        node[step.relation] = None
                        break
                    node = node.setdefault(step.relation, self.attributes(at))
                else:
                    node[column.path.field.name] = self.show(column.path.field, self.follow(item, column.path))
            answers.append(shown)
        return answers

    def cell(self, column: Column, group: list[Item]) -> Any:
        if not column.function:
            return self.show(column.path.field, self.follow(group[0], column.path))
        value = self.aggregate(column.function, column.path, group)
        return value if column.function in ("COUNT", "COUNT_DISTINCT", "AVG") else self.show(column.path.field, value)

    def page(self, records: list[dict]) -> dict:
        return {"totalSize": len(records), "done": True, "records": records}

    def dump(self, item: Item) -> dict:
        """A record with all its fields."""
        return self.attributes(item) | {field.name: self.show(field, self.get(item, field.name)) for field in self.fields[item[0]].values()}

    # Tools.

    def getUserInfo(self) -> dict:
        me = self.index[self.state["user"]]
        manager = self.index.get(self.get(me, "ManagerId"))
        return {
            "userId": me[1]["Id"], "name": self.get(me, "Name"), "username": me[1]["Username"], "email": me[1]["Email"], "title": me[1].get("Title"),
            "profile": self.state.get("profile"), "role": self.state.get("role"), "manager": {"id": manager[1]["Id"], "name": self.get(manager, "Name")} if manager else None,
            "localTime": datetime.combine(self.today, time(), self.zone).isoformat(), "timeZone": self.zone.key,
        }

    def getObjectSchema(self, **given: str) -> dict:
        if "object-name" not in given:
            return {"objects": [{"name": name, "label": name, "labelPlural": PLURALS.get(name, f"{name}s"), "keyPrefix": prefix} for name, prefix in PREFIXES.items()]}
        name = self.object(given["object-name"])
        fields = []
        for field in self.fields[name].values():
            settable = name != "User" and field.mark not in ("~", "=")
            defaults = [value for value, entry in self.lists.get((name, field.name), {}).items() if entry.get("default")]
            shown = {"name": field.name, "type": field.type, "required": field.mark == "!" and not defaults, "createable": settable, "updateable": settable and field.mark != "+"}
            if field.label:
                shown["label"] = field.label
            if field.type in TEXTS and field.type != "picklist":
                shown["length"] = field.length
            if field.values:
                shown |= {"picklistValues": list(field.values)} | ({"defaultValue": defaults[0]} if defaults else {})
            if field.refers:
                shown |= {"referenceTo": list(field.refers), "relationshipName": field.relation}
            fields.append(shown)
        return {"name": name, "label": name, "fields": fields, "childRelationships": [{"relationshipName": relation, "childSObject": child, "field": link} for relation, (child, link) in CHILDREN[name].items()]}

    def soqlQuery(self, query: str) -> dict:
        parser = Parser(self, query)
        asked = parser.query()
        if parser.tokens[parser.at][0] != "end":
            raise parser.wrong("the end of the query")
        records = self.found(asked)
        if asked.columns[0].function == "COUNT()":
            return {"totalSize": len(records[asked.offset:][:asked.limit]), "done": True, "records": []}
        return self.page(self.answer(asked, self.cut(asked, records)))

    def find(self, search: str) -> dict:
        opened = re.match(r"\s*FIND\s*\{((?:[^\\}]|\\.)*)\}", search, re.IGNORECASE | re.DOTALL)
        if not opened:
            raise fault("MALFORMED_SEARCH", "the search must begin with FIND and its words in braces: FIND {Acme} IN ALL FIELDS RETURNING Account(Id, Name), Contact(Id, Name)")
        wanted = Search(opened[1])
        parser = Parser(self, search[opened.end():], "MALFORMED_SEARCH")
        if parser.take("IN") and not parser.take("ALL", "FIELDS"):
            raise fault("MALFORMED_SEARCH", "a search here is always IN ALL FIELDS: NAME, EMAIL, PHONE and SIDEBAR FIELDS are not supported, so leave IN out")
        queries = []
        if parser.take("RETURNING"):
            while True:
                name = self.object(parser.word("an object's name"))
                queries.append(query := Query(name, []))
                parser.alias = {name.lower()}
                if parser.take("("):
                    while True:
                        path = parser.path(name, parser.word("a field"))
                        if parser.peek("("):
                            raise fault("MALFORMED_SEARCH", f"RETURNING {name}(...) takes fields only, without functions")
                        query.columns.append(Column(path))
                        if not parser.take(","):
                            break
                    parser.tail(query, grouping=False)
                    parser.whole(query, "")
                    parser.need(")")
                if not parser.take(","):
                    break
            if len({query.object for query in queries}) < len(queries):
                raise fault("MALFORMED_SEARCH", "an object can be only once in RETURNING")
        else:
            queries = [Query(name, []) for name in PREFIXES]
        limit = min(parser.count(), MOST) if parser.take("LIMIT") else MOST
        if parser.tokens[parser.at][0] != "end":
            raise parser.wrong("RETURNING, LIMIT or the end of the search")
        answers = []
        for query in queries:
            query.columns = query.columns or [Column(Path([], self.fields[query.object]["id"]))]
            answers += self.answer(query, self.found(query, self.matches(wanted, query.object))[:query.limit][:limit - len(answers)])
        return {"searchRecords": answers}

    def matches(self, wanted: Search, name: str) -> list[Item]:
        """The records of an object a search finds, best first: with the most terms in their name, then anywhere, then by Id."""
        ranked = []
        for item in self.index.values():
            if item[0] != name:
                continue
            texts = {field.name: (value, field.type == "phone") for field in self.fields[name].values() if field.type in TEXTS and field.type != "picklist" and (field.mark != "=" or field.name == "Name") and (value := self.get(item, field.name))}
            if name == "Contact" and (account := self.index.get(item[1].get("AccountId"))):
                texts["AccountName"] = (account[1]["Name"], False)
            inside = texts.values()
            if any(all(any(within(term, *text) for text in inside) for term in way) for way in wanted.ways):
                title = texts.get(TITLE[name], ("", False))
                ranked.append((-sum(within(term, *title) for term in wanted.terms), -sum(any(within(term, *text) for text in inside) for term in wanted.terms), item[1]["Id"], item))
        return [item for *_, item in sorted(ranked, key=lambda entry: entry[:3])]

    def listRecentSobjectRecords(self, **given: str) -> dict:
        name = self.object(given["sobject-name"])
        if "lastvieweddate" not in self.fields[name]:
            raise fault("INVALID_TYPE", f"{name} keeps no LastViewedDate here: query it by LastModifiedDate or ActivityDate")
        seen = sorted((item for item in self.index.values() if item[0] == name and "LastViewedDate" in item[1]), key=lambda item: item[1]["Id"])
        seen.sort(key=lambda item: item[1]["LastViewedDate"], reverse=True)
        fields = [self.fields[name][key.lower()] for key in dict.fromkeys(("Id", TITLE[name], "Subject" if name == "Case" else TITLE[name], "LastViewedDate"))]
        return self.page([self.attributes(item) | {field.name: self.show(field, self.get(item, field.name)) for field in fields} for item in seen[:MOST]])

    def walk(self, given: dict[str, Any], parents: bool) -> Item | list[Item]:
        """The record at the end of a relationship path, or, unless only ``parents`` will do, the children there."""
        item = self.record(self.object(given["sobject-name"]), given["id"])
        parts = [part.strip() for part in re.split(r"[./]", given["relationship-path"].strip())]
        for at, part in enumerate(parts):
            name = item[0]
            child = next((pair for key, pair in CHILDREN[name].items() if key.lower() == part.lower()), None)
            if child:
                if parents:
                    raise fault("INVALID_FIELD", f"{part} leads from {name} to its children: only a parent can be changed through a relationship, so use the child's own Id")
                if at + 1 < len(parts):
                    raise fault("INVALID_FIELD", f"no more than one level of children can be followed: {part} must come last. Use soqlQuery for the rest.")
                return sorted((other for other in self.index.values() if other[0] == child[0] and other[1].get(child[1]) == item[1]["Id"]), key=lambda other: other[1]["Id"])
            if at == 5:
                raise fault("INVALID_FIELD", "no more than five parents can be followed")
            if not any(field.relation.lower() == part.lower() for field in self.fields[name].values() if field.relation):
                above = [field.relation for field in self.fields[name].values() if field.relation]
                raise fault("NOT_FOUND", f"{name} has no relationship '{part[:100]}'. To a parent: {', '.join(above)}. To children: {', '.join(CHILDREN[name]) or 'none'}.")
            step = self.relation(name, part)
            item = self.index.get(self.get(item, step.name))
            if not item:
                raise fault("NOT_FOUND", f"the {name} has no {step.relation}: its {step.name} is empty")
        return item

    def getRelatedRecords(self, **given: str) -> dict:
        found = self.walk(given, parents=False)
        return self.dump(found) if isinstance(found, tuple) else self.page([self.dump(item) for item in self.cut(Query("", []), found)])

    def createSobjectRecord(self, **given: Any) -> dict:
        name = self.object(given["sobject-name"])
        if f"{name}.Status" in GIVEN and (name, "Status") not in self.lists:
            raise fault("INVALID_TYPE", f"no {name} can be made in this org: it has no statuses for one")
        asked = self.changes(name, given["body"], new=True)
        record = {key: value for key, value in asked.items() if value is not None}
        for (kind, key), values in self.lists.items():
            if kind == name and key not in asked and (default := next((value for value, entry in values.items() if entry.get("default")), None)):
                record[key] = default
        while (known := full(f"{PREFIXES[name]}Ng{self.new_number():010d}")) in self.index:
            pass
        me = self.state["user"]
        record = {"Id": known, "OwnerId": me} | record | {"CreatedDate": self.now, "CreatedById": me}
        if name == "Case":
            record["CaseNumber"] = f"{max((int(other['CaseNumber']) for other in self.state['records'].get('Case', [])), default=1000) + 1:08d}"
            if "ContactId" in record and "AccountId" not in record and (account := self.index[record["ContactId"]][1].get("AccountId")):
                record["AccountId"] = account
        self.state["records"].setdefault(name, []).append(record)
        return self.settled(name, {}, record, asked)

    def updateSobjectRecord(self, **given: Any) -> dict:
        return self.update(self.record(self.object(given["sobject-name"]), given["id"]), given["body"])

    def updateRelatedRecord(self, **given: Any) -> dict:
        return self.update(self.walk(given, parents=True), given["body"])

    def update(self, item: Item, body: dict[str, Any]) -> dict:
        name, record = item
        changes = self.changes(name, body, new=False)
        if record.get("IsConverted"):
            raise fault("CANNOT_UPDATE_CONVERTED_LEAD", "cannot reference converted lead: it is read only")
        if not changes:
            raise fault("INVALID_FIELD", "body has no fields to update")
        before = dict(record)
        for key, value in changes.items():
            if value is None:
                record.pop(key, None)
            else:
                record[key] = value
        return self.settled(name, before, record, changes)

    def changes(self, name: str, body: dict[str, Any], new: bool) -> dict[str, Any]:
        """The fields a call sets, by their names, None for those it empties."""
        if name == "User":
            raise fault("INSUFFICIENT_ACCESS", "users can be read here, not made or changed")
        found: dict[str, Any] = {}
        for key, value in body.items():
            field = self.field(name, key)
            if field.name in found:
                raise fault("INVALID_FIELD", f"{field.name} is given twice", field.name)
            if field.mark in ("~", "=") or field.mark == "+" and not new:
                raise fault("INVALID_FIELD_FOR_INSERT_UPDATE", f"Unable to create/update fields: {field.name}. It is set by Salesforce{', or only when the record is made' if field.mark == '+' else ''}.", field.name)
            found[field.name] = self.clean(name, field, value)
        if "OwnerId" in found:
            if found["OwnerId"] is None:
                raise fault("INVALID_CROSS_REFERENCE_KEY", "OwnerId: owner cannot be blank", "OwnerId")
            if not self.get(self.index[found["OwnerId"]], "IsActive"):
                raise fault("INACTIVE_OWNER_OR_USER", f"operation performed with inactive user [{found['OwnerId']}] as owner of the {name}", "OwnerId")
        return found

    def settled(self, name: str, before: dict[str, Any], record: dict[str, Any], asked: dict[str, Any]) -> dict:
        """A new or changed record's other fields, as Salesforce sets them, and the answer; ``before`` as it was, ``asked`` what the call set."""
        self.check_rules((name, record))
        if name == "Lead" and self.lists[name, "Status"][record["Status"]].get("converted"):
            raise fault("INVALID_FIELD", f"Status: a lead is not converted by the status {record['Status']}, and no tool here converts one", "Status")
        if name == "Opportunity":
            entry = self.lists[name, "StageName"][record["StageName"]]
            for key, implied in (("Probability", entry["probability"]), ("ForecastCategoryName", entry["forecast"])):
                # What the old stage had is not the new one's, and what the stage implies is not kept.
                if record.get(key) == implied or before and before["StageName"] != record["StageName"] and key not in asked:
                    record.pop(key, None)
        for kind, key in (("Case", "ClosedDate"), ("Task", "CompletedDateTime")):
            if name == kind:
                closed = self.get((name, record), "IsClosed")
                if closed and not (before and self.get((name, before), "IsClosed")):
                    record[key] = self.now
                elif not closed:
                    record.pop(key, None)
        if before:
            record |= {"LastModifiedDate": self.now, "LastModifiedById": self.state["user"]}
        if "lastvieweddate" in self.fields[name]:
            record["LastViewedDate"] = self.now
        return {"id": record["Id"], "success": True, "errors": []}

    def deleteSobjectRecord(self, **given: str) -> dict:
        return self.erase(self.record(self.object(given["sobject-name"]), given["id"]))

    def deleteRelatedRecord(self, **given: str) -> dict:
        return self.erase(self.walk(given, parents=True))

    def erase(self, item: Item) -> dict:
        name, record = item
        if name == "User":
            raise fault("INSUFFICIENT_ACCESS", "users can be read here, not deleted")
        gone = {record["Id"]}
        if name == "Account":
            for kind, other in self.index.values():
                if kind in ("Contact", "Opportunity") and other.get("AccountId") == record["Id"]:
                    gone.add(other["Id"])
                    if kind == "Opportunity" and (other["OwnerId"] != self.state["user"] or self.get((kind, other), "IsWon")):
                        raise fault("DELETE_FAILED", f"the account cannot be deleted: its opportunity {other['Id']} ({other['Name']}) is another user's, or won")
        for kind, other in self.index.values():
            if kind == "Case" and other["Id"] not in gone and {other.get("AccountId"), other.get("ContactId")} & gone:
                raise fault("DELETE_FAILED", f"the record cannot be deleted: it, or a contact deleted with it, is associated with the case {other['CaseNumber']}")
        for kind, other in self.index.values():
            if kind == "Task" and (other.get("WhatId") in gone or other.get("WhoId") in gone and "WhatId" not in other):
                gone.add(other["Id"])
        for kind in self.state["records"]:
            self.state["records"][kind] = [other for other in self.state["records"][kind] if other["Id"] not in gone]
            for other in self.state["records"][kind]:
                for key in [field.name for field in self.fields[kind].values() if field.refers and other.get(field.name) in gone]:
                    del other[key]
        return {"id": record["Id"], "success": True, "errors": []}
