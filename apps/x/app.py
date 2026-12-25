"""X (Twitter), through the tools of X's own MCP server.

The connector is xmcp, github.com/xdevplatform/xmcp at 63d34362, which makes one tool of each operation in X's public OpenAPI
file, api.x.com/2/openapi.json, here version 2.175. Neither has a licence that allows copying, so connector.json has the names and
arguments of 31 of its tools and every description in it is our own. Left out: media uploads, polls, lists, Spaces, communities,
group chats, drafts, streams, trends and analytics; the fields and expansions the data cannot answer; and Idempotency-Key. X's API has no
tool for editing a profile or for the Notifications tab. An answer is the API's JSON, as a text; no tool declares an output schema.

What X does follows its documentation, docs.x.com, read on 2026-12-25:

  * a post is shown with id, text and its edit history, a user with id, name and username; fields and expansions add the rest
    (x-api/fundamentals/fields, /expansions). A list goes from new to old, page by page by its next_token (/pagination);
  * a query's words must all be there, OR joins its two neighbours before that (since 2026-12-04), - leaves out one operator, not a
    group; case and accents do not matter; some operators need another beside them; a repost is found by its own short text and a
    quote only by what it adds. The full archive is searched for 30 days back unless told otherwise
    (x-api/posts/search/integrate/build-a-query, /operators, x-api/posts/search/quickstart/full-archive-search);
  * a post has at most 280 characters by weight, a link 23 and an emoji 2 (fundamentals/counting-characters, and the ranges of
    github.com/twitter/twitter-text, config/v3.json). The text of a longer one, which needs Premium, is cut and note_post has it all;
  * a mention is also a reply or a quote; the home timeline holds the accounts followed (x-api/posts/timelines/introduction);
  * a block ends the follow both ways and stops posts and messages, a mute hides posts only (x-api/users/blocks/integrate, /mutes);
  * messages go back 30 days, and a conversation is <smaller id>-<larger id> (x-api/direct-messages/lookup);
  * only Enterprise access may reply to anyone, block, and search with 4,096 characters: the account has it.

And its help center, help.x.com/en, as a search engine quotes it on that day, since the site refuses automated reading: a
protected account approves its followers, only they see its posts, and nobody reposts them; a deleted post takes its reposts with it,
not its quotes; Premium allows 25,000 characters (safety-and-security/public-and-protected-posts, using-x/delete-posts, /x-premium).

Where neither settles it, the choice made here is this:

  * a word is found by apps.py's rules, so also in its plural and in a hashtag, and an emoji as it is. relevancy orders by likes,
    reposts, quotes and replies. An operator the data cannot answer, and an unknown one, is refused by name;
  * searchUsers finds an account by any of the words, the one with most of them first, a word inside a handle too;
  * the home timeline has one's own posts too, and none by, or reposted from, a muted or blocked account. Mentions by a muted one stay;
  * without max_results a list of posts gives 10, any other list 100. Followers and following go from the last follow to the first;
  * a cut text is 279 characters and an ellipsis; a repost's text is RT @user: and the original's, cut to 140. Only http(s) links count 23;
  * the author of a post under includes is there too when both referenced_posts and author_id are asked for;
  * in a query AND in capitals is a space. To like, bookmark, repost or follow again, or to undo what is not there, answers as if it had just been done. What is done to a
    repost is done to the original. The same text posted twice within a day is refused, as X does without documenting it;
  * a protected post cannot be quoted. One's own likes, bookmarks and reposts can be taken back also when the author is now blocked
    or hidden, and one's own repost stays in one's own posts. A search with only an end before the last 30 days is refused, and
    so is from: with a user who does not exist, or whose posts the account cannot see;
  * liked posts are shown only to who liked them. A message has at most 10,000 characters. The errors' details are our own.

The data file: ``user``, the account's username; ``users``; ``posts``; and maybe the other lists of SHAPES below, which names every
field. Users are named by username. Ids are digits, those of posts and messages in the order of time, as X's are. Times are UTC, as
2026-02-02T10:14:09Z, and none is after the start of the run's date.

  * a post has a ``text``, and maybe ``reply_to`` or ``quotes``, an older post's id; or it has ``reposts``, an original's id, and no text;
  * a ``..._count`` counts everybody: left out, it is what the data holds (views are then not shown); given, it cannot be less;
  * ``likes`` and ``bookmarks`` are post ids, the last added last; they, ``muted``, ``blocked``, ``follow_requests`` (sent, not yet
    approved) and ``messages`` are the account's own. ``deleted_posts`` are those a reply or quote still points to.
"""

import json
import re
import unicodedata
import zlib
from collections import Counter
from datetime import UTC, datetime, timedelta

from apps import App, ToolError, has, hits, problem, terms, words

SHORT, LONG, REPOST, MESSAGE = 280, 25_000, 140, 10_000
DEEPEST = 20
LINK, TAG, CASHTAG, MENTION = r"https?://[^\s<>\"]*[^\s<>\".,;:!?')\]]", r"(?<![\w&/])[#＃](\w*[^\W\d]\w*)", r"(?<![\w$])\$([A-Za-z]{1,6}(?:[._][A-Za-z]{1,2})?)(?!\w)", r"(?<![\w@/])@([A-Za-z0-9_]{1,15})(?![\w@])"
PICTURE = "[\u00a9\u00ae\u203c-\u3299\U0001f000-\U0001faff]\ufe0f?[\U0001f3fb-\U0001f3ff]?"
EMOJI = re.compile(f"[0-9#*]\ufe0f?\u20e3|[\U0001f1e6-\U0001f1ff]{{2}}|{PICTURE}(?:\u200d{PICTURE})*")
# Operators that stand alone and those that need one of these beside them.
ALONE = ("from", "to", "url", "retweets_of", "conversation_id", "in_reply_to_tweet_id", "retweets_of_tweet_id", "quotes_of_tweet_id", "min_likes", "min_replies", "min_reposts")
BESIDE = {"is": ("retweet", "reply", "quote", "verified"), "has": ("hashtags", "cashtags", "links", "mentions", "media", "images", "video_link", "videos"), "lang": ()}

STRING, FLAG, COUNT, FILLED = {"type": "string"}, {"type": "boolean"}, {"type": "integer", "minimum": 0, "maximum": 10**12}, {"type": "string", "pattern": r"\S"}
ID, USERNAME = STRING | {"pattern": "^([1-9][0-9]{0,17}|[1-8][0-9]{18})$"}, STRING | {"pattern": "^[A-Za-z0-9_]{1,15}$"}
TIME = STRING | {"pattern": "^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$"}


def row(needed: dict, maybe: dict) -> dict:
    return {"type": "object", "properties": needed | maybe, "required": list(needed), "additionalProperties": False}


def rows(needed: dict, maybe: dict) -> dict:
    return {"type": "array", "items": row(needed, maybe)}


POST_COUNTS, USER_COUNTS = ("repost_count", "reply_count", "like_count", "quote_count", "bookmark_count", "impression_count"), ("followers_count", "following_count", "post_count")
MEDIA = rows({"type": STRING | {"enum": ["photo", "video", "animated_gif"]}, "url": FILLED}, {"alt_text": FILLED})
SHAPES = {
    "users": rows(
        {"id": ID, "name": FILLED, "username": USERNAME},
        {"description": STRING, "location": STRING, "url": STRING, "created_at": TIME, "pinned_post_id": ID, **dict.fromkeys(("verified", "protected", "premium", "receives_your_dm"), FLAG), **dict.fromkeys(USER_COUNTS, COUNT)},
    ),
    "posts": rows({"id": ID, "author": USERNAME, "created_at": TIME}, {"text": STRING | {"maxLength": LONG}, "reply_to": ID, "quotes": ID, "reposts": ID, "lang": FILLED, "media": MEDIA, **dict.fromkeys(POST_COUNTS, COUNT)}),
    "deleted_posts": rows({"id": ID, "author": USERNAME}, {"reply_to": ID}),
    "follows": rows({"follower": USERNAME, "followed": USERNAME}, {}),
    "messages": rows({"id": ID, "from": USERNAME, "to": USERNAME, "text": FILLED | {"maxLength": MESSAGE}, "created_at": TIME}, {}),
    **dict.fromkeys(("likes", "bookmarks"), {"type": "array", "items": ID}),
    **dict.fromkeys(("muted", "blocked", "follow_requests"), {"type": "array", "items": USERNAME}),
}
DATA = row({"user": USERNAME, "users": SHAPES["users"], "posts": SHAPES["posts"]}, SHAPES)


def fail(status: int, title: str, detail: str, kind: str = "about:blank") -> ToolError:
    """An error of the API, as FastMCP passes it on."""
    kind = kind if kind == "about:blank" else f"https://api.x.com/2/problems/{kind}"
    return ToolError(f"HTTP error {status}: {title} - {json.dumps({'title': title, 'detail': detail, 'type': kind, 'status': status}, ensure_ascii=False)}")


def bad(detail: str) -> ToolError:
    return fail(400, "Bad Request", detail, "invalid-request")


def forbidden(detail: str) -> ToolError:
    return fail(403, "Forbidden", detail)


def weight(text: str) -> int:
    """How many characters X counts in a post."""
    text = unicodedata.normalize("NFC", text)
    text, links = re.subn(LINK, "", text)
    text, emoji = EMOJI.subn("", text)
    return links * 23 + emoji * 2 + sum(1 if (code := ord(char)) <= 4351 or 8192 <= code <= 8205 or 8208 <= code <= 8223 or 8242 <= code <= 8247 else 2 for char in text)


def cut(text: str, most: int) -> str:
    return text if len(text) <= most else text[:most - 1] + "…"


def blank(text: str) -> bool:
    """Whether the text shows nothing: spaces, characters without a shape, fillers."""
    return all(char.isspace() or char in "\u115f\u1160\u2800\u3164\uffa0" or unicodedata.category(char) in ("Cc", "Cf") for char in text)


def moment(name: str, text: str) -> datetime:
    """A time the agent gave."""
    if not re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(\.\d{1,6})?(Z|[+-]\d\d:\d\d)", text, re.ASCII):
        raise bad(f"{name} must be a time such as 2026-01-31T00:00:00Z, not {text!r}")
    try:
        return datetime.fromisoformat(text).astimezone(UTC)
    except (ValueError, OverflowError):
        raise bad(f"{name}: there is no time {text!r}") from None


def marks(text: str) -> dict[str, list[dict]]:
    """The hashtags, cashtags, mentions and links in a text, and where they are."""
    links = [found.span() for found in re.finditer(LINK, text)]
    entities = {"urls": [{"start": start, "end": end, "url": text[start:end]} for start, end in links]}
    for name, pattern, key in (("hashtags", TAG, "tag"), ("cashtags", CASHTAG, "tag"), ("mentions", MENTION, "username")):
        entities[name] = [{"start": found.start(), "end": found.end(), key: found[1]} for found in re.finditer(pattern, text) if not any(start <= found.start() < end for start, end in links)]
    return {name: found for name, found in entities.items() if found}


class X(App):
    def check_state(self) -> None:
        if wrong := problem(DATA, self.state, "the data", {}):
            raise ValueError(wrong)
        self.now = datetime.combine(self.today, datetime.min.time(), UTC)
        self.users = {user["username"]: user for user in self.state["users"]}
        self.by_id = {user["id"]: user for user in self.state["users"]}
        if len({name.casefold() for name in self.users}) != len(self.state["users"]) or len(self.by_id) != len(self.state["users"]):
            raise ValueError("users: two have the same id or username")
        self.posts = {post["id"]: post for post in sorted(self.state["posts"], key=lambda post: int(post["id"]))}
        self.gone = {post["id"]: post for post in self.state.get("deleted_posts", [])}
        if len(self.posts) != len(self.state["posts"]) or len(self.gone) != len(self.state.get("deleted_posts", [])) or set(self.posts) & set(self.gone):
            raise ValueError("posts, deleted_posts: two have the same id")
        for name in ("posts", "messages"):
            ordered = sorted(self.state.get(name, []), key=lambda item: int(item["id"]))
            times = [self.time(name, item["created_at"]) for item in ordered]
            if times != sorted(times):
                raise ValueError(f"{name}: a later one must have a larger id")
        for name, field in (("users", "username"), ("posts", "author"), ("deleted_posts", "author"), ("follows", "follower"), ("follows", "followed"), ("messages", "from"), ("messages", "to")):
            if unknown := {item[field] for item in self.state.get(name, [])} - set(self.users):
                raise ValueError(f"{name}: {field}: not in users, written as there: {sorted(unknown)}")
        if self.state["user"] not in self.users:
            raise ValueError(f"user: {self.state['user']} is not in users")
        self.me = self.users[self.state["user"]]
        self.check_posts()
        self.check_own()
        self.derive()

    def normalize_arguments(self, tool: dict, arguments: dict) -> dict:
        """Without the optional arguments an agent filled in with nothing."""
        return {key: value for key, value in arguments.items() if value not in ("", {}, []) or key in tool["inputSchema"].get("required", [])}

    def time(self, name: str, text: str) -> datetime:
        if (time := datetime.fromisoformat(text)) > self.now:
            raise ValueError(f"{name}: {text} is after the start of the run's date")
        return time

    def check_posts(self) -> None:
        known, reposted = self.posts | self.gone, set()
        for post in [*self.posts.values(), *self.gone.values()]:
            number, links = post["id"], [post[field] for field in ("reply_to", "quotes", "reposts") if field in post]
            if any(link not in known or int(link) >= int(number) for link in links):
                raise ValueError(f"posts: what {number} replies to, quotes or reposts must be there, with a smaller id")
            if number in self.gone:
                continue
            if "reposts" in post:
                original = self.posts.get(post["reposts"])
                if set(post) != {"id", "author", "created_at", "reposts"} or original is None or "reposts" in original or self.users[original["author"]].get("protected") or (post["author"], original["id"]) in reposted:
                    raise ValueError(f"posts: {number} must have only id, author, created_at and reposts, an original of an account that is not protected, reposted once by each")
                reposted.add((post["author"], original["id"]))
            elif "text" not in post or blank(post["text"]) and not post.get("media"):
                raise ValueError(f"posts: {number} needs a text, or media, or reposts")
            elif any("reposts" in self.posts.get(link, {}) for link in links):
                raise ValueError(f"posts: {number} replies to or quotes a repost: name the original")
        for user in self.users.values():
            if "created_at" in user:
                made = self.time("users", user["created_at"])
                if early := [post["id"] for post in self.posts.values() if post["author"] == user["username"] and datetime.fromisoformat(post["created_at"]) < made]:
                    raise ValueError(f"posts: older than the account of {user['username']}, their author: {early}")
            if "pinned_post_id" in user and ((pinned := self.posts.get(user["pinned_post_id"], {})).get("author") != user["username"] or "reposts" in pinned):
                raise ValueError(f"users: {user['username']}'s pinned_post_id is not a post of their own")

    def check_own(self) -> None:
        me = self.me["username"]
        self.follows = {(follow["follower"], follow["followed"]) for follow in self.state.get("follows", [])}
        if len(self.follows) != len(self.state.get("follows", [])) or any(one == other for one, other in self.follows):
            raise ValueError("follows: one is there twice, or follows itself")
        for name in ("likes", "bookmarks", "muted", "blocked", "follow_requests"):
            items, known = self.state.get(name, []), self.posts if name in ("likes", "bookmarks") else self.users
            if len(set(items)) != len(items) or not set(items) <= set(known) or me in items:
                raise ValueError(f"{name}: one is there twice, or is not in the data, or is the account itself")
            if known is self.posts and any("reposts" in self.posts[item] for item in items):
                raise ValueError(f"{name}: one is a repost: name the original")
        for name in self.state.get("blocked", []):
            if {(me, name), (name, me)} & self.follows or name in self.state.get("follow_requests", []):
                raise ValueError(f"blocked: {name} is blocked, so neither follows the other")
        for name in self.state.get("follow_requests", []):
            if (me, name) in self.follows or not self.users[name].get("protected"):
                raise ValueError(f"follow_requests: {name} is followed already, or is not protected")
        messages = self.state.get("messages", [])
        if len({message["id"] for message in messages}) != len(messages) or any((message["from"] == me) == (message["to"] == me) for message in messages):
            raise ValueError(f"messages: two have the same id, or one is not between {me} and another user")

    def derive(self) -> None:
        """What the data holds of each count, and what each post says of itself."""
        self.held = {field: Counter() for field in (*POST_COUNTS, *USER_COUNTS)}
        for post in self.posts.values():
            self.held["post_count"][post["author"]] += 1
            for field, count in (("reply_to", "reply_count"), ("quotes", "quote_count"), ("reposts", "repost_count")):
                self.held[count][post.get(field)] += 1
        for name, count in (("likes", "like_count"), ("bookmarks", "bookmark_count")):
            self.held[count].update(self.state.get(name, []))
        for follower, followed in self.follows:
            self.held["following_count"][follower] += 1
            self.held["followers_count"][followed] += 1
        for name, key, fields in (("users", "username", USER_COUNTS), ("posts", "id", POST_COUNTS)):
            for item in self.state[name]:
                if low := [field for field in fields if item.get(field, 10**12) < self.held[field][item[key]]]:
                    raise ValueError(f"{name}: {item[key]}: {', '.join(low)}: the data itself holds more")

    # What is derived from the state.

    def bump(self, item: dict | None, field: str, by: int) -> None:
        if item is not None and field in item:
            item[field] += by

    def find_user(self, user_id: str) -> dict:
        if (found := self.by_id.get(user_id)) is None:
            raise fail(404, "Not Found", f"Could not find user with id: [{user_id}]. getUsersByUsername and searchUsers give the id of a user", "resource-not-found")
        return found

    def mine(self, user_id: str) -> str:
        """The account's username, when this is its id."""
        if user_id != self.me["id"]:
            raise forbidden(f"The id must be the authenticated user's own, {self.me['id']}, not {user_id}")
        return self.me["username"]

    def other(self, user_id: str, what: str) -> dict:
        if (found := self.find_user(user_id)) is self.me:
            raise bad(f"You cannot {what} yourself")
        return found

    def listed(self, name: str, item: str, wanted: bool) -> bool:
        """Puts the item on one of the account's lists or takes it off. Whether that changed the list."""
        items = self.state.setdefault(name, []) if wanted else self.state.get(name, [])
        if (item in items) == wanted:
            return False
        (items.append if wanted else items.remove)(item)
        return True

    def hidden(self, user: dict) -> str:
        """Why the account cannot see the user's posts, or nothing."""
        me, name = self.me["username"], user["username"]
        if name in self.state.get("blocked", []):
            return f"you blocked @{name}"
        return f"@{name} is protected and you do not follow it" if name != me and user.get("protected") and (me, name) not in self.follows else ""

    def open_to_me(self, user: dict) -> None:
        if why := self.hidden(user):
            raise fail(403, "Forbidden", f"You are not authorized to see this: {why}", "not-authorized-for-resource")

    def sees(self, post: dict) -> bool:
        """Whether the account can see the post, and what it reposts; its own always."""
        return post["author"] == self.me["username"] or not self.hidden(self.users[post["author"]]) and ("reposts" not in post or self.sees(self.posts[post["reposts"]]))

    def post(self, post_id: str) -> dict:
        if (found := self.posts.get(post_id)) is None:
            raise fail(404, "Not Found", f"Could not find post with id: [{post_id}]. searchPostsAll and the lists of posts give the ids of posts", "resource-not-found")
        if not self.sees(found):
            for post in (found, self.posts.get(found.get("reposts"), found)):
                self.open_to_me(self.users[post["author"]])
        return found

    def original(self, post_id: str) -> dict:
        """The post, or what it reposts."""
        found = self.post(post_id)
        return self.post(found["reposts"]) if "reposts" in found else found

    def undone(self, post_id: str, name: str) -> dict:
        """The post whose like, bookmark or repost the account takes back, which it may do without seeing the post any more."""
        found = self.posts.get(post_id, {})
        found = self.posts.get(found.get("reposts"), found)
        return found if found and (found["id"] in self.state.get(name, []) or name == "reposts" and self.own_repost(found)) else self.original(post_id)

    def text(self, post: dict) -> str:
        if "reposts" in post:
            original = self.posts[post["reposts"]]
            return cut(f"RT @{original['author']}: {original['text']}", REPOST)
        return cut(post["text"], SHORT) if weight(post["text"]) > SHORT else post["text"]

    def full(self, post: dict) -> str:
        """The text a search reads."""
        return self.text(post) if "reposts" in post else post["text"]

    def root(self, post: dict) -> str:
        while "reply_to" in post:
            post = self.posts.get(post["reply_to"]) or self.gone[post["reply_to"]]
        return post["id"]

    def answers(self, post: dict) -> str | None:
        """The username of whom the post replies to."""
        return (self.posts | self.gone)[post["reply_to"]]["author"] if "reply_to" in post else None

    def mentioned(self, post: dict) -> set[str]:
        return {found["username"].casefold() for found in marks(self.full(post)).get("mentions", [])}

    # What the tools show.

    def show_user(self, user: dict, fields: list) -> dict:
        me, name = self.me["username"], user["username"]
        ties = {
            "following": (me, name) in self.follows, "follow_request_sent": name in self.state.get("follow_requests", []), "followed_by": (name, me) in self.follows,
            "blocking": name in self.state.get("blocked", []), "muting": name in self.state.get("muted", []),
        }
        every = {field: user[field] for field in ("description", "location", "url") if user.get(field)} | {
            "verified": user.get("verified", False), "protected": user.get("protected", False), "receives_your_dm": self.takes_messages(user),
            "connection_status": [tie for tie, there in ties.items() if there], "public_metrics": {field: user.get(field, self.held[field][name]) for field in USER_COUNTS},
        }
        if "created_at" in user:
            every["created_at"] = user["created_at"].replace("Z", ".000Z")
        return {"id": user["id"], "name": user["name"], "username": name} | {field: every[field] for field in fields if field in every}

    def takes_messages(self, user: dict) -> bool:
        return user is not self.me and user.get("receives_your_dm", True) and user["username"] not in self.state.get("blocked", [])

    def media(self, post: dict) -> list[dict]:
        codes = {"photo": 3, "video": 7, "animated_gif": 16}
        return [{"media_key": f"{codes[item['type']]}_{post['id']}{at}", **item} for at, item in enumerate(post.get("media", []), 1)]

    def show_post(self, post: dict, fields: list, expansions: list) -> dict:
        text = self.text(post)
        every = {
            "created_at": post["created_at"].replace("Z", ".000Z"), "conversation_id": self.root(post), "public_metrics": {field: post.get(field, self.held[field][post["id"]]) for field in POST_COUNTS if field in post or field != "impression_count"},
            "entities": marks(text), "lang": post.get("lang"), "note_post": {"text": post["text"]} if post.get("text", text) != text else None, "attachments": {"media_keys": [item["media_key"] for item in self.media(post)]} if post.get("media") else None,
        }
        kinds = {"reposts": "retweeted", "quotes": "quoted", "reply_to": "replied_to"}
        added = {
            "author_id": self.users[post["author"]]["id"], "in_reply_to_user_id": self.users[self.answers(post)]["id"] if "reply_to" in post else None,
            "referenced_posts": [{"type": kind, "id": post[field]} for field, kind in kinds.items() if field in post], "attachments.media_keys": every["attachments"],
        }
        shown = {field: every.get(field) for field in fields} | {name.split(".")[0]: added.get(name) for name in expansions}
        return {"id": post["id"], "text": text, "edit_history_post_ids": [post["id"]]} | {field: value for field, value in shown.items() if value}

    def include(self, posts: list[dict], options: dict) -> dict:
        """The objects that expansions add beside these posts."""
        expansions, fields = options.get("expansions", []), options.get("post.fields", [])
        near, missing = {}, []
        if "referenced_posts" in expansions:
            for number in dict.fromkeys(post[field] for post in posts for field in ("reposts", "quotes", "reply_to") if field in post):
                if number in self.posts and self.sees(self.posts[number]):
                    near[number] = self.posts[number]
                else:
                    missing.append({"resource_id": number, "resource_type": "post", "title": "Not Found Error", "detail": f"Could not find post with referenced_posts: [{number}]: it was deleted, or you may not see it.", "type": "https://api.x.com/2/problems/resource-not-found"})
        names = {}
        for post in posts:
            names |= dict.fromkeys([post["author"]] * ("author_id" in expansions) + [self.answers(post)] * ("in_reply_to_user_id" in expansions and "reply_to" in post))
            if "entities.mentions.username" in expansions:
                names |= {name: None for name in self.users if name.casefold() in self.mentioned(post)}
        if "author_id" in expansions:
            names |= {post["author"]: None for post in near.values()}
        shown = posts + list(near.values())
        wanted = ["media_key", "type", *options.get("media.fields", [])]
        includes = {
            "users": [self.show_user(self.users[name], options.get("user.fields", [])) for name in names], "posts": [self.show_post(post, fields, [name for name in expansions if name == "author_id"]) for post in near.values()],
            "media": [{field: item[field] for field in item if field in wanted} for post in shown for item in self.media(post)] if "attachments.media_keys" in expansions else [],
        }
        return {**({"includes": kept} if (kept := {name: items for name, items in includes.items() if items}) else {}), **({"errors": missing} if missing else {})}

    def page(self, items: list, key: str, asked: int, token: str | None) -> tuple[list, dict]:
        """A page of a list from new to old, and what says how to get the next. A token holds how many are left, so that what is
        added before them, or removed there, moves nothing."""
        left, code = len(items), f"{zlib.crc32(key.encode()):08x}"
        if token is not None:
            if not re.fullmatch(f"{code}[0-9a-f]{{8}}", token):
                raise bad(f"{token!r} is not a next_token of this list. Take it from the meta of the answer before, with the same other arguments")
            left = min(left, int(token[8:], 16))
        shown = items[len(items) - left:][:asked]
        more = left - len(shown)
        return shown, {"result_count": len(shown), **({"next_token": f"{code}{more:08x}"} if more else {})}

    def answer_posts(self, posts: list[dict], options: dict, key: str, asked: int = 10) -> dict:
        narrowed = [(name, options[name]) for name in ("start_time", "end_time", "since_id", "until_id", "exclude", "sort_order") if name in options]
        shown, meta = self.page(posts, f"{key} {narrowed}", options.get("max_results", asked), options.get("pagination_token", options.get("next_token")))
        ends = {"newest_id": max(ids, key=int), "oldest_id": min(ids, key=int)} if (ids := [post["id"] for post in shown]) else {}
        data = {"data": [self.show_post(post, options.get("post.fields", []), options.get("expansions", [])) for post in shown]} if shown else {}
        return data | self.include(shown, options) | {"meta": ends | meta}

    def within(self, posts: list[dict], options: dict, start: datetime | None = None) -> list[dict]:
        """The posts the account can see, from new to old, by the times, ids and kinds asked for."""
        times = {name: moment(name, options[name]) for name in ("start_time", "end_time") if name in options}
        if len(times) == 2 and times["start_time"] >= times["end_time"]:
            raise bad("start_time must be before end_time")
        if "since_id" in options and "until_id" in options and int(options["since_id"]) >= int(options["until_id"]):
            raise bad("since_id must be less than until_id")
        first, last, left_out = times.get("start_time", start), times.get("end_time"), options.get("exclude", [])
        since, until = int(options.get("since_id", 0)), int(options.get("until_id", 10**19))
        return [
            post for post in sorted(posts, key=lambda post: int(post["id"]), reverse=True)
            if self.sees(post) and since < int(post["id"]) < until and (first is None or datetime.fromisoformat(post["created_at"]) >= first) and (last is None or datetime.fromisoformat(post["created_at"]) < last)
            and not ("replies" in left_out and "reply_to" in post or "retweets" in left_out and "reposts" in post)
        ]

    # Users.

    def one_user(self, user: dict, options: dict) -> dict:
        pinned = [self.posts[user["pinned_post_id"]]] if "pinned_post_id" in user and "pinned_post_id" in options.get("expansions", []) else []
        extra = {"pinned_post_id": pinned[0]["id"]} if pinned else {}
        shown = {"data": self.show_user(user, options.get("user.fields", [])) | extra}
        return shown | ({"includes": {"posts": [self.show_post(pinned[0], options.get("post.fields", []), [])]}} if pinned and self.sees(pinned[0]) else {})

    def getUsersMe(self, **options) -> dict:
        return self.one_user(self.me, options)

    def getUsersByUsername(self, username: str, **options) -> dict:
        if (found := next((user for name, user in self.users.items() if name.casefold() == username.casefold()), None)) is None:
            raise fail(404, "Not Found", f"Could not find user with username: [{username}]. searchUsers finds users by name", "resource-not-found")
        return self.one_user(found, options)

    def many_users(self, users: list[dict], key: str, options: dict) -> dict:
        shown, meta = self.page(users, key, options.get("max_results", 100), options.get("pagination_token", options.get("next_token")))
        answers = [self.one_user(user, options) for user in shown]
        posts = [post for answer in answers for post in answer.get("includes", {}).get("posts", [])]
        return ({"data": [answer["data"] for answer in answers]} if shown else {}) | ({"includes": {"posts": posts}} if posts else {}) | {"meta": meta}

    def searchUsers(self, query: str, **options) -> dict:
        asked = terms(query.replace("@", " "))
        if not asked:
            raise bad("query has no word or number to search for")
        ranked = []
        for user in self.state["users"]:
            handle = user["username"].replace("_", "").casefold()
            named, said = f"{user['name']} {user['username']}", f"{user['name']}\n{user['username']}\n{user.get('description', '')}"
            whole = "".join(words(" ".join(asked))) in (handle, "".join(words(user["name"])))
            found = [has(term, said) or len(part := "".join(words(term))) > 2 and part in handle for term in asked]
            points = max(sum(found), hits(" ".join(asked), said))
            ranked += [((whole, points, hits(" ".join(asked), named), user.get("followers_count", self.held["followers_count"][user["username"]])), user)] if points else []
        return self.many_users([user for _, user in sorted(ranked, key=lambda pair: pair[0], reverse=True)], f"users {query}", options)

    def related(self, user_id: str, wanted: int, options: dict) -> dict:
        user = self.find_user(user_id)
        self.open_to_me(user)
        found = [self.users[follow[("follower", "followed")[wanted]]] for follow in reversed(self.state.get("follows", [])) if follow[("followed", "follower")[wanted]] == user["username"]]
        return self.many_users(found, f"follows {wanted} {user_id}", options)

    def getUsersFollowers(self, id: str, **options) -> dict:
        return self.related(id, 0, options)

    def getUsersFollowing(self, id: str, **options) -> dict:
        return self.related(id, 1, options)

    def part(self, follower: str, followed: str) -> None:
        """Ends a follow, if there is one."""
        if (follower, followed) in self.follows:
            self.state["follows"].remove({"follower": follower, "followed": followed})
            self.bump(self.users[follower], "following_count", -1)
            self.bump(self.users[followed], "followers_count", -1)

    def followUser(self, id: str, target_user_id: str) -> dict:
        me, target = self.mine(id), self.other(target_user_id, "follow")
        name = target["username"]
        if name in self.state.get("blocked", []):
            raise forbidden(f"You have blocked @{name}. Unblock it first to follow it")
        following = (me, name) in self.follows
        if not following and target.get("protected"):
            self.listed("follow_requests", name, True)
        elif not following:
            following = True
            self.state.setdefault("follows", []).append({"follower": me, "followed": name})
            self.bump(self.me, "following_count", 1)
            self.bump(target, "followers_count", 1)
        return {"data": {"following": following, "pending_follow": not following}}

    def unfollowUser(self, source_user_id: str, target_user_id: str) -> dict:
        me, target = self.mine(source_user_id), self.other(target_user_id, "unfollow")
        self.part(me, target["username"])
        self.listed("follow_requests", target["username"], False)
        return {"data": {"following": False}}

    def muteUser(self, id: str, target_user_id: str) -> dict:
        self.mine(id)
        self.listed("muted", self.other(target_user_id, "mute")["username"], True)
        return {"data": {"muting": True}}

    def unmuteUser(self, source_user_id: str, target_user_id: str) -> dict:
        self.mine(source_user_id)
        self.listed("muted", self.other(target_user_id, "unmute")["username"], False)
        return {"data": {"muting": False}}

    def getUsersMuting(self, id: str, **options) -> dict:
        self.mine(id)
        return self.many_users([self.users[name] for name in reversed(self.state.get("muted", []))], "muted", options)

    def usersIdBlock(self, id: str, target_user_id: str) -> dict:
        me, name = self.mine(id), self.other(target_user_id, "block")["username"]
        self.listed("blocked", name, True)
        self.listed("follow_requests", name, False)
        self.part(me, name)
        self.part(name, me)
        return {"data": {"blocking": True}}

    def usersIdUnblock(self, source_user_id: str, target_user_id: str) -> dict:
        self.mine(source_user_id)
        self.listed("blocked", self.other(target_user_id, "unblock")["username"], False)
        return {"data": {"blocking": False}}

    def getUsersBlocking(self, id: str, **options) -> dict:
        self.mine(id)
        return self.many_users([self.users[name] for name in reversed(self.state.get("blocked", []))], "blocked", options)

    # Posts.

    def getPostsById(self, id: str, **options) -> dict:
        post = self.post(id)
        return {"data": self.show_post(post, options.get("post.fields", []), options.get("expansions", []))} | self.include([post], options)

    def getUsersPosts(self, id: str, **options) -> dict:
        user = self.find_user(id)
        self.open_to_me(user)
        return self.answer_posts(self.within([post for post in self.posts.values() if post["author"] == user["username"]], options), options, f"posts {id}")

    def getUsersTimeline(self, id: str, **options) -> dict:
        me, unwanted = self.mine(id), {*self.state.get("muted", []), *self.state.get("blocked", [])}
        feed = [
            post for post in self.posts.values()
            if (post["author"] == me or (me, post["author"]) in self.follows) and not {post["author"], self.posts[post["reposts"]]["author"] if "reposts" in post else ""} & unwanted
        ]
        return self.answer_posts(self.within(feed, options), options, "timeline")

    def getUsersMentions(self, id: str, **options) -> dict:
        name = self.find_user(id)["username"]
        found = [
            post for post in self.posts.values()
            if post["author"] != name and "reposts" not in post and (name.casefold() in self.mentioned(post) or self.answers(post) == name or "quotes" in post and (self.posts | self.gone)[post["quotes"]]["author"] == name)
        ]
        return self.answer_posts(self.within(found, options), options, f"mentions {id}")

    def new_id(self) -> str:
        return str(max((int(item["id"]) for name in ("posts", "deleted_posts", "messages") for item in self.state.get(name, [])), default=0) + self.new_number())

    def add(self, **fields) -> str:
        """A new post of the account; its id."""
        new = self.new_id()
        self.state["posts"].append({"id": new, "author": self.me["username"], **fields, "created_at": self.stamp()})
        self.bump(self.me, "post_count", 1)
        return new

    def stamp(self) -> str:
        return self.now.strftime("%Y-%m-%dT%H:%M:%SZ")

    def createPosts(self, text: str, reply: dict | None = None, quote_tweet_id: str | None = None) -> dict:
        if blank(text):
            raise bad("text must not be empty")
        most = LONG if self.me.get("premium") else SHORT
        if (long := weight(text)) > most or len(text) > LONG:
            raise forbidden(f"The text is too long: X counts {long:,} characters, and this account may post {most:,}")
        above = {} if reply is None else {"reply_to": self.original(reply["in_reply_to_tweet_id"])["id"]}
        about = {} if quote_tweet_id is None else {"quotes": self.original(quote_tweet_id)["id"]}
        if quote_tweet_id is not None and self.users[self.posts[about["quotes"]]["author"]].get("protected"):
            raise forbidden(f"@{self.posts[about['quotes']]['author']} is protected, and protected posts cannot be quoted")
        same = {"text": text, **above, **about}
        for post in self.posts.values():
            if post["author"] == self.me["username"] and {field: post[field] for field in ("text", "reply_to", "quotes") if field in post} == same and datetime.fromisoformat(post["created_at"]) >= self.now - timedelta(1):
                raise forbidden(f"You are not allowed to create a post with duplicate content: post {post['id']} says the same")
        for field, count in (("reply_to", "reply_count"), ("quotes", "quote_count")):
            self.bump(self.posts.get(same.get(field)), count, 1)
        new = self.add(**same)
        return {"data": {"id": new, "text": text, "edit_history_post_ids": [new]}}

    def deletePosts(self, id: str) -> dict:
        post = self.post(id)
        if post["author"] != self.me["username"]:
            raise forbidden(f"You can only delete your own posts, and post {id} is by @{post['author']}")
        self.drop(post)
        return {"data": {"deleted": True}}

    def drop(self, post: dict) -> None:
        """Takes a post away, with its reposts, likes and bookmarks. What replies to it or quotes it stays."""
        for repost in [other for other in self.state["posts"] if other.get("reposts") == post["id"]]:
            self.drop(repost)
        self.state["posts"].remove(post)
        for field, count in (("reply_to", "reply_count"), ("quotes", "quote_count"), ("reposts", "repost_count")):
            self.bump(self.posts.get(post.get(field)), count, -1)
        author = self.users[post["author"]]
        self.bump(author, "post_count", -1)
        if author.get("pinned_post_id") == post["id"]:
            del author["pinned_post_id"]
        for name in ("likes", "bookmarks"):
            self.listed(name, post["id"], False)
        if "reposts" not in post:
            self.state.setdefault("deleted_posts", []).append({field: post[field] for field in ("id", "author", "reply_to") if field in post})

    def mark(self, name: str, count: str, post: dict, wanted: bool) -> None:
        if self.listed(name, post["id"], wanted):
            self.bump(post, count, 1 if wanted else -1)

    def likePost(self, id: str, tweet_id: str) -> dict:
        self.mine(id)
        self.mark("likes", "like_count", self.original(tweet_id), True)
        return {"data": {"liked": True}}

    def unlikePost(self, id: str, tweet_id: str) -> dict:
        self.mine(id)
        self.mark("likes", "like_count", self.undone(tweet_id, "likes"), False)
        return {"data": {"liked": False}}

    def kept(self, name: str, options: dict) -> dict:
        found = [self.posts[number] for number in reversed(self.state.get(name, []))]
        return self.answer_posts([post for post in found if self.sees(post)], options, name)

    def getUsersLikedPosts(self, id: str, **options) -> dict:
        self.mine(id)
        return self.kept("likes", options)

    def getUsersBookmarks(self, id: str, **options) -> dict:
        self.mine(id)
        return self.kept("bookmarks", options)

    def createUsersBookmark(self, id: str, tweet_id: str | None = None, tweet_ids: list[str] | None = None) -> dict:
        self.mine(id)
        if (tweet_id is None) == (tweet_ids is None):
            raise bad("Give either tweet_id or tweet_ids")
        for post in [self.original(number) for number in tweet_ids or [tweet_id]]:
            self.mark("bookmarks", "bookmark_count", post, True)
        return {"data": {"bookmarked": True}}

    def deleteUsersBookmark(self, id: str, tweet_id: str) -> dict:
        self.mine(id)
        self.mark("bookmarks", "bookmark_count", self.undone(tweet_id, "bookmarks"), False)
        return {"data": {"bookmarked": False}}

    def own_repost(self, post: dict) -> dict | None:
        return next((other for other in self.posts.values() if other["author"] == self.me["username"] and other.get("reposts") == post["id"]), None)

    def repostPost(self, id: str, tweet_id: str) -> dict:
        self.mine(id)
        post = self.original(tweet_id)
        if self.users[post["author"]].get("protected"):
            raise forbidden(f"@{post['author']} is protected, and protected posts cannot be reposted")
        if self.own_repost(post) is None:
            self.bump(post, "repost_count", 1)
            self.add(reposts=post["id"])
        return {"data": {"rest_id": post["id"], "retweeted": True}}

    def unrepostPost(self, id: str, source_tweet_id: str) -> dict:
        self.mine(id)
        if (repost := self.own_repost(self.undone(source_tweet_id, "reposts"))) is not None:
            self.drop(repost)
        return {"data": {"retweeted": False}}

    # Search. A query is read into nested lists: ("and", parts), ("or", parts) and ("is", what a post is asked, its operator, not).

    def searchPostsAll(self, query: str, **options) -> dict:
        tokens = re.findall(r'\(|\)|-?(?:[A-Za-z_]+:)?"[^"]*"|(?:(?!")[^\s()])+|"', re.sub("[“”]", '"', query))
        wanted, rest, alone = self.read(tokens, 0)
        if rest:
            raise bad("The query closes a parenthesis it did not open")
        if not alone:
            raise bad("The query needs at least one word, #hashtag, @user or operator such as from: that is not left out with -. is:, has: and lang: only narrow such a query")
        if "start_time" in options and "since_id" in options or "end_time" in options and "until_id" in options:
            raise bad("At most one of start_time and since_id, and one of end_time and until_id, may be given")
        start = None if {"start_time", "since_id"} & set(options) else self.now - timedelta(30)
        before = max((post["created_at"] for post in self.posts.values() if int(post["id"]) < int(options["until_id"])), default="") if "until_id" in options else ""
        if start and ("end_time" in options and moment("end_time", options["end_time"]) <= start or before and datetime.fromisoformat(before) < start):
            raise bad(f"Without start_time the search begins 30 days ago, at {start:%Y-%m-%dT%H:%M:%SZ}, after the end you gave. Send an earlier start_time too")
        found = [post for post in self.within(list(self.posts.values()), options, start) if self.fits(post, wanted)]
        if options.get("sort_order") == "relevancy":
            found.sort(key=lambda post: sum(post.get(field, self.held[field][post["id"]]) for field in POST_COUNTS[:4]), reverse=True)
        return self.answer_posts(found, options, f"search {query}")

    def read(self, tokens: list[str], depth: int) -> tuple[tuple, list[str], bool]:
        """A group, what comes after it, and whether something in it can stand alone."""
        if depth > DEEPEST:
            raise bad(f"The query nests more than {DEEPEST} parentheses")
        parts, alone, joined = [], False, False
        while tokens and tokens[0] != ")":
            token, *tokens = tokens
            if token == "OR":
                if not parts or joined:
                    raise bad("OR must stand between two alternatives")
                joined = True
                continue
            if token == "NOT":
                raise bad("NOT is no operator: put a dash right before the word to leave out, as in -word. To search for the word itself, write it in lowercase or in quotes")
            if token == "(":
                part, tokens, stands = self.read(tokens, depth + 1)
                if not tokens:
                    raise bad("The query opens a parenthesis it does not close")
                tokens = tokens[1:]
            elif token == "-" and tokens and tokens[0] == "(":
                raise bad("- cannot leave out a group in parentheses. Put it before each word instead: -one -other")
            elif token == "AND" or (part := self.operator(token)) is None:
                continue
            else:
                stands = part[1] not in BESIDE and not part[3]
            if joined:
                parts[-1] = ("or", [*(parts[-1][1] if parts[-1][0] == "or" else [parts[-1]]), part])
            else:
                parts.append(part)
            alone, joined = alone or stands, False
        if joined:
            raise bad("OR must stand between two alternatives")
        if depth and not parts:
            raise bad("The query has empty parentheses")
        return ("and", parts), tokens, alone

    def operator(self, token: str) -> tuple | None:
        """One word or operator, as ("is", its name, what it asks for, whether it is left out); None for a lone dash or the like."""
        out = len(token) > 1 and token[0] == "-"
        text = token[1:] if out else token
        if named := re.match(r"([A-Za-z_]+):(?=[^\s/])", text):
            name, value = named[1].lower(), text[named.end():].strip('"')
            if name not in (*ALONE, *BESIDE) or BESIDE.get(name) and value.lower() not in BESIDE[name]:
                instead = {"since": "the argument start_time", "until": "the argument end_time", "min_faves": "min_likes:", "min_retweets": "min_reposts:", "filter": "has:links, has:media or is:reply"}.get(name)
                raise bad(f"The operator {named[1]}:{value} is not supported here. {f'Use {instead} instead. ' if instead else ''}Supported: {', '.join(f'{one}:' for one in ALONE)}, lang:, {', '.join(f'{one}:{kind}' for one in ('is', 'has') for kind in BESIDE[one])}. To search for the words themselves, put them in quotes")
            if (name.startswith("min_") or name.endswith("_id")) and not re.fullmatch("[0-9]{1,19}", value) or not value:
                raise bad(f"{name}: needs {'a whole number' if name.startswith('min_') else 'an id' if name.endswith('_id') else 'a value'}, not {value!r}")
            if name == "from" and not out:
                person = value.removeprefix("@").casefold()
                author = next((user for user in self.users.values() if person in (user["username"].casefold(), user["id"])), None)
                if author is None:
                    raise bad(f"from:{value} names no user. searchUsers finds users by name")
                if why := self.hidden(author):
                    raise bad(f"from:{value} finds nothing, which does not mean that there are no posts: {why}")
            return ("is", name, value.casefold(), out)
        if text.lower().removesuffix(":") in (*ALONE, *BESIDE) and text.endswith(":"):
            raise bad(f"{text} needs its value right after it, without a space or a parenthesis: ({text}one OR {text}other)")
        if re.fullmatch(r"[#＃$@]\w[\w.]*", text):
            return ("is", {"$": "$", "@": "@"}.get(text[0], "#"), text[1:].casefold(), out)
        if not terms(text) and not any(unicodedata.category(char) == "So" for char in text):
            return None
        return ("is", "word", text, out)

    def fits(self, post: dict, wanted: tuple) -> bool:
        kind, *rest = wanted
        if kind != "is":
            return (all if kind == "and" else any)(self.fits(post, part) for part in rest[0])
        name, value, out = rest
        return self.answers_to(post, name, value) != out

    def answers_to(self, post: dict, name: str, value: str) -> bool:
        text = self.full(post)
        if name == "word":
            return all(has(term, text) for term in asked) if (asked := terms(value)) else value.strip('"') in text
        if name in ("#", "$"):
            return value in {found["tag"].casefold() for found in marks(text).get("hashtags" if name == "#" else "cashtags", [])}
        if name in ("from", "to", "@", "retweets_of"):
            person = value.removeprefix("@")
            if name == "@":
                return person in self.mentioned(post)
            who = {"from": post["author"], "to": self.answers(post), "retweets_of": self.posts[post["reposts"]]["author"] if "reposts" in post else None}[name]
            return who is not None and person in (who.casefold(), self.users[who]["id"])
        if name.startswith("min_"):
            field = {"min_likes": "like_count", "min_replies": "reply_count", "min_reposts": "repost_count"}[name]
            return post.get(field, self.held[field][post["id"]]) >= int(value)
        if name == "url":
            return any(has(f'"{value}"', found["url"]) for found in marks(text).get("urls", []))
        if name == "lang":
            return post.get("lang", "").casefold() == value
        if name == "conversation_id":
            return self.root(post) == value
        if name.endswith("_tweet_id"):
            return post.get({"in_reply_to_tweet_id": "reply_to", "retweets_of_tweet_id": "reposts", "quotes_of_tweet_id": "quotes"}[name]) == value
        if name == "is":
            return self.users[post["author"]].get("verified", False) if value == "verified" else {"retweet": "reposts", "reply": "reply_to", "quote": "quotes"}[value] in post
        if value in ("media", "images", "video_link", "videos"):
            kinds = {"images": ("photo",), "video_link": ("video",), "videos": ("video",)}.get(value, ("photo", "video", "animated_gif"))
            return any(item["type"] in kinds for item in post.get("media", []))
        return bool(marks(text).get({"links": "urls"}.get(value, value)))

    # Direct messages.

    def answer_messages(self, others: set[str], key: str, options: dict) -> dict:
        me, expansions = self.me["username"], options.get("expansions", [])
        recent = [message for message in self.state.get("messages", []) if {message["from"], message["to"]} - {me} <= others and datetime.fromisoformat(message["created_at"]) >= self.now - timedelta(30)]
        shown, meta = self.page(sorted(recent, key=lambda message: int(message["id"]), reverse=True), key, options.get("max_results", 100), options.get("pagination_token"))
        data, names = [], {}
        for message in shown:
            ids = [self.users[message[end]]["id"] for end in ("from", "to")]
            every = {"created_at": message["created_at"].replace("Z", ".000Z"), "dm_conversation_id": "-".join(sorted(ids, key=int)), "sender_id": ids[0], "participant_ids": ids}
            data.append({"id": message["id"], "text": message["text"], "event_type": "MessageCreate"} | {field: every[field] for field in [*options.get("dm_event.fields", []), *expansions] if field in every})
            names |= dict.fromkeys(([message["from"]] if "sender_id" in expansions else []) + ([message["from"], message["to"]] if "participant_ids" in expansions else []))
        users = [self.show_user(self.users[name], options.get("user.fields", [])) for name in names]
        return ({"data": data} if data else {}) | ({"includes": {"users": users}} if users else {}) | {"meta": meta}

    def getDirectMessagesEvents(self, **options) -> dict:
        return self.answer_messages(set(self.users), "messages", options)

    def getDirectMessagesEventsByParticipantId(self, participant_id: str, **options) -> dict:
        return self.answer_messages({self.other(participant_id, "have a conversation with")["username"]}, f"messages {participant_id}", options)

    def createDirectMessagesByParticipantId(self, participant_id: str, text: str) -> dict:
        user = self.other(participant_id, "send a message to")
        if blank(text) or len(text) > MESSAGE:
            raise bad(f"text must not be empty, and have at most {MESSAGE:,} characters, not {len(text):,}")
        if not self.takes_messages(user):
            raise fail(403, "Forbidden", f"@{user['username']} " + ("is blocked by you: unblock it to send messages" if user["username"] in self.state.get("blocked", []) else "does not accept your direct messages"), "dm-recipient-not-accepting")
        new = self.new_id()
        self.state.setdefault("messages", []).append({"id": new, "from": self.me["username"], "to": user["username"], "text": text, "created_at": self.stamp()})
        return {"data": {"dm_conversation_id": "-".join(sorted((self.me["id"], user["id"]), key=int)), "dm_event_id": new}}
