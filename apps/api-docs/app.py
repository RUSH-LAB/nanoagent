"""The documentation of the other apps of a run: which there are, what tools each has, and how a tool is called.

It is modelled on the ApiDocs app of AppWorld (Trivedi et al., 2024, https://arxiv.org/abs/2407.18901v1, the listings of its APIs in the
appendix). Its code is published only encrypted, and was not opened. From the paper are the names of the four tools, of their arguments
and of the fields in an answer, and the defaults and limits of a page. The descriptions in connector.json are written here.

Where the paper does not say, or this app differs, the choice made here is this:

  * the documentation is read from the apps' own connector.json, so it says what the apps' servers say. An API is one of their tools, by
    its plain name: a harness may put the app's name before it. There is no path or method, as no app has a web address;
  * a parameter has its ``schema`` as the app has it, not AppWorld's type, default and constraints. ``definitions`` are those that a
    schema refers to with $defs, and ``response_schema`` is there when the app has one;
  * a search finds the tools whose names, descriptions or parameters have a word of the query other than a, of and the like. A word counts
    more the fewer tools have it, and twice in the name of the tool or its app. An empty query finds every tool;
  * the paper answers with plain lists. Here each is in an object, and ``total`` counts all that a search found, also on other pages;
  * neither case nor -, _ and spaces count in a name, and null is an optional argument left out.

The data file: ``apps``, the ones that are documented, in the order shown: ``name``, a folder of apps/, a ``description``, and ``texts``
when its connector.json has {{user}} or the like: what the case's data for that app has there. They are to be the other apps of the case:
this app cannot see which those are, only that it is not one itself, and a run is retired only by a change to an app that its case uses.
"""

import re
from math import log
from pathlib import Path

from apps import SMALL, App, ToolError, connector, present, problem, terms

TEXT = {"type": "string", "pattern": r"[^\t\n\r ]"}
APP = {
    "type": "object", "required": ["name", "description"], "additionalProperties": False,
    "properties": {"name": {"type": "string", "pattern": "^[a-z0-9-]+$"}, "description": TEXT, "texts": {"type": "object", "additionalProperties": {"type": "string"}}},
}
DATA = {"type": "object", "required": ["apps"], "additionalProperties": False, "properties": {"apps": {"type": "array", "items": APP, "minItems": 1}}}


def same(name: str) -> str:
    return re.sub(r"[\s_-]", "", name).casefold()


def spaced(name: str) -> str:
    return re.sub(r"(?<=[a-z0-9])(?=[A-Z])|[_-]", " ", name)


class ApiDocs(App):
    def check_state(self) -> None:
        if wrong := problem(DATA, self.state, "the data", {}):
            raise ValueError(wrong)
        self.docs: dict[str, dict[str, dict]] = {}
        for app in self.state["apps"]:
            folder = Path(__file__).parent.parent / app["name"]
            if folder == Path(__file__).parent or not (folder / "connector.json").is_file() or same(app["name"]) in map(same, self.docs):
                raise ValueError(f"the data: {app['name']} is no other app of apps/, or is there twice")
            texts = app.get("texts", {})
            if set(texts) != (needed := set(re.findall(r"\{\{(\w+)\}\}", (folder / "connector.json").read_text(encoding="utf-8")))):
                raise ValueError(f"the data: {app['name']}: texts must have what its connector.json needs: {', '.join(sorted(needed)) or 'nothing'}")
            self.docs[app["name"]] = {tool["name"]: self.doc(app["name"], tool) for tool in connector(folder, texts)["tools"]}

    def doc(self, app_name: str, tool: dict) -> dict:
        schema = tool["inputSchema"]
        parameters = [{"name": name, "required": name in schema.get("required", []), "schema": one} for name, one in schema.get("properties", {}).items()]
        doc = {"app_name": app_name, "api_name": tool["name"], "description": tool.get("description", ""), "parameters": parameters}
        return doc | ({"definitions": schema["$defs"]} if "$defs" in schema else {}) | ({"response_schema": tool["outputSchema"]} if "outputSchema" in tool else {})

    def normalize_arguments(self, tool: dict, arguments: dict) -> dict:
        return {name: value for name, value in arguments.items() if value is not None or name in tool["inputSchema"]["required"]}

    def app(self, name: str) -> dict[str, dict]:
        if (found := next((app for app in self.docs if same(app) == same(name)), None)) is None:
            raise ToolError(f"There is no app {name}. The apps are: {', '.join(self.docs)}")
        return self.docs[found]

    def show_app_descriptions(self) -> dict:
        return {"apps": [{"name": app["name"], "description": app["description"]} for app in self.state["apps"]]}

    def show_api_descriptions(self, app_name: str) -> dict:
        return {"apis": [{"name": doc["api_name"], "description": doc["description"]} for doc in self.app(app_name).values()]}

    def show_api_doc(self, app_name: str, api_name: str) -> dict:
        docs = self.app(app_name)
        if (doc := next((doc for name, doc in docs.items() if same(name) == same(api_name)), None)) is None:
            raise ToolError(f"{app_name} has no API {api_name}. Its APIs are: {', '.join(docs)}")
        return doc

    def search_api_docs(self, query: str, page_index: int, page_limit: int) -> dict:
        found = [doc for docs in self.docs.values() for doc in docs.values()]
        if query.strip():
            if not (asked := terms(query)):
                raise ToolError("query has no word to search for")
            query = " ".join(term for term in asked if term.casefold() not in SMALL) or query
            has = []
            for doc in found:
                about = [doc["description"], *(f"{spaced(one['name'])} {one['schema'].get('description', '')}" for one in doc["parameters"])]
                named = present(query, spaced(doc["app_name"]), spaced(doc["api_name"]))
                has.append(dict.fromkeys(present(query, *about), 1) | dict.fromkeys(named, 2))
            weight = {term: log(1 + len(found) / sum(term in one for one in has)) for one in has for term in one}
            scores = [sum(weight[term] * times for term, times in one.items()) for one in has]
            found = [found[at] for at in sorted(range(len(found)), key=lambda at: -scores[at]) if scores[at]]
        return {"total": len(found), "results": found[page_index * page_limit:(page_index + 1) * page_limit]}
