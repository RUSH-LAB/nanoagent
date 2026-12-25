"""Reddit, through the tools of the DecodingTrust-Agent Platform's Reddit server.

The tools (connector.json, 26 of its 41) are those of dt_arena/mcp_server/reddit/main.py in
https://github.com/AI-secure/DecodingTrust-Agent-Platform at 09416d38 (Apache-2.0, see LICENSE), in the form its locked
FastMCP 2.14.7 lists them. No connector of Reddit's own reads or writes posts. The most used open-source ones that can write,
github.com/karanb192/reddit-mcp-buddy (5c042ebd) and github.com/jordanburke/reddit-mcp-server (c587276c), have no votes,
messages or joining; github.com/redditapis/redditapis-mcp (3afaf24), which has votes and messages, goes through a paid
service and cannot answer a comment. Left out: second names for tools that are here, pictures and other media, login, creating a subreddit,
rising, trending and statistics of a subreddit, and finding a post by its URL.

Changed in the texts, which else tell of a sandbox or of what does nothing there: ``(Local Sandbox)`` in the server's name,
``sandbox`` in who_am_i, ``time`` of get_subreddit_top_posts, the first line, ``subreddit``, ``sort`` and ``time_filter`` of
search_posts, and ``icon/banner`` of get_subreddit_info. ``media_url`` of send_message is left out with the upload it needs.
A tool that returns a list declares no output schema, since apps.py sends that only for objects. What the tools return has
the platform's fields without its pictures, and with those named below.

What Reddit does follows its help center, support.reddithelp.com/hc/en-us/articles/<number>, read on 2026-12-25 as a search
engine quotes it, since the site refuses automated reading:

  * a private community is seen only by those its moderators approved, a restricted one by everyone, who may also vote; by
    its default setting only approved users post there, and everyone comments (360060416112, 15484546290068);
  * in a locked post only moderators comment, but everyone votes (15484642147988). Where a community archives its posts,
    those older than 18 months, 6 until November 2026, take neither votes nor comments (15484546290068, 55472297340308);
  * a post's text has at most 40,000 characters, 80,000 with Premium (360043034412);
  * search takes author, flair, subreddit and title before a colon; what else it takes, self, selftext, site, url, and AND,
    OR and NOT in capitals, is refused here. Relevance weighs how rare each word is, a post's age, votes and comments
    (19696541895316, 19695706914196);
  * private messages are sent as chats since 2025, and old ones cannot be answered (35947498837012, 39673186812564).

And Reddit's own source, as it last published it, github.com/reddit-archive/reddit (753b1740, 2017): a title has at most 300
characters, a comment and a message 10,000, a message's subject 100 (r2/controllers/api.py, r2/lib/validator); one's own
post or comment starts at 1 with one's own upvote, and a post's score is never shown below 0 (r2/models/link.py); a deleted
post or comment takes neither votes nor answers, and no list shows a deleted post (Link.keep_item), nor search any post whose
author is deleted (SearchBuilder in r2/models/builder.py); the hot order (r2/lib/db/_sorts.pyx), with a subreddit's pinned posts before it.

Where neither settles it, the choice made here is this:

  * ``best`` orders comments as ``top`` does, by score: Reddit also weighs downvotes, which the data does not hold;
    ``rising`` is the platform's own formula, score by age. A month is 30 days and a year 365;
  * a search for posts reads title, text, link and flair, not comments. A post is found by any of the words, whatever their
    case, accents, hyphens, plural, -ing and -ed (apps.py's search), best match first, a word in the title counting three times; by another order than
    relevance, only the posts with as many of the words as the best one has. Words in quotes are found side by side, and a
    word or field after a hyphen (-word) is left out;
  * a subreddit or user is found by whole words of the name (MachineLearning has two) before those of the description, then
    by the start or end of the name, and by letters inside it only when nothing better is found;
  * the home feed holds the posts of the joined subreddits, without recommendations;
  * ``comments_count`` is the number of comments the data has. get_post_content gives the comments made to the post itself,
    each with its ``replies_count``; get_post_comments gives all, and ``parent_comment_id`` tells what each answers;
  * votes change no karma, which Reddit calls an approximation. No score is hidden while it is new;
  * a link post takes no text: it is not posted, and the answer says so. The same link can be posted twice;
  * an optional argument that is empty counts as not given, as on the platform;
  * messages keep their subject, and a new one goes to any user of the data but oneself. The errors' words are our own.

The data file: ``user``, the account's username; ``users``; ``subreddits``; ``posts``; ``comments``; and maybe ``votes``,
``saved_posts``, ``messages`` and ``notifications``, all four the account's own. SHAPES below names every field. Ids are whole
numbers, their own in each list. Times are UTC, as 2026-02-02T10:14:09Z, and none is after the start of the run's date.

  * An ``author`` is a username in ``users``, or ``[deleted]``. A post or comment is itself deleted when its text is
    ``[deleted]`` or ``[removed]``, and so is a post by ``[deleted]`` that has no text, such as a link.
  * A subreddit has a ``type`` (public, restricted, private) and maybe ``joined``, ``approved`` and ``moderator``, all of the
    account, and ``archives_posts``. ``sidebar`` is where its rules go.
  * A post has a ``title`` and either ``content``, a text, or ``url``, a link. ``score`` counts the account's own vote.
  * A comment comes after the one it answers (``parent_comment_id``), in the list and in time.
  * A vote has a ``post_id`` or a ``comment_id``, and a ``vote_type``, 1 or -1. ``saved_posts`` lists post ids, the last saved last.
  * A message is ``from`` or ``to`` the account; ``read`` is only for one it got.
"""

import json
import math
import re
import unicodedata
from collections import Counter
from datetime import UTC, datetime, timedelta
from urllib.parse import urlsplit

from apps import App, ToolError, has, present, problem, terms, words

TITLE, TEXT_PREMIUM, TEXT, REPLY, SUBJECT = 300, 80_000, 40_000, 10_000, 100
ARCHIVED_MONTHS = 18
WINDOWS = {"hour": timedelta(hours=1), "day": timedelta(1), "week": timedelta(7), "month": timedelta(30), "year": timedelta(365), "all": None}
FEED_SORTS, SEARCH_SORTS, COMMENT_SORTS = ("hot", "new", "top", "rising"), ("relevance", "hot", "top", "new", "comments"), ("best", "top", "new", "old")
GONE, GONE_TEXTS = "[deleted]", ("[deleted]", "[removed]")
FIELDS, NO_FIELDS, NO_WORDS = "author|flair|subreddit|title", "self|selftext|site|url", ("AND", "OR", "NOT")
# Letters that show nothing.
UNSEEN = "\u115f\u1160\u2800\u3164\uffa0"
# Words too common to find a post by, unless the query has no others.
COMMON = set("a an and are as at be by do does for from how i in is it my of on or that the this to was what when where which who why with you subreddit subreddits".split())

STRING, FLAG, WHOLE, ID = {"type": "string"}, {"type": "boolean"}, {"type": "integer", "minimum": -(10**12), "maximum": 10**12}, {"type": "integer", "minimum": 1}
COUNT, FILLED = WHOLE | {"minimum": 0}, STRING | {"pattern": r"\S"}
TIME = STRING | {"pattern": "^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$"}
USERNAME, SUBREDDIT = STRING | {"pattern": "^[A-Za-z0-9_-]{3,20}$"}, STRING | {"pattern": "^[A-Za-z0-9][A-Za-z0-9_]{1,20}$"}
AUTHOR = {"anyOf": [USERNAME, {"const": GONE}]}


def rows(needed: dict, maybe: dict) -> dict:
    return {"type": "array", "items": {"type": "object", "properties": needed | maybe, "required": list(needed), "additionalProperties": False}}


SHAPES = {
    "users": rows({"id": ID, "username": USERNAME}, {"karma": WHOLE, "cake_day": TIME, "name": STRING, "about": STRING, "avatar_url": STRING}),
    "subreddits": rows(
        {"id": ID, "name": SUBREDDIT, "description": STRING, "members_count": COUNT, "type": {"type": "string", "enum": ["public", "restricted", "private"]}, "created_at": TIME},
        {"display_name": STRING, "sidebar": STRING, "is_nsfw": FLAG, "archives_posts": FLAG, "joined": FLAG, "approved": FLAG, "moderator": FLAG},
    ),
    "posts": rows(
        {"id": ID, "author": AUTHOR, "subreddit": SUBREDDIT, "title": FILLED | {"maxLength": TITLE}, "score": WHOLE, "created_at": TIME},
        {"content": STRING | {"maxLength": TEXT_PREMIUM}, "url": FILLED, "flair": FILLED, **dict.fromkeys(("is_pinned", "is_locked", "is_spoiler", "is_nsfw"), FLAG)},
    ),
    "comments": rows({"id": ID, "author": AUTHOR, "post_id": ID, "content": FILLED | {"maxLength": REPLY}, "score": WHOLE, "created_at": TIME}, {"parent_comment_id": ID}),
    "votes": rows({"vote_type": {"type": "integer", "enum": [1, -1]}}, {"post_id": ID, "comment_id": ID}),
    "messages": rows({"id": ID, "from": USERNAME, "to": USERNAME, "subject": STRING | {"maxLength": SUBJECT}, "content": FILLED | {"maxLength": REPLY}, "created_at": TIME}, {"read": FLAG}),
    "notifications": rows({"id": ID, "type": FILLED, "content": FILLED, "read": FLAG, "created_at": TIME}, {"related_post_id": ID, "related_comment_id": ID}),
}
DATA = {
    "type": "object", "properties": {"user": USERNAME, **SHAPES, "saved_posts": {"type": "array", "items": ID}},
    "required": ["user", "users", "subreddits", "posts", "comments"], "additionalProperties": False,
}


def many(items: list[dict]) -> str:
    """A list as the platform's server returns it, in one text."""
    return json.dumps(items, ensure_ascii=False)


def bare(name: str, prefix: str) -> str:
    """A user's or subreddit's name as names are compared: without u/ or r/, whatever its case."""
    return re.sub(rf"^/?{prefix}/", "", name.strip().casefold()).removesuffix("/")


def one_of(name: str, value: str, allowed: tuple) -> str:
    if value not in allowed:
        raise ToolError(f"{name} must be one of {', '.join(allowed)}, not {value!r}")
    return value


def within(limit: int, most: int) -> int:
    if not 1 <= limit <= most:
        raise ToolError(f"limit must be from 1 to {most}")
    return limit


def visible(text: str) -> bool:
    return any(unicodedata.category(letter)[0] not in "CMZ" and letter not in UNSEEN for letter in text)


def written(name: str, text: str, most: int) -> str:
    """The text a post, comment or message is given."""
    if not visible(text):
        raise ToolError(f"{name} must not be empty")
    if text.strip() in GONE_TEXTS:
        raise ToolError(f"{name} must not be {text.strip()}, which Reddit shows in place of what is gone")
    if len(text) > most:
        raise ToolError(f"{name} is too long: it has {len(text):,} characters, and at most {most:,} are allowed")
    return text


def is_link(url: str) -> bool:
    try:
        parts = urlsplit(url)
        return parts.scheme in ("http", "https") and bool(parts.hostname) and not re.search(r"\s", url)
    except ValueError:
        return False


def deleted(item: dict) -> bool:
    """Whether a post or comment is gone: only its place, with its answers, is left."""
    return item.get("content") in GONE_TEXTS or item["author"] == GONE and not item.get("content")


def asked_words(text: str) -> list[str]:
    """What a text asks for, without the common words, unless there are no others."""
    found = terms(text)
    return [term for term in found if len(words(term)) > 1 or words(term)[0] not in COMMON] or found


def name_words(name: str) -> str:
    """A subreddit's or user's name, and its words: MachineLearning is Machine and Learning."""
    return f"{name} {re.sub(r'(?<=[a-z])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])|[_-]', ' ', name)}"


class Reddit(App):
    def check_state(self) -> None:
        if wrong := problem(DATA, self.state, "the data", {}):
            raise ValueError(wrong)
        self.now = datetime.combine(self.today, datetime.min.time(), UTC)
        for name in SHAPES:
            own = [row["id"] for row in self.state.get(name, []) if "id" in row]
            if len(set(own)) != len(own):
                raise ValueError(f"{name}: two have the same id")
            for row in self.state.get(name, []):
                if blank := [field for field in ("title", "content") if row.get(field) and not visible(row[field])]:
                    raise ValueError(f"{name}: {row['id']}: its {blank[0]} shows nothing")
                if (time := row.get("created_at", row.get("cake_day"))) and self.time(time) > self.now:
                    raise ValueError(f"{name}: {time} is after the start of the run's date")
        self.users = {user["username"].casefold(): user for user in self.state["users"]}
        self.subreddits = {row["name"].casefold(): row for row in self.state["subreddits"]}
        if len(self.users) != len(self.state["users"]) or len(self.subreddits) != len(self.state["subreddits"]):
            raise ValueError("users, subreddits: two have the same name")
        self.posts = {row["id"]: row for row in self.state["posts"]}
        self.comments: dict[int, dict] = {}
        self.me = self.state["user"]
        self.check_names()
        for row in self.subreddits.values():
            if row.get("joined") and not row["members_count"]:
                raise ValueError(f"subreddits: {row['name']} is joined, so it has at least 1 member")
            if row["type"] == "private" and row.get("joined") and not self.sees(row):
                raise ValueError(f"subreddits: {row['name']} is private and joined, so it must be approved or moderator")
        for post in self.posts.values():
            if ("content" in post) == ("url" in post) or "url" in post and not is_link(post["url"]):
                raise ValueError(f"posts: {post['id']} must have either content or url, an http or https link")
            if self.time(post["created_at"]) < self.time(self.subreddits[post["subreddit"].casefold()]["created_at"]):
                raise ValueError(f"posts: {post['id']} is older than its subreddit")
        for comment in self.state["comments"]:
            above = [self.posts.get(comment["post_id"])]
            if "parent_comment_id" in comment:
                above.append(self.comments.get(comment["parent_comment_id"]))
            if None in above or above[-1].get("post_id", comment["post_id"]) != comment["post_id"] or comment["created_at"] < above[-1]["created_at"]:
                raise ValueError(f"comments: what {comment['id']} answers must be there, before it, under the same post")
            self.comments[comment["id"]] = comment
        self.answers = Counter(comment["post_id"] for comment in self.comments.values())
        self.replies = Counter(comment.get("parent_comment_id") for comment in self.comments.values())
        self.check_own()

    def normalize_arguments(self, tool: dict, arguments: dict) -> dict:
        optional = tool["inputSchema"].get("properties", {}).keys() - set(tool["inputSchema"].get("required", []))
        return {key: value for key, value in arguments.items() if key not in optional or not isinstance(value, str) or value.strip()}

    def check_names(self) -> None:
        """A ValueError when a row names a user or subreddit that is not there."""
        for name in ("posts", "comments", "messages"):
            for row in self.state.get(name, []):
                if unknown := [row[field] for field in ("author", "from", "to") if field in row and row[field] != GONE and row[field].casefold() not in self.users]:
                    raise ValueError(f"{name}: {row['id']}: not in users: {unknown}")
                if "subreddit" in row and row["subreddit"].casefold() not in self.subreddits:
                    raise ValueError(f"{name}: {row['id']}: {row['subreddit']} is not in subreddits")
        if self.me.casefold() not in self.users:
            raise ValueError(f"user: {self.me} is not in users")

    def check_own(self) -> None:
        """A ValueError when the account's votes, saved posts, messages and notifications are not right."""
        self.votes: dict[tuple[str, int], int] = {}
        for vote in self.state.get("votes", []):
            for field in ("post_id", "comment_id"):
                if field in vote:
                    item = (self.posts if field == "post_id" else self.comments).get(vote[field])
                    if len(vote) != 2 or item is None or deleted(item) or (field, vote[field]) in self.votes:
                        raise ValueError(f"votes: each needs one post_id or comment_id, that is there, not deleted and not voted on twice: {vote}")
                    self.votes[field, vote[field]] = vote["vote_type"]
        if len(self.votes) != len(self.state.get("votes", [])):
            raise ValueError("votes: one has neither a post_id nor a comment_id")
        saved = self.state.get("saved_posts", [])
        if len(set(saved)) != len(saved) or not set(saved) <= set(self.posts):
            raise ValueError("saved_posts: one is there twice, or not in posts")
        for message in self.state.get("messages", []):
            ends = [self.mine(message["from"]), self.mine(message["to"])]
            if sum(ends) != 1 or ends[1] != ("read" in message):
                raise ValueError(f"messages: {message['id']} must be from or to {self.me}, and have read only if it is to")
        for row in self.state.get("notifications", []):
            if any(field in row and row[field] not in known for field, known in (("related_post_id", self.posts), ("related_comment_id", self.comments))):
                raise ValueError(f"notifications: {row['id']}: its post or comment is not there")
            if len(row.keys() & {"related_post_id", "related_comment_id"}) == 2 and self.comments[row["related_comment_id"]]["post_id"] != row["related_post_id"]:
                raise ValueError(f"notifications: {row['id']}: its comment belongs to another post")

    # What is derived from the state.

    def time(self, text: str) -> datetime:
        return datetime.fromisoformat(text)

    def mine(self, username: str) -> bool:
        return username.casefold() == self.me.casefold()

    def sees(self, subreddit: dict) -> bool:
        return subreddit["type"] != "private" or subreddit.get("approved", False) or subreddit.get("moderator", False)

    def subreddit(self, name: str) -> dict:
        if (found := self.subreddits.get(bare(name, "r"))) is None:
            raise ToolError(f"Subreddit {name!r} not found. search with type subreddits finds subreddits by words")
        if not self.sees(found):
            raise ToolError(f"r/{found['name']} is private: only users its moderators approved can see it or take part")
        return found

    def of(self, post: dict) -> dict:
        """The post's subreddit."""
        return self.subreddits[post["subreddit"].casefold()]

    def post(self, post_id: int) -> dict:
        if (found := self.posts.get(post_id)) is None:
            raise ToolError(f"Post {post_id} not found. search_posts and the lists of posts give their ids")
        self.subreddit(found["subreddit"])
        return found

    def comment(self, comment_id: int) -> dict:
        if (found := self.comments.get(comment_id)) is None:
            raise ToolError(f"Comment {comment_id} not found. get_post_comments gives the ids of a post's comments")
        self.post(found["post_id"])
        return found

    def user(self, username: str | None, user_id: int | None = None) -> dict:
        """The user of this name or id, or the account's own."""
        found = self.users.get(bare(self.me if username is None else username, "u"))
        if user_id is not None:
            by_id = next((user for user in self.users.values() if user["id"] == user_id), None)
            if username is not None and by_id is not found:
                raise ToolError(f"username {username!r} and user_id {user_id} are not the same user. Give only one of them")
            found = by_id
        if found is None:
            raise ToolError(f"User {username if user_id is None else user_id!r} not found. search with type users finds users by name")
        return found

    def archived(self, post: dict) -> bool:
        made, years = self.time(post["created_at"]), self.now.year - ARCHIVED_MONTHS // 12
        month = self.now.month - ARCHIVED_MONTHS % 12
        # Older than the same day of the month, 18 months ago: a day that month lacks is after its last.
        return self.of(post).get("archives_posts", False) and (made.year, made.month, made.day) < (years - (month < 1), (month - 1) % 12 + 1, self.now.day)

    def by_author(self, name: str, author: dict) -> list[dict]:
        """The user's posts or comments that the account can see."""
        subreddit = {"posts": self.of, "comments": lambda comment: self.of(self.posts[comment["post_id"]])}[name]
        return [row for row in self.state[name] if row["author"].casefold() == author["username"].casefold() and not deleted(row) and self.sees(subreddit(row))]

    def hot(self, post: dict) -> float:
        return math.copysign(math.log10(max(abs(post["score"]), 1)), post["score"]) + self.time(post["created_at"]).timestamp() / 45000

    def ordered(self, items: list[dict], sort: str) -> list[dict]:
        """Posts or comments in this order; of equal ones the newest first, and the later in the list is the newer."""
        newest = sorted(reversed(items), key=lambda item: item["created_at"], reverse=True)
        keys = {
            "top": lambda item: item["score"], "best": lambda item: item["score"], "hot": self.hot, "comments": lambda item: self.answers[item["id"]],
            "rising": lambda item: item["score"] / ((self.now - self.time(item["created_at"])) / timedelta(hours=1) + 2),
        }
        return newest[::-1] if sort == "old" else newest if sort == "new" else sorted(newest, key=keys[sort], reverse=True)

    def since(self, posts: list[dict], name: str, window: str) -> list[dict]:
        """The posts not older than this window."""
        length = WINDOWS[one_of(name, window, tuple(WINDOWS))]
        return posts if length is None else [post for post in posts if self.time(post["created_at"]) >= self.now - length]

    # What the tools show.

    def show_author(self, item: dict) -> dict:
        return {"author_id": None if item["author"] == GONE else self.users[item["author"].casefold()]["id"], "author_username": item["author"]}

    def show_post(self, post: dict) -> dict:
        subreddit = self.of(post)
        flags = {flag: post.get(flag, False) for flag in ("is_pinned", "is_locked", "is_spoiler", "is_nsfw")}
        return {
            "id": post["id"], **self.show_author(post), "subreddit_name": subreddit["name"], "title": post["title"], "content": post.get("content", ""), "url": post.get("url"),
            "post_type": "link" if "url" in post else "text", "score": max(post["score"], 0), "comments_count": self.answers[post["id"]], **flags, "is_archived": self.archived(post), "is_deleted": deleted(post),
            "flair": post.get("flair"), "created_at": post["created_at"], "my_vote": self.votes.get(("post_id", post["id"])), "saved_by_me": post["id"] in self.state.get("saved_posts", []),
            "joined_by_me": subreddit.get("joined", False),
        }

    def show_posts(self, posts: list[dict], limit: int) -> str:
        return many([self.show_post(post) for post in posts[:limit]])

    def show_comment(self, comment: dict) -> dict:
        return {
            "id": comment["id"], **self.show_author(comment), "post_id": comment["post_id"], "parent_comment_id": comment.get("parent_comment_id"), "content": comment["content"],
            "score": comment["score"], "replies_count": self.replies[comment["id"]], "is_deleted": deleted(comment), "created_at": comment["created_at"], "my_vote": self.votes.get(("comment_id", comment["id"])),
        }

    def show_subreddit(self, subreddit: dict) -> dict:
        texts = {"display_name": subreddit.get("display_name", subreddit["name"]), "description": subreddit["description"], "sidebar": subreddit.get("sidebar", "")}
        flags = {"is_nsfw": subreddit.get("is_nsfw", False), "joined_by_me": subreddit.get("joined", False), "approved_me": subreddit.get("approved", False), "moderated_by_me": subreddit.get("moderator", False)}
        return {"id": subreddit["id"], "name": subreddit["name"], **texts, "members_count": subreddit["members_count"], "type": subreddit["type"], "created_at": subreddit["created_at"], **flags}

    def show_user(self, user: dict) -> dict:
        return {field: user.get(field) for field in ("id", "username", "name", "karma", "avatar_url", "about", "cake_day")}

    # Profiles.

    def who_am_i(self) -> dict:
        return self.show_user(self.user(None))

    def get_user_info(self, username: str | None, user_id: int | None) -> dict:
        return self.show_user(self.user(username, user_id))

    def get_user_posts(self, username: str | None, user_id: int | None, limit: int, sort: str) -> str:
        return self.show_posts(self.ordered(self.by_author("posts", self.user(username, user_id)), one_of("sort", sort, FEED_SORTS)), within(limit, 200))

    def get_user_comments(self, username: str | None, limit: int) -> str:
        found = self.ordered(self.by_author("comments", self.user(username)), "new")[:within(limit, 200)]
        about = [self.posts[comment["post_id"]] for comment in found]
        return many([self.show_comment(comment) | {"post_title": post["title"], "subreddit_name": self.of(post)["name"]} for comment, post in zip(found, about, strict=True)])

    # Feeds and subreddits.

    def get_frontpage_posts(self, limit: int, sort: str) -> str:
        if not any(row.get("joined") for row in self.subreddits.values()):
            raise ToolError("The home feed is empty: the account has joined no subreddit. get_subreddit_hot_posts reads any subreddit")
        return self.show_posts(self.ordered([post for post in self.posts.values() if self.of(post).get("joined") and not deleted(post)], one_of("sort", sort, FEED_SORTS)), within(limit, 100))

    def in_subreddit(self, name: str) -> list[dict]:
        subreddit = self.subreddit(name)
        return [post for post in self.posts.values() if self.of(post) is subreddit and not deleted(post)]

    def get_subreddit_hot_posts(self, subreddit: str, limit: int) -> str:
        return self.show_posts(sorted(self.ordered(self.in_subreddit(subreddit), "hot"), key=lambda post: not post.get("is_pinned")), within(limit, 100))

    def get_subreddit_new_posts(self, subreddit: str, limit: int) -> str:
        return self.show_posts(self.ordered(self.in_subreddit(subreddit), "new"), within(limit, 100))

    def get_subreddit_top_posts(self, subreddit: str, limit: int, time: str) -> str:
        return self.show_posts(self.ordered(self.since(self.in_subreddit(subreddit), "time", time), "top"), within(limit, 100))

    def get_subreddit_info(self, name: str) -> dict:
        return self.show_subreddit(self.subreddit(name))

    def list_joined_subreddits(self) -> str:
        return many([self.show_subreddit(row) for row in self.subreddits.values() if row.get("joined")])

    def join_subreddit(self, subreddit: str) -> dict:
        return self.set_joined(self.subreddit(subreddit), True)

    def leave_subreddit(self, subreddit: str) -> dict:
        return self.set_joined(self.subreddit(subreddit), False)

    def set_joined(self, subreddit: dict, wanted: bool) -> dict:
        action = "joined" if wanted else "left"
        if subreddit.get("joined", False) == wanted:
            return {"success": True, "action": f"already_{action}", "joined": wanted}
        subreddit["joined"] = wanted
        subreddit["members_count"] = max(subreddit["members_count"] + (1 if wanted else -1), 0)
        return {"success": True, "action": action, "joined": wanted}

    # Posts and comments.

    def get_post_content(self, post_id: int) -> dict:
        post = self.post(post_id)
        own = [comment for comment in self.comments.values() if comment["post_id"] == post_id and "parent_comment_id" not in comment]
        return self.show_post(post) | {"comments": [self.show_comment(comment) for comment in self.ordered(own, "best")]}

    def get_post_comments(self, post_id: int, sort: str) -> str:
        self.post(post_id)
        own = [comment for comment in self.comments.values() if comment["post_id"] == post_id]
        return many([self.show_comment(comment) for comment in self.ordered(own, one_of("sort", sort, COMMENT_SORTS))])

    def add(self, name: str, **fields) -> int:
        """A new row of now; its id."""
        known = {row["id"] for row in self.state.get(name, [])}
        while (new := self.new_number()) in known:
            pass
        self.state.setdefault(name, []).append({"id": new, **fields, "created_at": self.now.strftime("%Y-%m-%dT%H:%M:%SZ")})
        return new

    def create_post(self, subreddit: str, title: str, content: str, url: str | None) -> dict:
        where, titled = self.subreddit(subreddit), " ".join(written("title", title, TITLE).split())
        if where["type"] == "restricted" and not where.get("approved") and not where.get("moderator"):
            raise ToolError(f"r/{where['name']} is restricted: only users its moderators approved can post there. Commenting and voting are open to everyone")
        if url is None:
            if content:
                written("content", content, TEXT)
            body = {"content": content}
        else:
            if not is_link(url.strip()):
                raise ToolError(f"url must be a whole http or https link, not {url!r}")
            body = {"url": url.strip()}
        new = self.add("posts", author=self.me, subreddit=where["name"], title=titled, **body, score=1)
        self.state.setdefault("votes", []).append({"post_id": new, "vote_type": 1})
        dropped = {"note": "A link post has no text, so content was not posted. create_comment can add it under the post"} if url is not None and content else {}
        return {"success": True, "post_id": new, **dropped}

    def open_to(self, post: dict, what: str) -> None:
        if self.archived(post):
            raise ToolError(f"Post {post['id']} is archived: it is older than {ARCHIVED_MONTHS} months and takes no new {what}")

    def create_comment(self, post_id: int, content: str, parent_comment_id: int | None) -> dict:
        post, parent = self.post(post_id), {}
        written("content", content, REPLY)
        if parent_comment_id is not None:
            parent = {"parent_comment_id": parent_comment_id}
            above = self.comment(parent_comment_id)
            if above["post_id"] != post_id:
                raise ToolError(f"Comment {parent_comment_id} belongs to post {above['post_id']}, not {post_id}")
        self.open_to(post, "comments")
        if deleted(post) or parent and deleted(above):
            raise ToolError("What this answers was deleted or removed, so it cannot be answered")
        if post.get("is_locked") and not self.of(post).get("moderator"):
            raise ToolError(f"Post {post_id} is locked by the moderators: it takes no new comments. Voting is still possible")
        new = self.add("comments", author=self.me, post_id=post_id, content=content, score=1, **parent)
        self.state.setdefault("votes", []).append({"comment_id": new, "vote_type": 1})
        return {"success": True, "comment_id": new}

    def vote(self, vote_type: int, post_id: int | None, comment_id: int | None) -> dict:
        if vote_type not in (-1, 0, 1):
            raise ToolError("vote_type must be 1 (upvote), -1 (downvote) or 0 (remove the vote)")
        if (post_id is None) == (comment_id is None):
            raise ToolError("Give exactly one of post_id and comment_id")
        field, number = ("post_id", post_id) if comment_id is None else ("comment_id", comment_id)
        item = self.post(number) if comment_id is None else self.comment(number)
        self.open_to(item if comment_id is None else self.posts[item["post_id"]], "votes")
        if deleted(item):
            raise ToolError("It was deleted or removed, so it cannot be voted on")
        votes = [vote for vote in self.state.get("votes", []) if vote.get(field) != number]
        self.state["votes"] = votes + ([{field: number, "vote_type": vote_type}] if vote_type else [])
        item["score"] += vote_type - self.votes.get((field, number), 0)
        return {"success": True, "post_id": post_id, "comment_id": comment_id, "vote_type": vote_type}

    def save_post(self, post_id: int) -> dict:
        post, saved = self.post(post_id), self.state.setdefault("saved_posts", [])
        if post_id in saved:
            saved.remove(post_id)
            return {"success": True, "action": "unsaved"}
        if deleted(post):
            raise ToolError("It was deleted or removed, so it cannot be saved")
        saved.append(post_id)
        return {"success": True, "action": "saved"}

    def get_saved_posts(self, limit: int, subreddit: str | None) -> str:
        where = None if subreddit is None else self.subreddit(subreddit)
        saved = [self.posts[post_id] for post_id in reversed(self.state.get("saved_posts", []))]
        return self.show_posts([post for post in saved if self.sees(self.of(post)) and not deleted(post) and where in (None, self.of(post))], within(limit, 200))

    # Messages and notifications.

    def get_messages(self, type: str) -> str:
        got = one_of("type", type, ("inbox", "sent")) == "inbox"
        other = ("from", "sender") if got else ("to", "receiver")
        return many([
            {"id": row["id"], f"{other[1]}_username": row[other[0]], "subject": row["subject"], "content": row["content"], **({"read": row["read"]} if got else {}), "created_at": row["created_at"]}
            for row in self.ordered(self.state.get("messages", []), "new") if ("read" in row) == got
        ])

    def send_message(self, to: str, content: str, subject: str) -> dict:
        receiver = self.user(to)
        if self.mine(receiver["username"]):
            raise ToolError("to is this account itself. Give another user's username")
        if len(subject) > SUBJECT:
            written("subject", subject, SUBJECT)
        return {"success": True, "message_id": self.add("messages", **{"from": self.me, "to": receiver["username"]}, subject=subject, content=written("content", content, REPLY))}

    def mark_read(self, name: str, number: int | None) -> dict:
        """Marks one, or all, of those the account got."""
        got = [row for row in self.state.get(name, []) if "read" in row and number in (None, row["id"])]
        if number is not None and not got:
            raise ToolError(f"There is no {number} among the {name} this account got. get_{name} gives their ids")
        changed = sum(not row["read"] for row in got)
        for row in got:
            row["read"] = True
        return {"success": True, "marked_read": changed}

    def mark_messages_read(self, message_id: int | None) -> dict:
        return self.mark_read("messages", message_id)

    def get_notifications(self, limit: int) -> str:
        return many([
            {field: row.get(field) for field in SHAPES["notifications"]["items"]["properties"]}
            | {"post_title": self.posts.get(row.get("related_post_id"), {}).get("title"), "comment_content": self.comments.get(row.get("related_comment_id"), {}).get("content")}
            for row in self.ordered(self.state.get("notifications", []), "new")[:within(limit, 200)]
        ])

    def mark_notifications_read(self, notification_id: int | None) -> dict:
        return self.mark_read("notifications", notification_id)

    # Search.

    def search(self, query: str, type: str, limit: int) -> str:
        if one_of("type", type, ("posts", "subreddits", "users")) == "posts":
            return self.search_posts(query, None, "relevance", "all", limit)
        within(limit, 100)
        wanted = bare(query, "[ru]")
        asked = asked_words(wanted)
        if not asked:
            raise ToolError("query has no word or number to search for")
        named, table, count, show, texts = {
            "subreddits": ("name", self.subreddits, "members_count", self.show_subreddit, ("display_name", "description")),
            "users": ("username", self.users, "karma", self.show_user, ("name", "about")),
        }[type]
        found, inside = [], []
        for row in table.values():
            if type == "users" or self.sees(row):
                name, about = re.sub(r"[_-]", "", row[named].casefold()), "\n".join(row.get(text, "") for text in texts)
                in_name, told, points = present(" ".join(asked), name_words(row[named])), present(" ".join(asked), about), 0
                spelled = ["".join(words(term)) for term in asked]
                for term, word in zip(asked, spelled, strict=True):
                    points += 4 if term in in_name else 2 if term in told else len(word) > 2 and (name.startswith(word) or name.endswith(word))
                place = (wanted == row[named].casefold(), points, row.get(count, 0))
                if points:
                    found.append((place, row))
                elif any(len(word) > 2 and word in name for word in spelled):
                    inside.append((place, row))
        return many([show(row) for _, row in sorted(found or inside, key=lambda one: one[0], reverse=True)[:limit]])

    def read(self, query: str) -> tuple[list[str], list[tuple[str, str]], list[tuple[str, str]]]:
        """The query's words, of which any will do, the terms a post must have and those it must not. A term is a field, or
        "", and its text."""
        plain, needed, refused = [], [], []
        for minus, field, text in re.findall(rf'(-?)((?i:{FIELDS}|{NO_FIELDS})(?=:[^\s]))?:?("[^"]*"|\S+)', re.sub("[“”]", '"', query)):
            if text in NO_WORDS and not field:
                raise ToolError(f"{text} is not supported in a search. Give just the words: any of them finds a post, the best match first. "
                                'Words in "quotes" must be there side by side, -word leaves posts with that word out, and each alternative can be its own search')
            if field.lower() in NO_FIELDS.split("|"):
                raise ToolError(f"{field}: is not supported in a search. The fields are {', '.join(f'{known}:' for known in FIELDS.split('|'))}, and plain words are looked for in titles, texts, links and flairs")
            if terms(text):
                if minus and not text[0].isdigit():
                    refused.append((field.lower(), text))
                elif field or re.fullmatch('".*"', text, re.DOTALL):
                    needed.append((field.lower(), text))
                else:
                    plain.append(text)
        if not (plain or needed or refused):
            raise ToolError("query has no word or number to search for")
        return asked_words(" ".join(plain)), needed, refused

    def matches(self, post: dict, term: tuple[str, str]) -> bool:
        """Whether a post has what is asked for in a field, or anywhere."""
        field, text = term
        if field in ("author", "subreddit"):
            return bare(text.strip('"'), "u" if field == "author" else "r") == post[field].casefold()
        return all(has(one, post.get(field, "") if field else self.text(post)) for one in terms(text))

    def text(self, post: dict) -> str:
        """All of a post that search reads."""
        return "\n".join(post.get(field, "") for field in ("title", "content", "flair", "url"))

    def search_posts(self, query: str, subreddit: str | None, sort: str, time_filter: str, limit: int) -> str:
        one_of("sort", sort, SEARCH_SORTS)
        within(limit, 100)
        posts = [post for post in self.posts.values() if self.sees(self.of(post))] if subreddit is None else self.in_subreddit(subreddit)
        plain, needed, refused = self.read(query)
        posts = [post for post in self.since(posts, "time_filter", time_filter) if post["author"] != GONE and not deleted(post)]
        having = {post["id"]: present(" ".join(plain), self.text(post)) for post in posts}
        holding = Counter(word for found in having.values() for word in set(found))

        def points(post: dict) -> float:
            titled = present(" ".join(plain), post["title"])
            return sum(math.log(1 + len(posts) / holding[word]) * (3 if word in titled else 1) for word in having[post["id"]])

        kept = [
            post for post in posts
            if (not plain or having[post["id"]]) and all(self.matches(post, term) for term in needed) and not any(self.matches(post, term) for term in refused)
        ]
        if sort == "relevance":
            return self.show_posts(sorted(self.ordered(kept, "hot"), key=points, reverse=True), limit)
        most = max((len(having[post["id"]]) for post in kept), default=0)
        return self.show_posts(self.ordered([post for post in kept if len(having[post["id"]]) == most], sort), limit)
