"""Context7, up-to-date documentation of code libraries, through the two tools of its MCP server.

The tools, their descriptions, the server's instructions and the form of the answers are those of https://github.com/upstash/context7 at 767eb78d (its
packages/mcp 4.9.19, MIT, see LICENSE). Left out are its experimental tools, off by default, and all about accounts and limits.

The rules are those of docs/api-guide.mdx and docs/openapi-enterprise.json there, read on 2026-12-25: an id is /owner/repo or
/websites/name, maybe with /version or @version. A version gets the release with its numbers, else a newer one of the same line, else
the current documentation, and a note says so when it is not the one asked for; a name that is no release, such as canary, is an error.
A version named in the question counts when the id and ``version`` give none, but not when it names several or a migration "from" one.
A bare number for which there is no release says nothing. A snippet has its title, source and text.

Context7 ranks with models of its own, so these are ours:

  * a library is found by any word of ``libraryName``, with or without a js at its end, in its title, id or description: the same name
    first, then those with the most words in title and id, then in the description, then with the most words of ``query``, then in the
    data's order;
  * a snippet is a part of a page under one heading. Those with any word of the question count, best first: a word is worth more the
    fewer snippets have it, and double in the title; code in ``language`` makes a snippet count three times. At most 10 are given,
    equals in the data's order. When none has a word of it, the answer says so;
  * a line is the releases with the same first number, and a pre-release (15.0.0-rc.1) is served only when asked for by name;
  * the version note's words; an id in capitals or not is the same.

The data: ``libraries``, each with ``id``, ``title``, ``description`` and ``pages``, its current documentation, and maybe the ``version`` this is of,
``versions``, {"v14.2.0": pages} for other releases, ``trust_score`` (0 to 10, shown as High from 7 and Medium from 4), ``benchmark_score`` (up
to 100) and ``snippets``, the number shown, else counted. A page has its ``source``, an address, and ``text``, Markdown with # headings, maybe
a file beside the data ({"file": ...}).
"""

import math
import re
from typing import Any

from apps import App, ToolError, has, hits, problem, terms, words

MOST, RULE = 10, "\n\n--------------------------------\n\n"
ASKING = {*"a an and are as at be by can do does for from how i in is it my of on or that the this to use using we what when where which why with you your".split()}
LANGUAGES = {name: group for group in ({"js", "javascript", "jsx", "mjs"}, {"ts", "typescript", "tsx"}, {"py", "python"}, {"c#", "csharp", "cs"}, {"c++", "cpp"}, {"sh", "bash", "shell", "zsh"}, {"go", "golang"}, {"rb", "ruby"}, {"rs", "rust"}, {"kt", "kotlin"}, {"yml", "yaml"}) for name in group}

SOME = {"type": "string", "pattern": r"\S"}
PAGES = {"type": "array", "minItems": 1, "items": {"type": "object", "properties": {"source": SOME, "text": SOME}, "required": ["source", "text"], "additionalProperties": False}}
LIBRARY = {
    "type": "object",
    "properties": {
        **{"id": {"type": "string", "pattern": r"^/[^/@\s]+/[^/@\s]+$"}, "title": SOME, "description": SOME, "pages": PAGES, "version": SOME, "versions": {"type": "object", "additionalProperties": PAGES}},
        **{"trust_score": {"type": "number", "minimum": 0, "maximum": 10}, "benchmark_score": {"type": "number", "minimum": 0, "maximum": 100}, "snippets": {"type": "integer", "minimum": 1}},
    },
    "required": ["id", "title", "description", "pages"], "additionalProperties": False,
}
STATE = {"type": "object", "properties": {"libraries": {"type": "array", "items": LIBRARY}}, "required": ["libraries"], "additionalProperties": False}


def numbers(version: str) -> tuple[int, ...]:
    """The numbers of a version as it is written in a project: ^15.4.3, v14, 3.x; none when it is a name."""
    found = re.fullmatch(r"[\^~=<>v\s]*([0-9]{1,9}(?:\.[0-9]{1,9})*)(?:\.[x*])*(?:[-+].*)?", version.strip(), re.IGNORECASE)
    return tuple(map(int, found[1].split("."))) if found else ()


def split(pages: list[dict[str, str]]) -> list[dict[str, str]]:
    """The snippets of pages: what is under each heading, titled with the headings above it."""
    found = []
    for page in pages:
        above, lines, fence = [], [], ""
        for line in [*page["text"].splitlines(), None]:
            mark = re.match(r"\s{0,3}(`{3,}|~{3,})", line or "")
            heading = None if fence or line is None else re.match(r"(#{1,6})\s+(.*?)[\s#]*$", line)
            if heading or line is None:
                if text := "\n".join(lines).strip():
                    found.append({"title": " > ".join(title for _, title in above) or page["source"], "source": page["source"], "text": text})
                lines = []
            else:
                lines.append(line)
            if heading:
                above = [*((level, title) for level, title in above if level < len(heading[1])), (len(heading[1]), heading[2])]
            elif mark:
                fence = "" if fence and mark[1].startswith(fence) else fence or mark[1]
    return found


class Context7(App):
    def check_state(self) -> None:
        if wrong := problem(STATE, self.state, "the data", {}):
            raise ValueError(wrong)
        self.libraries = {row["id"].casefold(): row for row in self.state["libraries"]}
        if len(self.libraries) != len(self.state["libraries"]):
            raise ValueError("libraries: two have the same id")
        self.releases: dict[str, dict[str, list[dict[str, str]]]] = {}
        for key, row in self.libraries.items():
            tags = [*([row["version"]] if "version" in row else []), *row.get("versions", {})]
            if len({numbers(tag) + (self.early(tag) and tag,) for tag in tags}) != len(tags) or not all(map(numbers, tags)) or "versions" in row and "version" not in row:
                raise ValueError(f"library {row['id']}: each version must have a number of its own, such as v14.2.0, and with versions the current version is needed")
            self.releases[key] = {row.get("version", ""): split(row["pages"]), **{tag: split(pages) for tag, pages in row.get("versions", {}).items()}}
            if not all(self.releases[key].values()):
                raise ValueError(f"library {row['id']}: a version has no text under its headings")

    @staticmethod
    def early(tag: str) -> bool:
        return "-" in tag

    def normalize_arguments(self, tool: dict[str, Any], arguments: dict[str, Any]) -> dict[str, Any]:
        """The server takes these other names of its arguments, and an optional one left empty counts as not given."""
        other = {"userQuery": "query", "question": "query"}
        if tool["name"] == "query-docs":
            other |= dict.fromkeys(("context7CompatibleLibraryID", "libraryID", "libraryName"), "libraryId")
        named = {name: value for key, value in arguments.items() if (name := other.get(key, key)) == key or name not in arguments}
        return {key: value for key, value in named.items() if key in tool["inputSchema"]["required"] or value is not None and (not isinstance(value, str) or value.strip())}

    def resolve_library_id(self, query: str, libraryName: str) -> str:
        if not terms(libraryName) or not terms(query):
            raise ToolError("query and libraryName are required, and must have a letter or a digit")
        found, names = [], [name for name in (libraryName, re.sub(r"[.\s-]?js\b", "", libraryName, flags=re.IGNORECASE)) if terms(name)]
        for row in self.libraries.values():
            named, told = (max(hits(name, *texts) for name in names) for texts in ((row["title"], row["id"]), (row["description"],)))
            if named or told:
                same = any("".join(words(name)) in ("".join(words(row["title"])), "".join(words(row["id"]))) for name in names)
                asked = sum(has(term, row["title"], row["description"]) for term in self.asked(query))
                found.append(((same, named, told, asked), row))
        if not found:
            return "No documentation libraries found matching your query."
        return "Available Libraries:\n\n" + "\n----------\n".join(map(self.shown, (row for _, row in sorted(found, key=lambda one: one[0], reverse=True))))

    def shown(self, row: dict[str, Any]) -> str:
        trust = row.get("trust_score")
        return "\n".join([
            *(f"- Title: {row['title']}", f"- Context7-compatible library ID: {row['id']}", f"- Description: {row['description']}"),
            f"- Code Snippets: {row.get('snippets', len(self.releases[row['id'].casefold()][row.get('version', '')]))}",
            f"- Source Reputation: {'Unknown' if trust is None else 'High' if trust >= 7 else 'Medium' if trust >= 4 else 'Low'}",
            *([f"- Benchmark Score: {row['benchmark_score']}"] if row.get("benchmark_score") else []),
        ])

    @staticmethod
    def asked(query: str) -> list[str]:
        """The words of a question that say what it is about, or all when none does."""
        return list(dict.fromkeys(term for term in terms(query) if term.casefold().strip("?!.,") not in ASKING)) or terms(query)

    def named(self, row: dict[str, Any], query: str) -> tuple[str, bool]:
        """The version that the question names, and whether it surely is this library's: beside its name, with a v or a point."""
        name = rf"\b{re.escape(row['title'])}\s+"
        found = re.findall(rf"({name}|\bversion\s+|^)(v?[0-9]+(?:\.[0-9]+)*)\b", query, re.IGNORECASE)
        if len({numbers(version) for _, version in found}) != 1 or re.search(rf"\b(?:from|to|and|or|vs\.?)\s+(?:{name}|version\s+)?v?[0-9]", query, re.IGNORECASE):
            return "", False
        return found[0][1], any(before.strip().casefold() not in ("", "version") and not version.isdecimal() for before, version in found)

    def release(self, row: dict[str, Any], asked: str) -> tuple[str, bool]:
        """The release to serve for a version, and whether it is the one asked for."""
        tags, current = [tag for tag in self.releases[row["id"].casefold()] if tag], row.get("version", "")
        if asked.casefold() == "latest":
            return current, True
        if same := [tag for tag in tags if tag.casefold().lstrip("v") == asked.casefold().lstrip("v")]:
            return same[0], True
        if not (wanted := numbers(asked)):
            raise ToolError(f"version_not_found: {row['id']} has no version {asked}. Its versions: {', '.join(tags) or 'only the current documentation'}")
        # 15.4 is 15.4.0.
        stable = sorted(((*numbers(tag), 0, 0), tag) for tag in tags if not self.early(tag))[::-1]
        fits = [] if self.early(asked) else [tag for full, tag in stable if full[:len(wanted)] == wanted]
        newer = [tag for full, tag in stable if full[0] == wanted[0] and full >= wanted]
        return (fits or newer or [current])[0], bool(fits)

    def query_docs(self, libraryId: str, query: str, language: str = "", version: str = "") -> str:
        path = re.fullmatch(r"(/[^/@\s]+/[^/@\s]+)(?:[/@](\S+))?", libraryId.strip())
        if path is None or (row := self.libraries.get(path[1].casefold())) is None:
            raise ToolError(f"Library \"{libraryId}\" not found. Please check the library ID, which has the form /org/project: resolve-library-id gives it.")
        if not terms(query):
            raise ToolError("query and libraryId are required, and query must have a letter or a digit")
        asked, sure = (given.strip(), True) if (given := version or path[2] or "") else self.named(row, query)
        tag, exact = self.release(row, asked) if asked else (row.get("version", ""), True)
        if not exact and not sure:
            tag, exact = row.get("version", ""), True
        snippets, words_asked = self.releases[row["id"].casefold()][tag], self.asked(query)
        note = "" if exact else f"Note: version {asked} of {row['id']} is not indexed. This is the documentation of {'version ' + tag if tag else 'its current version'}.{RULE}"
        rows = [({term for term in words_asked if has(term, one["title"])}, {term for term in words_asked if has(term, one["title"], one["text"])}, one) for one in snippets]
        worth = {term: math.log(1 + len(rows) / count) for term in words_asked if (count := sum(term in every for _, every, _ in rows))}
        speech = LANGUAGES.get(language.strip().casefold(), {language.strip().casefold()})
        scored = []
        for title, every, one in rows:
            codes = {code.casefold() for code in re.findall(r"^\s{0,3}(?:`{3,}|~{3,})\s*([^\s`{]+)", one["text"], re.MULTILINE)}
            scored.append((sum(worth[term] * (1 + (term in title)) for term in words_asked if term in every) * (3 if codes & speech else 1), one))
        best = [one for score, one in sorted(scored, key=lambda pair: -pair[0]) if score][:MOST]
        if not best:
            return f"{note}No documentation of {row['id']} matches this query. Try other words."
        return note + RULE.join(f"### {one['title']}\n\nSource: {one['source']}\n\n{one['text']}" for one in best)
