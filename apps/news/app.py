"""News feeds: the RSS feeds a person follows and their articles, through a connector to the reader Miniflux, read only.

The tools (connector.json, 10 of its 44) are those of https://github.com/tssujt/miniflux-mcp 0.9.1 at 4129c17 (MIT, see LICENSE),
whose errors and compact feeds are kept. Of the connectors to a feed reader it is the one whose service has a documented API;
https://github.com/richardwooding/feed-mcp has more stars, but no search and no read or unread. Left out: all that changes the
account or fetches (new feeds and categories, marking as read, starring, refreshing), users, API keys, icons and enclosures by
id, export, and get_feed_entry and get_category_entry, which give what get_entry does. The benchmark Claw-Eval's own service has
the same feeds, categories and articles, and one more tool, which sends a newsletter: that is another app's work here.

What Miniflux does follows its API's reference, github.com/miniflux/v2 at 0947372, internal/api/README.md, read on 2026-12-25:

  * entries come by ``published_at``, the oldest first, unless ``order`` and ``direction`` say otherwise, then by id; 100 of them, at
    most 1,000, and 0 is 1,000; ``total`` counts them before limit and offset; all filters must fit;
  * ``search`` looks in title and content as PostgreSQL's websearch_to_tsquery: all words, whatever their endings, "phrases", or, -word.
    Entries that are alike in ``order`` come by how well they fit, the title before the content;
  * ``before`` and ``after`` are seconds since 1970, and leave out that very second; a negative or fractional number is cut or not
    given; ``published_at`` is in the user's timezone, every other time in UTC;
  * a feed or category that is not there is an error, 400 for a filter and 404 for an id; so is a status but read and unread, though the
    connector's schema still has removed.

Where nothing settles it, the choice made here is this:

  * the reader's database is an English one, so a search passes over PostgreSQL's English common words (the, from, what), of which us
    is none;
  * a feed and the user are shown without their settings (scraper rules, notifications, theme), and texts are written as they
    are, not with \\u003c for <;
  * ``reading_time`` is the words by 265 a minute, Miniflux's own default, the characters by 500 in Chinese and its like.

The data file has the ``user``, whose reader it is, ``categories``, ``feeds`` and ``entries``, with the fields of :data:`DATA`. A feed names its
category and an entry its feed by id. An entry is unread unless ``status`` says read. Times are written 2026-02-11T08:00:00Z, and none may be
after the start of the run's date. ``content`` is HTML or plain text, or {"file": "001/article.html"}.
"""

import hashlib
import html
import json
import math
import re
from collections import Counter
from datetime import UTC, datetime, time
from typing import Any
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from apps import App, ToolError, has, hits, problem, terms, words

# The words PostgreSQL leaves out of an English search: its src/backend/snowball/stopwords/english.stop.
STOP = set((
    "i me my myself we our ours ourselves you your yours yourself yourselves he him his himself she her hers herself it its itself they them their theirs themselves what which who whom "
    "this that these those am is are was were be been being have has had having do does did doing a an the and but if or because as until while of at by for with about against between "
    "into through during before after above below to from up down in out on off over under again further then once here there when where why how all any both each few more most other "
    "some such no nor not only own same so than too very s t can will just don should now"
).split())


def record(properties: dict[str, Any], *required: str) -> dict[str, Any]:
    return {"type": "object", "properties": properties, "required": list(required), "additionalProperties": False}


def every(item: dict[str, Any]) -> dict[str, Any]:
    return {"type": "array", "items": item}


ID, TEXT, ANY, FLAG, LINK = {"type": "integer", "minimum": 1, "maximum": 2**53}, {"type": "string", "pattern": r"\S"}, {"type": "string"}, {"type": "boolean"}, {"type": "string", "pattern": r"^https?://\S+$"}
TIME = {"type": "string", "pattern": r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$"}
DATA = record({
    "user": record({"id": ID, "username": TEXT, "is_admin": FLAG, "language": TEXT, "timezone": TEXT}, "id", "username", "timezone"),
    "categories": every(record({"id": ID, "title": TEXT, "hide_globally": FLAG}, "id", "title")),
    "feeds": every(record({"id": ID, "title": TEXT, "feed_url": LINK, "site_url": LINK, "category": ID, "description": ANY, "language": ANY, "disabled": FLAG, "hide_globally": FLAG, "checked_at": TIME,
                           "parsing_error_message": TEXT, "parsing_error_count": ID}, "id", "title", "feed_url", "site_url", "category")),
    "entries": every(record({"id": ID, "feed": ID, "title": TEXT, "url": LINK, "content": ANY, "published_at": TIME, "author": ANY, "status": {"enum": ["read", "unread"]}, "starred": FLAG, "tags": every(TEXT), "language": ANY,
                             "comments_url": LINK, "created_at": TIME, "changed_at": TIME, "enclosures": every(record({"id": ID, "url": LINK, "mime_type": TEXT, "size": ID}, "id", "url", "mime_type"))}, "id", "feed", "title", "url", "content", "published_at")),
}, "user", "categories", "feeds", "entries")  # fmt: skip


def shown(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, indent=2)


def plain(content: str) -> str:
    """An article without its markup, its scripts and its styles."""
    kept, inside = [], ""
    for part in re.split(r"(?i)(</?(?:script|style)\b[^<>]*>)", content):
        name = re.match(r"(?i)<(/?)(script|style)\b", part)
        if not name:
            kept += [] if inside else [part]
        elif not inside or name[1] and name[2].lower() == inside:
            inside = "" if name[1] else name[2].lower()
    return html.unescape(re.sub(r"<[a-zA-Z/!][^<>]*>", " ", " ".join(kept)))


def reading_time(text: str) -> int:
    letters = [letter for letter in text if letter.isalpha()][:99]
    together = sum(bool(re.match("[\u3040-\u30ff\u3100-\u312f\u3400-\u9fff\ua000-\ua4cf\uac00-\ud7af]", letter)) for letter in letters) > len(letters) // 2
    return math.ceil(len(text) / 500) if together else math.ceil(len(text.split()) / 265)


def bad(what: str, why: str) -> ToolError:
    return ToolError(f"Failed to fetch {what}: miniflux: bad request ({why})")


class News(App):
    def check_state(self) -> None:
        if wrong := problem(DATA, self.state, "the data", {}):
            raise ValueError(wrong)
        try:
            self.zone = ZoneInfo(self.state["user"]["timezone"])
        except (ZoneInfoNotFoundError, ValueError, OSError) as error:
            raise ValueError(f"user: there is no timezone {self.state['user']['timezone']}") from error
        self.now = datetime.combine(self.today, time(), self.zone)
        self.items = {kind: {item["id"]: item for item in self.state[kind]} for kind in ("categories", "feeds", "entries")}
        for kind, items in self.items.items():
            if len(items) < len(self.state[kind]):
                raise ValueError(f"{kind}: two have the same id")
        if len({category["title"].casefold() for category in self.state["categories"]}) < len(self.state["categories"]) or len({feed["feed_url"] for feed in self.state["feeds"]}) < len(self.state["feeds"]):
            raise ValueError("two categories have the same title, or two feeds the same feed_url")
        for feed in self.state["feeds"]:
            if feed["category"] not in self.items["categories"]:
                raise ValueError(f"feeds: {feed['id']} is in category {feed['category']}, which is not there")
            if ("parsing_error_message" in feed) != ("parsing_error_count" in feed):
                raise ValueError(f"feeds: {feed['id']} has only one of parsing_error_message and parsing_error_count")
            if "checked_at" in feed and self.moment(feed["checked_at"]) > self.now:
                raise ValueError(f"feeds: {feed['id']} is checked after the start of the run's date")
        self.texts, self.times = {}, {}
        for entry in self.state["entries"]:
            published = entry["published_at"]
            created = entry.get("created_at", published)
            self.times[entry["id"]] = times = {name: self.moment(value) for name, value in (("published_at", published), ("created_at", created), ("changed_at", entry.get("changed_at", created)))}
            if entry["feed"] not in self.items["feeds"]:
                raise ValueError(f"entries: {entry['id']} is from feed {entry['feed']}, which is not there")
            if max(times.values()) > self.now or times["changed_at"] < times["created_at"]:
                raise ValueError(f"entries: {entry['id']} has a time after the start of the run's date, or is changed before it was created")
            if "checked_at" in (feed := self.items["feeds"][entry["feed"]]) and self.moment(feed["checked_at"]) < times["created_at"]:
                raise ValueError(f"feeds: {feed['id']} is checked before its entry {entry['id']} was created")
            self.texts[entry["id"]] = (entry["title"], plain(entry["content"]))
        files = [file["id"] for entry in self.state["entries"] for file in entry.get("enclosures", [])]
        if len({(entry["feed"], entry["url"]) for entry in self.state["entries"]}) < len(self.state["entries"]) or len(set(files)) < len(files):
            raise ValueError("two entries of one feed have the same url, or two enclosures the same id")

    def normalize_arguments(self, tool: dict[str, Any], arguments: dict[str, Any]) -> dict[str, Any]:
        """The connector sends no empty text and no null."""
        for name, value in arguments.items():
            if isinstance(value, float) and not math.isfinite(value):
                raise ToolError(f"{name} must be a number, not {value}")
        return {name: value for name, value in arguments.items() if value not in (None, "")}

    def moment(self, text: str) -> datetime:
        return datetime.fromisoformat(text)

    def category(self, number: int) -> dict[str, Any]:
        category = self.items["categories"][number]
        return {"id": number, "title": category["title"], "user_id": self.state["user"]["id"], "hide_globally": category.get("hide_globally", False)}

    def feed(self, feed: dict[str, Any]) -> dict[str, Any]:
        return {"id": feed["id"], "user_id": self.state["user"]["id"], "feed_url": feed["feed_url"], "site_url": feed["site_url"], "title": feed["title"], "description": feed.get("description", ""), "language": feed.get("language", ""),
                "checked_at": feed.get("checked_at", self.now.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")), "parsing_error_message": feed.get("parsing_error_message", ""), "parsing_error_count": feed.get("parsing_error_count", 0),
                "disabled": feed.get("disabled", False), "hide_globally": feed.get("hide_globally", False), "category": self.category(feed["category"])}  # fmt: skip

    def compact(self, feed: dict[str, Any]) -> dict[str, Any]:
        category = self.items["categories"][feed["category"]]
        return {"id": feed["id"], "title": feed["title"], "feed_url": feed["feed_url"], "disabled": feed.get("disabled", False), "category": {"id": category["id"], "title": category["title"]}}

    def entry(self, entry: dict[str, Any]) -> dict[str, Any]:
        """An entry as the API gives it, but for its feed."""
        user, created = self.state["user"]["id"], entry.get("created_at", entry["published_at"])
        return {
            "id": entry["id"], "user_id": user, "feed_id": entry["feed"], "status": entry.get("status", "unread"), "hash": hashlib.sha256(entry["url"].encode()).hexdigest(), "title": entry["title"], "url": entry["url"],
            "comments_url": entry.get("comments_url", ""), "language": entry.get("language", ""), "published_at": re.sub(r"\+00:00$", "Z", self.times[entry["id"]]["published_at"].astimezone(self.zone).isoformat()),
            "created_at": created, "changed_at": entry.get("changed_at", created), "content": entry["content"], "author": entry.get("author", ""), "share_code": "", "starred": entry.get("starred", False),
            "reading_time": reading_time(self.texts[entry["id"]][1]), "tags": entry.get("tags", []),
            "enclosures": [{"id": file["id"], "user_id": user, "entry_id": entry["id"], "url": file["url"], "mime_type": file["mime_type"], "size": file.get("size", 0), "media_progression": 0} for file in entry.get("enclosures", [])],
        }  # fmt: skip

    def one(self, kind: str, what: str, number: float) -> dict[str, Any]:
        """The item an id in the address names."""
        if int(number) < 1:
            raise bad(what, f"invalid {what.split()[0]} ID")
        if int(number) not in self.items[kind]:
            raise ToolError(f"Failed to fetch {what}: miniflux: resource not found")
        return self.items[kind][int(number)]

    def found(self, search: str, entries: list[dict[str, Any]]) -> dict[int, int]:
        """The entries a search finds, by id, with how well each fits."""
        either: list[list[tuple[bool, list[str]]]] = [[]]
        tokens = re.findall(r'-?"[^"]*"|[^\s"]+', re.sub("[\u201c\u201d]", '"', search))
        for token in tokens:
            if token.casefold() == "or":
                either.append([])
                continue
            term = token.lstrip("-")
            said = [word for part in re.split("['\u2019]", term) for word in words(part)]
            if all(word in STOP for word in said):
                continue
            if term[0] == '"':
                # Its words in this order, whatever their endings; common words around them do not count.
                while said[0] in STOP:
                    said = said[1:]
                while said[-1] in STOP:
                    said = said[:-1]
                either[-1].append((token[0] == "-", [" ".join(said)]))
            else:
                either[-1].append((token[0] == "-", terms(term)))
        either = [group for group in either if group]
        asked = " ".join(one for group in either for no, term in group if not no for one in term)
        count = {entry["id"]: hits(asked, *self.texts[entry["id"]]) for entry in entries}
        kept = [id for id in count if any(all(all(has(one, *self.texts[id]) for one in term) != no for no, term in group) for group in either)]
        return {id: count[id] + 3 * hits(asked, self.texts[id][0]) for id in kept}

    def entries(self, what: str, feed_id: int | None = None, category_id: int | None = None, status: str | None = None, statuses: list[str] | None = None, limit: float | None = None, offset: float = 0, search: str = "",
                starred: bool | None = None, order: str = "published_at", direction: str = "asc", globally_visible: bool = False, **bounds: float) -> str:  # fmt: skip
        if "removed" in (wanted := statuses or ([status] if status else [])):
            raise bad(what, 'invalid entry status, valid status values are: "read" and "unread"')
        for kind, name, number in (("feeds", "feed", feed_id), ("categories", "category", category_id)):
            if number is not None and int(number) > 0 and int(number) not in self.items[kind]:
                raise bad(what, f"invalid {name} ID")
        size = 100 if limit is None or int(limit) < 0 else int(limit) or 1000
        if size > 1000:
            raise bad(what, "limit value should be <= 1000")
        rows = [entry for entry in self.state["entries"] if (not wanted or entry.get("status", "unread") in wanted) and (starred is None or entry.get("starred", False) == starred)]
        rows = [entry for entry in rows if not int(feed_id or 0) > 0 or entry["feed"] == int(feed_id)]
        rows = [entry for entry in rows if not int(category_id or 0) > 0 or self.items["feeds"][entry["feed"]]["category"] == int(category_id)]
        if globally_visible:
            feeds = {id for id, feed in self.items["feeds"].items() if not feed.get("hide_globally") and not self.items["categories"][feed["category"]].get("hide_globally")}
            rows = [entry for entry in rows if entry["feed"] in feeds]
        for name, bound in bounds.items():
            side, field = ("before" in name, "changed_at" if "changed" in name else "published_at")
            if int(bound) > 0:
                of = {entry["id"]: entry["id"] if "entry_id" in name else self.times[entry["id"]][field].timestamp() for entry in rows}
                rows = [entry for entry in rows if (of[entry["id"]] < int(bound) if side else of[entry["id"]] > int(bound))]
        keys = {
            "id": lambda entry: entry["id"], "status": lambda entry: entry.get("status", "unread"), "title": lambda entry: entry["title"].casefold(), "author": lambda entry: entry.get("author", "").casefold(),
            "category_id": lambda entry: self.items["feeds"][entry["feed"]]["category"], "category_title": lambda entry: self.category(self.items["feeds"][entry["feed"]]["category"])["title"].casefold(),
        }  # fmt: skip
        rows = sorted(rows, key=keys["id"], reverse=direction == "desc")
        if search.strip():
            fit = self.found(search, rows)
            rows = sorted((entry for entry in rows if entry["id"] in fit), key=lambda entry: -fit[entry["id"]])
        rows = sorted(rows, key=keys.get(order, lambda entry: self.times[entry["id"]].get(order)), reverse=direction == "desc")
        start = max(int(offset), 0)
        return shown({"total": len(rows), "entries": [self.entry(entry) | {"feed": self.compact(self.items["feeds"][entry["feed"]])} for entry in rows[start:start + size]]})

    def get_entries(self, **filters: Any) -> str:
        return self.entries("entries", **filters)

    def get_feed_entries(self, feed_id: float, **filters: Any) -> str:
        return self.entries("feed entries", **filters | {"feed_id": self.one("feeds", "feed entries", feed_id)["id"]})

    def get_category_entries(self, category_id: float, **filters: Any) -> str:
        return self.entries("category entries", **filters | {"category_id": self.one("categories", "category entries", category_id)["id"]})

    def get_entry(self, entry_id: float) -> str:
        entry = self.one("entries", "entry", entry_id)
        feed = self.feed(self.items["feeds"][entry["feed"]])
        return shown(self.entry(entry) | {"feed": {name: feed[name] for name in ("id", "title", "feed_url", "site_url", "category")}})

    def get_feeds(self) -> str:
        return shown([self.compact(feed) for feed in sorted(self.state["feeds"], key=lambda feed: feed["title"].casefold())])

    def get_feed(self, feed_id: float) -> str:
        return shown(self.feed(self.one("feeds", "feed", feed_id)))

    def get_categories(self) -> str:
        return shown([self.category(category["id"]) for category in sorted(self.state["categories"], key=lambda category: category["title"].casefold())])

    def get_category_feeds(self, category_id: float) -> str:
        number = self.one("categories", "category feeds", category_id)["id"]
        unread = Counter(entry["feed"] for entry in self.state["entries"] if entry.get("status", "unread") == "unread")
        feeds = sorted(self.state["feeds"], key=lambda feed: (feed.get("disabled", False), -feed.get("parsing_error_count", 0), -unread[feed["id"]], feed["title"]))
        return shown([self.feed(feed) for feed in feeds if feed["category"] == number])

    def fetch_counters(self) -> str:
        counts: dict[str, dict[str, int]] = {"reads": {}, "unreads": {}}
        for entry in sorted(self.state["entries"], key=lambda entry: entry["feed"]):
            kind = counts[entry.get("status", "unread") + "s"]
            kind[str(entry["feed"])] = kind.get(str(entry["feed"]), 0) + 1
        return shown(counts)

    def get_me(self) -> str:
        user = self.state["user"]
        return shown({"id": user["id"], "username": user["username"], "is_admin": user.get("is_admin", False), "language": user.get("language", "en_US"), "timezone": user["timezone"]})
