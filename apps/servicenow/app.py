"""ServiceNow, a service desk's tickets (incidents), knowledge articles and catalog, through the connector servicenow-mcp.

The tools, their schemas (connector.json) and what they return are those of https://github.com/echelon-ai-labs/servicenow-mcp
0.1.0, commit 0625060 (src/servicenow_mcp/tools/, server.py; MIT, see LICENSE): 19 of its 82. ServiceNow's own MCP server runs
on a customer's instance, and its tools' schemas cannot be read without signing in to one. The connector has nothing for
orders, refunds, returns or credits.

It misreads some of ServiceNow's answers, and so does this: get_article gives an empty workflow_state; list_categories says of
every category that it is not active; list_articles and list_categories give some values as {display_value, value}. No tool
shows an incident's caller, group, impact, urgency, comments or resolution. create_article's title replaces its short
description, and update_article's short description its title. So no case should ask which categories are active.

What ServiceNow does follows its documentation, under https://www.servicenow.com/docs/:

  * r/yokohama/it-service-management/incident-management/def-prio-lookup-rules.html: PRIORITY, calculated from impact and
    urgency, and not to be set; .../c_IncidentManagementStateModel.html: the states' names;
  * bundle/yokohama-api-reference/page/integrate/inbound-rest/concept/c_TableAPI.html: dates are kept in UTC and shown in the
    person's time zone; bundle/yokohama-platform-user-interface/page/use/common-ui-elements/reference/r_OpAvailableFiltersQueries.html:
    a search, LIKE, finds the whole phrase anywhere in the text;
  * bundle/yokohama-servicenow-platform/page/product/knowledge-management/reference/r_KnowledgeWorkflows.html: a draft may be
    published without approval, and a retired article again;

and what people say of the base system on https://www.servicenow.com/community/: resolving and closing need a resolution code
and notes (the data policy "Make close info mandatory when resolved or closed"); assigning a new incident puts it in progress
(the business rule "Incident State Active on Assignment"); a closed or canceled incident cannot be changed.

Where nothing settles it, the choice made here is this:

  * now is midnight at the start of the run's date in ``zone``; a list is in the data's order, new things last;
  * the states' numbers 2, 3 and 8; a new incident's impact and urgency, 3 - Low; a resolved incident may be reopened, and
    keeps its resolution until it is resolved again;
  * a search ignores case and accents, and reads an article's &amp; as &; a ^, which would add conditions to it, is refused;
  * what the real one might ignore, or store though it means nothing, is refused: a priority that impact and urgency do not
    give, an unknown person, group, category, state or code, an empty text in an update, a workflow_version, a group's type;
  * a person is given by sys_id or user name and a group by sys_id or name, exactly; a new category drops a subcategory it lacks;
  * an article cannot be made in, or moved to, a category or knowledge base that is not active, but an incident can be given to
    a person or group that is not;
  * a published article is changed in place, where ServiceNow's own form makes a new version;
  * an error's words, which say what to do instead, where the connector gives only an HTTP status.

The data file: ``instance``, its address (https://example.service-now.com); ``user``, the sys_id of the person whose account it is;
``zone``, their IANA zone; ``users``, everyone, customers too; ``groups``; ``categories``, an incident's, {name: [subcategories]};
``resolution_codes``; ``incidents``; ``knowledge_bases``, ``article_categories`` and ``articles``; ``catalog_categories`` and
``catalog_items``. DATA has their fields. Every sys_id is 32 of 0-9a-f and used once, and names another thing by it; ``created``
and ``updated`` are in UTC (2026-12-21 14:05:00). An incident's ``state`` is a number of STATES, and its ``journal`` its
comments and work notes, oldest first: {at, by, kind, text}. A price is a text, as shown ($1,499.00).
"""

import hashlib
import html
import json
import re
import unicodedata
from datetime import UTC, datetime, time
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from apps import App, ToolError, problem

STATES = {1: "New", 2: "In Progress", 3: "On Hold", 6: "Resolved", 7: "Closed", 8: "Canceled"}
LEVELS = {1: "High", 2: "Medium", 3: "Low"}
PRIORITIES = {1: "Critical", 2: "High", 3: "Moderate", 4: "Low", 5: "Planning"}
# (impact, urgency): priority.
PRIORITY = {(1, 1): 1, (1, 2): 2, (1, 3): 3, (2, 1): 2, (2, 2): 3, (2, 3): 4, (3, 1): 3, (3, 2): 4, (3, 3): 5}
WORKFLOW = {"draft": "Draft", "review": "Review", "published": "Published", "retired": "Retired"}
ARTICLE_TYPES = ("html", "text", "wiki")

TEXT, FLAG, COUNT = {"type": "string"}, {"type": "boolean"}, {"type": "integer", "minimum": 0}
NAME, ID = {"type": "string", "pattern": r"[^\t\n\r ]"}, {"type": "string", "pattern": "^[0-9a-f]{32}$"}
WHEN = {"type": "string", "pattern": "^(?:19|20)[0-9]{2}-[0-9]{2}-[0-9]{2} [0-9]{2}:[0-9]{2}:[0-9]{2}$"}


def record(required: dict, **optional: dict) -> dict:
    return {"type": "object", "properties": required | optional, "required": list(required), "additionalProperties": False}


def listed(item: dict) -> dict:
    return {"type": "array", "items": item}


TIMES = {"created": WHEN, "updated": WHEN}
JOURNAL = record({"at": WHEN, "by": ID, "kind": {"enum": ["comments", "work_notes"]}, "text": NAME})
VARIABLE = record({"sys_id": ID, "name": NAME, "label": TEXT, "type": TEXT, "mandatory": FLAG}, default_value=TEXT, help_text=TEXT)
TABLES = {
    "users": record({"sys_id": ID, "user_name": NAME, "name": NAME, "email": TEXT, "active": FLAG}, title=TEXT, department=NAME, manager=ID, phone=TEXT, mobile_phone=TEXT),
    "groups": record({"sys_id": ID, "name": NAME, "active": FLAG}, description=TEXT, manager=ID, email=TEXT),
    "incidents": record(
        {
            "sys_id": ID, "number": {"type": "string", "pattern": "^INC[0-9]{7,}$"}, "short_description": NAME, "description": TEXT, "state": {"type": "integer", "enum": list(STATES)},
            "impact": {"type": "integer", "enum": list(LEVELS)}, "urgency": {"type": "integer", "enum": list(LEVELS)}, **TIMES, "journal": listed(JOURNAL),
        },
        category=TEXT, subcategory=TEXT, caller=ID, assigned_to=ID, assignment_group=ID, close_code=TEXT, close_notes=NAME,
    ),
    "knowledge_bases": record({"sys_id": ID, "title": NAME, "active": FLAG, **TIMES}, description=TEXT, owner=ID),
    "article_categories": record({"sys_id": ID, "label": NAME, "knowledge_base": ID, "active": FLAG, **TIMES}, description=TEXT, parent=ID),
    "articles": record(
        {
            "sys_id": ID, "short_description": NAME, "text": TEXT, "knowledge_base": ID, "article_type": {"enum": list(ARTICLE_TYPES)}, "workflow_state": {"enum": list(WORKFLOW)},
            "author": ID, "views": COUNT, **TIMES,
        },
        category=ID, keywords=TEXT,
    ),
    "catalog_categories": record({"sys_id": ID, "title": NAME, "active": FLAG}, description=TEXT, parent=ID),
    "catalog_items": record({"sys_id": ID, "name": NAME, "short_description": TEXT, "price": TEXT, "active": FLAG}, description=TEXT, category=ID, delivery_time=TEXT, availability=TEXT, variables=listed(VARIABLE)),
}
DATA = record({
    "instance": {"type": "string", "pattern": "^https://[a-z0-9.-]+$"}, "user": ID, "zone": TEXT, "categories": {"type": "object", "additionalProperties": listed(NAME)},
    "resolution_codes": listed(NAME), **{table: listed(form) for table, form in TABLES.items()},
})
# The fields that name another thing, and in which table it is.
LINKS = {
    "users": {"manager": "users"}, "groups": {"manager": "users"}, "incidents": {"caller": "users", "assigned_to": "users", "assignment_group": "groups"},
    "knowledge_bases": {"owner": "users"}, "article_categories": {"knowledge_base": "knowledge_bases", "parent": "article_categories"},
    "articles": {"knowledge_base": "knowledge_bases", "category": "article_categories", "author": "users"},
    "catalog_categories": {"parent": "catalog_categories"}, "catalog_items": {"category": "catalog_categories"},
}
# What a tool's failure has beside success and message.
EMPTY = {
    **dict.fromkeys(("create_incident", "update_incident", "add_comment", "resolve_incident"), {"incident_id": None, "incident_number": None}),
    **dict.fromkeys(("create_article", "update_article", "publish_article"), {"article_id": None, "article_title": None, "workflow_state": None}),
    "get_catalog_item": {"data": None}, "list_incidents": {"incidents": []},
    "list_knowledge_bases": {"knowledge_bases": [], "count": 0}, "list_categories": {"categories": [], "count": 0}, "list_articles": {"articles": [], "count": 0},
    "list_catalog_items": {"items": [], "total": 0}, "list_catalog_categories": {"categories": [], "total": 0},
}


def plain(text: str) -> str:
    """The text as a search compares it: without case and accents."""
    return "".join(letter for letter in unicodedata.normalize("NFKD", text.casefold()) if not unicodedata.combining(letter))


def dumped(value: dict) -> str:
    return json.dumps(value, indent=2)


def choices(options: dict[int, str]) -> str:
    return ", ".join(f"{number} ({name})" for number, name in options.items())


class ServiceNow(App):
    def check_state(self) -> None:
        def need(right: bool, wrong: str) -> None:
            if not right:
                raise ValueError(f"the data: {wrong}")

        if wrong := problem(DATA, self.state, "the data", {}):
            raise ValueError(wrong)
        try:
            now = self.now()
        except (ZoneInfoNotFoundError, OSError) as error:
            raise ValueError(f"the data: zone: there is no time zone {self.state['zone']}") from error
        # Each thing, by its sys_id, and which table it is in.
        self.things, self.table = {}, {}
        for table in TABLES:
            for thing in self.state[table]:
                for item in (thing, *thing.get("variables", [])):
                    need(item["sys_id"] not in self.things, f"two things have the sys_id {item['sys_id']}")
                    self.things[item["sys_id"]], self.table[item["sys_id"]] = item, table if item is thing else "variables"
        need(self.table.get(self.state["user"]) == "users" and self.things[self.state["user"]]["active"], "user is not one of the active users")
        for table, fields in LINKS.items():
            for thing in self.state[table]:
                for field, other in fields.items():
                    need(field not in thing or self.table.get(thing[field]) == other, f"{thing['sys_id']}: its {field} is not in {other}")
                if "created" in thing:
                    for field in ("created", "updated"):
                        self.moment(thing[field])
                    need(thing["created"] <= thing["updated"] <= now, f"{thing['sys_id']}: it is updated before it is created, or after the run's date begins")
        for table in ("article_categories", "catalog_categories"):
            for thing in self.state[table]:
                seen = {thing["sys_id"]}
                while "parent" in thing:
                    thing = self.things[thing["parent"]]
                    need(thing["sys_id"] not in seen, f"{thing['sys_id']} is inside itself")
                    seen.add(thing["sys_id"])
        # The names a call gives, whose ends are cut before they are compared.
        given = [*self.state["categories"], *(name for names in self.state["categories"].values() for name in names), *self.state["resolution_codes"], *(group["name"] for group in self.state["groups"])]
        for name in (*given, *(user[field] for user in self.state["users"] for field in ("user_name", "email", "department") if field in user)):
            need(name == name.strip(), f"{name!r} begins or ends with a space")
        for table, field in (("users", "user_name"), ("users", "email"), ("groups", "name"), ("incidents", "number")):
            values = [plain(thing[field]) for thing in self.state[table] if thing[field]]
            need(len(set(values)) == len(values), f"two {table} have the same {field}")
        for names in (list(self.state["categories"]), *self.state["categories"].values(), self.state["resolution_codes"]):
            need(len({plain(name) for name in names}) == len(names), f"a name is there twice in {names}")
        for category in self.state["article_categories"]:
            need("parent" not in category or self.things[category["parent"]]["knowledge_base"] == category["knowledge_base"], f"{category['sys_id']}: its parent is in another knowledge base")
        for article in self.state["articles"]:
            need("category" not in article or self.things[article["category"]]["knowledge_base"] == article["knowledge_base"], f"{article['sys_id']}: its category is in another knowledge base")
        for incident in self.state["incidents"]:
            number = incident["number"]
            need("category" not in incident or incident["category"] in self.state["categories"], f"{number}: categories has no {incident.get('category')}")
            need("subcategory" not in incident or incident["subcategory"] in self.state["categories"].get(incident.get("category"), []), f"{number}: its category has no subcategory {incident.get('subcategory')}")
            need("close_code" not in incident or incident["close_code"] in self.state["resolution_codes"], f"{number}: resolution_codes has no {incident.get('close_code')}")
            need(incident["state"] not in (6, 7) or {"close_code", "close_notes"} <= set(incident), f"{number}: it is resolved or closed without a close_code and close_notes")
            need(incident["state"] != 1 or "assigned_to" not in incident, f"{number}: it is New though it is assigned, which makes it In Progress")
            times = [incident["created"], *(entry["at"] for entry in incident["journal"]), incident["updated"]]
            for entry in incident["journal"]:
                self.moment(entry["at"])
                need(self.table.get(entry["by"]) == "users", f"{number}: its journal has an entry by nobody in users")
            need(times == sorted(times), f"{number}: its journal is not in order, or not between created and updated")

    def normalize_arguments(self, tool: dict, arguments: dict) -> dict:
        """The connector reads "5" as 5 and "true" as true where it wants a number or a yes or no (pydantic's conversions)."""
        given = dict(arguments)
        for name, form in tool["inputSchema"]["properties"].items():
            kinds, value = {form.get("type"), *(option["type"] for option in form.get("anyOf", []))}, given.get(name)
            if isinstance(value, str) and "integer" in kinds and re.fullmatch(r"[+-]?[0-9]{1,18}", value):
                given[name] = int(value)
            if isinstance(value, str) and "boolean" in kinds and value.lower() in ("true", "false"):
                given[name] = value.lower() == "true"
        return given

    # What the tools share.

    def now(self) -> str:
        return datetime.combine(self.today, time(), ZoneInfo(self.state["zone"])).astimezone(UTC).strftime("%Y-%m-%d %H:%M:%S")

    @staticmethod
    def moment(at: str) -> datetime:
        return datetime.strptime(at, "%Y-%m-%d %H:%M:%S").replace(tzinfo=UTC)

    def shown(self, at: str) -> str:
        """A date as the person sees it, in their zone."""
        return self.moment(at).astimezone(ZoneInfo(self.state["zone"])).strftime("%Y-%m-%d %H:%M:%S")

    def failed(self, tool: str, message: str) -> ToolError:
        """The connector's failure: an ordinary result whose success is false."""
        empty = EMPTY.get(tool, {})
        return ToolError(dumped({"success": False, "message": message, **empty, **(self.asked if {"count", "total"} & set(empty) else {})}), flagged=False)

    def new_id(self) -> str:
        while (made := hashlib.md5(f"new {self.new_number()}".encode()).hexdigest()) in self.things:
            pass
        return made

    def title(self, thing: dict, field: str, name: str) -> str:
        """The name of what ``thing``'s ``field`` points to, or nothing."""
        return self.things[thing[field]][name] if field in thing else ""

    def reference(self, table: str, sys_id: str, name: str) -> dict:
        return {"display_value": name, "link": f"{self.state['instance']}/api/now/table/{table}/{sys_id}"}

    def filters(self, tool: str, limit: int, offset: int, **given: str | None) -> None:
        """Refuses a page that cannot be, and a filter with ServiceNow's sign between conditions."""
        self.asked = {"limit": limit, "offset": offset}
        if limit < 1 or offset < 0:
            raise self.failed(tool, "limit must be 1 or more and offset 0 or more")
        for name, value in given.items():
            if "^" in (value or ""):
                raise self.failed(tool, f"{name}: ^ joins conditions in a ServiceNow query and cannot be searched for here; leave it out and use the other filters")

    def thing(self, tool: str, table: str, sys_id: str, name: str, where: str) -> dict:
        """The thing with this sys_id, for the argument ``name``; ``where`` is the tool that lists them."""
        if self.table.get(sys_id) != table:
            raise self.failed(tool, f"{name}: there is no {sys_id!r}; give a sys_id that {where} shows")
        return self.things[sys_id]

    def named(self, tool: str, table: str, value: str, name: str) -> str:
        """The sys_id of a person or group, given by it or by their user name or its name."""
        if self.table.get(value) == table:
            return value
        field, where = ("user_name", "list_users") if table == "users" else ("name", "list_groups")
        for thing in self.state[table]:
            if thing[field].casefold() == value.strip().casefold():
                return thing["sys_id"]
        raise self.failed(tool, f"{name}: there is no {value!r}; give a sys_id or {field} that {where} shows")

    def one_of(self, tool: str, name: str, value: str, options: list[str]) -> str:
        """The option ``value`` is, whatever its case."""
        for option in options:
            if option.casefold() == value.strip().casefold():
                return option
        raise self.failed(tool, f"{name}: there is no {value!r}; it is one of {', '.join(options) or 'none: there are no such values'}")

    def numbered(self, tool: str, name: str, value: str, options: dict[int, str]) -> int:
        for number in options:
            if value.strip() == str(number):
                return number
        raise self.failed(tool, f"{name}: {value!r} is not a number of a {name}: {choices(options)}")

    # Incidents.

    def incident(self, tool: str, incident_id: str) -> dict:
        if self.table.get(incident_id) == "incidents":
            return self.things[incident_id]
        for incident in self.state["incidents"]:
            if incident["number"].casefold() == incident_id.strip().casefold():
                return incident
        raise self.failed(tool, f"Incident not found: {incident_id}")

    def incident_row(self, incident: dict) -> dict:
        priority = PRIORITY[incident["impact"], incident["urgency"]]
        return {
            "sys_id": incident["sys_id"], "number": incident["number"], "short_description": incident["short_description"], "description": incident["description"],
            "state": STATES[incident["state"]], "priority": f"{priority} - {PRIORITIES[priority]}", "assigned_to": self.title(incident, "assigned_to", "name"),
            "category": incident.get("category", ""), "subcategory": incident.get("subcategory", ""),
            "created_on": self.shown(incident["created"]), "updated_on": self.shown(incident["updated"]),
        }

    def write_incident(self, tool: str, failure: str, incident: dict, given: dict[str, str | None]) -> None:
        """Puts the fields given in ``incident``, which the caller drops when this fails."""
        fields = {name: value for name, value in given.items() if value is not None}
        if incident["state"] in (7, 8):
            raise self.failed(tool, f"{failure}: {incident['number']} is {STATES[incident['state']]} and cannot be changed; create a new incident instead")
        if not fields:
            raise self.failed(tool, f"{failure}: no field to change was given")
        for name, value in fields.items():
            if not value.strip():
                raise self.failed(tool, f"{failure}: {name} must not be empty: an empty text changes nothing")
        for name in ("short_description", "description", "close_notes"):
            if name in fields:
                incident[name] = fields[name]
        for name, options in (("impact", LEVELS), ("urgency", LEVELS), ("state", STATES)):
            if name in fields:
                incident[name] = self.numbered(tool, name, fields[name], options)
        if "priority" in fields:
            priority = self.numbered(tool, "priority", fields["priority"], PRIORITIES)
            if priority != PRIORITY[incident["impact"], incident["urgency"]]:
                pairs = " or ".join(f"impact {impact} and urgency {urgency}" for (impact, urgency), result in PRIORITY.items() if result == priority)
                raise self.failed(tool, f"{failure}: priority is calculated from impact and urgency and cannot be set; for {priority} - {PRIORITIES[priority]} give {pairs}")
        if "category" in fields:
            incident["category"] = self.one_of(tool, "category", fields["category"], list(self.state["categories"]))
            if incident.get("subcategory") not in self.state["categories"][incident["category"]]:
                incident.pop("subcategory", None)
        if "subcategory" in fields:
            if "category" not in incident:
                raise self.failed(tool, f"{failure}: a subcategory needs a category; it is one of {', '.join(self.state['categories'])}")
            incident["subcategory"] = self.one_of(tool, "subcategory", fields["subcategory"], self.state["categories"][incident["category"]])
        for name, field, table in (("caller_id", "caller", "users"), ("assigned_to", "assigned_to", "users"), ("assignment_group", "assignment_group", "groups")):
            if name in fields:
                incident[field] = self.named(tool, table, fields[name], name)
        if "close_code" in fields:
            incident["close_code"] = self.one_of(tool, "close_code", fields["close_code"], self.state["resolution_codes"])
        if incident["state"] == 1 and "assigned_to" in incident:
            if "state" in fields:
                raise self.failed(tool, f"{failure}: an assigned incident cannot be New: it is In Progress (2)")
            incident["state"] = 2
        if incident["state"] in (6, 7) and not {"close_code", "close_notes"} <= set(incident):
            raise self.failed(tool, f"{failure}: {STATES[incident['state']]} needs a close_code and close_notes; the codes are {', '.join(self.state['resolution_codes'])}")
        for kind in ("comments", "work_notes"):
            if kind in fields:
                incident["journal"].append({"at": self.now(), "by": self.state["user"], "kind": kind, "text": fields[kind]})
        incident["updated"] = self.now()

    def written(self, message: str, incident: dict) -> str:
        return json.dumps({"success": True, "message": message, "incident_id": incident["sys_id"], "incident_number": incident["number"]}, indent=2, ensure_ascii=False)

    def create_incident(self, short_description: str, **given: str | None) -> str:
        number = max((int(incident["number"][3:]) for incident in self.state["incidents"]), default=10000) + 1
        incident = {
            "sys_id": self.new_id(), "number": f"INC{number:07}", "short_description": "", "description": "", "state": 1, "impact": 3, "urgency": 3,
            "created": self.now(), "updated": self.now(), "journal": [],
        }
        # As in the connector, an empty text here is one not given.
        self.write_incident("create_incident", "Failed to create incident", incident, {"short_description": short_description} | {name: value or None for name, value in given.items()})
        self.state["incidents"].append(incident)
        return self.written("Incident created successfully", incident)

    def update_incident(self, incident_id: str, **given: str | None) -> str:
        incident = self.incident("update_incident", incident_id)
        self.write_incident("update_incident", "Failed to update incident", incident, given)
        return self.written("Incident updated successfully", incident)

    def add_comment(self, incident_id: str, comment: str, is_work_note: bool) -> str:
        incident = self.incident("add_comment", incident_id)
        self.write_incident("add_comment", "Failed to add comment", incident, {"work_notes" if is_work_note else "comments": comment})
        return self.written("Comment added successfully", incident)

    def resolve_incident(self, incident_id: str, resolution_code: str, resolution_notes: str) -> str:
        incident = self.incident("resolve_incident", incident_id)
        self.write_incident("resolve_incident", "Failed to resolve incident", incident, {"state": "6", "close_code": resolution_code, "close_notes": resolution_notes})
        return self.written("Incident resolved successfully", incident)

    def list_incidents(self, limit: int, offset: int, state: str | None, assigned_to: str | None, category: str | None, query: str | None) -> str:
        tool = "list_incidents"
        self.filters(tool, limit, offset, query=query)
        wanted = {}
        if state:
            wanted["state"] = self.numbered(tool, "state", state, STATES)
        if assigned_to:
            wanted["assigned_to"] = self.named(tool, "users", assigned_to, "assigned_to")
        if category:
            wanted["category"] = self.one_of(tool, "category", category, list(self.state["categories"]))
        found = [
            incident for incident in self.state["incidents"]
            if all(incident.get(field) == value for field, value in wanted.items()) and has(query, incident["short_description"], incident["description"])
        ]
        rows = [self.incident_row(incident) for incident in found[offset:offset + limit]]
        return dumped({"success": True, "message": f"Found {len(rows)} incidents", "incidents": rows})

    def get_incident_by_number(self, incident_number: str) -> str:
        for incident in self.state["incidents"]:
            if incident["number"].casefold() == incident_number.strip().casefold():
                return dumped({"success": True, "message": f"Incident {incident_number} found", "incident": self.incident_row(incident)})
        raise self.failed("get_incident_by_number", f"Incident not found: {incident_number}")

    # Knowledge.

    def both(self, at: str) -> dict:
        return {"display_value": self.shown(at), "value": at}

    def page(self, name: str, rows: list[dict], limit: int, offset: int, count: str = "count", found: str = "Found") -> str:
        """The answer of a tool that lists ``name``: one page of the rows."""
        rows = rows[offset:offset + limit]
        return dumped({"success": True, "message": f"{found} {len(rows)} {name.replace('_', ' ')}", name.removeprefix("catalog_"): rows, count: len(rows), "limit": limit, "offset": offset})

    def list_knowledge_bases(self, limit: int, offset: int, active: bool | None, query: str | None) -> str:
        self.filters("list_knowledge_bases", limit, offset, query=query)
        return self.page("knowledge_bases", [
            {
                "id": base["sys_id"], "title": base["title"], "description": base.get("description", ""), "owner": self.title(base, "owner", "name"), "managers": "",
                "active": base["active"], "created": self.shown(base["created"]), "updated": self.shown(base["updated"]),
            }
            for base in self.state["knowledge_bases"] if active in (None, base["active"]) and has(query, base["title"], base.get("description", ""))
        ], limit, offset)

    def list_categories(self, knowledge_base: str | None, parent_category: str | None, limit: int, offset: int, active: bool | None, query: str | None) -> str:
        tool = "list_categories"
        self.filters(tool, limit, offset, query=query)
        if knowledge_base:
            self.thing(tool, "knowledge_bases", knowledge_base, "knowledge_base", "list_knowledge_bases")
        if parent_category:
            self.thing(tool, "article_categories", parent_category, "parent_category", tool)
        return self.page("categories", [
            {
                "id": same(category["sys_id"]), "title": same(category["label"]), "description": same(category.get("description", "")),
                "knowledge_base": self.title(category, "knowledge_base", "title"), "parent_category": self.title(category, "parent", "label"), "active": False,
                "created": self.both(category["created"]), "updated": self.both(category["updated"]),
            }
            for category in self.state["article_categories"]
            if knowledge_base in (None, "", category["knowledge_base"]) and parent_category in (None, "", category.get("parent"))
            and active in (None, category["active"]) and has(query, category["label"], category.get("description", ""))
        ], limit, offset)

    def list_articles(self, limit: int, offset: int, knowledge_base: str | None, category: str | None, query: str | None, workflow_state: str | None) -> str:
        tool = "list_articles"
        self.filters(tool, limit, offset, query=query)
        if knowledge_base:
            self.thing(tool, "knowledge_bases", knowledge_base, "knowledge_base", "list_knowledge_bases")
        if category:
            self.thing(tool, "article_categories", category, "category", "list_categories")
        state = self.one_of(tool, "workflow_state", workflow_state, list(WORKFLOW)) if workflow_state else None
        return self.page("articles", [
            {
                "id": same(article["sys_id"]), "title": same(article["short_description"]), "knowledge_base": self.title(article, "knowledge_base", "title"),
                "category": self.title(article, "category", "label"), "workflow_state": WORKFLOW[article["workflow_state"]],
                "created": self.both(article["created"]), "updated": self.both(article["updated"]),
            }
            for article in self.state["articles"]
            if knowledge_base in (None, "", article["knowledge_base"]) and category in (None, "", article.get("category"))
            and state in (None, article["workflow_state"]) and has(query, article["short_description"], html.unescape(article["text"]))
        ], limit, offset)

    def get_article(self, article_id: str) -> str:
        article = self.thing("get_article", "articles", article_id, "article_id", "list_articles")
        return dumped({"success": True, "message": "Article retrieved successfully", "article": {
            "id": article["sys_id"], "title": article["short_description"], "text": article["text"], "knowledge_base": self.title(article, "knowledge_base", "title"),
            "category": self.title(article, "category", "label"), "workflow_state": "", "created": self.shown(article["created"]), "updated": self.shown(article["updated"]),
            "author": self.title(article, "author", "name"), "keywords": article.get("keywords", ""), "article_type": article["article_type"], "views": str(article["views"]),
        }})

    def article_category(self, tool: str, category: str, knowledge_base: str) -> str:
        base, found = self.things[knowledge_base], self.thing(tool, "article_categories", category, "category", "list_categories")
        if not base["active"]:
            raise self.failed(tool, f"knowledge_base: {base['title']} is not active; list_knowledge_bases with active shows those that are")
        if found["knowledge_base"] != knowledge_base or not found["active"]:
            raise self.failed(tool, f"category: {found['label']} is not an active category of {base['title']}; list_categories with knowledge_base and active shows those")
        return category

    def article(self, message: str, article: dict) -> str:
        article["updated"] = self.now()
        return json.dumps({"success": True, "message": message, "article_id": article["sys_id"], "article_title": article["short_description"], "workflow_state": article["workflow_state"]}, indent=2, ensure_ascii=False)

    def create_article(self, title: str, text: str, short_description: str, knowledge_base: str, category: str, keywords: str | None, article_type: str | None) -> str:
        tool, title = "create_article", title or short_description
        self.thing(tool, "knowledge_bases", knowledge_base, "knowledge_base", "list_knowledge_bases")
        if not title.strip() or not text.strip():
            raise self.failed(tool, "Failed to create article: title and text must not be empty")
        article = {
            "sys_id": self.new_id(), "short_description": title, "text": text, "knowledge_base": knowledge_base, "category": self.article_category(tool, category, knowledge_base),
            "article_type": self.one_of(tool, "article_type", article_type or "html", list(ARTICLE_TYPES)), "workflow_state": "draft", "author": self.state["user"], "views": 0,
            "created": self.now(), "updated": self.now(), **({"keywords": keywords} if keywords else {}),
        }
        self.state["articles"].append(article)
        return self.article("Article created successfully", article)

    def update_article(self, article_id: str, title: str | None, text: str | None, short_description: str | None, category: str | None, keywords: str | None) -> str:
        tool = "update_article"
        article = self.thing(tool, "articles", article_id, "article_id", "list_articles")
        fields = {name: value for name, value in {"title": title, "text": text, "short_description": short_description, "category": category, "keywords": keywords}.items() if value is not None}
        if not fields:
            raise self.failed(tool, "Failed to update article: no field to change was given")
        for name, value in fields.items():
            if not value.strip():
                raise self.failed(tool, f"Failed to update article: {name} must not be empty: an empty text changes nothing")
        if category:
            self.article_category(tool, category, article["knowledge_base"])
        if "title" in fields:
            fields = {"short_description": fields.pop("title")} | fields
        article.update(fields)
        return self.article("Article updated successfully", article)

    def publish_article(self, article_id: str, workflow_state: str | None, workflow_version: str | None) -> str:
        tool = "publish_article"
        article = self.thing(tool, "articles", article_id, "article_id", "list_articles")
        if workflow_version:
            raise self.failed(tool, "Failed to publish article: workflow_version is not supported here; leave it out")
        article["workflow_state"] = self.one_of(tool, "workflow_state", workflow_state or "published", list(WORKFLOW))
        return self.article("Article published successfully", article)

    # People.

    def department(self, name: str) -> str:
        """The sys_id of a department, which the data only names."""
        return hashlib.md5(f"department {name}".encode()).hexdigest()

    def user_row(self, user: dict) -> dict:
        manager, department = user.get("manager"), user.get("department")
        return {
            "sys_id": user["sys_id"], "user_name": user["user_name"], "name": user["name"], "email": user["email"], "title": user.get("title", ""),
            "department": self.reference("cmn_department", self.department(department), department) if department else "",
            "manager": self.reference("sys_user", manager, self.things[manager]["name"]) if manager else "",
            "phone": user.get("phone", ""), "mobile_phone": user.get("mobile_phone", ""), "active": str(user["active"]).lower(),
        }

    def get_user(self, user_id: str | None, user_name: str | None, email: str | None) -> str:
        field, value = next(((field, value) for field, value in (("sys_id", user_id), ("user_name", user_name), ("email", email)) if value), (None, ""))
        if field is None:
            raise self.failed("get_user", "At least one search parameter is required")
        for user in self.state["users"]:
            if user[field].casefold() == value.strip().casefold():
                return dumped({"success": True, "message": "User found", "user": self.user_row(user)})
        raise self.failed("get_user", f"User not found: no user has the {field} {value!r}; list_users with a query searches names, user names and emails")

    def list_users(self, limit: int, offset: int, active: bool | None, department: str | None, query: str | None) -> str:
        self.filters("list_users", limit, offset, query=query)
        if department:
            known = sorted({user["department"] for user in self.state["users"] if "department" in user})
            department = next((name for name in known if self.department(name) == department), None) or self.one_of("list_users", "department", department, known)
        rows = [
            self.user_row(user) for user in self.state["users"]
            if active in (None, user["active"]) and department in (None, "", user.get("department")) and has(query, user["name"], user["user_name"], user["email"])
        ][offset:offset + limit]
        return dumped({"success": True, "message": f"Found {len(rows)} users", "users": rows, "count": len(rows)})

    def list_groups(self, limit: int, offset: int, active: bool | None, query: str | None, type: str | None) -> str:
        self.filters("list_groups", limit, offset, query=query)
        if type:
            raise self.failed("list_groups", "type: groups have no types here; leave it out")
        rows = [
            {
                "sys_id": group["sys_id"], "name": group["name"], "description": group.get("description", ""),
                "manager": self.reference("sys_user", group["manager"], self.title(group, "manager", "name")) if "manager" in group else "",
                "email": group.get("email", ""), "active": str(group["active"]).lower(),
            }
            for group in self.state["groups"] if active in (None, group["active"]) and has(query, group["name"], group.get("description", ""))
        ][offset:offset + limit]
        return dumped({"success": True, "message": f"Found {len(rows)} groups", "groups": rows, "count": len(rows)})

    # The catalog.

    def item_row(self, item: dict, **more: str) -> dict:
        return {
            "sys_id": item["sys_id"], "name": item["name"], "short_description": item["short_description"], **more, "category": self.title(item, "category", "title"),
            "price": item["price"], "picture": "", "active": str(item["active"]).lower(), "order": "0",
        }

    def list_catalog_items(self, limit: int, offset: int, category: str | None, query: str | None, active: bool) -> str:
        self.filters("list_catalog_items", limit, offset, query=query)
        if category:
            self.thing("list_catalog_items", "catalog_categories", category, "category", "list_catalog_categories")
        return self.page("catalog_items", [
            self.item_row(item) for item in self.state["catalog_items"]
            if (item["active"] or not active) and category in (None, "", item.get("category")) and has(query, item["short_description"], item["name"])
        ], limit, offset, count="total", found="Retrieved")

    def get_catalog_item(self, item_id: str) -> str:
        if self.table.get(item_id) != "catalog_items":
            raise self.failed("get_catalog_item", f"Catalog item not found: {item_id}; give a sys_id that list_catalog_items shows")
        item = self.things[item_id]
        variables = [
            {
                "sys_id": variable["sys_id"], "name": variable["name"], "label": variable["label"], "type": variable["type"], "mandatory": str(variable["mandatory"]).lower(),
                "default_value": variable.get("default_value", ""), "help_text": variable.get("help_text", ""), "order": str((place + 1) * 100),
            }
            for place, variable in enumerate(item.get("variables", []))
        ]
        data = self.item_row(item, description=item.get("description", "")) | {"delivery_time": item.get("delivery_time", ""), "availability": item.get("availability", ""), "variables": variables}
        return json.dumps({"success": True, "message": f"Retrieved catalog item: {item['name']}", "data": data}, indent=2, ensure_ascii=False)

    def list_catalog_categories(self, limit: int, offset: int, query: str | None, active: bool) -> str:
        self.filters("list_catalog_categories", limit, offset, query=query)
        return self.page("catalog_categories", [
            {
                "sys_id": category["sys_id"], "title": category["title"], "description": category.get("description", ""), "parent": self.title(category, "parent", "title"),
                "icon": "", "active": str(category["active"]).lower(), "order": "0",
            }
            for category in self.state["catalog_categories"] if (category["active"] or not active) and has(query, category["title"], category.get("description", ""))
        ], limit, offset, count="total", found="Retrieved")


def has(query: str | None, *texts: str) -> bool:
    """Whether the phrase is in one of the texts; with none, always."""
    return any(plain((query or "").strip()) in plain(text) for text in texts)


def same(value: str) -> dict:
    """A value that is shown as it is kept."""
    return {"display_value": value, "value": value}
