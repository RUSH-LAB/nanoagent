"""Instagram, for the owner of a professional account, through the tools of Smithery's Instagram server.

The tools (connector.json) are all 16 that MCP-Persona recorded from that hosted server, whose page is gone:
https://github.com/wwh0411/MCP-Persona/blob/b510f5a5371c4524a58aeeb679c1ace845603e95/data/real_tools/instagram.json. They are also
tools of Composio's Instagram toolkit (docs.composio.dev/toolkits/instagram). The file has no licence, so only the names and the
arguments are its own: every description is ours, as are the server's name and version. Meta has no server of its own for this.
What a tool returns is the JSON of the Instagram API with Instagram Login, which it calls. So, as there: one's own account
alone, no search, no following, liking, saving or feed, and no stories, since none of the tools reads them.

What Instagram does follows Meta's documentation, developers.facebook.com/documentation/instagram-platform/..., read on
2026-12-25:

  * content-publishing: a post is drafted, then published. A picture must be a JPEG at a public address; a carousel has at most
    20 pictures and videos; a draft not published within 24 hours is EXPIRED; a published reel has media_type VIDEO;
  * instagram-graph-api/reference/ig-user/media: a caption has at most 2,200 characters, 30 hashtags and 20 @ tags, and is not
    supported on the parts of a carousel; no reel is part of one; cover_url is for reels only. The list
    of posts has no stories. .../media_publish: 50 posts in 24 hours, a carousel being one (content-publishing also says 100);
  * instagram-graph-api/reference/ig-media/comments: newest first, only top-level ones, at most 50 in an answer.
    .../ig-comment/replies: a reply to a reply goes under the top-level comment; a hidden comment cannot be replied to;
  * reference/instagram-media: comments_count counts replies too;
  * reference/instagram-media/insights: the metrics of posts and of reels, always over the post's lifetime; none for a part of a
    carousel; impressions only for what was published before July 2, 2024. What has no data is left out, not given as 0;
  * api-reference/instagram-user/insights: the metrics of an account, each a time_series or a total_value; both ends of the
    range are included, and without one it is the last 24 hours; follower_count (new followers) goes back 30 days, without
    today, and needs 100 followers. The one period of these metrics is day;
  * instagram-api-with-instagram-login/messaging-api: only a person who wrote to the account can be written to, for 24 hours
    after their message; a text has at most 1,000 bytes; a picture is PNG, JPEG or GIF; answering marks a message as read.
    .../conversations-api: only the 20 newest messages of a conversation can be read, of the others the id and time.

developers.facebook.com/docs/graph-api/changelog/versions: v21.0 is the oldest version that works. Composio's page: a carousel has at
least 2 parts; a comment at most 300 characters, 4 hashtags and 1 link, and not all in capitals.

Where neither says, the choice made here is this:

  * a video is posted as a reel: Meta's page lists no other type for a single video. IMAGE, VIDEO and REELS are the values of
    media_type; what contradicts content_type or the address given is refused. An optional text or list given empty counts as left
    out, since some models fill in every argument;
  * a draft is FINISHED at once, for no time passes, but a carousel's is no longer once a part of it is published in another;
    Meta's limit of 400 drafts in 24 hours is not kept. Whether an address leads to a file is not known, so only an address whose
    ending names another kind of file is refused. The post shows the address it was drafted from. A carousel's parts are
    PUBLISHED with it and cannot be published alone;
  * a comment comes with its replies, oldest first, and a conversation in the list with its participants; Meta gives both when
    asked for those fields, which these tools cannot do. The tools' other fields are those a person would look at;
  * get_user_insights has no metric_type or breakdown: reach and follower_count are given by day, every other metric as the total of
    the days, whose dates its description tells. accounts_engaged is refused, since the days' accounts cannot be added up, and
    so are the metrics that need a breakdown or a timeframe. Days are UTC. A range that starts before the data is refused;
  * without ``metric`` every metric with data is given. ``left_out`` names each one that has no number, and why; Meta leaves it
    out without a word. Insights have no delay: a post's likes and comments are those it shows,
    and total_interactions is their sum with saves and shares;
  * send_image refuses a caption, which Meta's messages do not have. Its 7-day windows (human agent, ads) are not offered;
  * of two conversations with a last message at the same time, the one written to last here comes first. mark_seen needs no recent message. No tool of the connector shows whether a conversation was read;
  * an id that is not there, an empty text, an unknown cursor and a version other than v21.0 to v27.0 are refused, with "me" taken
    for the account's own id. The errors' words are our own.

The data file. Ids of the account, people, posts and comments are texts of digits; those of conversations and messages any
text without spaces. Times are UTC, as 2026-02-10T18:20:00+0000, none after the start of the run's date, which is now. Captions and
the addresses of posts and drafts must be such as the tools take.

  * ``account``: ``id``, ``username``, ``name``, ``account_type`` (Business or Media_Creator), ``followers_count``, ``follows_count``,
    and maybe ``biography``, ``website`` and ``profile_picture_url``. The number of posts is counted.
  * ``media``: the posts, each with ``id``, ``media_type`` (IMAGE, VIDEO, CAROUSEL_ALBUM), ``media_product_type`` (FEED, REELS),
    ``media_url``, ``permalink``, ``timestamp``, ``like_count``, and maybe ``caption``, ``thumbnail_url`` (a video's), ``children`` (a
    carousel's parts: ``id``, ``media_type``, ``media_url``) and ``insights``: numbers by the names in POST_METRICS. Likes, comments and
    total_interactions are worked out.
  * ``comments``: ``id``, ``media_id``, ``from`` (``id``, ``username``), ``text``, ``timestamp``, ``like_count``, and maybe ``parent_id`` (of
    the top-level comment it replies to) and ``hidden``. All of a post's comments must be there, for they are counted.
  * maybe ``insights``, the account's: ``first_day`` (2026-01-12) and ``daily``, for each metric a list of one number a day, from that
    day to yesterday. They must agree with the posts and with each other: a day's views are at least its reach and its likes, its
    total_interactions at least its likes, comments, saves and shares together, its comments at least those in ``comments``; and
    since a post was published the account has at least its numbers. A post's views are at least its likes and its reach.
  * maybe ``conversations``: ``id``, ``user`` (``id``, ``username``), ``seen`` (whether the account has read it) and ``messages``, oldest
    first: ``id``, ``from_id``, ``created_time``, and ``text`` or ``attachments`` (``type``, image, video or share, and ``url``) or both,
    maybe ``reply_to_id``. A person has one conversation.
  * maybe ``containers``, the drafts: ``id``, ``type`` (IMAGE, VIDEO, REELS, CAROUSEL), ``created``, ``status`` (FINISHED, ERROR, PUBLISHED;
    EXPIRED is worked out), ``is_carousel_item``, ``url`` or ``children`` (ids of drafts), and maybe ``caption``, ``cover_url`` and, once
    published, ``media_id``.
"""

import base64
import re
from collections import Counter
from datetime import UTC, date, datetime, timedelta

from apps import App, ToolError, problem

VERSIONS = [f"v{number}.0" for number in range(21, 28)]
CAPTION, HASHTAGS, MENTIONS = 2200, 30, 20
POSTS_A_DAY = 50
DRAFT_LASTS = timedelta(hours=24)
COMMENT, COMMENT_HASHTAGS, COMMENT_LINKS = 300, 4, 1
COMMENTS_AT_ONCE = 50
MESSAGE_BYTES = 1000
READABLE = 20  # the newest messages of a conversation, whose content can be read
FOLLOWER_DAYS = 30
SENT = "aWdfZAG1faXRlbToxOk1lc3NhZA"  # how the ids of the messages sent here begin
IMPRESSIONS_UNTIL = "2024-07-02"
# The endings of a web address that tell what file it is, by kind.
PICTURES, VIDEOS = {"jpg": "JPEG", "jpeg": "JPEG", "png": "PNG", "gif": "GIF"}, {"mp4": "MP4", "mov": "MOV"}
OTHER_FILES = {"webp", "heic", "heif", "avif", "bmp", "tif", "tiff", "svg", "mpo", "jps", "avi", "webm", "mkv", "ogg", "mp3", "wav", "m4a", "pdf", "zip"}

EVERY, FEED, REELS = {"FEED", "REELS"}, {"FEED"}, {"REELS"}
# A post's metrics the data holds: where each exists, its title, and what it counts.
POST_METRICS = {
    "views": (EVERY, "Views", "Times the post was played or displayed"),
    "reach": (EVERY, "Accounts reached", "Accounts that saw the post at least once"),
    "saved": (EVERY, "Saved", "Times the post was saved"),
    "shares": (EVERY, "Shares", "Times the post was shared"),
    "follows": (FEED, "Follows", "Accounts that followed from the post"),
    "profile_visits": (FEED, "Profile visits", "Visits to the profile from the post"),
    "profile_activity": (FEED, "Profile activity", "Actions taken on the profile after the post"),
    "impressions": (FEED, "Impressions", "Times the post was on screen"),
    "ig_reels_avg_watch_time": (REELS, "Average watch time", "Average time spent playing the reel, in milliseconds"),
    "ig_reels_video_view_total_time": (REELS, "Total watch time", "Total time the reel was played, in milliseconds"),
}
COUNTED = {
    "likes": (EVERY, "Likes", "Likes on the post"),
    "comments": (EVERY, "Comments", "Comments on the post, replies included"),
    "total_interactions": (EVERY, "Interactions", "Likes, comments, saves and shares together"),
}
BY_DAY = {
    "reach": ("Accounts reached", "Accounts that saw the content at least once that day"),
    "follower_count": ("New followers", "Accounts that followed that day, without those that stopped"),
}
TOTALS = {
    "views": ("Views", "Times the content was played or displayed"),
    "profile_views": ("Profile views", "Visits to the profile"),
    "website_clicks": ("Website clicks", "Taps on the profile's website link"),
    "profile_links_taps": ("Profile link taps", "Taps on the profile's address, call, email and text buttons"),
    "likes": ("Likes", "Likes on posts, reels and videos"),
    "comments": ("Comments", "Comments on posts, reels and videos"),
    "shares": ("Shares", "Shares of posts, stories, reels and videos"),
    "saves": ("Saves", "Saves of posts, reels and videos"),
    "replies": ("Replies", "Replies to stories"),
    "reposts": ("Reposts", "Reposts of posts, stories, reels and videos"),
    "total_interactions": ("Interactions", "Interactions with posts, stories, reels and videos"),
}

TEXT, FLAG, COUNT = {"type": "string"}, {"type": "boolean"}, {"type": "integer", "minimum": 0, "maximum": 10**15}
FILLED = TEXT | {"pattern": r"\S"}
ID, KEY = TEXT | {"pattern": "^[0-9]{5,20}$"}, TEXT | {"pattern": r"^\S+$"}
TIME = TEXT | {"pattern": r"^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}\+0000$"}
URL = TEXT | {"pattern": r"^https?://[^\s/?#]+\.[^\s/?#]+([/?#]\S*)?$"}
USERNAME = TEXT | {"pattern": r"^[A-Za-z0-9._]{1,30}$"}


def one(*values: str) -> dict:
    return {"type": "string", "enum": list(values)}


def shape(needed: dict, maybe: dict) -> dict:
    return {"type": "object", "properties": needed | maybe, "required": list(needed), "additionalProperties": False}


def rows(needed: dict, maybe: dict, **limits: int) -> dict:
    return {"type": "array", "items": shape(needed, maybe), **limits}


PERSON = shape({"id": ID, "username": USERNAME}, {})
DATA = shape(
    {
        "account": shape(
            {"id": ID, "username": USERNAME, "name": FILLED, "account_type": one("Business", "Media_Creator"), "followers_count": COUNT, "follows_count": COUNT},
            {"biography": TEXT, "website": URL, "profile_picture_url": URL},
        ),
        "media": rows(
            {"id": ID, "media_type": one("IMAGE", "VIDEO", "CAROUSEL_ALBUM"), "media_product_type": one("FEED", "REELS"), "media_url": URL, "permalink": URL, "timestamp": TIME, "like_count": COUNT},
            {"caption": TEXT | {"maxLength": CAPTION}, "thumbnail_url": URL, "insights": shape({}, dict.fromkeys(POST_METRICS, COUNT)),
             "children": rows({"id": ID, "media_type": one("IMAGE", "VIDEO"), "media_url": URL}, {}, minItems=2, maxItems=20)},
        ),
        "comments": rows({"id": ID, "media_id": ID, "from": PERSON, "text": FILLED, "timestamp": TIME, "like_count": COUNT}, {"parent_id": ID, "hidden": FLAG}),
    },
    {
        "insights": shape({"first_day": TEXT | {"pattern": "^[0-9]{4}-[0-9]{2}-[0-9]{2}$"}, "daily": shape({}, dict.fromkeys(BY_DAY | TOTALS, {"type": "array", "items": COUNT}))}, {}),
        "conversations": rows(
            {"id": KEY, "user": PERSON, "seen": FLAG,
             "messages": rows({"id": KEY, "from_id": ID, "created_time": TIME}, {"text": FILLED, "attachments": rows({"type": one("image", "video", "share"), "url": URL}, {}, minItems=1), "reply_to_id": KEY}, minItems=1)}, {},
        ),
        "containers": rows(
            {"id": ID, "type": one("IMAGE", "VIDEO", "REELS", "CAROUSEL"), "created": TIME, "status": one("FINISHED", "ERROR", "PUBLISHED"), "is_carousel_item": FLAG},
            {"url": URL, "children": {"type": "array", "items": ID, "minItems": 2, "maxItems": 20}, "caption": TEXT | {"maxLength": CAPTION}, "cover_url": URL, "media_id": ID},
        ),
    },
)


def unique(ids: list[str], where: str) -> None:
    if twice := sorted(one_id for one_id, count in Counter(ids).items() if count > 1):
        raise ValueError(f"{where}: there twice: {twice}")


def stamp(moment: datetime) -> str:
    return moment.strftime("%Y-%m-%dT%H:%M:%S+0000").rjust(24, "0")


def read(time: str) -> datetime:
    return datetime.strptime(time, "%Y-%m-%dT%H:%M:%S%z")


def asked_day(text: str, name: str) -> date:
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", text):
        raise ToolError(f"{name} must be a day as YYYY-MM-DD, not {text!r}")
    try:
        return date.fromisoformat(text)
    except ValueError as error:
        raise ToolError(f"{name}: there is no day {text}") from error


def empty(text: str) -> bool:
    return problem(FILLED, text, "text", {}) is not None


def address(url: str, name: str, takes: dict[str, str]) -> str:
    """The web address of a file of one of the kinds ``takes`` names by their endings."""
    if problem(URL, url, name, {}):
        raise ToolError(f"{name} must be the public web address of the file, beginning with http:// or https://, not {url!r}")
    path = re.sub(r"[?#].*", "", url).split("/", 3)[3:]
    ending = path[0].rpartition(".")[2].lower() if path and "." in path[0] else ""
    if ending in PICTURES.keys() | VIDEOS.keys() | OTHER_FILES and ending not in takes:
        raise ToolError(f"{name} leads to a .{ending} file; Instagram takes only {' or '.join(dict.fromkeys(takes.values()))} here")
    return url


def caption_fits(caption: str | None) -> None:
    text = caption or ""
    for count, limit, what in (
        (len(text), CAPTION, "characters"),
        (len(re.findall(r"#\w", text)), HASHTAGS, "hashtags"),
        (len(re.findall(r"(?<!\w)@\w", text)), MENTIONS, "@mentions"),
    ):
        if count > limit:
            raise ToolError(f"The caption has {count} {what}; Instagram allows at most {limit}")


def cursor(item: dict) -> str:
    return base64.urlsafe_b64encode(item["id"].encode()).decode()


def metrics_asked(metric: list[str] | None, known: dict) -> list[str]:
    """The metrics asked for, or all."""
    if missing := [name for name in metric or [] if name not in known]:
        raise ToolError(f"Not available here: {', '.join(map(repr, missing))}. The metrics are {', '.join(known)}")
    return list(dict.fromkeys(metric or known))


def with_left_out(data: list[dict], left_out: dict[str, str]) -> dict:
    """The metrics given, and the names of the others by the reason they have no number."""
    reasons = [{"why": why, "metrics": [name for name in left_out if left_out[name] == why]} for why in dict.fromkeys(left_out.values())]
    return {"data": data} | ({"left_out": reasons} if reasons else {})


def as_data(where: str, check, *asked):
    """What a tool refuses to take is wrong in the data too."""
    try:
        check(*asked)
    except ToolError as error:
        raise ValueError(f"{where}: {error}") from error


def photo(url: str, name: str) -> str:
    return address(url, name, {ending: kind for ending, kind in PICTURES.items() if kind == "JPEG"})


def video(url: str, name: str) -> str:
    return address(url, name, VIDEOS)


class Instagram(App):
    def normalize_arguments(self, tool: dict, arguments: dict) -> dict:
        """Without the optional arguments given empty."""
        schema = tool["inputSchema"]
        optional = schema["properties"].keys() - set(schema.get("required", []))
        return {key: value for key, value in arguments.items() if key not in optional or value not in ("", [])}

    def check_state(self) -> None:
        if wrong := problem(DATA, self.state, "the data", {}):
            raise ValueError(wrong)
        state = self.state
        self.now = datetime(self.today.year, self.today.month, self.today.day, tzinfo=UTC)
        self.account, self.media, self.comments = state["account"], {post["id"]: post for post in state["media"]}, {row["id"]: row for row in state["comments"]}
        self.containers = {row["id"]: row for row in state.get("containers", [])}
        self.conversations = {row["id"]: row for row in state.get("conversations", [])}
        self.parts = {part["id"]: part for post in state["media"] for part in post.get("children", [])}
        messages = [message["id"] for row in state.get("conversations", []) for message in row["messages"]]
        unique([row["id"] for rows in (state["media"], state["comments"], state.get("containers", [])) for row in rows] + [part["id"] for post in state["media"] for part in post.get("children", [])], "media, comments, containers")
        unique([*(row["id"] for row in state.get("conversations", [])), *messages], "conversations")
        unique([row["user"]["id"] for row in self.conversations.values()], "conversations: a person has only one")
        unique([post["permalink"] for post in state["media"]], "media: permalink")
        self.check_people()
        for post in state["media"]:
            self.check_post(post)
        for row in state["comments"]:
            self.check_comment(row)
        for row in self.conversations.values():
            self.check_conversation(row)
        for row in self.containers.values():
            self.check_container(row)
        unique([row["media_id"] for row in self.containers.values() if "media_id" in row], "containers: media_id")
        self.check_insights()

    def check_people(self) -> None:
        people = {(person["id"], person["username"].lower()) for person in (self.account, *(row["from"] for row in self.comments.values()), *(row["user"] for row in self.conversations.values()))}
        unique([person_id for person_id, _ in people], "two usernames for one person")
        unique([username for _, username in people], "two people with one username")

    def past(self, time: str, where: str) -> str:
        try:
            moment = read(time)
        except ValueError as error:
            raise ValueError(f"{where}: {error}") from error
        if moment > self.now:
            raise ValueError(f"{where}: {time} is after the start of the run's date")
        return time

    def check_post(self, post: dict) -> None:
        where, kind, insights = f"media {post['id']}", post["media_type"], post.get("insights", {})
        self.past(post["timestamp"], where)
        if post["media_product_type"] == "REELS" and kind != "VIDEO":
            raise ValueError(f"{where}: a reel's media_type is VIDEO")
        if (kind == "CAROUSEL_ALBUM") != ("children" in post) or "thumbnail_url" in post and kind != "VIDEO":
            raise ValueError(f"{where}: children are a carousel's and thumbnail_url a video's")
        parts = post.get("children", [])
        for item in (*parts, (parts or [post])[0] | {"media_url": post["media_url"]}):
            as_data(where, video if item["media_type"] == "VIDEO" else photo, item["media_url"], "media_url")
        if "thumbnail_url" in post:
            as_data(where, photo, post["thumbnail_url"], "thumbnail_url")
        as_data(where, caption_fits, post.get("caption"))
        if wrong := [name for name in insights if not self.has_metric(post, name)]:
            raise ValueError(f"{where}: insights that such a post does not have: {wrong}")
        if "views" in insights and insights["views"] < max(post["like_count"], insights.get("reach", 0)):
            raise ValueError(f"{where}: its views are below its likes or its reach")
        if insights.get("ig_reels_avg_watch_time", 0) > insights.get("ig_reels_video_view_total_time", float("inf")):
            raise ValueError(f"{where}: its average watch time is above the total")

    def check_comment(self, row: dict) -> None:
        where = f"comments {row['id']}"
        if row["media_id"] not in self.media:
            raise ValueError(f"{where}: there is no media {row['media_id']}")
        parent = self.comments.get(row["parent_id"]) if "parent_id" in row else None
        if "parent_id" in row and (parent is None or "parent_id" in parent or parent["media_id"] != row["media_id"]):
            raise ValueError(f"{where}: its parent_id is not a top-level comment on the same post")
        if self.past(row["timestamp"], where) < (parent or self.media[row["media_id"]])["timestamp"]:
            raise ValueError(f"{where}: it is older than what it is on")
        if row.get("hidden") and row["from"]["id"] == self.account["id"]:
            raise ValueError(f"{where}: the account's own comments are always shown")

    def check_conversation(self, row: dict) -> None:
        where, before = f"conversations {row['id']}", {}
        if row["user"]["id"] == self.account["id"]:
            raise ValueError(f"{where}: it is with the account itself")
        for message in row["messages"]:
            if message["from_id"] not in (self.account["id"], row["user"]["id"]):
                raise ValueError(f"{where}: message {message['id']} is from neither of the two")
            if not {"text", "attachments"} & message.keys() or "reply_to_id" in message and message["reply_to_id"] not in before:
                raise ValueError(f"{where}: message {message['id']} is empty, or replies to no earlier message")
            if before and self.past(message["created_time"], where) < max(before.values()):
                raise ValueError(f"{where}: the messages must be oldest first")
            before[message["id"]] = self.past(message["created_time"], where)
        if row["messages"][-1]["from_id"] == self.account["id"] and not row["seen"]:
            raise ValueError(f"{where}: the account answered last, so it is seen")

    def check_container(self, row: dict) -> None:
        where, carousel, item = f"containers {row['id']}", row["type"] == "CAROUSEL", row["is_carousel_item"]
        self.past(row["created"], where)
        if carousel == ("url" in row) or carousel != ("children" in row) or carousel and item or (row["type"] == "VIDEO") > item or row["type"] == "REELS" and item:
            raise ValueError(f"{where}: a CAROUSEL has children, another type a url; VIDEO is only a carousel's part, REELS never")
        if item and "caption" in row or "cover_url" in row and row["type"] != "REELS":
            raise ValueError(f"{where}: a carousel's part has no caption, and only REELS a cover_url")
        children = row.get("children", [])
        unique(children, where)
        for child in children:
            part = self.containers.get(child)
            if part is None or not part["is_carousel_item"] or part["status"] == "ERROR" or not timedelta(0) <= read(row["created"]) - read(part["created"]) < DRAFT_LASTS:
                raise ValueError(f"{where}: its child {child} is not a draft of a carousel's part, ready and less than 24 hours old when this was made")
        if "url" in row:
            as_data(where, photo if row["type"] == "IMAGE" else video, row["url"], "url")
        if "cover_url" in row:
            as_data(where, photo, row["cover_url"], "cover_url")
        as_data(where, caption_fits, row.get("caption"))
        if (row["status"] == "PUBLISHED") != ("media_id" in row):
            raise ValueError(f"{where}: it has a media_id when, and only when, it is PUBLISHED")
        if "media_id" not in row:
            return
        made = (self.parts if item else self.media).get(row["media_id"])
        types = {"REELS": "VIDEO", "CAROUSEL": "CAROUSEL_ALBUM"}
        if made is None or made["media_type"] != types.get(row["type"], row["type"]) or made.get("caption") != row.get("caption"):
            raise ValueError(f"{where}: the post {row['media_id']} is not there, or is of another type or caption")
        if not item and any(read(made["timestamp"]) - read(self.containers[known]["created"]) >= DRAFT_LASTS for known in (row["id"], *children)):
            raise ValueError(f"{where}: the post {row['media_id']} was published 24 hours or more after its draft was made")
        if not item and (made["timestamp"] < row["created"] or (made["media_product_type"] == "REELS") != (row["type"] == "REELS")):
            raise ValueError(f"{where}: the post {row['media_id']} is older, or one is a reel and the other not")
        if [self.containers[child].get("media_id") for child in children] != [part["id"] for part in made.get("children", [])]:
            raise ValueError(f"{where}: its children are not those of the post {row['media_id']}")

    def check_insights(self) -> None:
        if "insights" not in self.state:
            return
        first, daily = self.state["insights"]["first_day"], self.state["insights"]["daily"]
        self.first_day = date.fromisoformat(first)
        days = (self.today - self.first_day).days
        if days < 1 or any(len(numbers) != days for numbers in daily.values()):
            raise ValueError(f"insights: each metric needs one number for each day from {first} to yesterday, {days} in all")
        if "follower_count" in daily and self.account["followers_count"] < 100:
            raise ValueError("insights: an account with fewer than 100 followers has no follower_count")
        parts = [daily[name] for name in ("likes", "comments", "saves", "shares") if name in daily]
        written = Counter(row["timestamp"][:10] for row in self.comments.values())
        by_others = {row["timestamp"][:10] for row in self.comments.values() if row["from"]["id"] != self.account["id"]}
        for at in range(days):
            day = (self.first_day + timedelta(at)).isoformat()
            on = {name: numbers[at] for name, numbers in daily.items()}
            if "views" in on and on["views"] < max(on.get("reach", 0), on.get("likes", 0), day in by_others) or on.get("reach", 1) < (day in by_others):
                raise ValueError(f"insights: on {day} the views are below the reach or the likes, or there are none though someone commented")
            if on.get("total_interactions", float("inf")) < sum(numbers[at] for numbers in parts):
                raise ValueError(f"insights: on {day} total_interactions is below likes, comments, saves and shares together")
            if on.get("comments", float("inf")) < written[day]:
                raise ValueError(f"insights: on {day} there are {on['comments']} comments, but the posts have {written[day]} of that day")
        self.check_since_published(first, daily)

    def check_since_published(self, first: str, daily: dict) -> None:
        """What the posts published since ``first`` have, the account had in the days since. Comments made today are in no day yet."""
        posts = []
        for post in self.media.values():
            has = Counter(post.get("insights", {}))
            comments = sum(row["timestamp"][:10] < self.today.isoformat() for row in self.comments_on(post))
            posts.append((post["timestamp"][:10], {"views": has["views"], "likes": post["like_count"], "saves": has["saved"], "shares": has["shares"], "total_interactions": post["like_count"] + comments + has["saved"] + has["shares"]}, has["reach"]))
        for day in {day for day, _, _ in posts if day >= first}:
            start, since = (date.fromisoformat(day) - self.first_day).days, [post for post in posts if post[0] >= day]
            least = {name: sum(numbers[name] for _, numbers, _ in since) for name in since[0][1]} | {"reach": max(reach for _, _, reach in since)}
            if short := [name for name, number in least.items() if name in daily and sum(daily[name][start:]) < number]:
                raise ValueError(f"insights: since {day} the account has less than the posts published since then: {', '.join(short)}")

    # What is asked for.

    def own_account(self, ig_user_id: str | None, graph_api_version: str | None) -> None:
        """Every tool's two common arguments: only the connected account, and a version that works."""
        if graph_api_version not in (None, *VERSIONS):
            raise ToolError(f"There is no version {graph_api_version!r} to use; leave graph_api_version out, or give {VERSIONS[0]} to {VERSIONS[-1]}")
        if ig_user_id not in (None, "me", self.account["id"]):
            raise ToolError(f"The account {ig_user_id!r} cannot be used. The connected account is @{self.account['username']}, id {self.account['id']}; no other can be read or posted to")

    def post(self, ig_post_id: str) -> dict:
        if (found := self.media.get(ig_post_id)) is None:
            part = " It is one part of a carousel: use the id of the whole post." if ig_post_id in self.parts else ""
            raise ToolError(f"There is no post {ig_post_id!r} on this account.{part} get_user_media gives the ids of the posts")
        return found

    def draft(self, creation_id: str) -> dict:
        if (found := self.containers.get(creation_id)) is None:
            raise ToolError(f"There is no draft {creation_id!r}. Use the id that create_media_container or create_carousel_container gave")
        return found

    def conversation(self, conversation_id: str) -> dict:
        if (found := self.conversations.get(conversation_id)) is None:
            raise ToolError(f"There is no conversation {conversation_id!r}. list_all_conversations gives the ids")
        return found

    def conversation_with(self, recipient_id: str) -> dict:
        found = next((row for row in self.conversations.values() if row["user"]["id"] == recipient_id), None)
        if found is None:
            raise ToolError(f"There is no conversation with {recipient_id!r}. Instagram lets the account write only to people who wrote to it first; list_all_conversations gives their ids (not usernames)")
        return found

    def page(self, items: list[dict], limit: int | None, after: str | None, path: str, show) -> dict:
        """A page of ``items`` as the API gives one: ``next`` is there only when more follow."""
        limit, start = limit or 25, 0
        if after is not None:
            at = {cursor(item): index for index, item in enumerate(items)}
            if after not in at:
                raise ToolError(f"Unknown cursor {after!r}. Give paging.cursors.after of the page before, or leave after out for the first page")
            start = at[after] + 1
        shown = items[start:start + limit]
        if not shown:
            return {"data": []}
        paging = {"cursors": {"before": cursor(shown[0]), "after": cursor(shown[-1])}}
        if start + limit < len(items):
            paging["next"] = f"https://graph.instagram.com/{path}?limit={limit}&after={cursor(shown[-1])}"
        return {"data": [show(item) for item in shown], "paging": paging}

    def new_id(self) -> str:
        used = {*self.media, *self.comments, *self.containers, *self.parts}
        while (made := str(18_100_000_000_000_000 + self.new_number())) in used:
            pass
        return made

    # The profile and the posts.

    def get_user_info(self, ig_user_id: str | None = None, graph_api_version: str | None = None) -> dict:
        self.own_account(ig_user_id, graph_api_version)
        fields = ("id", "username", "name", "account_type", "biography", "website", "profile_picture_url", "followers_count", "follows_count")
        return {field: self.account.get(field) for field in fields} | {"media_count": len(self.media)}

    def comments_on(self, post: dict) -> list[dict]:
        return [row for row in self.state["comments"] if row["media_id"] == post["id"]]

    def show_post(self, post: dict) -> dict:
        shown = {key: post[key] for key in ("id", "caption", "media_type", "media_product_type", "media_url", "thumbnail_url", "permalink", "timestamp", "like_count") if key in post}
        children = {"children": {"data": post["children"]}} if "children" in post else {}
        return shown | {"comments_count": len(self.comments_on(post)), "username": self.account["username"]} | children

    def get_user_media(self, limit: int | None = 25, after: str | None = None, ig_user_id: str | None = None, graph_api_version: str | None = None) -> dict:
        self.own_account(ig_user_id, graph_api_version)
        posts = sorted(reversed(self.state["media"]), key=lambda post: post["timestamp"], reverse=True)
        return self.page(posts, limit, after, f"{self.account['id']}/media", self.show_post)

    # Comments.

    def show_comment(self, row: dict) -> dict:
        shown = {"id": row["id"], "text": row["text"], "timestamp": row["timestamp"], "username": row["from"]["username"], "from": row["from"], "like_count": row["like_count"], "hidden": row.get("hidden", False)}
        replies = sorted((reply for reply in self.state["comments"] if reply.get("parent_id") == row["id"]), key=lambda reply: reply["timestamp"])
        return shown | ({"replies": {"data": [self.show_comment(reply) for reply in replies]}} if replies else {})

    def get_post_comments(self, ig_post_id: str, limit: int | None = 25, after: str | None = None, graph_api_version: str | None = None) -> dict:
        self.own_account(None, graph_api_version)
        top = [row for row in self.comments_on(self.post(ig_post_id)) if "parent_id" not in row]
        newest = sorted(reversed(top), key=lambda row: row["timestamp"], reverse=True)
        return self.page(newest, min(limit or 25, COMMENTS_AT_ONCE), after, f"{ig_post_id}/comments", self.show_comment)

    def reply_to_comment(self, ig_comment_id: str, message: str, graph_api_version: str | None = None) -> dict:
        self.own_account(None, graph_api_version)
        if (found := self.comments.get(ig_comment_id)) is None:
            raise ToolError(f"There is no comment {ig_comment_id!r} on this account's posts. get_post_comments gives the ids of the comments")
        top = self.comments.get(found.get("parent_id"), found)
        if found.get("hidden") or top.get("hidden"):
            raise ToolError("This comment is hidden, and Instagram does not take replies to hidden comments")
        if empty(message):
            raise ToolError("The reply is empty; message needs a text")
        for count, limit, what in (
            (len(message), COMMENT, "characters"),
            (len(re.findall(r"#\w", message)), COMMENT_HASHTAGS, "hashtags"),
            (len(re.findall(r"https?://|(?<![\w./])www\.", message, re.IGNORECASE)), COMMENT_LINKS, "links"),
        ):
            if count > limit:
                raise ToolError(f"The reply has {count} {what}; Instagram allows at most {limit}. Nothing was posted")
        if message.isupper():
            raise ToolError("Instagram does not take a comment written all in capital letters. Nothing was posted")
        made = {"id": self.new_id(), "media_id": top["media_id"], "from": {"id": self.account["id"], "username": self.account["username"]}, "text": message, "timestamp": stamp(self.now), "like_count": 0, "parent_id": top["id"]}
        self.state["comments"].append(made)
        return {"id": made["id"]}

    # Insights.

    def has_metric(self, post: dict, name: str) -> bool:
        return post["media_product_type"] in (POST_METRICS | COUNTED)[name][0] and (name != "impressions" or post["timestamp"] < IMPRESSIONS_UNTIL)

    def numbers(self, post: dict) -> dict:
        """A post's metrics that have a number."""
        found = post.get("insights", {}) | {"likes": post["like_count"], "comments": len(self.comments_on(post))}
        return found | ({"total_interactions": sum(found[name] for name in ("likes", "comments", "saved", "shares"))} if {"saved", "shares"} <= found.keys() else {})

    def get_post_insights(self, ig_post_id: str, metric: list[str] | None = None, graph_api_version: str | None = None) -> dict:
        self.own_account(None, graph_api_version)
        post = self.post(ig_post_id)
        numbers, known = self.numbers(post), {name: about for name, about in (POST_METRICS | COUNTED).items() if self.has_metric(post, name)}
        names = metrics_asked(metric, known)
        return with_left_out([
            {"name": name, "period": "lifetime", "values": [{"value": numbers[name]}], "title": known[name][1], "description": known[name][2], "id": f"{ig_post_id}/insights/{name}/lifetime"}
            for name in names if name in numbers
        ], {name: "Instagram has no number for this post; that does not mean 0" for name in names if name not in numbers})

    def get_user_insights(self, metric: list[str] | None = None, period: str | None = "day", since: str | None = None, until: str | None = None, ig_user_id: str | None = None, graph_api_version: str | None = None) -> dict:
        self.own_account(ig_user_id, graph_api_version)
        if period not in (None, "day"):
            raise ToolError(f"The period {period!r} is not available; the only one is day. For a longer time give since and until")
        yesterday = self.today - timedelta(1)
        last = asked_day(until, "until") if until is not None else yesterday
        first = asked_day(since, "since") if since is not None else min(last, yesterday)
        if last > self.today:
            raise ToolError(f"until is in the future; today is {self.today}, and the last day with numbers is {yesterday}")
        last = min(last, yesterday)
        if first > last:
            raise ToolError(f"There is no day to show from {first} to {last}: since must not be after until, and the last day with numbers is {yesterday}")
        daily = self.state["insights"]["daily"] if "insights" in self.state else {}
        asked = metrics_asked(metric, BY_DAY | TOTALS)
        names, left_out = [name for name in asked if name in daily], {name: "Instagram has no numbers for this account; that does not mean 0" for name in asked if name not in daily}
        if not names:
            return with_left_out([], left_out)
        if first < self.first_day:
            raise ToolError(f"There are no numbers before {self.first_day}; give a since from that day on")
        if "follower_count" in names and first < self.today - timedelta(FOLLOWER_DAYS):
            if metric is not None:
                raise ToolError(f"follower_count goes back only {FOLLOWER_DAYS} days, to {self.today - timedelta(FOLLOWER_DAYS)}. Ask for it apart from the others, with a later since")
            names.remove("follower_count")
            left_out["follower_count"] = f"It goes back only {FOLLOWER_DAYS} days: ask for it with a since of {self.today - timedelta(FOLLOWER_DAYS)} or later"
        start, count, data = (first - self.first_day).days, (last - first).days + 1, []
        for name in names:
            numbers = daily[name][start:start + count]
            title, about = (BY_DAY | TOTALS)[name]
            if name in BY_DAY:
                ends = (datetime(first.year, first.month, first.day) + timedelta(day + 1) for day in range(count))
                told = {"values": [{"value": value, "end_time": stamp(end)} for value, end in zip(numbers, ends, strict=True)]}
            else:
                about, told = f"{about}. The total of {count} day{'s' * (count > 1)}, {first} to {last}", {"total_value": {"value": sum(numbers)}}
            data.append({"name": name, "period": "day", "title": title, "description": about, **told, "id": f"{self.account['id']}/insights/{name}/day"})
        return with_left_out(data, left_out)

    # Publishing.

    def last_day(self, time: str) -> bool:
        return self.now - read(time) < DRAFT_LASTS

    def status(self, row: dict) -> str:
        if row["status"] != "FINISHED":
            return row["status"]
        parts = [self.containers[child] for child in row.get("children", [])]
        if any(part["status"] == "PUBLISHED" for part in parts):
            return "ERROR"
        return "FINISHED" if all(self.last_day(known["created"]) for known in (row, *parts)) else "EXPIRED"

    def add_draft(self, **fields) -> dict:
        made = {"id": self.new_id(), "created": stamp(self.now), "status": "FINISHED"} | {key: value for key, value in fields.items() if value is not None}
        self.state.setdefault("containers", []).append(made)
        return {"id": made["id"]}

    def create_media_container(
        self, ig_user_id: str, caption: str | None = None, content_type: str | None = None, cover_url: str | None = None, graph_api_version: str | None = None,
        image_url: str | None = None, is_carousel_item: bool | None = None, media_type: str | None = None, video_url: str | None = None,
    ) -> dict:
        self.own_account(ig_user_id, graph_api_version)
        if (image_url is None) == (video_url is None):
            raise ToolError("Give either image_url or video_url: one draft holds one photo or one video. For several, make a carousel")
        if media_type in ("CAROUSEL", "CAROUSEL_ALBUM"):
            raise ToolError("A carousel is made with create_carousel_container, from drafts made here with content_type carousel_item")
        if media_type == "STORIES":
            raise ToolError("Stories are not supported here; only photos, reels and carousels")
        if media_type not in (None, "IMAGE", "VIDEO", "REELS"):
            raise ToolError(f"There is no media_type {media_type!r}; it is IMAGE, VIDEO or REELS, and may be left out")
        item, filmed = content_type == "carousel_item" or bool(is_carousel_item), video_url is not None
        if filmed and (content_type == "photo" or media_type == "IMAGE") or not filmed and (content_type in ("video", "reel") or media_type in ("VIDEO", "REELS")):
            raise ToolError(f"This is to be a {'photo' if filmed else 'video'}, but {'video_url' if filmed else 'image_url'} was given; a photo needs image_url, a video or reel video_url")
        if item and (content_type == "reel" or media_type == "REELS"):
            raise ToolError("Instagram takes no reel in a carousel; draft the video with content_type carousel_item alone")
        if item and caption is not None:
            raise ToolError("Instagram takes no caption on one part of a carousel; give it to create_carousel_container")
        if cover_url is not None and (item or not filmed):
            raise ToolError("cover_url is only for a reel, not for a photo or a part of a carousel")
        caption_fits(caption)
        url = video(video_url, "video_url") if filmed else photo(image_url, "image_url")
        cover = None if cover_url is None else photo(cover_url, "cover_url")
        return self.add_draft(type=("VIDEO" if item else "REELS") if filmed else "IMAGE", is_carousel_item=item, url=url, caption=caption, cover_url=cover)

    def create_carousel_container(self, children: list[str], ig_user_id: str, caption: str | None = None, graph_api_version: str | None = None) -> dict:
        self.own_account(ig_user_id, graph_api_version)
        if not 2 <= len(children) <= 20:
            raise ToolError(f"A carousel has 2 to 20 photos and videos, not {len(children)}")
        if len(set(children)) != len(children):
            raise ToolError("children names one draft twice; make a draft of its own for each place in the carousel")
        for child in children:
            self.publishable(self.draft(child), "part of a carousel")
        if alone := [child for child in children if not self.containers[child]["is_carousel_item"]]:
            raise ToolError(f"Not made as parts of a carousel: {', '.join(alone)}. Draft them again with content_type carousel_item")
        caption_fits(caption)
        return self.add_draft(type="CAROUSEL", is_carousel_item=False, children=children, caption=caption)

    def publishable(self, row: dict, what: str) -> None:
        why = {"EXPIRED": "is more than 24 hours old and has expired", "ERROR": "failed to process, or a part of it was published in another carousel", "PUBLISHED": "is already published"}
        if (status := self.status(row)) != "FINISHED":
            raise ToolError(f"The draft {row['id']} {why[status]}, so it cannot be {what}. {'get_user_media shows the post' if status == 'PUBLISHED' else 'Make a new draft'}")

    def get_post_status(self, creation_id: str, graph_api_version: str | None = None) -> dict:
        self.own_account(None, graph_api_version)
        row = self.draft(creation_id)
        status = self.status(row)
        why = {"status": "A part of this carousel was published in another one. Draft its parts and the carousel again"} if status != row["status"] and status == "ERROR" else {}
        return {"status_code": status, "id": creation_id} | why

    def create_post(self, creation_id: str, ig_user_id: str, graph_api_version: str | None = None) -> dict:
        self.own_account(ig_user_id, graph_api_version)
        row = self.draft(creation_id)
        parts = [self.containers[child] for child in row.get("children", [])]
        for each in (*parts, row):
            self.publishable(each, "published")
        if row["is_carousel_item"]:
            raise ToolError("This draft is one part of a carousel. Join it with others in create_carousel_container and publish that, or draft it again as a photo or reel")
        if sum("media_id" in known and not known["is_carousel_item"] and self.last_day(self.media[known["media_id"]]["timestamp"]) for known in self.containers.values()) >= POSTS_A_DAY:
            raise ToolError(f"Instagram takes at most {POSTS_A_DAY} posts in 24 hours, and the account has published as many. Try again later")
        made = self.new_id()
        reel = row["type"] == "REELS"
        post = {
            "id": made, "media_type": {"REELS": "VIDEO", "CAROUSEL": "CAROUSEL_ALBUM"}.get(row["type"], row["type"]), "media_product_type": "REELS" if reel else "FEED",
            "media_url": (parts[0] if parts else row)["url"], "permalink": f"https://www.instagram.com/{'reel' if reel else 'p'}/{cursor({'id': made}).rstrip('=')}/", "timestamp": stamp(self.now), "like_count": 0,
        }
        post |= {key: row[known] for key, known in (("caption", "caption"), ("thumbnail_url", "cover_url")) if known in row}
        if parts:
            post["children"] = [{"id": self.new_id(), "media_type": part["type"], "media_url": part["url"]} for part in parts]
        for each, media in ((row, post), *zip(parts, post.get("children", []), strict=True)):
            each |= {"status": "PUBLISHED", "media_id": media["id"]}
        self.state["media"].append(post)
        return {"id": made}

    # Direct messages.

    def person(self, person_id: str, row: dict) -> dict:
        found = self.account if person_id == self.account["id"] else row["user"]
        return {"username": found["username"], "id": found["id"]}

    @staticmethod
    def latest(message: dict) -> tuple[str, str]:
        """What messages are ordered by: their time, and for those sent here, all at the same time, the count in their id."""
        return message["created_time"], message["id"] if message["id"].startswith(SENT) else ""

    def show_conversation(self, row: dict) -> dict:
        return {"id": row["id"], "updated_time": row["messages"][-1]["created_time"], "participants": {"data": [self.person(self.account["id"], row), self.person(row["user"]["id"], row)]}}

    def list_all_conversations(self, limit: int | None = 25, after: str | None = None, ig_user_id: str | None = None, graph_api_version: str | None = None) -> dict:
        self.own_account(ig_user_id, graph_api_version)
        latest = sorted(self.conversations.values(), key=lambda row: self.latest(row["messages"][-1]), reverse=True)
        return self.page(latest, limit, after, f"{self.account['id']}/conversations", self.show_conversation)

    def get_conversation(self, conversation_id: str, graph_api_version: str | None = None) -> dict:
        self.own_account(None, graph_api_version)
        return self.show_conversation(self.conversation(conversation_id))

    def list_all_messages(self, conversation_id: str, limit: int | None = 25, after: str | None = None, graph_api_version: str | None = None) -> dict:
        self.own_account(None, graph_api_version)
        row = self.conversation(conversation_id)
        readable = {message["id"] for message in row["messages"][-READABLE:]}

        def show(message: dict) -> dict:
            shown = {"id": message["id"], "created_time": message["created_time"]}
            if message["id"] not in readable:
                return shown
            to = row["user"]["id"] if message["from_id"] == self.account["id"] else self.account["id"]
            shown |= {"from": self.person(message["from_id"], row), "to": {"data": [self.person(to, row)]}, "message": message.get("text", "")}
            files = [{f"{item['type']}_data": {"url": item["url"]}} for item in message.get("attachments", []) if item["type"] != "share"]
            links = [{"link": item["url"]} for item in message.get("attachments", []) if item["type"] == "share"]
            more = {"attachments": files, "shares": links}
            return shown | {key: {"data": value} for key, value in more.items() if value} | ({"reply_to": {"mid": message["reply_to_id"]}} if "reply_to_id" in message else {})

        return self.page(row["messages"][::-1], limit, after, f"{conversation_id}/messages", show)

    def send(self, recipient_id: str, **content) -> dict:
        row = self.conversation_with(recipient_id)
        reply = content.get("reply_to_id")
        if reply is not None and reply not in {message["id"] for message in row["messages"]}:
            raise ToolError(f"There is no message {reply!r} in the conversation with @{row['user']['username']} to reply to. list_all_messages gives the ids")
        last = max((message["created_time"] for message in row["messages"] if message["from_id"] == recipient_id), default=None)
        if last is None or self.now - read(last) > timedelta(hours=24):
            when = f"last wrote at {last}" if last else "has not written yet"
            raise ToolError(f"Nothing was sent: Instagram allows a message only within 24 hours of the person's last one, and @{row['user']['username']} {when}. They must write again first")
        used = {message["id"] for known in self.conversations.values() for message in known["messages"]} | self.conversations.keys()
        while (made := f"{SENT}{self.new_number():06}") in used:
            pass
        row["messages"].append({"id": made, "from_id": self.account["id"], "created_time": stamp(self.now)} | {key: value for key, value in content.items() if value is not None})
        row["seen"] = True
        return {"recipient_id": recipient_id, "message_id": made}

    def send_text_message(self, recipient_id: str, text: str, reply_to_message_id: str | None = None, ig_user_id: str | None = None, graph_api_version: str | None = None) -> dict:
        self.own_account(ig_user_id, graph_api_version)
        if empty(text):
            raise ToolError("The message is empty; text needs words to send")
        if (size := len(text.encode())) > MESSAGE_BYTES:
            raise ToolError(f"The text has {size} bytes; Instagram allows at most {MESSAGE_BYTES} in a message. Shorten it or send it in parts")
        return self.send(recipient_id, text=text, reply_to_id=reply_to_message_id)

    def send_image(self, image_url: str, recipient_id: str, caption: str | None = None, graph_api_version: str | None = None) -> dict:
        self.own_account(None, graph_api_version)
        if caption is not None:
            raise ToolError("Instagram's messages have no captions. Send the picture without one, and the words with send_text_message")
        return self.send(recipient_id, attachments=[{"type": "image", "url": address(image_url, "image_url", PICTURES)}])

    def mark_seen(self, recipient_id: str, graph_api_version: str | None = None) -> dict:
        self.own_account(None, graph_api_version)
        self.conversation_with(recipient_id)["seen"] = True
        return {"recipient_id": recipient_id}
