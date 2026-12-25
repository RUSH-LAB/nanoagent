"""An Obsidian vault, through the connector mcp-obsidian.

The tools (connector.json, 14 of its 15) and what they return are those of https://github.com/MarkusPfundstein/mcp-obsidian
at 5ee0b84f, version 0.2.2 (tools.py, obsidian.py; MIT, see LICENSE). Obsidian has no connector of its own. Left out is
obsidian_complex_search, which runs formulas and regular expressions the agent writes. The connector asks the plugin
https://github.com/coddingtonbear/obsidian-local-rest-api; what that does is followed at 3.6.2 (5d5fdb2, MIT), the last version
that answers these calls:

  * requestHandler.ts: a folder is there as long as a file is in it, and folders are listed with a slash at their end; an
    append begins on a new line and makes a note that is missing; a patch needs its note and its target; errors are numbered;
  * its library markdown-patch 0.4.5: a heading's section ends at the next heading of its level or a higher one; a blank line
    before the next heading stays there; a text the target has already is refused; a patch of a property needs a text there.

What Obsidian does follows its help (help.obsidian.md, from github.com/obsidianmd/obsidian-help at 3b46c809), read on
2026-12-25: Tags (their characters, in any case, not a number alone), Properties (YAML, each name once, none nested, links in
quotes), Internal links (a block's id, at the end of its line or below it). obsidian-api at 3dd534d8, DataAdapter.remove:
deleting is for files. Periodic notes have the names obsidian-daily-notes-interface (constants.ts) gives them: 2026-03-01,
2026-W09, 2026-03, 2026-Q1 and 2026.

Where they document nothing, or the connector would mislead, the choice made here is this:

  * a search gives the notes that have any of the query's words but the smallest (the, is), those with the most first, then the
    newest; ``score`` is how many a note has, one in its name counted twice. Obsidian's own search asks for all the words, and its ranking is not public. A query has at most 1,000 characters;
  * obsidian_get_recent_periodic_notes fails in reality, since the plugin has no such request. Here it does what it says, for
    notes up to now, with each note's path, period and text;
  * a patch of a section puts its text on lines of its own, where the library can join it to the next heading; one of a block joins
    it to the block's first or last character, as the library does. Of two headings with one path, or two blocks with one id, where
    the library takes the last, none is taken;
  * a patch of a property always writes a text, as the connector sends no other: tags replaced with lunch is then no list, and
    the note has no tag, and done replaced with true is the text "true". The other properties stay as they are written;
  * properties are read by a small reader of YAML: texts, numbers, true, false, nothing and lists of them. A note with anything
    else is refused, in the data and from the agent, and so nothing here has properties that cannot be read;
  * headings are the lines that begin with #; those underlined are not seen;
  * a file's or folder's name differs from another in more than its case and has none of the characters in NOT_IN_NAMES, and a
    file's has an ending, letters and digits after a dot: Obsidian does not show a file without one. A tag is found in any case, with or without #;
  * weeks begin on Sunday, as in Obsidian's American English; times are in UTC; of two notes for one day the
    one in fewer folders is taken; a file that is not text cannot be read;
  * an error also says what to do.

The data file: ``vault``, its name; ``files``; and maybe ``periodic``, the folder of each kind of periodic note that is on
({"daily": "Journal"}, the text empty for the vault itself). A file has ``path`` (Recipes/Soup.md), ``modified`` and maybe ``created``
(UTC, 2026-02-02T10:14:09Z, not after now), and either ``content``, its text, or ``size`` in bytes.
"""

import json
import re
from datetime import date, datetime, timedelta

from apps import SMALL, App, ToolError, has, hits, problem, terms

TEXT, TIME = {"type": "string"}, {"type": "string", "pattern": "^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$"}
# How a period's notes are named.
PERIODS = {"daily": "[0-9]{4}-[0-9]{2}-[0-9]{2}", "weekly": "[0-9]{4}-W(?:0[1-9]|[1-4][0-9]|5[0-3])", "monthly": "[0-9]{4}-(?:0[1-9]|1[0-2])", "quarterly": "[0-9]{4}-Q[1-4]", "yearly": "[0-9]{4}"}
DATA = {
    "type": "object", "required": ["vault", "files"], "additionalProperties": False,
    "properties": {
        "vault": TEXT, "periodic": {"type": "object", "properties": dict.fromkeys(PERIODS, TEXT), "additionalProperties": False},
        "files": {"type": "array", "items": {
            "type": "object", "required": ["path", "modified"], "additionalProperties": False,
            "properties": {"path": TEXT, "modified": TIME, "created": TIME, "content": TEXT, "size": {"type": "integer", "minimum": 0}},
        }},
    },
}
NOT_IN_NAMES = '\\:*?"<>|#^[]'
MOST_PATH = 1000
# The plugin's messages, constants.ts and HTTP's own.
ERRORS = {
    40060: "Specified period is not enabled.", 40080: "The patch you provided could not be applied to the target content.", 40400: "Not Found",
    40461: "Periodic note does not exist for the specified period.", 40510: "Request method is valid only for file paths, not directories.",
    50000: "Internal Server Error",
}
FRONTMATTER = re.compile(r"---\r?\n(.*?)\r?\n---(?:\r?\n|\Z)", re.S)
QUOTED = r'"(?:[^"\\]|\\.)*"|\'(?:[^\']|\'\')*\''
PROPERTY = re.compile(rf"({QUOTED}|[^\s\-?:,\[\]{{}}#&*!|>'\"%@`][^:#]*):(?:[ \t]+(.*))?")
# In a tag: letters, digits, _, -, / and the symbols beyond ASCII, but no punctuation.
TAG = re.compile(r"(?<!\S)#((?:[\w/-]|[^\x00-\u02ff\s\u2000-\u206f\u3000-\u303f\uff00-\uff0f\uff1a-\uff20])+)")


def failure(message: str) -> ToolError:
    return ToolError(f"Caught Exception. Error: {message}")


def refusal(code: int, more: str) -> ToolError:
    """The plugin's numbered error, with what to do about it."""
    return failure(f"Error {code}: {ERRORS[code]}\n{more}")


def value(text: str) -> object:
    """A property's value, from what YAML has on one line; a ValueError when it is none this reader takes."""
    if text.startswith(("'", '"')):
        if not (found := re.fullmatch(rf"({QUOTED})(?:[ \t]+#.*)?", text)):
            raise ValueError("a quote does not end, or something follows it")
        return json.loads(found[1]) if text[0] == '"' else found[1][1:-1].replace("''", "'")
    if text.startswith("["):
        if not (found := re.fullmatch(rf"\[((?:{QUOTED}|[^'\"\[\]{{}}])*)\](?:[ \t]+#.*)?", text)):
            raise ValueError("lists inside a list are not supported; put a link in quotes, as \"[[Note]]\"")
        parts = [part.strip() for part in re.findall(rf"[ \t]*(?:{QUOTED})[^,]*|[^,]+", found[1])]
        return [value(part) for part in parts if part]
    text = re.split(r"(?:^|[ \t])#", text, maxsplit=1)[0].strip()
    if text[:1] and text[0] in "{}]&*!|>%@`," or re.match(r"[-?:](?:\s|$)", text) or re.search(r":(?:\s|$)", text):
        raise ValueError(f"{text[:60]!r} is not supported; put a text with such characters in quotes, on one line")
    if text.lower() in ("", "~", "null"):
        return None
    if text.lower() in ("true", "false"):
        return text.lower() == "true"
    if re.fullmatch(r"[-+]?[0-9]{1,15}", text):
        return int(text)
    if re.fullmatch(r"[-+]?(?:[0-9]{1,15}(?:\.[0-9]{0,15})?|\.[0-9]{1,15})(?:[eE][-+]?[0-9]{1,2})?", text):
        return float(text)
    return text


def properties(text: str) -> tuple[dict[str, object], dict[str, tuple[int, int]], int]:
    """A note's properties, the lines each is written on, and where the note's text begins after them."""
    if not (found := FRONTMATTER.match(text)):
        return {}, {}, 0
    known, places, lines, at = {}, {}, [line.rstrip(" \t\r") for line in found[1].split("\n")], 0
    while at < len(lines):
        begin, line = at, lines[at]
        at += 1
        if not line or line.lstrip().startswith("#"):
            continue
        try:
            if not (pair := PROPERTY.fullmatch(line)):
                raise ValueError("a property is written as name: value, on a line that begins with its name; nested ones are not supported")
            key = value(pair[1]) if pair[1][0] in "'\"" else pair[1].strip()
            if key in known:
                raise ValueError(f"there are two properties {key}")
            read = value(pair[2] or "")
            if read is None:
                items = []
                while at < len(lines) and re.match(r"[ \t]*(?:-(?:[ \t]|$)|#|$)", lines[at]):
                    if item := re.match(r"[ \t]*-(.*)", lines[at]):
                        items.append(value(item[1].strip()))
                    at += 1
                read = items or None
        except ValueError as error:
            raise ValueError(f"the property in line {begin + 2} of the note cannot be read ({line[:80]!r}): {error}") from error
        known[key], places[key] = read, (begin, at)
    return known, places, found.end()


def every(text: str, begin: int) -> list[tuple[int, str, int]]:
    """Each line from ``begin`` on: where it starts, and the number of the block of code it is in, or 0."""
    found, fence, number = [], "", 0
    for line in text[begin:].split("\n"):
        mark = re.match(r" {0,3}(`{3,}|~{3,})", line)
        number += bool(mark and not fence)
        found.append((begin, line.rstrip("\r"), number if fence or mark else 0))
        if not fence:
            fence = mark[1] if mark else ""
        elif mark and mark[1].startswith(fence) and line.strip() == mark[1]:
            fence = ""
        begin += len(line) + 1
    return found


def lines(text: str) -> list[tuple[int, str]]:
    """Each line of the note's text that is not in a block of code, and where it starts."""
    return [(at, line) for at, line, code in every(text, properties(text)[2]) if not code]


def heading(line: str) -> tuple[int, str] | None:
    """The level and text of a line that is a heading."""
    marked = line.lstrip(" ")
    level = len(marked) - len(rest := marked.lstrip("#"))
    if len(line) - len(marked) > 3 or not 1 <= level <= 6 or rest[:1] not in ("", " ", "\t"):
        return None
    bare = rest.rstrip().rstrip("#")
    return level, (rest if bare and bare[-1] not in " \t" else bare).strip()


def sections(text: str) -> list[tuple[str, int, int]]:
    """Each heading's path (Outer::Inner), and where its section begins, after its line, and ends."""
    marks = [(at, line, *found) for at, line in lines(text) if (found := heading(line))]
    found, above = [], []
    for index, (at, _, level, title) in enumerate(marks):
        above = [(over, name) for over, name in above if over < level] + [(level, title)]
        begin = text.find("\n", at) + 1 or len(text)
        found.append(("::".join(name for _, name in above), begin, next((later for later, _, other, _ in marks[index + 1:] if other <= level), len(text))))
    return found


def block(text: str, name: str) -> list[tuple[int, int]]:
    """Where each block with the id begins and ends, the id left out."""
    known, found = every(text, properties(text)[2]), []

    def joined(index: int) -> bool:
        """Whether the line above is of the same block."""
        above = known[index - 1] if index else (0, "", 0)
        return above[2] == known[index][2] and (above[2] > 0 or bool(above[1].strip()) and not heading(above[1]) and not heading(known[index][1]))

    for index, (at, line, code) in enumerate(known):
        if code or not re.search(rf"(?:^|\s)\^{re.escape(name)}$", line.rstrip()):
            continue
        end = at + len(line.rstrip()[:-len(name) - 1].rstrip())
        if alone := line.strip() == f"^{name}":  # below its block
            while index and not known[index - 1][1].strip() and not known[index - 1][2]:
                index -= 1
            index -= 1
            if index < 0:
                continue
            end = known[index][0] + len(known[index][1].rstrip())
        while joined(index) and (known[index][2] or alone or not re.match(r"\s*(?:[-*+]|[0-9]+[.)])\s", known[index][1])):
            index -= 1
        found.append((known[index][0], end))
    return found


def tags(text: str) -> list[str]:
    """The note's tags: those of its property and those in its text, without the #."""
    listed = properties(text)[0].get("tags")
    inline = [tag for _, line in lines(text) for tag in TAG.findall(re.sub(r"`[^`]*`", " ", line)) if not re.fullmatch("[0-9]+", tag)]
    return list(dict.fromkeys([str(tag).removeprefix("#") for tag in (listed if isinstance(listed, list) else []) if tag] + inline))


def legal(path: str) -> bool:
    return len(path) <= MOST_PATH and not re.search(f"[{re.escape(NOT_IN_NAMES)}\\0-\\x1f\\x7f]", path) and all(part and part[0] != "." and part == part.strip() for part in path.split("/"))


def ending(path: str) -> bool:
    """Whether the file's name has one: Meeting v1.2 and Dr. Smith have none."""
    return re.search(r"[^/]\.(?![0-9]+$)[A-Za-z0-9]+$", path) is not None


def stem(path: str) -> str:
    return path.rpartition("/")[2].rpartition(".")[0]


class Obsidian(App):
    def check_state(self) -> None:
        if wrong := problem(DATA, self.state, "the data", {}):
            raise ValueError(wrong)
        self.now = datetime.fromisoformat(f"{self.today}T00:00:00Z")
        self.files = {file["path"]: file for file in self.state["files"]}
        folded = [path.lower() for path in self.files]
        spelled = {path[:at] for path in self.files for at in range(len(path)) if path[at] == "/"}
        self.folders = {folder.lower(): folder for folder in spelled}
        if len(set(folded)) != len(self.state["files"]):
            raise ValueError("files: two have the same path, or differ only in its case")
        if len(self.folders) != len(spelled):
            raise ValueError("files: a folder is written in two ways, which differ only in their case")
        for path, file in self.files.items():
            if not legal(path) or not ending(path) or path.lower() in self.folders:
                raise ValueError(f"{path}: is no path for a file, has no ending such as .md, or is a folder too")
            if ("content" in file) == ("size" in file) or self.note(file) and "content" not in file:
                raise ValueError(f"{path}: must have either content or size, a note content")
            if any(datetime.fromisoformat(file[field]) > self.now for field in ("modified", "created") if field in file) or file.get("created", file["modified"]) > file["modified"]:
                raise ValueError(f"{path}: created after it was modified, or modified after the start of the run's date")
            if self.note(file):
                try:
                    properties(file["content"])
                except ValueError as error:
                    raise ValueError(f"{path}: {error}") from error
        if wrong := [folder for folder in self.state.get("periodic", {}).values() if folder and not legal(folder)]:
            raise ValueError(f"periodic: no paths for a folder: {wrong}")

    @staticmethod
    def note(file: dict) -> bool:
        return file["path"].lower().endswith(".md")

    def file(self, path: str, reads: bool = True) -> dict:
        path = path.removeprefix("/")
        if path in self.files:
            if reads and "content" not in self.files[path]:
                raise failure(f"{path} is not a text file, so its contents cannot be read here")
            return self.files[path]
        near = [other for other in self.files if other.lower() in (path.lower(), f"{path.lower()}.md") or stem(other).lower() == (stem(path) or path).lower()]
        raise refusal(40400, f"There is no file {path}. {'Is it ' + ' or '.join(sorted(near)[:5]) + '?' if near else 'obsidian_list_files_in_vault and obsidian_simple_search show the paths there are.'}")

    def write(self, path: str, content: str) -> None:
        """The file's new contents, and the file, when it is not there."""
        stamp = f"{self.today}T00:00:00Z"
        if self.note({"path": path}):
            try:
                properties(content)
            except ValueError as error:
                raise failure(f"{path} was not changed: {error}") from error
        if path not in self.files:
            self.files[path] = {"path": path, "created": stamp}
            self.state["files"].append(self.files[path])
        self.files[path] |= {"content": content, "modified": stamp}

    def target(self, path: str) -> str:
        """``path`` when a file is, or can be, written there."""
        path = path.removeprefix("/")
        if not path or path.endswith("/") or self.under(path):
            raise refusal(40510, "Give the path of a file, such as Folder/Note.md")
        if path not in self.files:
            if not legal(path):
                raise failure(f"{path[:200]} cannot be a file's path: none of its names may be empty, begin with a dot, begin or end with a space, or have one of {' '.join(NOT_IN_NAMES)}")
            if not ending(path):
                raise failure(f"{path} has no ending, and Obsidian would not show it: {'the note is' if f'{path}.md' in self.files else 'for a note, write'} {path}.md")
            names, there = path.split("/"), {other.lower(): other for other in self.files}
            for at in range(1, len(names) + 1):
                part = "/".join(names[:at])
                if other := there.get(part.lower()):
                    raise failure(f"{path} cannot be made: there is a file {other}")
                if (other := self.folders.get(part.lower(), part)) != part or at == len(names) and part.lower() in self.folders:
                    raise failure(f"{path} cannot be made: there is a folder {other}. Write it so")
        return path

    def under(self, folder: str) -> list[str]:
        """The files in the folder and in its folders; the empty text is the vault."""
        return [path for path in self.files if not folder or path.startswith(folder + "/")]

    def listed(self, folder: str) -> list[str]:
        rests = [path[len(folder) + 1 if folder else 0:] for path in self.under(folder)]
        return sorted({name + slash for name, slash, _ in (rest.partition("/") for rest in rests)})

    # The tools.

    def obsidian_list_files_in_vault(self) -> str:
        return json.dumps(self.listed(""), indent=2)

    def obsidian_list_files_in_dir(self, dirpath: str) -> str:
        return json.dumps(self.listed(self.folder(dirpath)), indent=2)

    def folder(self, path: str) -> str:
        folder = path.strip("/")
        if folder and not self.under(folder):
            raise refusal(40400, f"There is no folder {folder} with a file in it. obsidian_list_files_in_vault shows the vault's folders")
        return folder

    def obsidian_get_file_contents(self, filepath: str) -> str:
        if filepath.strip("/") not in self.files and self.under(folder := filepath.strip("/")):
            return json.dumps(json.dumps({"files": self.listed(folder)}))
        return json.dumps(self.file(filepath)["content"], indent=2)

    def obsidian_batch_get_file_contents(self, filepaths: list) -> str:
        if not filepaths:
            raise failure("filepaths is empty: give the path of each file to read")
        parts = []
        for path in filepaths:
            try:
                parts.append(f"# {path}\n\n{self.file(path)['content']}\n\n---\n\n")
            except ToolError as error:
                parts.append(f"# {path}\n\nError reading file: {str(error).removeprefix('Caught Exception. Error: ')}\n\n---\n\n")
        return "".join(parts)

    def obsidian_simple_search(self, query: str, context_length: int) -> str:
        if not terms(query):
            raise failure("the query has no word to search for")
        if len(query) > 1000:
            raise failure("the query has more than 1,000 characters: search for a few words")
        if context_length < 0:
            raise failure("context_length must be 0 or more")
        query = " ".join(dict.fromkeys([term for term in terms(query) if term.lower() not in SMALL] or terms(query)))
        notes = [file for file in self.files.values() if self.note(file)]
        for start in (False, True):  # whole words, or else the beginnings of words, which a name is always found by
            scores = {}
            for file in notes:
                named = hits(query, stem(file["path"]), start=True)
                scores[file["path"]] = named + max(named, hits(query, stem(file["path"]), file["content"], start=start))
            if any(scores.values()):
                break
        found = []
        for file in sorted((file for file in notes if scores[file["path"]]), key=lambda file: (scores[file["path"]], file["modified"]), reverse=True):
            name, content = stem(file["path"]), file["content"]
            matches = [{"context": name, "match_position": {"start": begin, "end": end}} for begin, end in self.places(query, name, True)]
            matches += [
                {"context": content[max(begin - context_length, 0):end + context_length], "match_position": {"start": begin, "end": end}}
                for begin, end in self.places(query, content, start)
            ]
            found.append({"filename": file["path"], "score": scores[file["path"]], "matches": matches})
        return json.dumps(found, indent=2)

    @staticmethod
    def places(query: str, text: str, start: bool) -> list[tuple[int, int]]:
        """Where the query's words are in the text."""
        found, tokens = set(), {}
        for token in re.finditer(r"\S+", text):
            tokens.setdefault(token[0], []).append(token.start())
        for term in terms(query):
            exact = [match.span() for match in re.finditer(re.escape(term.strip('"')), text, re.I)] if term[0] == '"' or not term.isascii() else []
            found.update(exact)
            for token, places in tokens.items() if not exact else ():
                if has(term, token, start=start):
                    words = [word.span() for word in re.finditer(r"[^\W_]+", token) if has(term, word[0], start=start)] or [(0, len(token))]
                    found.update((at + begin, at + end) for at in places for begin, end in words)
        return sorted(found)

    def obsidian_search_by_tag(self, tag: str, dirpath: str = "") -> str:
        if not (wanted := tag.strip().removeprefix("#").lower()):
            raise failure("tag is empty")
        paths = self.under(self.folder(dirpath))
        return json.dumps([path for path in paths if self.note(self.files[path]) and wanted in map(str.lower, tags(self.files[path]["content"]))], indent=2)

    def obsidian_get_frontmatter(self, filepath: str) -> str:
        file = self.file(filepath)
        return json.dumps(properties(file["content"])[0] if self.note(file) else {}, indent=2)

    def obsidian_append_content(self, filepath: str, content: str) -> str:
        path = self.target(filepath)
        before = self.file(path)["content"] if path in self.files else ""
        self.write(path, before + ("\n" if path in self.files and not before.endswith("\n") else "") + content)
        return f"Successfully appended content to {filepath}"

    def obsidian_put_content(self, filepath: str, content: str) -> str:
        path = self.target(filepath)
        if path in self.files:
            self.file(path)
        self.write(path, content)
        return f"Successfully uploaded content to {filepath}"

    def obsidian_delete_file(self, filepath: str, confirm: bool) -> str:
        if not confirm:
            raise failure("confirm must be set to true to delete a file")
        path = filepath.removeprefix("/")
        if path not in self.files and (not path.strip("/") or self.under(path.strip("/"))):
            raise refusal(40510, "Delete the files in the folder one by one; a folder without files is not there any more")
        self.state["files"].remove(self.file(path, reads=False))
        del self.files[path]
        return f"Successfully deleted {filepath}"

    def obsidian_patch_content(self, filepath: str, operation: str, target_type: str, target: str, content: str) -> str:
        file = self.file(filepath)
        if not self.note(file):
            raise failure(f"{file['path']} is not a note: obsidian_put_content replaces its contents")
        text = file["content"]
        if windows := "\r\n" in text and text.count("\r\n") == text.count("\n"):  # the patch's lines then end so too
            text, content = text.replace("\r\n", "\n"), content.replace("\r\n", "\n")
        patched = {"heading": self.patch_section, "block": self.patch_block, "frontmatter": self.patch_property}[target_type](text, operation, target, content)
        self.write(file["path"], patched.replace("\n", "\r\n") if windows else patched)
        return f"Successfully patched content in {filepath}"

    @staticmethod
    def fresh(old: str, content: str) -> None:
        if content.strip() in old:
            raise refusal(40080, "content-already-preexists-in-target: nothing was changed, since the target already has all of this text. To take text away, write the whole note with obsidian_put_content")

    def patch_section(self, text: str, operation: str, target: str, content: str) -> str:
        known = sections(text)
        found = [place for place in known if place[0] == target]
        if not found and "::" not in target:
            found = [place for place in known if place[0].rpartition("::")[2].lower() == target.strip().lower()]
            if len({place[0] for place in found}) > 1:
                raise failure(f"Ambiguous heading '{target}'. Candidates: {', '.join(place[0] for place in found[:50])}. Specify the qualified path with '::' delimiter.")
        if not found or not target:
            raise refusal(40080, f"invalid-target: the note has no heading {target!r}. Its headings are: {', '.join(place[0] for place in known[:50]) or 'none'}")
        if len(found) > 1:
            raise failure(f"Ambiguous heading '{target}': the note has {len(found)} with this path. obsidian_put_content can write the whole note")
        _, begin, end = found[0]
        old, after = text[begin:end], text[end:]
        self.fresh(old, content)
        before = text[:begin] if text[:begin].endswith("\n") else text[:begin] + "\n"
        if operation == "append":
            old = old if after else re.sub(r"\n+\Z", "\n", old)
            before += old if not old or old.endswith("\n") else old + "\n"
        rest = old + after if operation == "prepend" else after
        if rest and not content.endswith("\n"):
            content += "\n"
        if operation != "prepend" and after and text[:end].endswith("\n\n") and not content.endswith("\n\n"):
            content += "\n"
        return before + content + rest

    def patch_block(self, text: str, operation: str, target: str, content: str) -> str:
        name = target.removeprefix("^")
        found = block(text, name) if re.fullmatch("[A-Za-z0-9_-]+", name) else []
        if len(found) != 1:
            raise refusal(40080, f"invalid-target: the note has {len(found) or 'no'} blocks with the id ^{name}")
        [(begin, end)] = found
        old = text[begin:end]
        self.fresh(old, content)
        return text[:begin] + {"append": old + content, "prepend": content + old, "replace": content}[operation] + text[end:]

    def patch_property(self, text: str, operation: str, target: str, content: str) -> str:
        known, places, _ = properties(text)
        if target not in known:
            raise refusal(40080, f"invalid-target: the note has no property {target!r}. Its properties are: {', '.join(known) or 'none'}. obsidian_put_content can add one, with the whole note")
        if operation != "replace":
            if not isinstance(known[target], str):
                raise refusal(50000, f"Cannot merge objects of different types or unsupported types: {target} is not a text. obsidian_put_content can change it, with the whole note")
            content = known[target] + content if operation == "append" else content + known[target]
        begin, end = places[target]
        written = text.split("\n")
        shown = content
        try:
            plain = value(content) == content and "\n" not in content and "\r" not in content
        except ValueError:
            plain = False
        if not plain:
            shown = json.dumps(content, ensure_ascii=False)
        # The first line of the note is its ---.
        name = PROPERTY.fullmatch(written[begin + 1].rstrip(" \t\r"))[1].strip()
        return "\n".join([*written[:begin + 1], f"{name}: {shown}", *written[end + 1:]])

    # Periodic notes.

    def period(self, period: str) -> str:
        """The folder of the period's notes."""
        folders = self.state.get("periodic", {})
        if period not in folders:
            raise refusal(40060, f"The vault has notes that are {', '.join(folders)}" if folders else "The vault has no periodic notes")
        return folders[period]

    def current(self, period: str) -> str:
        """The name of the period's note for now."""
        day = self.today
        if period == "weekly":  # the week belongs to the year of its last day, a Saturday
            last = min(day.toordinal() + (5 - day.weekday()) % 7, date.max.toordinal())
            last = date.fromordinal(last)
            return f"{last.year:04}-W{(last.timetuple().tm_yday - 1) // 7 + 1:02}"
        return {"daily": day.isoformat(), "monthly": f"{day.year:04}-{day.month:02}", "quarterly": f"{day.year:04}-Q{(day.month + 2) // 3}", "yearly": f"{day.year:04}"}[period]

    def periodic(self, period: str) -> list[dict]:
        """The period's notes up to now, the newest first."""
        paths = [path for path in self.under(self.period(period)) if self.note(self.files[path]) and re.fullmatch(PERIODS[period], stem(path)) and stem(path) <= self.current(period)]
        return [self.files[path] for path in sorted(paths, key=lambda path: (stem(path), -path.count("/"), path), reverse=True)]

    def obsidian_get_periodic_note(self, period: str, type: str) -> str:
        if not (notes := self.periodic(period)) or stem(notes[0]["path"]) != self.current(period):
            folder = self.period(period)
            raise refusal(40461, f"It would be {folder + '/' if folder else ''}{self.current(period)}.md. obsidian_get_recent_periodic_notes shows the ones before")
        file = notes[0]
        if type == "content":
            return file["content"]
        stat = {name: int(datetime.fromisoformat(file[field]).timestamp() * 1000) for name, field in (("ctime", "created"), ("mtime", "modified")) if field in file}
        return json.dumps({
            "tags": tags(file["content"]), "frontmatter": properties(file["content"])[0], "stat": stat | {"size": len(file["content"].encode())},
            "path": file["path"], "content": file["content"],
        }, indent=2, ensure_ascii=False)

    def obsidian_get_recent_periodic_notes(self, period: str, limit: int, include_content: bool) -> str:
        return json.dumps([
            {"path": file["path"], "period": stem(file["path"]), **({"content": file["content"]} if include_content else {})}
            for file in self.periodic(period)[:limit]
        ], indent=2)

    def obsidian_get_recent_changes(self, limit: int, days: int) -> str:
        since = self.now - timedelta(min(days, (self.now.date() - date.min).days))
        notes = [file for file in self.files.values() if self.note(file) and datetime.fromisoformat(file["modified"]) >= since]
        notes.sort(key=lambda file: file["modified"], reverse=True)
        return json.dumps([{"filename": file["path"], "result": {"file.mtime": file["modified"].replace("Z", ".000Z")}} for file in notes[:limit]], indent=2)
