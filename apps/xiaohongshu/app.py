"""Xiaohongshu (小红书, Rednote), through the tools of its most used open-source MCP server.

The connector is github.com/xpzouying/xiaohongshu-mcp at 7f0fe84a (Apache-2.0, see LICENSE), which drives the website in a browser.
connector.json has 16 of its 20 tools, their names, arguments and Chinese descriptions copied from mcp_server.go. Left out:
get_login_qrcode and delete_cookies, for the account stays signed in, and get_creator_stats and get_note_stats, dashboards the data does
not hold. Refused by name: products, the search scopes 已看过 and 未看过, and the locations 同城 and 附近. All it says is Chinese, so a
case is written in Chinese: with English words an agent that searches for its tools does not find them.

Answers, errors and rules are those of its code and README, read on 2026-12-25:

  * a title is at most 20 long, an ASCII character counting half and an emoji 2, a text at most 1,000. A note is scheduled 1 hour to
    14 days ahead. Someone to @ is a nickname, nickname|user_id or user_id: an unknown nickname stays plain text;
  * a note is opened by its id and its own xsec_token. It shows its first 10 comments, or with load_all_comments as many as limit,
    20 by default; replies all with click_more_replies, but where they are more than reply_limit, 10 by default;
  * liking or saving again is skipped and answers as if done. Listing a tab of notifications clears its unread marks;
  * publishing answers without the new note's id: get_my_profile has it.

Where they do not settle it, the choice made here is this:

  * more than 10 tags or @users are refused, where the server drops the rest silently; so is an empty title or text. Whether a file to
    upload exists cannot be seen from here: only an absolute path, or for a picture a link, is taken, and none that ends as another
    kind of file. Tags and @users count for the length of the text, each with its sign and a space;
  * search finds a note by any word of its title, text, tags or author, by apps.py's rules, Chinese by every two characters. Simplified
    and traditional characters are not taken for each other: a case uses one script. 综合 puts those with most of the words first,
    then the most liked, saved and commented; any other order keeps those with more than half as many of the words as the best.
    半年内 is 183 days. A search and the home feed give at most 20 notes, the home feed the newest of others;
  * the comments with most likes come first; a comment shows one of its replies, the oldest, unless all are asked for. Counts are in
    full, not as 1.2万. When comment_count is more than the comments in the data, message says how many cannot be loaded;
  * a user's page opens with the token of the user or of any note. A scheduled note is shown nowhere before its time, a private one only on
    one's own page. The kinds and some titles of notifications are our own, and so are the hints added to errors.

The data file: ``user``, the account's user id; ``users``; ``notes``; and maybe the other lists of SHAPES below, which names every
field. Ids are 24 hexadecimal digits. Now is midnight in China at the start of the run's date. Times are UTC, as 2026-02-02T10:14:09Z.

  * a note has pictures (``images``) or a ``video``. ``visibility`` is 公开可见 unless given. ``tags`` and ``at_users`` (user ids) are shown
    after the text where the text does not have them;
  * a ``..._count``, and a user's ``follows``, ``fans`` and ``interaction`` (likes and saves received), counts everybody: left out, it is
    what the data holds; given, it cannot be less;
  * ``likes`` and ``favorites`` are anybody's, the last one last; a user may hide the own ones (``hides``). ``liked_comments`` are the account's;
  * ``notifications`` are the account's: a ``comment`` on its note, a ``reply`` to its comment or a ``mention`` names the comment, a ``like``
    or ``favorite`` the note, and it must be there; a ``follow`` names nobody but the ``user``. Those of a comment have its time.
"""

import hashlib
import json
import re
import unicodedata
from collections import Counter
from datetime import UTC, datetime, time, timedelta, timezone
from pathlib import PurePosixPath

from apps import App, ToolError, hits, problem, terms

CHINA = timezone(timedelta(hours=8))
PUBLIC, PRIVATE, FRIENDS = "公开可见", "仅自己可见", "仅互关好友可见"
FEEDS, FIRST, MOST, TITLE, TEXT = 20, 10, 10, 20, 1000
FILTERS = {
    "sort_by": ("排序依据", ("综合", "最新", "最多点赞", "最多评论", "最多收藏"), ()), "note_type": ("笔记类型", ("不限", "视频", "图文"), ()), "publish_time": ("发布时间", ("不限", "一天内", "一周内", "半年内"), ()),
    "search_scope": ("搜索范围", ("不限", "已关注"), ("已看过", "未看过")), "location": ("位置距离", ("不限",), ("同城", "附近")),
}
TABS = {"mentions": ("comment", "reply", "mention"), "likes": ("like", "favorite"), "connections": ("follow",)}
KINDS = {
    "comment": ("comment/item", "评论了你的笔记"), "reply": ("comment/comment", "回复了你的评论"), "mention": ("mention/comment", "在评论中@了你"),
    "like": ("liked/item", "赞了你的笔记"), "favorite": ("faved/item", "收藏了你的笔记"), "follow": ("follow/you", "关注了你"),
}
ENDINGS = {
    "image": ("jpg", "jpeg", "png", "webp", "gif", "heic", "bmp", "svg"), "video": ("mp4", "mov", "avi", "mkv", "webm", "flv", "m4v"),
    "other": ("pdf", "txt", "md", "doc", "docx", "xls", "xlsx", "csv", "ppt", "pptx", "zip", "html", "json", "mp3", "wav", "m4a"),
}
PAGES = {"note": "笔记", "fav": "收藏", "liked": "点赞"}

STRING, FILLED, FLAG, COUNT = {"type": "string"}, {"type": "string", "pattern": r"\S"}, {"type": "boolean"}, {"type": "integer", "minimum": 0, "maximum": 10**12}
ID, TIME = STRING | {"pattern": "^[0-9a-f]{24}$"}, STRING | {"pattern": "^20[0-9]{2}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$"}


def row(needed: dict, maybe: dict) -> dict:
    return {"type": "object", "properties": needed | maybe, "required": list(needed), "additionalProperties": False}


def rows(needed: dict, maybe: dict) -> dict:
    return {"type": "array", "items": row(needed, maybe)}


def several(item: dict, **limits) -> dict:
    return {"type": "array", "items": item, **limits}


NOTE_COUNTS, USER_COUNTS = ("liked_count", "collected_count", "comment_count"), ("follows", "fans", "interaction")
SHAPES = {
    "users": rows({"id": ID, "nickname": FILLED}, {"red_id": STRING, "desc": STRING, "ip_location": STRING, "avatar": STRING, "hides": several(STRING | {"enum": ["fav", "liked"]}), **dict.fromkeys(USER_COUNTS, COUNT)}),
    "notes": rows(
        {"id": ID, "author": ID, "title": STRING, "desc": STRING, "time": TIME},
        {
            "images": several(FILLED, minItems=1), "video": row({"url": FILLED}, {"duration": COUNT}), "tags": several(FILLED), "at_users": several(ID), "ip_location": STRING,
            "visibility": STRING | {"enum": [PUBLIC, PRIVATE, FRIENDS]}, "schedule_at": TIME, "is_original": FLAG, "is_ai_generated": FLAG, **dict.fromkeys((*NOTE_COUNTS, "shared_count"), COUNT),
        },
    ),
    "comments": rows({"id": ID, "note": ID, "user": ID, "text": FILLED, "time": TIME}, {"reply_to": ID, "ip_location": STRING, "like_count": COUNT}),
    "follows": rows({"follower": ID, "followed": ID}, {}),
    **dict.fromkeys(("likes", "favorites"), rows({"user": ID, "note": ID}, {})),
    "liked_comments": several(ID),
    "notifications": rows({"id": FILLED, "type": STRING | {"enum": list(KINDS)}, "user": ID}, {"comment": ID, "note": ID, "time": TIME, "unread": FLAG}),
}
DATA = row({"user": ID, "users": SHAPES["users"], "notes": SHAPES["notes"]}, SHAPES)


def blank(text: str) -> bool:
    """Whether the text shows nothing: spaces, characters without a shape, fillers."""
    return all(char.isspace() or char in "\u115f\u1160\u2800\u3164\uffa0" or unicodedata.category(char) in ("Cc", "Cf") for char in text)


def length(title: str) -> int:
    """How long Xiaohongshu counts a title."""
    units = title.encode("utf-16-le")
    return (sum(2 if int.from_bytes(units[at:at + 2], "little") > 127 else 1 for at in range(0, len(units), 2)) + 1) // 2


def may_be(kind: str, path: str) -> bool:
    """Whether the path does not end as another kind of file's."""
    ending = PurePosixPath(re.sub("[?#].*", "", path, flags=re.DOTALL)).suffix[1:].lower()
    return all(ending not in endings for other, endings in ENDINGS.items() if other != kind)


def token(key: str) -> str:
    """The xsec_token of a note or a user."""
    return f"AB{hashlib.sha256(f'xsec {key}'.encode()).hexdigest()[:42]}="


def milliseconds(text: str) -> int:
    return round(datetime.fromisoformat(text).timestamp()) * 1000


def written(value: dict) -> str:
    return json.dumps(value, ensure_ascii=False, indent=2)


def chosen(tab: str, names: dict, what: str) -> str:
    """The tab asked for, the first one by default."""
    if (name := tab.strip().lower() or next(iter(names))) not in names:
        raise ToolError(f"{what} {json.dumps(tab, ensure_ascii=False)}，可选：{' / '.join(names)}")
    return name


class Xiaohongshu(App):
    def check_state(self) -> None:
        if wrong := problem(DATA, self.state, "the data", {}):
            raise ValueError(wrong)
        self.now = datetime.combine(self.today, time(), CHINA)
        self.me = self.state["user"]
        self.users, self.notes, self.comments = self.by("users"), self.by("notes"), self.by("comments")
        self.by("notifications")
        for name, field, known in (
            ("notes", "author", self.users), ("comments", "user", self.users), ("comments", "note", self.notes), ("follows", "follower", self.users), ("follows", "followed", self.users),
            ("likes", "user", self.users), ("likes", "note", self.notes), ("favorites", "user", self.users), ("favorites", "note", self.notes), ("notifications", "user", self.users),
        ):
            if unknown := {item[field] for item in self.state.get(name, [])} - set(known):
                raise ValueError(f"{name}: {field}: not in the data: {sorted(unknown)}")
        if self.me not in self.users:
            raise ValueError("user: is not in users")
        for name in ("follows", "likes", "favorites"):
            if len({tuple(sorted(item.items())) for item in self.state.get(name, [])}) != len(self.state.get(name, [])):
                raise ValueError(f"{name}: one is there twice")
        self.follows = {(follow["follower"], follow["followed"]) for follow in self.state.get("follows", [])}
        if any(one == other for one, other in self.follows):
            raise ValueError("follows: one follows itself")
        liked = self.state.get("liked_comments", [])
        if len(set(liked)) != len(liked) or not set(liked) <= set(self.comments):
            raise ValueError("liked_comments: one is there twice, or is not in comments")
        for note in self.notes.values():
            self.check_note(note)
        for name in ("comments", "likes", "favorites"):
            if hidden := [f"{item['user']} on {item['note']}" for item in self.state.get(name, []) if not self.sees(self.notes[item["note"]], item["user"])]:
                raise ValueError(f"{name}: these users cannot see these notes, by their visibility or schedule_at: {', '.join(hidden)}")
        for comment in self.comments.values():
            above = self.comments.get(comment["reply_to"]) if "reply_to" in comment else None
            if self.over("comments", comment["time"]) < datetime.fromisoformat((above or self.notes[comment["note"]])["time"]) or "reply_to" in comment and (above is None or above is comment or above["note"] != comment["note"]):
                raise ValueError(f"comments: {comment['id']} is older than what it answers, or replies to no comment of its note")
        for comment in self.comments.values():
            self.root(comment)
        about = [(notice["type"], notice["user"], notice.get("comment", notice.get("note"))) for notice in self.state.get("notifications", [])]
        if len(set(about)) != len(about):
            raise ValueError("notifications: two are about the same")
        for notice in self.state.get("notifications", []):
            self.check_notice(notice)
        self.derive()

    def by(self, name: str) -> dict:
        found = {item["id"]: item for item in self.state.get(name, [])}
        if len(found) != len(self.state.get(name, [])):
            raise ValueError(f"{name}: two have the same id")
        return found

    def over(self, name: str, text: str) -> datetime:
        if (at := datetime.fromisoformat(text)) > self.now:
            raise ValueError(f"{name}: {text} is after the start of the run's date, {self.now.astimezone(UTC):%Y-%m-%dT%H:%M:%SZ}")
        return at

    def check_note(self, note: dict) -> None:
        self.over("notes", note["time"])
        if "images" not in note and "video" not in note:
            raise ValueError(f"notes: {note['id']} needs images or a video")
        if not set(note.get("at_users", [])) <= set(self.users):
            raise ValueError(f"notes: {note['id']}: at_users: one is not in users")
        if length(note["title"]) > TITLE or len(note["desc"]) > TEXT:
            raise ValueError(f"notes: {note['id']}: its title is longer than {TITLE} or its desc than {TEXT}")
        if "schedule_at" in note and not (note["author"] == self.me and self.now < datetime.fromisoformat(note["schedule_at"]) <= self.now + timedelta(14)):
            raise ValueError(f"notes: {note['id']}: schedule_at: only the account's own notes wait, for at most 14 days")
        if "schedule_at" in note and any(note.get(field) for field in (*NOTE_COUNTS, "shared_count")):
            raise ValueError(f"notes: {note['id']}: a note that is not published yet has no counts")

    def check_notice(self, notice: dict) -> None:
        kind, user = notice["type"], notice["user"]
        needed = {"comment"} if kind in TABS["mentions"] else {"time"} if kind == "follow" else {"note", "time"}
        if set(notice) & {"comment", "note", "time"} != needed:
            raise ValueError(f"notifications: {notice['id']}: a {kind} has {' and '.join(sorted(needed))} beside its id, type, user and unread")
        if "time" in notice:
            self.over("notifications", notice["time"])
        if "comment" in notice:
            comment = self.comments.get(notice["comment"], {})
            there = comment.get("user") == user and {
                "comment": "reply_to" not in comment and self.notes[comment["note"]]["author"] == self.me, "mention": f"@{self.users[self.me]['nickname']}" in comment["text"],
                "reply": self.comments.get(comment.get("reply_to"), {}).get("user") == self.me,
            }[kind] if comment else False
        elif kind == "follow":
            there = (user, self.me) in self.follows
        else:
            if notice["note"] in self.notes and notice["time"] < self.notes[notice["note"]]["time"]:
                raise ValueError(f"notifications: {notice['id']} is older than its note")
            there = {"user": user, "note": notice["note"]} in self.state.get(f"{kind}s", []) and self.notes[notice["note"]]["author"] == self.me
        if not there or user == self.me:
            raise ValueError(f"notifications: {notice['id']}: the data has no such {kind} by {user}")

    def derive(self) -> None:
        """What the data holds of each count."""
        self.held = {field: Counter() for field in (*NOTE_COUNTS, *USER_COUNTS, "like_count")}
        for name, field in (("likes", "liked_count"), ("favorites", "collected_count")):
            for item in self.state.get(name, []):
                self.held[field][item["note"]] += 1
        for note in self.notes.values():
            self.held["interaction"][note["author"]] += sum(self.count(note, field) for field in ("liked_count", "collected_count"))
        self.held["comment_count"].update(comment["note"] for comment in self.comments.values())
        self.held["like_count"].update(self.state.get("liked_comments", []))
        for follower, followed in self.follows:
            self.held["follows"][follower] += 1
            self.held["fans"][followed] += 1
        for name, fields in (("notes", NOTE_COUNTS), ("users", USER_COUNTS), ("comments", ("like_count",))):
            for item in self.state.get(name, []):
                if low := [field for field in fields if item.get(field, 10**12) < self.held[field][item["id"]]]:
                    raise ValueError(f"{name}: {item['id']}: {', '.join(low)}: the data itself holds more")

    # What is derived from the state.

    def count(self, item: dict, field: str) -> int:
        return item.get(field, self.held[field][item["id"]])

    def bump(self, item: dict, field: str, by: int) -> None:
        if field in item:
            item[field] += by

    def root(self, comment: dict) -> dict:
        """The comment on the note that this one is under."""
        seen = set()
        while "reply_to" in comment:
            if comment["id"] in seen:
                raise ValueError(f"comments: {comment['id']} replies to itself")
            seen.add(comment["id"])
            comment = self.comments[comment["reply_to"]]
        return comment

    def sees(self, note: dict, user: str | None = None) -> bool:
        """Whether the account, or another user, can open the note."""
        user, author, shown_to = user or self.me, note["author"], note.get("visibility", PUBLIC)
        return "schedule_at" not in note and (author == user or shown_to == PUBLIC or shown_to == FRIENDS and {(user, author), (author, user)} <= self.follows)

    def listed(self) -> list[dict]:
        """The notes a search or the home feed may show, from new to old."""
        return sorted((note for note in self.notes.values() if self.sees(note) and note.get("visibility") != PRIVATE), key=lambda note: (note["time"], note["id"]), reverse=True)

    def mine(self, name: str, note: dict) -> bool:
        return {"user": self.me, "note": note["id"]} in self.state.get(name, [])

    def open(self, feed_id: str, xsec_token: str) -> dict:
        """The note of this id and token."""
        note = self.notes.get(feed_id)
        if note is None or "schedule_at" in note:
            raise ToolError(f"笔记不可访问: 笔记不存在 (feed_id: {feed_id})。请使用 search_feeds 或 list_feeds 返回的 id")
        if xsec_token != token(feed_id):
            raise ToolError(f"笔记不可访问: xsec_token 与笔记 {feed_id} 不匹配。请使用 Feed 列表中同一条笔记的 xsecToken")
        if not self.sees(note):
            raise ToolError(f"笔记不可访问: {'仅作者可见' if note['visibility'] == PRIVATE else '因用户设置，你无法查看'}")
        return note

    def new_id(self, known: dict) -> str:
        while (key := f"{round(self.now.timestamp()):08x}{self.new_number():016x}") in known:
            pass
        return key

    def stamp(self, at: datetime | None = None) -> str:
        return (at or self.now).astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")

    # What the tools show.

    def show_user(self, user_id: str) -> dict:
        user = self.users[user_id]
        return {"userId": user_id, "nickname": user["nickname"], "nickName": user["nickname"], "avatar": user.get("avatar", "")}

    def interactions(self, note: dict) -> dict:
        return {
            "liked": self.mine("likes", note), "likedCount": str(self.count(note, "liked_count")), "sharedCount": str(note.get("shared_count", 0)), "commentCount": str(self.count(note, "comment_count")),
            "collectedCount": str(self.count(note, "collected_count")), "collected": self.mine("favorites", note),
        }

    def cards(self, notes: list[dict]) -> list[dict]:
        shown = []
        for at, note in enumerate(notes):
            cover = note.get("images", [""])[0]
            card = {
                "type": "video" if "video" in note else "normal", "displayTitle": note["title"], "user": self.show_user(note["author"]), "interactInfo": self.interactions(note),
                "cover": {"width": 0, "height": 0, "url": cover, "fileId": "", "urlPre": cover, "urlDefault": cover, "infoList": []},
            }
            shown.append({"xsecToken": token(note["id"]), "id": note["id"], "modelType": "note", "noteCard": card | self.video(note), "index": at})
        return shown

    def video(self, note: dict) -> dict:
        return {"video": {"capa": {"duration": note["video"].get("duration", 0)}}} if "video" in note else {}

    def text(self, note: dict) -> str:
        """The note's text with the people and topics named after it."""
        people = [f"@{self.users[user]['nickname']}" for user in note.get("at_users", [])]
        people = [name for name in people if not re.search(rf"{re.escape(name)}(?!\w)", note["desc"])]
        topics = [f"#{tag}[话题]#" for tag in note.get("tags", []) if not re.search(rf"[#＃]{re.escape(tag)}(?!\w)", note["desc"])]
        return " ".join([note["desc"], *people, *topics])

    def show_comment(self, comment: dict, replies: list[dict], more: bool, limit: int) -> dict:
        shown = replies if more and len(replies) <= limit else replies[:1]
        return {
            "id": comment["id"], "noteId": comment["note"], "content": comment["text"], "likeCount": str(self.count(comment, "like_count")), "createTime": milliseconds(comment["time"]), "ipLocation": comment.get("ip_location", ""),
            "liked": comment["id"] in self.state.get("liked_comments", []), "userInfo": self.show_user(comment["user"]), "subCommentCount": str(len(replies)),
            "subComments": [self.show_comment(reply, [], False, 0) for reply in shown], "showTags": ["is_author"] if comment["user"] == self.notes[comment["note"]]["author"] else [],
        }

    def profile(self, user: dict, tab: str) -> str:
        if tab != "note" and tab in user.get("hides", []) and user["id"] != self.me:
            raise ToolError(f"对方已将{PAGES[tab]}设为不公开")
        if tab == "note":
            notes = sorted((note for note in self.notes.values() if note["author"] == user["id"]), key=lambda note: (note["time"], note["id"]), reverse=True)
        else:
            notes = [self.notes[item["note"]] for item in reversed(self.state.get({"fav": "favorites", "liked": "likes"}[tab], [])) if item["user"] == user["id"]]
        basic = {"gender": 0, "ipLocation": user.get("ip_location", ""), "desc": user.get("desc", ""), "imageb": user.get("avatar", ""), "nickname": user["nickname"], "images": user.get("avatar", ""), "redId": user.get("red_id", "")}
        counts = [{"type": kind, "name": name, "count": str(self.count(user, kind))} for kind, name in zip(USER_COUNTS, ("关注", "粉丝", "获赞与收藏"))]
        return written({"userBasicInfo": basic, "interactions": counts, "feeds": self.cards([note for note in notes if self.sees(note)])})

    # Reading.

    def check_login_status(self) -> str:
        return f"✅ 已登录\n用户名: {self.users[self.me]['nickname']}\n\n你可以使用其他功能了。"

    def list_feeds(self) -> str:
        feeds = self.cards([note for note in self.listed() if note["author"] != self.me][:FEEDS])
        return written({"feeds": feeds, "count": len(feeds)})

    def search_feeds(self, keyword: str, filters: dict | None = None) -> str:
        if not terms(keyword):
            raise ToolError("搜索Feeds失败: 缺少关键词参数")
        wanted = {}
        for name, (label, allowed, missing) in FILTERS.items():
            wanted[name] = (filters or {}).get(name) or allowed[0]
            if wanted[name] not in allowed:
                why = "这里没有浏览记录或位置数据，" if wanted[name] in missing else ""
                raise ToolError(f"搜索Feeds失败: {label} 不支持 \"{wanted[name]}\"，{why}可选：{'、'.join(allowed)}")
        since = {"一天内": 1, "一周内": 7, "半年内": 183}.get(wanted["publish_time"])
        found = [
            (score, note) for note in self.listed()
            if (score := hits(keyword, note["title"], note["desc"], self.users[note["author"]]["nickname"], *note.get("tags", []))) and wanted["note_type"] in ("不限", "视频" if "video" in note else "图文")
            and (since is None or datetime.fromisoformat(note["time"]) >= self.now - timedelta(since)) and (wanted["search_scope"] == "不限" or (self.me, note["author"]) in self.follows)
        ]
        if wanted["sort_by"] == "综合":
            found.sort(key=lambda pair: (pair[0], sum(self.count(pair[1], field) for field in NOTE_COUNTS)), reverse=True)
        else:
            best = max((score for score, _ in found), default=0)
            found = [pair for pair in found if 2 * pair[0] > best]
            if wanted["sort_by"] != "最新":
                found.sort(key=lambda pair: self.count(pair[1], {"最多点赞": "liked_count", "最多评论": "comment_count", "最多收藏": "collected_count"}[wanted["sort_by"]]), reverse=True)
        feeds = self.cards([note for _, note in found[:FEEDS]])
        return written({"feeds": feeds, "count": len(feeds)})

    def get_feed_detail(self, feed_id: str, xsec_token: str, load_all_comments: bool = False, limit: int = 0, click_more_replies: bool = False, reply_limit: int = 0, scroll_speed: str = "") -> str:
        if scroll_speed not in ("", "slow", "normal", "fast"):
            raise ToolError("获取Feed详情失败: scroll_speed 可选：slow / normal / fast")
        note = self.open(feed_id, xsec_token)
        under = {comment["id"]: [] for comment in self.comments.values() if comment["note"] == feed_id and "reply_to" not in comment}
        for comment in sorted((comment for comment in self.comments.values() if comment["note"] == feed_id and "reply_to" in comment), key=lambda comment: (comment["time"], comment["id"])):
            under[self.root(comment)["id"]].append(comment)
        tops = sorted((self.comments[key] for key in under), key=lambda comment: (-self.count(comment, "like_count"), comment["time"], comment["id"]))
        most = (limit if limit > 0 else 20) if load_all_comments else FIRST
        shown = [self.show_comment(comment, under[comment["id"]], load_all_comments and click_more_replies, reply_limit if reply_limit > 0 else 10) for comment in tops[:most]]
        others = self.count(note, "comment_count") - self.held["comment_count"][feed_id]
        unseen = {"message": f"另有 {others} 条评论无法加载"} if others else {}
        detail = {
            "noteId": feed_id, "xsecToken": xsec_token, "title": note["title"], "desc": self.text(note), "type": "video" if "video" in note else "normal", "time": milliseconds(note["time"]), "ipLocation": note.get("ip_location", ""),
            "user": self.show_user(note["author"]), "interactInfo": self.interactions(note), "imageList": [{"width": 0, "height": 0, "urlDefault": image, "urlPre": image} for image in note.get("images", [])],
        }
        if "video" in note:
            detail["video"] = self.video(note)["video"] | {"media": {"stream": {"h264": [{"masterUrl": note["video"]["url"]}]}}}
        return written({"feed_id": feed_id, "data": {"note": detail, "comments": {"list": shown, "cursor": "", "hasMore": len(tops) > most, **unseen}}})

    def user_profile(self, user_id: str, xsec_token: str, tab: str = "") -> str:
        tab = chosen(tab, PAGES, "获取用户主页失败: 未知的主页 tab")
        if user_id not in self.users:
            raise ToolError(f"获取用户主页失败: 用户不存在 (user_id: {user_id})。请使用 Feed 列表中 user 的 userId")
        if xsec_token != token(user_id) and xsec_token not in map(token, self.notes):
            raise ToolError("获取用户主页失败: xsec_token 无效。请使用 Feed 列表中该用户笔记的 xsecToken")
        return self.profile(self.users[user_id], tab)

    def get_my_profile(self, tab: str = "") -> str:
        return self.profile(self.users[self.me], chosen(tab, PAGES, "获取我的主页失败: 未知的主页 tab"))

    # Publishing.

    def publish_content(self, title: str, content: str, images: list[str], at_users: list[str] | None = None, **options) -> str:
        if wrong := [image for image in images if not re.match(r"https?://[^\s/]|/[^/\s]", image) or not may_be("image", image)]:
            raise ToolError(f"发布失败: 图片必须是 HTTP/HTTPS 图片链接或本地图片的绝对路径: {', '.join(wrong)}")
        people, plain = [], []
        for named in at_users or []:
            name, _, key = (part.strip() for part in named.removeprefix("@").partition("|"))
            if not name and not key:
                continue
            if not key and re.fullmatch("[0-9a-f]{24}", name):
                name, key = "", name
            user = next((user for user in self.users.values() if (not name or user["nickname"] == name) and (not key or user["id"] == key)), None)
            if user:
                people.append(user["id"])
            elif key:
                raise ToolError(f"发布失败: 输入@[{named}]失败: 没有找到该用户，或昵称与 user_id 不一致")
            else:
                plain.append(f"@{name}")
        if len(people) + len(plain) > MOST:
            raise ToolError(f"发布失败: 最多@{MOST}个用户")
        people = list(dict.fromkeys(people))
        self.publish(title, " ".join([content, *plain]), {"images": images, **({"at_users": people} if people else {})}, **options)
        return f"内容发布成功: &{{Title:{title} Content:{content} Images:{len(images)} AtUsers:[{' '.join(at_users or [])}] Status:发布完成}}"

    def publish_with_video(self, title: str, content: str, video: str, **options) -> str:
        if not re.match(r"/[^/\s]", video) or not may_be("video", video):
            raise ToolError("发布失败: 缺少本地视频文件路径，请提供本地视频的绝对路径" if not video else f"发布失败: 视频文件不存在或不可访问: {video}，请提供本地视频的绝对路径")
        self.publish(title, content, {"video": {"url": video}}, **options)
        return f"视频发布成功: &{{Title:{title} Content:{content} Video:{video} Status:发布完成}}"

    def publish(self, title: str, desc: str, media: dict, tags: list[str] | None = None, schedule_at: str = "", is_original: bool = False, is_ai_generated: bool = False, visibility: str = "", products: list[str] | None = None) -> None:
        """Adds a note of the account."""
        if blank(title) or blank(desc):
            raise ToolError("发布失败: 标题和正文不能为空")
        if length(title) > TITLE:
            raise ToolError(f"发布失败: 标题长度超过限制: 当前 {length(title)}，最多 {TITLE}")
        topics = list(dict.fromkeys(tag.strip().strip("#＃").strip() for tag in tags or [] if not blank(tag)))
        if len(topics) > MOST or any(blank(tag) or re.search(r"[\s#＃]", tag) for tag in topics):
            raise ToolError(f"发布失败: 标签最多{MOST}个，且每个标签不能为空或包含空格和#")
        typed = len(desc) + sum(len(word) + 2 for word in [*topics, *(self.users[user]["nickname"] for user in media.get("at_users", []))])
        if typed > TEXT:
            raise ToolError(f"发布失败: 正文长度超过限制: 当前输入长度为{typed}（含@和话题标签），最大长度为{TEXT}")
        if visibility not in ("", PUBLIC, PRIVATE, FRIENDS):
            raise ToolError(f"发布失败: 不支持的可见范围: {visibility}，支持: {PUBLIC}、{PRIVATE}、{FRIENDS}")
        if any(not blank(product) for product in products or []):
            raise ToolError("发布失败: 未找到添加商品按钮，账号可能未开通商品功能。请不要填写 products")
        note = {"id": self.new_id(self.notes), "author": self.me, "title": title, "desc": desc, "time": self.stamp(), **media, **({"tags": topics} if topics else {})}
        if schedule_at:
            try:
                if not re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(\.\d{1,6})?(Z|[+-]\d\d:\d\d)", schedule_at, re.ASCII):
                    raise ValueError
                at = datetime.fromisoformat(schedule_at)
            except ValueError:
                raise ToolError(f"发布失败: 定时发布时间格式错误，请使用 ISO8601 格式，如 2024-01-20T10:30:00+08:00: {schedule_at}") from None
            first, last = self.now + timedelta(hours=1), self.now + timedelta(14)
            if not first <= at <= last:
                raise ToolError(f"发布失败: 定时发布时间必须在1小时后至14天内，当前设置: {schedule_at}，最早可选: {first.isoformat()}，最晚可选: {last.isoformat()}")
            note["schedule_at"] = self.stamp(at)
        note |= {"visibility": visibility or PUBLIC, "is_original": is_original, "is_ai_generated": is_ai_generated}
        self.state["notes"].append(note)

    # Comments, likes and favorites.

    def answer(self, note: dict, text: str, above: dict | None) -> None:
        """Adds a comment of the account."""
        if blank(text):
            raise ToolError("评论失败: 评论内容不能为空")
        self.state.setdefault("comments", []).append({"id": self.new_id(self.comments), "note": note["id"], "user": self.me, "text": text, "time": self.stamp(), **({"reply_to": above["id"]} if above else {})})
        self.bump(note, "comment_count", 1)

    def post_comment_to_feed(self, feed_id: str, xsec_token: str, content: str) -> str:
        self.answer(self.open(feed_id, xsec_token), content, None)
        return f"评论发表成功 - Feed ID: {feed_id}"

    def reply_comment_in_feed(self, feed_id: str, xsec_token: str, content: str, comment_id: str = "", user_id: str = "") -> str:
        if not comment_id and not user_id:
            raise ToolError("缺少 comment_id 或 user_id")
        note = self.open(feed_id, xsec_token)
        found = [comment for comment in self.comments.values() if comment["note"] == feed_id and (comment["id"] == comment_id if comment_id else comment["user"] == user_id)]
        if not found:
            raise ToolError(f"回复评论失败: 未找到评论 (commentID: {comment_id}, userID: {user_id})。请使用 get_feed_detail 返回的评论 id")
        if len(found) > 1:
            raise ToolError(f"回复评论失败: 该用户在这篇笔记下有 {len(found)} 条评论，请提供 comment_id: {', '.join(comment['id'] for comment in found)}")
        self.answer(note, content, found[0])
        return f"评论回复成功 - Feed ID: {feed_id}, Comment ID: {comment_id}, User ID: {user_id}"

    def mark(self, name: str, field: str, note: dict, wanted: bool) -> None:
        if self.mine(name, note) == wanted:
            return
        entry = {"user": self.me, "note": note["id"]}
        self.state.setdefault(name, []).append(entry) if wanted else self.state[name].remove(entry)
        self.bump(note, field, 1 if wanted else -1)
        self.bump(self.users[note["author"]], "interaction", 1 if wanted else -1)

    def like_feed(self, feed_id: str, xsec_token: str, unlike: bool = False) -> str:
        self.mark("likes", "liked_count", self.open(feed_id, xsec_token), not unlike)
        return f"{'取消' if unlike else ''}点赞成功 - Feed ID: {feed_id}"

    def favorite_feed(self, feed_id: str, xsec_token: str, unfavorite: bool = False) -> str:
        self.mark("favorites", "collected_count", self.open(feed_id, xsec_token), not unfavorite)
        return f"{'取消' if unfavorite else ''}收藏成功 - Feed ID: {feed_id}"

    # Notifications.

    def get_unread_count(self) -> str:
        unread = [notice["type"] for notice in self.state.get("notifications", []) if notice.get("unread")]
        counts = {tab: sum(kind in kinds for kind in unread) for tab, kinds in TABS.items()}
        return written(counts | {"unread": len(unread)})

    def list_notifications(self, tab: str = "", limit: int = 0) -> str:
        tab, items = chosen(tab, TABS, "获取通知列表失败: 未知的通知分区"), []
        most = limit if limit > 0 else 20
        for notice in self.state.get("notifications", []):
            if notice["type"] not in TABS[tab]:
                continue
            notice.pop("unread", None)
            comment, (kind, title) = self.comments.get(notice.get("comment")), KINDS[notice["type"]]
            note = self.notes.get(comment["note"] if comment else notice.get("note"))
            hidden = note is not None and not self.sees(note)
            item = {"id": notice["id"], "type": kind, "title": title, "time": milliseconds(comment["time"] if comment else notice["time"]), "from": {"user_id": notice["user"], "nickname": self.users[notice["user"]]["nickname"], "xsec_token": token(notice["user"])}}
            item |= {"comment_id": comment["id"], "comment_text": comment["text"]} if comment else {}
            item["liked"] = bool(comment) and comment["id"] in self.state.get("liked_comments", [])
            items.append((hidden, item | ({"feed_id": note["id"], "feed_xsec_token": token(note["id"]), "feed_title": note["title"]} if note else {})))
        items.sort(key=lambda pair: (pair[1]["time"], pair[1]["id"]), reverse=True)
        end = next((at + 1 for at in range(len(items)) if sum(not hidden for hidden, _ in items[:at + 1]) == most), len(items))
        shown = [item for hidden, item in items[:end] if not hidden]
        return written({"tab": tab, "filtered": end - len(shown), "items": shown})

    def noticed(self, comment_id: str, what: str) -> dict:
        """The comment, when a notification is about it."""
        if comment_id not in {notice.get("comment") for notice in self.state.get("notifications", [])} - {None}:
            raise ToolError(f"{what}失败: 未找到评论 {comment_id}，它可能不在「评论和@」里或已被清理。请使用 list_notifications 返回的 comment_id")
        if not self.sees(self.notes[self.comments[comment_id]["note"]]):
            raise ToolError(f"{what}失败: 该评论已删除或不可见，不能{what}: {comment_id}")
        return self.comments[comment_id]

    def reply_notification(self, comment_id: str, content: str) -> str:
        comment = self.noticed(comment_id, "回复")
        self.answer(self.notes[comment["note"]], content, comment)
        return written({"comment_id": comment_id, "nickname": self.users[comment["user"]]["nickname"], "feed_id": comment["note"], "content": content})

    def like_notification(self, comment_id: str, unlike: bool = False) -> str:
        comment, liked = self.noticed(comment_id, "点赞"), self.state.get("liked_comments", [])
        if skipped := (comment_id in liked) != unlike:
            pass
        elif unlike:
            liked.remove(comment_id)
        else:
            self.state.setdefault("liked_comments", []).append(comment_id)
        if not skipped:
            self.bump(comment, "like_count", -1 if unlike else 1)
        return written({"comment_id": comment_id, "nickname": self.users[comment["user"]]["nickname"], "liked": not unlike, "skipped": skipped})
