"""A knowledge graph as an assistant's memory: entities, what is noted about each, and the relations between them.

The nine tools (connector.json) are those of the reference memory server, src/memory/index.ts in
https://github.com/modelcontextprotocol/servers at 27190e14 (version 2.2.4; Apache-2.0 and MIT, see LICENSE), their schemas written as its
zod schemas are in JSON Schema. The rules are those of that code and its descriptions: names, types and observations match exactly, case
and spaces too; an entity or relation that is there already is skipped, and named in ``skipped``; a relation needs both its entities, and a
new observation its entity, or the whole call fails; deleting an entity deletes its relations; deleting what is not there is a success that
says so; search_nodes finds the query as one piece of text in a name, a type or an observation, in the order of the graph; and an entity
comes with every relation that touches it, though the other end is not in the answer.

Where this app differs, the choice made here is this:

  * the text of an answer is the object the server gives as structuredContent. The server writes the bare list there, for some tools,
    and what was skipped in a second text;
  * null for an option, and an empty list of entityTypes, count as not given, where the server refuses them;
  * the graph as an MCP resource, and its limits of size, which are off unless set, are not there.

The name of the folder is not memory, as that is a toolset of Hermes. The data file is the graph: ``entities`` and ``relations``, in the
form of the server's answers. No two entities have the same name, no two relations are the same, and both ends of each are there.
"""

from apps import App, ToolError, problem

TEXTS = {"type": "array", "items": {"type": "string"}}


def record(**fields: dict) -> dict:
    return {"type": "object", "properties": fields, "required": list(fields), "additionalProperties": False}


ENTITY = record(name={"type": "string"}, entityType={"type": "string"}, observations=TEXTS)
RELATION = record(**dict.fromkeys(("from", "to", "relationType"), {"type": "string"}))
DATA = record(entities={"type": "array", "items": ENTITY}, relations={"type": "array", "items": RELATION})


def one_each(items: list) -> list:
    """The items without repeats, in their order."""
    return [item for at, item in enumerate(items) if item not in items[:at]]


def only(form: dict, items: list[dict]) -> list[dict]:
    """The items with no field but the form's: the server drops others."""
    return [{field: item[field] for field in form["properties"]} for item in items]


class MemoryGraph(App):
    def check_state(self) -> None:
        if wrong := problem(DATA, self.state, "the data", {}):
            raise ValueError(wrong)
        relations = self.state["relations"]
        self.entities = {entity["name"]: entity for entity in self.state["entities"]}
        if len(self.entities) < len(self.state["entities"]) or len({tuple(relation.values()) for relation in only(RELATION, relations)}) < len(relations):
            raise ValueError("the data: two entities have the same name, or two relations are the same")
        if lost := [relation for relation in relations if not {relation["from"], relation["to"]} <= set(self.entities)]:
            raise ValueError(f"the data: there is no entity at an end of {lost[0]}")
        if twice := [name for name, entity in self.entities.items() if len(set(entity["observations"])) < len(entity["observations"])]:
            raise ValueError(f"the data: {twice[0]} has the same observation twice")

    def normalize_arguments(self, tool: dict, arguments: dict) -> dict:
        required = tool["inputSchema"].get("required", [])
        return {name: value for name, value in arguments.items() if name in required or value not in (None, [])}

    def entity(self, name: str) -> dict:
        if name not in self.entities:
            raise ToolError(f"Entity with name {name} not found")
        return self.entities[name]

    def shown(self, entities: list[dict], limit: int | None) -> dict:
        """The entities, their observations up to the limit, and every relation that touches one."""
        names = {entity["name"] for entity in entities}
        if limit is not None:
            entities = [entity | {"observations": entity["observations"][:limit], "observationCount": len(entity["observations"])} for entity in entities]
        return {"entities": entities, "relations": [relation for relation in self.state["relations"] if names & {relation["from"], relation["to"]}]}

    def create_entities(self, entities: list[dict]) -> dict:
        made, skipped = {}, []
        for entity in only(ENTITY, entities):
            if entity["name"] in self.entities or entity["name"] in made:
                skipped.append(entity["name"])
            else:
                made[entity["name"]] = entity | {"observations": list(dict.fromkeys(entity["observations"]))}
        self.state["entities"] += made.values()
        return {"entities": list(made.values()), **({"skipped": skipped} if skipped else {})}

    def create_relations(self, relations: list[dict]) -> dict:
        made, skipped = [], []
        for relation in only(RELATION, relations):
            self.entity(relation["from"])
            self.entity(relation["to"])
            (skipped if relation in self.state["relations"] or relation in made else made).append(relation)
        self.state["relations"] += made
        return {"relations": made, **({"skipped": skipped} if skipped else {})}

    def add_observations(self, observations: list[dict]) -> dict:
        results = []
        for asked in observations:
            entity = self.entity(asked["entityName"])
            new = [text for text in dict.fromkeys(asked["contents"]) if text not in entity["observations"]]
            entity["observations"] += new
            results.append({"entityName": asked["entityName"], "addedObservations": new})
        return {"results": results}

    def delete_entities(self, entityNames: list[str]) -> dict:  # noqa: N803 - the tool's argument
        asked = list(dict.fromkeys(entityNames))
        missing = [name for name in asked if name not in self.entities]
        self.state["entities"] = [entity for entity in self.state["entities"] if entity["name"] not in asked]
        self.state["relations"] = [relation for relation in self.state["relations"] if not {relation["from"], relation["to"]} & set(asked)]
        left = f"Deleted {len(asked) - len(missing)} of {len(asked)} entities. Not found: {', '.join(missing)}"
        return {"success": True, "message": left if missing else "Entities deleted successfully"}

    def delete_observations(self, deletions: list[dict]) -> dict:
        asked = one_each([(deletion["entityName"], text) for deletion in deletions for text in deletion["observations"]])
        there = [(name, text) for name, text in asked if name in self.entities and text in self.entities[name]["observations"]]
        for name, text in there:
            self.entities[name]["observations"].remove(text)
        missing = [deletion["entityName"] for deletion in deletions if deletion["entityName"] not in self.entities]
        left = f"Deleted {len(there)} of {len(asked)} observations." + (f" Entities not found: {', '.join(missing)}" if missing else "")
        return {"success": True, "message": left if len(there) < len(asked) else "Observations deleted successfully"}

    def delete_relations(self, relations: list[dict]) -> dict:
        asked = one_each(only(RELATION, relations))
        kept = [relation for relation in self.state["relations"] if relation not in asked]
        gone = len(self.state["relations"]) - len(kept)
        self.state["relations"] = kept
        left = f"Deleted {gone} of {len(asked)} relations. The rest matched nothing."
        return {"success": True, "message": left if gone < len(asked) else "Relations deleted successfully"}

    def read_graph(self, entityTypes: list[str] | None = None, observationLimit: int | None = None) -> dict:  # noqa: N803 - the tool's arguments
        return self.shown([entity for entity in self.state["entities"] if entityTypes is None or entity["entityType"] in entityTypes], observationLimit)

    def search_nodes(self, query: str, limit: int | None = None, observationLimit: int | None = None) -> dict:  # noqa: N803 - the tool's argument
        found = [entity for entity in self.state["entities"] if any(query.lower() in text.lower() for text in (entity["name"], entity["entityType"], *entity["observations"]))]
        return self.shown(found[:limit], observationLimit)

    def open_nodes(self, names: list[str], observationLimit: int | None = None) -> dict:  # noqa: N803 - the tool's argument
        return self.shown([entity for entity in self.state["entities"] if entity["name"] in names], observationLimit)
