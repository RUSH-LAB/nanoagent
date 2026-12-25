"""Simplenote, through the connector its maker offers, simplenote-mcp.

The tools (connector.json, all 11, with those that write turned on) and what they return are those of
https://github.com/Automattic/simplenote-mcp at d3028c9, version 2.1.0 (src/tools/, src/providers/simperium-api.ts; MIT, see
LICENSE). Its rules:

  * a note's title is its first line. Pinned notes are listed first, then the ones changed last;
  * every change makes a new version, and a change that changes nothing makes none; an earlier version that is not kept any more
    is left out of the history. Going back to a version also brings back its tags, its pin and whether it is in the trash;
  * an update never empties a note, never cuts one of more than 500 characters by more than half, and never changes a note in
    the trash.

https://simplenote.com/help/, read on 2026-12-25: deleted notes go to the trash, from which they can be restored, and keep their
versions. The maker's own app (github.com/Automattic/simplenote-electron at c82488b5; lib/utils/tag-hash.ts, lib/tag-input,
lib/tag-field): a tag is the same in any case, and a space or a comma ends it.

Where they document nothing, or the connector would mislead, the choice made here is this:

  * a search gives the notes that have any of the query's words but the smallest (the, is), those with the most first, one in the
    title counted twice, then the ones changed last, where the connector looks for the whole query as one text. A query without a word, such as an emoji,
    is looked for as it is. A query has at most 1,000 characters;
  * a tag is found in any case, where the connector compares its letters. One with a space or a comma is refused, where the
    connector takes what the app could not make. A new tag is listed after the others and stays when no note has it.
    A note keeps the spelling it was given, Home, where the list may say home: compare tags in any case;
  * a tag that is an email address is, in the maker's app (lib/utils/is-email-tag.ts, lib/dialogs/share), a person the note is shared
    with. Such a tag thus shares the note, and an update without it ends that; here it is a tag like any other, listed too;
  * a result is the object the connector gives as structuredContent ({"notes": [...]}); its text has what is inside that;
  * the connector pauses after 5 changes in 30 seconds to have the user asked. No time passes here, and so it never does;
  * a note may have any length, and an error also says what to do.

The data file: ``account``, the user's email address, which no tool shows; ``tags``, the names of all tags in their order; and ``notes``. A note has
``id``, ``content``, ``created`` and ``modified`` (UTC, 2026-02-02T10:14:09Z, not after now), and maybe ``tags``, ``pinned``, ``markdown``, ``deleted``
(in the trash), ``version`` (1 when left out) and ``history``, its earlier versions, oldest first, each with ``version``, ``content``, ``modified``
and maybe ``tags``, ``pinned``, ``markdown``, ``deleted``. Versions the history does not have are no longer kept.
"""

import hashlib
import re
import unicodedata
import uuid
from datetime import datetime

from apps import SMALL, App, ToolError, has, hits, problem, terms

TEXT, YES, WHOLE = {"type": "string"}, {"type": "boolean"}, {"type": "integer", "minimum": 1}
TIME = {"type": "string", "format": "date-time", "pattern": "^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$"}
# What a version of a note has.
KEPT = {"content": TEXT, "modified": TIME, "tags": {"type": "array", "items": TEXT}, "pinned": YES, "markdown": YES, "deleted": YES, "version": WHOLE}
EARLIER = {"type": "object", "required": ["version", "content", "modified"], "additionalProperties": False, "properties": KEPT}
NOTE = {
    "type": "object", "required": ["id", "content", "created", "modified"], "additionalProperties": False,
    "properties": {"id": {"type": "string", "minLength": 1}, "created": TIME, "history": {"type": "array", "items": EARLIER}, **KEPT},
}
DATA = {
    "type": "object", "required": ["account", "tags", "notes"], "additionalProperties": False,
    "properties": {"account": TEXT, "tags": {"type": "array", "items": TEXT}, "notes": {"type": "array", "items": NOTE}},
}
PREVIEW = 100


def same(tag: str) -> str:
    """What two spellings of one tag have in common."""
    return unicodedata.normalize("NFC", tag).lower()


def title(content: str) -> str:
    return content.split("\n")[0].strip()[:100] or "(empty)"


def shown(time: str) -> str:
    return time.replace("Z", ".000Z")


def filled(version: dict) -> dict:
    """A note, or an earlier version of it, with what it may leave out."""
    return {"tags": [], "pinned": False, "markdown": False, "deleted": False, "version": 1} | version


def snippet(query: str, content: str) -> str:
    """The text around the first place that has the query, or else one of its words, or else the beginning."""
    found = re.search(re.escape(query.strip()), content, re.I)
    if not found:
        wanted = terms(query)
        found = next((word for word in re.finditer(r"\S+", content) if any(has(term, word[0], start=True) for term in wanted)), None)
    start, end = (max(found.start() - 40, 0), found.end() + 60) if found else (0, PREVIEW)
    return ("..." if start else "") + content[start:end].strip() + ("..." if end < len(content) else "")


class Simplenote(App):
    def check_state(self) -> None:
        if wrong := problem(DATA, self.state, "the data", {}):
            raise ValueError(wrong)
        self.now = f"{self.today}T00:00:00Z"
        self.notes = {note["id"]: note for note in self.state["notes"]}
        if len(self.notes) != len(self.state["notes"]):
            raise ValueError("notes: two have the same id")
        tags = {same(tag) for tag in self.state["tags"]}
        if len(tags) != len(self.state["tags"]) or any(not tag or re.search(r"[\s,]", tag) for tag in tags):
            raise ValueError("tags: one is there twice, is empty, or has a space or a comma")
        for note in self.state["notes"]:
            versions = [*note.get("history", []), filled(note)]
            if [one["version"] for one in versions] != sorted({one["version"] for one in versions}):
                raise ValueError(f"note {note['id']}: the versions in its history must rise, and end below its own")
            for time in (note["created"], *(one["modified"] for one in versions)):
                datetime.fromisoformat(time)  # a ValueError for a day that is not there
            times = [note["created"], *(one["modified"] for one in versions), self.now]
            if times != sorted(times):
                raise ValueError(f"note {note['id']}: created, the versions' modified, modified and the start of the run's date must follow one another")
            for one in versions:
                names = [same(tag) for tag in one.get("tags", [])]
                if len(set(names)) != len(names) or not tags.issuperset(names):
                    raise ValueError(f"note {note['id']}: a tag is there twice, or is not among the tags")

    def note(self, id: str) -> dict:
        if id not in self.notes:
            raise ToolError(f"Error: Note not found: {id}. search_notes and list_notes show the ids; include_deleted shows the trash too")
        return filled(self.notes[id])

    def change(self, id: str, new: dict) -> int:
        """The note's new version, the one before kept in its history."""
        old = self.note(id)
        earlier = {name: old[name] for name in KEPT}
        changed = old | new | {"modified": self.now, "version": old["version"] + 1, "history": [*old.get("history", []), earlier]}
        self.state["notes"].remove(self.notes[id])
        self.put(changed)
        return changed["version"]

    def put(self, note: dict) -> None:
        """The note, before all others of the same time, and its new tags."""
        self.state["notes"].insert(0, note)
        self.notes[note["id"]] = note
        known = {same(tag) for tag in self.state["tags"]}
        self.state["tags"] += [tag for tag in note["tags"] if same(tag) not in known]

    @staticmethod
    def given(tags: list[str]) -> list[str]:
        """The tags as they were given, each once."""
        if wrong := [tag for tag in tags if not tag or re.search(r"[\s,]", tag)]:
            raise ToolError(f"Error: {wrong[0]!r} cannot be a tag: a tag has no space and no comma, and is not empty. Write road-trip, or give two tags")
        return list({same(tag): tag for tag in reversed(tags)}.values())[::-1]

    @staticmethod
    def full(note: dict) -> dict:
        return {"id": note["id"], "content": note["content"], "tags": note["tags"], **{name: note[name] for name in ("pinned", "markdown", "deleted")}, "created": shown(note["created"]), "modified": shown(note["modified"])}

    def latest(self, include_deleted: bool) -> list[dict]:
        notes = [filled(note) for note in self.state["notes"]]
        return sorted((note for note in notes if include_deleted or not note["deleted"]), key=lambda note: note["modified"], reverse=True)

    # The tools.

    def list_tags(self) -> dict:
        return {"tags": [{"name": tag, "index": index} for index, tag in enumerate(self.state["tags"])]}

    def list_notes(self, limit: int, include_deleted: bool, tag: str = "") -> dict:
        notes = [note for note in self.latest(include_deleted) if not tag or same(tag) in map(same, note["tags"])]
        notes.sort(key=lambda note: not note["pinned"])
        return {"notes": [
            {"id": note["id"], "title": title(note["content"]), "tags": note["tags"], "pinned": note["pinned"], "modified": shown(note["modified"]), "deleted": note["deleted"]}
            for note in notes[:limit]
        ]}

    def search_notes(self, query: str, limit: int, include_deleted: bool) -> dict:
        if not query.strip():
            raise ToolError("Error: the query is empty. list_notes shows the notes")
        if len(query) > 1000:
            raise ToolError("Error: the query has more than 1,000 characters. Search for a few words")
        query = " ".join(dict.fromkeys([term for term in terms(query) if term.lower() not in SMALL] or terms(query))) or query.strip()
        notes = self.latest(include_deleted)
        for start in (False, True):  # whole words, or else the beginnings of words, which a title is always found by
            scores = {}
            for note in notes:
                named = hits(query, title(note["content"]), start=True)
                scores[note["id"]] = named + max(named, hits(query, note["content"], *note["tags"], start=start))
                if not terms(query):  # an emoji
                    scores[note["id"]] = int(any(query in text for text in (note["content"], *note["tags"])))
            if any(scores.values()):
                break
        notes.sort(key=lambda note: scores[note["id"]], reverse=True)
        return {"notes": [
            {"id": note["id"], "title": title(note["content"]), "tags": note["tags"], "snippet": snippet(query, note["content"]), "modified": shown(note["modified"]), "deleted": note["deleted"]}
            for note in notes if scores[note["id"]]
        ][:limit]}

    def get_note(self, id: str, include_deleted: bool) -> dict:
        note = self.note(id)
        if note["deleted"] and not include_deleted:
            raise ToolError("Note is deleted. Use include_deleted: true to retrieve it.")
        return {"note": self.full(note)}

    def create_note(self, content: str, tags: list | None = None, markdown: bool = True, pinned: bool = False) -> dict:
        tags = self.given(tags or [])
        while (id := str(uuid.UUID(bytes=hashlib.sha256(f"note {self.new_number()}".encode()).digest()[:16], version=4))) in self.notes:
            pass
        self.put({"id": id, "content": content, "tags": tags, "pinned": pinned, "markdown": markdown, "deleted": False, "created": self.now, "modified": self.now, "version": 1})
        return {"result": {"success": True, "id": id, "version": 1, "title": title(content)}}

    def update_note(self, id: str, content: str | None = None, tags: list | None = None, markdown: bool | None = None, pinned: bool | None = None) -> dict:
        new = {name: value for name, value in (("content", content), ("tags", tags), ("markdown", markdown), ("pinned", pinned)) if value is not None}
        if not new:
            raise ToolError("Error: At least one field (content, tags, markdown, pinned) must be provided.")
        if content is not None and not content.strip():
            raise ToolError("Error: Refusing to replace note content with blank text. Use `trash_note` if you want to remove this note.")
        note = self.note(id)
        if note["deleted"]:
            raise ToolError("Error: Note is in the trash and cannot be updated. Restore it with restore_note to edit.")
        before = len(note["content"])
        if content is not None and before > 500 and len(content) < before * 0.5:
            raise ToolError(
                f"Error: Refusing to shrink note from {before} to {len(content)} characters ({round(len(content) / before * 100)}% of the original). This usually "
                "means the assistant did not see the full note before writing — call get_note first and verify the entire content is visible before retrying. "
                "If the user genuinely wants to replace this note with much shorter content, use trash_note followed by create_note instead of update_note."
            )
        if tags is not None:
            new["tags"] = self.given(tags)
        return {"result": {"success": True, "id": id, "version": note["version"] if self.alike(note, note | new) else self.change(id, new)}}

    @staticmethod
    def alike(one: dict, other: dict) -> bool:
        return set(one["tags"]) == set(other["tags"]) and all(one[name] == other[name] for name in ("content", "pinned", "markdown", "deleted"))

    def moved(self, id: str, deleted: bool) -> dict:
        """The note, in the trash or out of it."""
        if self.note(id)["deleted"] != deleted:
            self.change(id, {"deleted": deleted})
        return self.note(id)

    def trash_note(self, id: str) -> dict:
        note = self.moved(id, True)
        return {"result": {"success": True, "id": id, "title": title(note["content"]), "trashed_at": shown(note["modified"])}}

    def restore_note(self, id: str) -> dict:
        note = self.moved(id, False)
        return {"result": {"success": True, "id": id, "title": title(note["content"]), "restored_at": shown(note["modified"])}}

    # Versions.

    def versions(self, id: str) -> list[dict]:
        """The note and its earlier versions, the newest first."""
        note = self.note(id)
        return [note, *(note | filled(earlier) for earlier in reversed(note.get("history", [])))]

    def version(self, id: str, version: int) -> dict:
        kept = self.versions(id)
        for one in kept:
            if one["version"] == version:
                return one
        raise ToolError(f"Error: Version {version} of note {id} not available; it may not exist or may be outside Simperium's retention window. The versions kept are {', '.join(str(one['version']) for one in kept[:25])}")

    def get_note_version(self, id: str, version: int) -> dict:
        return {"note": self.full(one := self.version(id, version)) | {"version": one["version"]}}

    def get_note_history(self, id: str, limit: int) -> dict:
        kept = self.versions(id)
        current = kept[0]["version"]
        return {"history": {"id": id, "current_version": current, "entries": [
            {"version": one["version"], "modified_at": shown(one["modified"]), "content_preview": one["content"][:PREVIEW] + ("…" if len(one["content"]) > PREVIEW else "")}
            for one in kept if one["version"] > current - limit
        ]}}

    def revert_note(self, id: str, version: int) -> dict:
        note, wanted = self.note(id), self.version(id, version)
        unchanged = self.alike(note, wanted)
        new = note["version"] if unchanged else self.change(id, {name: wanted[name] for name in ("content", "tags", "pinned", "markdown", "deleted")})
        return {"result": {"success": True, "id": id, "reverted_from_version": version, "new_version": new, "no_op": unchanged}}
