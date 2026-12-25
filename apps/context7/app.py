"""Context7, up-to-date documentation of code libraries, through the two tools of its MCP server.

The tools, their descriptions, the server's instructions and the form of the answers are those of https://github.com/upstash/context7 at 767eb78d (its
packages/mcp 4.9.19, MIT, see LICENSE). Left out are its experimental tools, off by default, and all about accounts and limits.

The rules are those of docs/api-guide.mdx and docs/openapi-enterprise.json there, read on 2026-12-25: an id is /owner/repo or
/websites/name, maybe with /version or @version. A version gets the newest release with its numbers, else the newest of the same line
(the guide has both a newer and the closest one), else the current documentation, and a note says so when it is not the one asked for; a
name that is no release, such as canary, is an error. A version named in the question counts when the id and ``version`` give none, but
not when it names several or a migration "from" one. A bare number for which there is no release says nothing. A snippet has its
title, source and text.

Context7 ranks with models of its own, so these are ours:

  * a library is found by any word of ``libraryName`` in its title, id or description, or the beginning of one in title and id. First
    comes the same name, without a js at its end, an npm scope or a version, then a title that begins with it (postgres), then those
    with the most words, then with the most words of ``query``, then in the data's order;
  * a snippet is a part of a page under one heading. Those with any word of the question count, best first: a word is worth more the
    fewer snippets have it, and double in the title, and the library's own name and version count only when nothing else is asked;
    code in ``language`` makes a snippet count three times. At most 10 are given, equals in the data's order. When none has a word of
    it, the answer lists the headings;
  * the name beside a version may be written as nextjs, Next or next.js@14; "in v14" counts like "version 14", and the next 15
    minutes are no version. Limits such as >=14 <16 or 14 || 15 get the newest release within them;
  * a line is the releases with the same first number, and a pre-release (15.0.0-rc.1) is served only when asked for by name;
  * the version note's words; an id in capitals or not is the same.

The data: ``libraries``, each with ``id``, ``title``, ``description`` and ``pages``, its current documentation, and maybe the ``version`` this is of,
``versions``, {"v14.2.0": pages} for other releases, ``trust_score`` (0 to 10, shown as High from 7 and Medium from 4), ``benchmark_score`` (up
to 100) and ``snippets``, the number shown, else counted. A page has its ``source``, an address, and ``text``, Markdown with # headings, maybe
a file beside the data ({"file": ...}).
"""

import math
import re
from itertools import pairwise
from typing import Any

from apps import App, ToolError, has, hits, problem, terms, words

MOST, NAMED, RULE = 10, 40, "\n\n--------------------------------\n\n"
ASKING = {*"a an and are as at be by can do does for from how i in is it my of on or that the this to use using we what when where which why with you your".split()}
LANGUAGES = {name: group for group in ({"js", "javascript", "jsx", "mjs"}, {"ts", "typescript", "tsx"}, {"py", "python"}, {"c#", "csharp", "cs"}, {"c++", "cpp"}, {"sh", "bash", "shell", "zsh"}, {"go", "golang"}, {"rb", "ruby"}, {"rs", "rust"}, {"kt", "kotlin"}, {"yml", "yaml"}) for name in group}

SOME = {"type": "string", "pattern": r"\S"}
PAGES = {"type": "array", "minItems": 1, "items": {"type": "object", "properties": {"source": {"type": "string", "pattern": r"^https?://\S+$"}, "text": SOME}, "required": ["source", "text"], "additionalProperties": False}}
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


# What the next 15 of something may be, which are no version of Next.js.
UNITS = r"\s*-?\s*(?:(?:milli)?seconds?|secs?|ms|minutes?|mins?|hours?|days?|weeks?|months?|years?|requests?|calls?|times|items?|entries|rows|users?|steps?|pages?(?!\s+(?:router|dir)))\b"
COMPARED = r"(\^|~[>=]?|[<>]=?|={1,3}|!=)?\s*v?([0-9]{1,9}(?:\.[0-9]{1,9})*)(?:\.[x*])*"


def allows(limits: str, full: tuple[int, ...]) -> bool:
    """Whether a release is within limits such as >=14 <16, all of which hold."""
    for sign, text in re.findall(COMPARED, limits):
        want = tuple(map(int, text.split(".")))
        least, start = full >= (*want, 0, 0)[:3], full[:len(want)]
        same = {"^": 1 if want[0] else 2, "~": min(len(want), 2), "~>": max(len(want) - 1, 1), "~=": max(len(want) - 1, 1)}.get(sign, 0)
        if not {">=": least, "<": not least, ">": start > want, "<=": start <= want, "!=": start != want}.get(sign, least and full[:same] == want[:same] if same else start == want):
            return False
    return True


def plain(name: str) -> str:
    """A library's name as names are compared: without case, signs, an npm scope and a js at the end."""
    joined = "".join(words(re.sub(r"^@[^/\s]+/", "", name.strip())))
    return re.sub(r"(?<=.)js$", "", joined)


def split(pages: list[dict[str, str]]) -> list[dict[str, str]]:
    """The snippets of pages: what is under each heading, titled with the headings above it."""
    found = []
    for page in pages:
        above, lines, fence = [], [], ""
        for line in [*page["text"].splitlines(), None]:
            mark = re.match(r"\s{0,3}(`{3,}|~{3,})", line or "")
            heading = None if fence or line is None else re.match(r"(#{1,6})\s+(.*?)(?:\s+#+)?\s*$", line)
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
            known = [((*numbers(tag), 0, 0)[:max(3, len(numbers(tag)))], self.early(tag) and tag) for tag in tags]
            if any(not early and full > known[0][0] for full, early in known):
                raise ValueError(f"library {row['id']}: the current version {row['version']} is older than one of its versions")
            if len(set(known)) != len(tags) or not all(map(numbers, tags)) or "versions" in row and "version" not in row:
                raise ValueError(f"library {row['id']}: each version must have a number of its own, such as v14.2.0, and with versions the current version is needed")
            self.releases[key] = {row.get("version", ""): split(row["pages"]), **{tag: split(pages) for tag, pages in row.get("versions", {}).items()}}
            if not all(self.releases[key].values()):
                raise ValueError(f"library {row['id']}: a version has no text under its headings")
            if row.get("snippets", 10**9) < len(self.releases[key][row.get("version", "")]):
                raise ValueError(f"library {row['id']}: it has more snippets than {row['snippets']}")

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
        # A version at the end is no part of the name, unless a library is called so.
        names = [re.sub(r"^\s*@[^/\s]+/", "", name) for name in (libraryName, re.sub(r"[\s@(]+v?[0-9][0-9.x]*\)?\s*$", "", libraryName)) if plain(name)]
        found = []
        for row in self.libraries.values():
            title, texts = row["title"], (row["title"], row["id"])
            ranks = [
                (
                    3 if plain(name) == plain(title) else 2 if plain(name) in (plain(row["id"].split("/")[2]), plain(row["id"])) else int(self.begins(plain(name), title)),
                    hits(re.sub(r"[.\s-]?js\s*$", "", name, flags=re.IGNORECASE), *texts), len(plain(name)) > 2 and hits(plain(name), *texts, start=True), hits(name, row["description"]),
                )
                for name in names
            ]
            if any(max(ranks)):
                asked = sum(has(term, title, row["description"]) for term in self.asked(query))
                found.append(((*max(ranks), asked), row))
        if not found:
            return "No documentation libraries found matching your query."
        return "Available Libraries:\n\n" + "\n----------\n".join(map(self.shown, (row for _, row in sorted(found, key=lambda one: one[0], reverse=True))))

    @staticmethod
    def begins(name: str, title: str) -> bool:
        """Whether a name is the beginning of a title of one word: postgres of PostgreSQL."""
        return len(name) > 3 and title.isalnum() and plain(title).startswith(name)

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
        """The words of a question that say what it is about, or all when none does, and two neighbours as one: use effect."""
        pairs = [one + other for one, other in pairwise(words(query)) if (one + other).isalpha()]
        return [*(list(dict.fromkeys(term for term in terms(query) if term.casefold().strip("?!.,") not in ASKING)) or terms(query)), *dict.fromkeys(pairs)]

    def named(self, row: dict[str, Any], query: str) -> tuple[str, bool]:
        """The version that the question names, and whether it surely is this library's: beside its name, with a v or a point."""
        names, found = {plain(row["title"]), plain(row["id"].split("/")[2])}, []
        for number in re.finditer(r"(?<![\w.$])v?[0-9]{1,9}(?:\.[0-9]{1,9})*(?![\w%])", query, re.IGNORECASE):
            before = query[:number.start()].rstrip(" @([")
            said = re.sub(r"\bversion$", "", before, flags=re.IGNORECASE).split()
            beside = next((said[at:] for at in range(max(len(said) - 4, 0), len(said)) if plain("".join(said[at:])) in names or self.begins(plain(said[at]), row["title"]) and at == len(said) - 1), None)
            if beside and "".join(words("".join(beside))) != "".join(words(row["title"])) and re.match(UNITS, query[number.end():], re.IGNORECASE):
                continue
            if beside or not said or before != before.removesuffix("version") or number[0][0] in "vV" and said[-1].casefold() in ASKING:
                source = said[:len(said) - len(beside or ())][-1:]
                follows = re.match(r"\s*(?:to|->|/|\u2192)\s*v?[0-9]|\s*(?:and|or|vs\.?|,)\s*v?[0-9][0-9.]*\s*(?:$|[^\w\s])", query[number.end():], re.IGNORECASE)
                if follows or source and (source[0].casefold() == "between" or source[0].casefold() == "from" and re.search(r"\b(?:upgrad|migrat|updat|mov|port|switch)|\bto\b", query, re.IGNORECASE)):
                    return "", False
                found.append((number[0], bool(beside) and not number[0].isdecimal()))
        return (found[0][0], any(sure for _, sure in found)) if len({numbers(version) for version, _ in found}) == 1 else ("", False)

    def release(self, row: dict[str, Any], asked: str) -> tuple[str, bool]:
        """The release to serve for a version, and whether it is the one asked for."""
        tags, current = [tag for tag in self.releases[row["id"].casefold()] if tag], row.get("version", "")
        if asked.casefold() in ("latest", "*", "x"):
            return current, True
        if same := [tag for tag in tags if tag.casefold().lstrip("v") == asked.casefold().lstrip("v")]:
            return same[0], True
        # 15.4 is 15.4.0.
        stable = sorted(((*numbers(tag), 0, 0), tag) for tag in tags if not self.early(tag))[::-1]
        if wanted := () if re.match(r"\s*(?:[<>]|~=)", asked) else numbers(asked):
            fits = [] if self.early(asked) else [tag for full, tag in stable if full[:len(wanted)] == wanted]
            return (fits or [tag for full, tag in stable if full[0] == wanted[0]] or [current])[0], bool(fits)
        ranges = [re.sub(r"(\S+)\s+-\s+(\S+)", r">=\1 <=\2", part).strip() for part in asked.split("||")]
        if not all(re.fullmatch(rf"{COMPARED}(?:[\s,]+{COMPARED})*", part) for part in ranges):
            raise ToolError(f"version_not_found: {row['id']} has no version {asked}. Its versions: {', '.join(tags) or 'only the current documentation'}")
        fits = [tag for full, tag in stable if any(allows(part, full[:3]) for part in ranges)]
        return (fits or [current])[0], bool(fits)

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
        snippets = self.releases[row["id"].casefold()][tag]
        # The library's own name and version say nothing of what is asked about it, unless nothing else is said.
        topic = re.sub(rf"\b(?:version\s+)?{re.escape(asked)}(?!\w)", " ", query, flags=re.IGNORECASE) if asked else query
        topic = " ".join(word for word in re.sub(re.escape(row["title"]), " ", topic, flags=re.IGNORECASE).split() if plain(word) != plain(row["title"]) and not self.begins(plain(word), row["title"]))
        words_asked = self.asked(topic if any(term.casefold() not in ASKING for term in terms(topic)) else query)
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
            titles = list(dict.fromkeys(one["title"] for one in snippets))
            more = f"\n- and {len(titles) - NAMED} more" if len(titles) > NAMED else ""
            return f"{note}No documentation of {row['id']} has a word of this query. It is about:\n" + "\n".join(f"- {title}" for title in titles[:NAMED]) + more
        return note + RULE.join(f"### {one['title']}\n\nSource: {one['source']}\n\n{one['text']}" for one in best)
