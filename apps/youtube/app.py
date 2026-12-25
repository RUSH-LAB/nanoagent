"""YouTube, through the tools of zubeid-youtube-mcp-server: search, videos, channels, playlists and transcripts, read only.

The tools (connector.json, all 10) are those of src/server.ts in https://github.com/ZubeidHendricks/youtube-mcp-server,
version 1.0.2 at 36142e30 (MIT, see LICENSE), the most used maintained YouTube connector and the one Toolathlon runs. It has
no tool for comments, and none that finds a playlist but by its ID. Which filter does what, the order of the results and the
fields it adds to a channel (``normalizedMetadata``) are its code's (src/services/). A filter on channels is applied, as
there, to the ``maxResults`` videos or channels already found, and so may leave fewer. Its transcripts come through
youtube-transcript 1.3.1 (npm, MIT), whose errors are kept.

What YouTube answers follows Google's pages, read on 2026-12-25, developers.google.com/youtube/v3/:

  * docs/search/list and docs/errors: the orders; dates are RFC 3339, with an offset, and ``publishedAfter`` is not in the
    future; an invalid channelId is refused. revision_history: both dates are inclusive (2 November
    2016); in a query ``-word`` excludes and ``|`` means or;
  * docs/channels/list, docs/playlistItems/list: at most 50 IDs, and 0 to 50 results;
  * docs/videos: ``duration`` is PT15M51S, PT1H0M5S, P1DT0H0M1S or P1D; ``caption`` says whether captions are available; a
    title has at most 100 characters and a description 5,000, without < and >. docs/channels: a description has at most
    1,000; the subscriber count is rounded down to three significant figures, and is not given when it is hidden;
    ``videoCount`` counts public videos. docs/playlists: a title has at most 150 characters;
  * docs/playlistItems: positions begin at 0; ``publishedAt`` is when the item was added; a private or deleted video keeps
    its place, titled "Private video" or "Deleted video", without its owner. A channel's uploads are a playlist too.

Where the pages settle nothing, the choice made here is this:

  * a search finds what holds any word of the query, in a video's title, tags, description or channel, or in a channel's
    name, handle or description. By relevance, first is what holds the most of the words, one
    in the title or name counting twice, then what holds more there, then what has more views or subscribers. Any other
    order sorts only what holds as many of the words as the first by relevance does. Case, accents, plurals, commas in numbers and hyphens do not matter
    (wifi, Wi-Fi, wi fi), and words such as "the" count only alone. Transcripts are not searched. Quotation marks do
    nothing. A query without words finds everything;
  * date is newest first, viewCount, videoCount and rating (a video's likes) highest first, title from A to Z; videoCount is
    refused for videos, and rating for channels;
  * a search gives at most 50 results, as the other lists do, and 10 or 5 by default, as in the connector's code;
  * a search result has the start of a description, up to 160 characters, as the real one has; its title is plain text,
    where the real one writes & as &amp;. Channels come in the order asked for. A channel's uploads come newest first;
  * what the real connector answers with null, an empty list or a wrong filter is refused, and the error says what to do:
    an ID that is nobody's, a date that is none, a range that is empty, an unknown order, ranking or part. In a list of
    channel IDs, only those found are given, as YouTube does, unless none is;
  * ``parts`` other than id, snippet, contentDetails and statistics (and brandingSettings, for channels) are refused, and so
    is ``channelType`` show. As in the connector, ``parts`` does not change what channels_getChannels answers;
  * a transcript also says ``timeUnit``: its times are milliseconds, which the real answer leaves to be guessed;
  * thumbnails, etags, ``localized`` and what the data does not say (whether content is licensed) are left out.

The data file (nobody is signed in, so there is no account in it), times as 2026-02-02T10:14:09Z, none after the start of
the run's date:

  * ``channels``: ``id`` (UC and 22 characters), ``title``, ``publishedAt``; maybe ``customUrl`` (the @handle),
    ``description``, ``country``, ``subscriberCount`` (exact; without it, hidden), and ``videoCount`` and ``viewCount``, which are
    otherwise worked out from its public videos here and are never less. When videoCount is more, the agent can see that
    videos are missing: a case that asks about all of a channel's videos must hold them all.
  * ``videos``: ``id`` (11 characters), ``channelId``, ``title``, ``publishedAt``, ``duration`` in seconds, ``viewCount``; maybe
    ``description``, ``tags``, ``categoryId``, ``defaultAudioLanguage``, ``definition`` (hd unless sd), ``likeCount`` and
    ``commentCount`` (without them, hidden or turned off), ``unlisted`` (true: found only by its ID or in a playlist), and
    ``transcripts``: by language code, a list of {``text``, ``offset``, ``duration``}, in milliseconds and in order: ten lines
    or more that all end in the first hundredth of the video are refused, as seconds.
  * maybe ``playlists``: ``id`` (as PL...), ``channelId``, ``title``, ``publishedAt``, ``items`` in order, each a ``videoId`` and
    ``publishedAt`` (when it was added, not before the playlist was made), and ``unavailable`` (private, deleted) for a video that is not in ``videos``; maybe
    ``description``. The playlists of channels' uploads (UU...) are made from the videos.
"""

import json
import re
import unicodedata
from datetime import UTC, datetime
from functools import cache

from apps import App, ToolError, problem

MOST = 50
CUT = 160
MOST_COUNT = 10**15
ORDERS = {"video": ("relevance", "date", "viewCount", "rating", "title"), "channel": ("relevance", "date", "viewCount", "videoCount", "title")}
RANKINGS = ("relevance", "indie_priority", "subscribers_asc", "subscribers_desc", "recent_activity")
VIDEO_PARTS = ("id", "snippet", "contentDetails", "statistics")
CHANNEL_PARTS = (*VIDEO_PARTS, "brandingSettings")
GONE = {"private": ("Private video", "This video is private."), "deleted": ("Deleted video", "This video is unavailable.")}
# Words that count in a query only when it has no other.
SMALL = set("a an and are at by do does for from how i in is it my of on or the this to video videos what with you your youtube".split())
# src/services/channel-metadata.ts, as it is there.
EMAIL = re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.ASCII | re.IGNORECASE)
LINK = re.compile(r"\bhttps?://[^\s<>\"')]+", re.IGNORECASE)
BRAND = ("official", "records", "vevo", "music", "news", "network", "media", "trailer", "trailers", "studio", "studios", "tv", "television", "clips", "highlights", "publisher", "developer", "esports", "radio", "topic")
CREATOR = ("i play", "my channel", "my videos", "my content", "i upload", "let's play", "lets play", "streamer", "content creator", "creator", "reviewer")


def text(most: int, blank: bool = True) -> dict:
    return {"type": "string", "maxLength": most, "pattern": r"^[^<>]*$" if blank else r"^[^<>]*[^<>\s][^<>]*$"}


def rows(needed: dict, maybe: dict) -> dict:
    return {"type": "array", "items": {"type": "object", "properties": needed | maybe, "required": list(needed), "additionalProperties": False}}


COUNT = {"type": "integer", "minimum": 0, "maximum": MOST_COUNT}
TIME = {"type": "string", "pattern": "^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$"}
CHANNEL_ID, VIDEO_ID = {"type": "string", "pattern": "^UC[A-Za-z0-9_-]{22}$"}, {"type": "string", "pattern": "^[A-Za-z0-9_-]{11}$"}
LANGUAGE = {"type": "string", "pattern": "^[a-z]{2,3}(-[A-Za-z0-9]+)*$"}
SNIPPETS = rows({"text": {"type": "string", "pattern": r"\S"}, "offset": COUNT, "duration": COUNT}, {})
LISTS = {
    "channels": rows(
        {"id": CHANNEL_ID, "title": text(100, blank=False), "publishedAt": TIME},
        {"customUrl": {"type": "string", "pattern": r"^@[^\s/@]+$"}, "description": text(1000), "country": {"type": "string", "pattern": "^[A-Z]{2}$"},
         "subscriberCount": COUNT, "videoCount": COUNT, "viewCount": COUNT},
    ),
    "videos": rows(
        {"id": VIDEO_ID, "channelId": CHANNEL_ID, "title": text(100, blank=False), "publishedAt": TIME, "duration": COUNT | {"minimum": 1}, "viewCount": COUNT},
        {"description": text(5000), "tags": {"type": "array", "items": text(100, blank=False)}, "categoryId": {"type": "string", "pattern": "^[0-9]+$"}, "defaultAudioLanguage": LANGUAGE,
         "definition": {"type": "string", "enum": ["hd", "sd"]}, "likeCount": COUNT, "commentCount": COUNT, "unlisted": {"type": "boolean"},
         "transcripts": {"type": "object", "additionalProperties": SNIPPETS | {"minItems": 1}}},
    ),
    "playlists": rows(
        {"id": {"type": "string", "pattern": "^(?!UU)[A-Za-z0-9_-]{12,}$"}, "channelId": CHANNEL_ID, "title": text(150, blank=False), "publishedAt": TIME,
         "items": rows({"videoId": VIDEO_ID, "publishedAt": TIME}, {"unavailable": {"type": "string", "enum": list(GONE)}})},
        {"description": text(5000)},
    ),
}
DATA = {"type": "object", "properties": LISTS, "required": ["channels", "videos"], "additionalProperties": False}


def stem(word: str) -> str:
    """The word without its plural: taxes and tax, movies and movie, cities and city are the same."""
    if len(word) > 3 and word[-1] == "s" and word[-2] not in "siu":
        word = word[:-1]
    if len(word) > 3 and word[-1] == "e":
        word = word[:-1]
    return f"{word[:-1]}i" if len(word) > 3 and word[-1] == "y" else word


@cache
def words(phrase: str) -> list[str]:
    """The words of a text as a search compares them. C++ and C# are words, as is each character of a script written
    without spaces."""
    plain = "".join(letter for letter in unicodedata.normalize("NFKD", phrase.casefold()) if not unicodedata.combining(letter))
    plain = re.sub(r"(?<=\d),(?=\d{3})|['\u2019]", "", unicodedata.normalize("NFC", plain))
    return [stem(word) for word in re.findall(r"\b[a-z](?:\+\+|#)(?!\w)|[\u0e00-\u0eff\u3040-\u30ff\u3400-\u9fff]|[^\W_\u0e00-\u0eff\u3040-\u30ff\u3400-\u9fff]+", plain)]


@cache
def index(phrase: str) -> frozenset[str]:
    """A text's words, and every two neighbors written as one: Wi-Fi is also wifi."""
    found = words(phrase)
    return frozenset(found) | {stem(one + other) for one, other in zip(found, found[1:], strict=False)}


def asked(query: str) -> tuple[list[set[str]], set[str]]:
    """What a query looks for, each word with the spellings it is found by, and the parts it excludes."""
    parts = query.replace("|", " ").split()
    out = {part[1:] for part in parts if part[0] == "-" and words(part[1:])}
    found = words(" ".join(part for part in parts if part[0] != "-"))
    wanted = [{word} | {stem(one + other) for one, other in zip(found, found[1:], strict=False) if word in (one, other)} for word in found]
    return [spellings for word, spellings in zip(found, wanted, strict=True) if word not in SMALL] or wanted, out


def holds(part: str, known: frozenset[str]) -> bool:
    return stem("".join(words(part))) in known or set(words(part)) <= known


def moment(name: str, value: str, day: bool = True) -> datetime:
    """A date an argument gives. ``day``: it may be one without a time, its start in UTC, as JavaScript reads it."""
    form = r"\d{4}-\d{2}-\d{2}" + (r"(T\d{2}:\d{2}:\d{2}(\.\d{1,9})?(Z|[+-]\d{2}:\d{2}))" + "?" * day)
    try:
        if not re.fullmatch(form, value, re.ASCII):
            raise ValueError
        read = datetime.fromisoformat(value)
        return (read if read.tzinfo else read.replace(tzinfo=UTC)).astimezone(UTC)
    except (ValueError, OverflowError):
        raise ToolError(f"{name} {value!r} is not a valid date. Write it as 2026-01-31T00:00:00Z{' or 2026-01-31' if day else ''}") from None


def at(value: str) -> datetime:
    return datetime.fromisoformat(value)


def count(name: str, value: float, most: int = MOST) -> int:
    if not 0 <= value <= most or value != int(value):
        raise ToolError(f"{name} must be a whole number from 0 to {most}, not {value}")
    return int(value)


def one_of(name: str, value: str, known: tuple[str, ...]) -> None:
    if value not in known:
        raise ToolError(f"{name} {value!r} is not supported here. Use one of: {', '.join(known)}")


def length(seconds: int) -> str:
    """ISO 8601, as YouTube writes a duration."""
    days, hours, minutes, rest = seconds // 86400, seconds // 3600 % 24, seconds // 60 % 60, seconds % 60
    if days:
        return f"P{days}D" + (f"T{hours}H{minutes}M{rest}S" if seconds % 86400 else "")
    return "PT" + (f"{hours}H" if hours else "") + (f"{minutes}M" if hours or minutes else "") + f"{rest}S"


def beginning(description: str) -> str:
    line = " ".join(description.split())
    return line if len(line) <= CUT else f"{line[:CUT].rsplit(' ', 1)[0]} ..."


def answer(value: dict | list) -> str:
    return json.dumps(value, indent=2, ensure_ascii=False)


class YouTube(App):
    def check_state(self) -> None:
        if wrong := problem(DATA, self.state, "the data", {}):
            raise ValueError(wrong)
        self.now = datetime(self.today.year, self.today.month, self.today.day, tzinfo=UTC)
        self.channels, self.videos, self.playlists = ({row["id"]: row for row in self.state.get(name, [])} for name in LISTS)
        for name, table in zip(LISTS, (self.channels, self.videos, self.playlists), strict=True):
            if len(table) != len(self.state.get(name, [])):
                raise ValueError(f"{name}: two have the same id")
            for row in table.values():
                if name != "channels" and row["channelId"] not in self.channels:
                    raise ValueError(f"{name} {row['id']}: channelId: there is no {row['channelId']} in channels")
                self.check_time(f"{name} {row['id']}", row["publishedAt"], self.channels[row["channelId"]]["publishedAt"] if name != "channels" else None)
        handles = [channel["customUrl"].casefold() for channel in self.channels.values() if "customUrl" in channel]
        if len(set(handles)) != len(handles):
            raise ValueError("channels: two have the same customUrl")
        for video in self.videos.values():
            if video.get("likeCount", 0) > video["viewCount"]:
                raise ValueError(f"videos {video['id']}: has more likes than views")
            for language, snippets in video.get("transcripts", {}).items():
                offsets = [snippet["offset"] for snippet in snippets]
                if problem(LANGUAGE, language, "a language", {}) or offsets != sorted(offsets) or offsets[-1] > (video["duration"] + 1) * 1000:
                    raise ValueError(f"videos {video['id']}: transcripts {language}: not a language code, or not in order, or begins after the video's end")
                if len(snippets) >= 10 and max(line["offset"] + line["duration"] for line in snippets) <= video["duration"] * 10:
                    raise ValueError(f"videos {video['id']}: transcripts {language}: all in the first hundredth of the video. Times are milliseconds, not seconds")
        for playlist in self.playlists.values():
            for item in playlist["items"]:
                where = f"playlists {playlist['id']}: item {item['videoId']}"
                self.check_time(where, item["publishedAt"], playlist["publishedAt"])
                if ("unavailable" in item) == (item["videoId"] in self.videos):
                    raise ValueError(f"{where}: is either in videos or unavailable")
        # A channel's public videos, newest first.
        self.uploads = {known: [] for known in self.channels}
        for video in sorted(self.videos.values(), key=lambda row: row["publishedAt"], reverse=True):
            if not video.get("unlisted"):
                self.uploads[video["channelId"]].append(video)
        for known, public in self.uploads.items():
            channel, seen = self.channels[known], sum(video["viewCount"] for video in public)
            if channel.get("videoCount", len(public)) < len(public) or channel.get("viewCount", seen) < seen:
                raise ValueError(f"channels {known}: videoCount or viewCount is less than its public videos have together: {len(public)} and {seen}")

    def check_time(self, where: str, time: str, since: str | None) -> None:
        try:
            late = at(time) > self.now
        except ValueError as error:
            raise ValueError(f"{where}: publishedAt: {error}") from error
        if late or since and time < since:
            raise ValueError(f"{where}: publishedAt {time} is after the start of the run's date, or before its channel or playlist was made")

    # What the tools show of the data.

    def total(self, channel: dict, field: str) -> int:
        public = self.uploads[channel["id"]]
        return channel.get(field, len(public) if field == "videoCount" else sum(video["viewCount"] for video in public))

    def latest(self, channel: dict) -> str | None:
        return next((video["publishedAt"] for video in self.uploads[channel["id"]]), None)

    def snippet(self, video: dict) -> dict:
        return {
            "publishedAt": video["publishedAt"], "channelId": video["channelId"], "title": video["title"], "description": video.get("description", ""),
            "channelTitle": self.channels[video["channelId"]]["title"],
        }

    def found(self, video: dict) -> dict:
        """A video as a search gives it."""
        snippet = self.snippet(video)
        return {
            "kind": "youtube#searchResult", "id": {"kind": "youtube#video", "videoId": video["id"]},
            "snippet": snippet | {"description": beginning(snippet["description"]), "liveBroadcastContent": "none", "publishTime": video["publishedAt"]},
        }

    def shown(self, channel: dict, latest: bool = True) -> dict:
        """A channel as the connector gives it: YouTube's, and what normalizeChannel adds."""
        known, title, description, url = channel["id"], channel["title"], channel.get("description", ""), channel.get("customUrl")
        country = {"country": channel["country"]} if "country" in channel else {}
        subscribers = channel.get("subscriberCount")
        if subscribers is not None:
            step = 10 ** max(len(str(subscribers)) - 3, 0)
            subscribers = subscribers // step * step
        written = f"{title} {description}".lower()
        brand, creator = ([word for word in kind if word in written] for kind in (BRAND, CREATOR))
        guess = "unknown"
        if len(brand) >= 2 and len(brand) > len(creator):
            guess = "brand_or_media"
        elif creator and len(creator) >= len(brand):
            guess = "creator"
        return {
            "kind": "youtube#channel", "id": known,
            "snippet": {"title": title, "description": description, **({"customUrl": url} if url else {}), "publishedAt": channel["publishedAt"], **country},
            "contentDetails": {"relatedPlaylists": {"likes": "", "uploads": f"UU{known[2:]}"}},
            "statistics": {
                "viewCount": str(self.total(channel, "viewCount")), **({} if subscribers is None else {"subscriberCount": str(subscribers)}),
                "hiddenSubscriberCount": subscribers is None, "videoCount": str(self.total(channel, "videoCount")),
            },
            "brandingSettings": {"channel": {"title": title, "description": description, **country}},
            "latestVideoPublishedAt": self.latest(channel) if latest else None,
            "normalizedMetadata": {
                "channelId": known, "title": title, "description": description, "customUrl": url, "url": f"https://www.youtube.com/{url or f'channel/{known}'}",
                "country": channel.get("country"), "defaultLanguage": None, "joinedAt": channel["publishedAt"], "uploadsPlaylistId": f"UU{known[2:]}",
                "subscriberCount": subscribers or 0, "videoCount": self.total(channel, "videoCount"), "viewCount": self.total(channel, "viewCount"),
                "emailsFound": list(dict.fromkeys(EMAIL.findall(description))), "contactLinks": list(dict.fromkeys(LINK.findall(description))), "businessEmail": None,
                "contactExtractionNote": "YouTube Data API does not expose business email. Emails and links are parsed from channel description only.",
                "channelTypeHeuristic": guess, "brandKeywordHits": brand, "creatorKeywordHits": creator, "heuristicConfidence": max(len(brand), len(creator)),
            },
        }

    def channel(self, known: str) -> dict:
        if known not in self.channels:
            raise ToolError(f"There is no channel with the ID {known!r}. A channel ID is UC and 22 more characters; find one by its name or @handle with channels_searchChannels")
        return self.channels[known]

    # Searching, filtering and ranking.

    def search(self, kind: str, query: str, order: str, most: float, rows: list[dict]) -> list[dict]:
        """The rows a query finds. Each is searched by its texts: first its title, then the others."""
        one_of("order", order, ORDERS[kind])
        most = count("maxResults", most)
        wanted, out = asked(query)
        ranked = []
        for row in rows:
            if kind == "video":
                owner = self.channels[row["channelId"]]
                texts = [row["title"], owner["title"], owner.get("customUrl", ""), *row.get("tags", []), row.get("description", "")]
            else:
                texts = [row["title"], row.get("customUrl", ""), row.get("description", "")]
            known = [index(part) for part in texts]
            everywhere = frozenset().union(*known)
            hits = sum(not everywhere.isdisjoint(spellings) for spellings in wanted)
            if (hits or not wanted) and not any(holds(part, everywhere) for part in out):
                in_title = sum(not known[0].isdisjoint(spellings) for spellings in wanted)
                ranked.append((hits + in_title, in_title, row["viewCount"] if kind == "video" else row.get("subscriberCount", 0), hits, row))
        ranked.sort(key=lambda found: found[:3], reverse=True)
        found = [row for *_, hits, row in ranked if order == "relevance" or hits >= ranked[0][3]]
        keys = {
            "date": lambda row: row["publishedAt"],
            "viewCount": lambda row: row["viewCount"] if kind == "video" else self.total(row, "viewCount"),
            "rating": lambda row: row.get("likeCount", -1),
            "videoCount": lambda row: self.total(row, "videoCount"),
            "title": lambda row: row["title"].casefold(),
        }
        if order != "relevance":
            found.sort(key=keys[order], reverse=order != "title")
        return found[:most]

    def published(self, after: str | None, before: str | None, names: tuple[str, str], rows: list[dict]) -> list[dict]:
        """The videos published between the two times, themselves included."""
        since, until = (None if value is None else moment(name, value, day=False) for name, value in zip(names, (after, before), strict=True))
        if since and since > self.now:
            raise ToolError(f"{names[0]} {after} is in the future: it is now {self.now:%Y-%m-%dT%H:%M:%SZ}")
        if since and until and since > until:
            raise ToolError(f"{names[0]} {after} is later than {names[1]} {before}, so no video could be found. Exchange them")
        return [row for row in rows if (not since or at(row["publishedAt"]) >= since) and (not until or at(row["publishedAt"]) <= until)]

    def kept(self, channels: list[dict], least: float | None, most: float | None, after: str | None, before: str | None, creators: bool, ranking: str) -> list[dict]:
        """The channels, as the connector gives them, that its filters leave, in the order it ranks them."""
        one_of("sortBy", ranking, RANKINGS)
        low, high = (None if value is None else count(f"the {name} subscribers", value, MOST_COUNT) for name, value in (("minimum", least), ("maximum", most)))
        since, until = (None if value is None else moment(f"last upload {name}", value) for name, value in (("after", after), ("before", before)))
        if low is not None and high is not None and low > high or since and until and since > until:
            raise ToolError("The least subscribers are more than the most, or the last upload is to be after a later time than it is to be before. Exchange them")
        left = []
        for channel in map(self.shown, channels):
            about, latest = channel["normalizedMetadata"], channel["latestVideoPublishedAt"]
            fits = (low is None or about["subscriberCount"] >= low) and (high is None or about["subscriberCount"] <= high)
            recent = not (since or until) or latest is not None and (not since or at(latest) >= since) and (not until or at(latest) <= until)
            if fits and recent and (not creators or about["channelTypeHeuristic"] == "creator"):
                left.append(channel)
        if ranking == "recent_activity":
            return sorted(left, key=lambda channel: channel["latestVideoPublishedAt"] or "", reverse=True)
        if ranking != "relevance":
            return sorted(left, key=lambda channel: channel["normalizedMetadata"]["subscriberCount"], reverse=ranking == "subscribers_desc")
        return left

    def public(self) -> list[dict]:
        return [video for video in self.videos.values() if not video.get("unlisted")]

    # The tools.

    def videos_getVideo(self, videoId: str, parts: list[str] = list(VIDEO_PARTS)) -> str:
        for part in parts:
            one_of("part", part, VIDEO_PARTS)
        if not parts:
            raise ToolError("parts is empty. Leave it out to get the video's snippet, contentDetails and statistics")
        if videoId not in self.videos:
            raise ToolError(f"Failed to get video: there is no video with the ID {videoId!r}. The ID is the 11 characters after v= in the video's address; find one with videos_searchVideos")
        video = self.videos[videoId]
        whole = {
            "snippet": self.snippet(video) | {key: video[key] for key in ("tags", "categoryId", "defaultAudioLanguage") if key in video} | {"liveBroadcastContent": "none"},
            "contentDetails": {
                "duration": length(video["duration"]), "dimension": "2d", "definition": video.get("definition", "hd"), "caption": "true" if video.get("transcripts") else "false",
            },
            "statistics": {key: str(video[key]) for key in ("viewCount", "likeCount", "commentCount") if key in video},
        }
        return answer({"kind": "youtube#video", "id": videoId, **{part: value for part, value in whole.items() if part in parts}})

    def videos_searchVideos(
        self, query: str, maxResults: float = 10, order: str = "relevance", publishedAfter: str | None = None, publishedBefore: str | None = None, channelId: str | None = None,
        uniqueChannels: bool = False, channelMinSubscribers: float | None = None, channelMaxSubscribers: float | None = None, channelLastUploadAfter: str | None = None,
        channelLastUploadBefore: str | None = None, creatorOnly: bool = False, sortBy: str = "relevance",
    ) -> str:
        rows = self.public() if channelId is None else self.uploads[self.channel(channelId)["id"]]
        rows = self.search("video", query, order, maxResults, self.published(publishedAfter, publishedBefore, ("publishedAfter", "publishedBefore"), rows))
        limits = (channelMinSubscribers, channelMaxSubscribers, channelLastUploadAfter, channelLastUploadBefore)
        owners = [self.channels[known] for known in dict.fromkeys(video["channelId"] for video in rows)]
        channels = {channel["id"]: channel for channel in self.kept(owners, *limits, creatorOnly, sortBy)}
        if not uniqueChannels and not creatorOnly and limits == (None,) * 4 and sortBy == "relevance":
            return answer([self.found(video) for video in rows])
        items, seen = [], set()
        for video in rows:
            if (known := video["channelId"]) in channels and not (uniqueChannels and known in seen):
                seen.add(known)
                items.append(self.found(video) | {"channelMetadata": channels[known]["normalizedMetadata"], "latestChannelUploadAt": channels[known]["latestVideoPublishedAt"]})
        if sortBy != "relevance":
            # Equal channels keep their videos in the order found, as in the connector.
            key = (lambda item: item["latestChannelUploadAt"]) if sortBy == "recent_activity" else lambda item: item["channelMetadata"]["subscriberCount"]
            items.sort(key=key, reverse=sortBy in ("recent_activity", "subscribers_desc"))
        return answer(items)

    def transcripts_getTranscript(self, videoId: str, language: str = "en") -> str:
        failed = "Failed to get transcript: [YoutubeTranscript] 🚨"
        # As youtube-transcript, which also takes the video's address.
        address = re.search(r"(?:youtube\.com/(?:(?:v|e(?:mbed)?)/|.*[?&]v=)|youtu\.be/)([^\"&?/\s]{11})", videoId, re.IGNORECASE)
        if len(videoId) != 11 and not address:
            raise ToolError(f"{failed} Impossible to retrieve Youtube video ID. Give the video's ID alone: the 11 characters after v=, or after the last / of a short address")
        known = videoId if len(videoId) == 11 else address[1]
        if known not in self.videos:
            raise ToolError(f"{failed} The video is no longer available ({videoId})")
        transcripts = self.videos[known].get("transcripts", {})
        if not transcripts:
            raise ToolError(f"{failed} Transcript is disabled on this video ({videoId})")
        if language not in transcripts:
            raise ToolError(f"{failed} No transcripts are available in {language} this video ({videoId}). Available languages: {', '.join(transcripts)}")
        lines = [{"text": line["text"], "duration": line["duration"], "offset": line["offset"], "lang": language} for line in transcripts[language]]
        return answer({"videoId": videoId, "language": language, "timeUnit": "milliseconds", "transcript": lines})

    def channels_getChannel(self, channelId: str) -> str:
        return answer(self.shown(self.channel(channelId)))

    def channels_getChannels(self, channelIds: list[str], parts: list[str] = list(CHANNEL_PARTS), includeLatestUpload: bool = True) -> str:
        for part in parts:
            one_of("part", part, CHANNEL_PARTS)
        if not 1 <= len(channelIds) <= MOST:
            raise ToolError(f"channelIds must hold 1 to {MOST} channel IDs, not {len(channelIds)}")
        known = [self.channels[given] for given in dict.fromkeys(channelIds) if given in self.channels]
        return answer([self.shown(channel, includeLatestUpload) for channel in known or [self.channel(channelIds[0])]])

    def channels_searchChannels(
        self, query: str, maxResults: float = 5, order: str = "relevance", channelType: str = "any", minSubscribers: float | None = None, maxSubscribers: float | None = None,
        lastUploadAfter: str | None = None, lastUploadBefore: str | None = None, creatorOnly: bool = False, sortBy: str = "relevance",
    ) -> str:
        one_of("channelType", channelType, ("any",))
        found = self.search("channel", query, order, maxResults, list(self.channels.values()))
        return answer(self.kept(found, minSubscribers, maxSubscribers, lastUploadAfter, lastUploadBefore, creatorOnly, sortBy))

    def channels_findCreators(
        self, query: str, maxResults: float = 10, order: str = "relevance", videoPublishedAfter: str | None = None, videoPublishedBefore: str | None = None,
        channelMinSubscribers: float | None = None, channelMaxSubscribers: float | None = None, channelLastUploadAfter: str | None = None, channelLastUploadBefore: str | None = None,
        creatorOnly: bool = False, sortBy: str = "relevance", sampleVideosPerChannel: float = 3,
    ) -> str:
        samples = count("sampleVideosPerChannel", sampleVideosPerChannel)
        matched: dict[str, list[dict]] = {}
        for video in self.search("video", query, order, maxResults, self.published(videoPublishedAfter, videoPublishedBefore, ("videoPublishedAfter", "videoPublishedBefore"), self.public())):
            matched.setdefault(video["channelId"], []).append({"videoId": video["id"]} | {
                key: value for key, value in self.found(video)["snippet"].items() if key in ("title", "description", "publishedAt", "channelTitle")
            })
        kept = self.kept([self.channels[known] for known in matched], channelMinSubscribers, channelMaxSubscribers, channelLastUploadAfter, channelLastUploadBefore, creatorOnly, sortBy)
        return answer([channel | {"matchedQuery": query, "matchCount": len(matched[channel["id"]]), "matchedVideos": matched[channel["id"]][:samples]} for channel in kept])

    def channels_listVideos(self, channelId: str, maxResults: float = MOST) -> str:
        return answer([self.found(video) for video in self.uploads[self.channel(channelId)["id"]][:count("maxResults", maxResults)]])

    def playlist(self, known: str) -> dict:
        """A playlist, or a channel's uploads as one."""
        if known in self.playlists:
            return self.playlists[known]
        channel = self.channels.get(f"UC{known[2:]}") if known.startswith("UU") else None
        if channel is None:
            raise ToolError(f"The playlist {known!r} cannot be found. Its ID is what follows list= in its address; a channel's uploads are its uploadsPlaylistId, from channels_getChannel")
        items = [{"videoId": video["id"], "publishedAt": video["publishedAt"]} for video in self.uploads[channel["id"]]]
        return {"id": known, "channelId": channel["id"], "title": f"Uploads from {channel['title']}", "publishedAt": channel["publishedAt"], "items": items}

    def playlists_getPlaylist(self, playlistId: str) -> str:
        playlist = self.playlist(playlistId)
        return answer({
            "kind": "youtube#playlist", "id": playlistId, "snippet": self.snippet(playlist),
            "contentDetails": {"itemCount": self.total(self.channels[playlist["channelId"]], "videoCount") if playlistId.startswith("UU") else len(playlist["items"])},
        })

    def playlists_getPlaylistItems(self, playlistId: str, maxResults: float = MOST) -> str:
        playlist, items = self.playlist(playlistId), []
        for position, item in enumerate(playlist["items"][:count("maxResults", maxResults)]):
            video = self.videos.get(item["videoId"])
            title, description = GONE[item["unavailable"]] if video is None else (video["title"], video.get("description", ""))
            owner = {} if video is None else {"videoOwnerChannelTitle": self.channels[video["channelId"]]["title"], "videoOwnerChannelId": video["channelId"]}
            items.append({
                "kind": "youtube#playlistItem", "id": f"{playlistId}.{position}",
                "snippet": {
                    "publishedAt": item["publishedAt"], "channelId": playlist["channelId"], "title": title, "description": description,
                    "channelTitle": self.channels[playlist["channelId"]]["title"], "playlistId": playlistId, "position": position,
                    "resourceId": {"kind": "youtube#video", "videoId": item["videoId"]}, **owner,
                },
                "contentDetails": {"videoId": item["videoId"], **({} if video is None else {"videoPublishedAt": video["publishedAt"]})},
            })
        return answer(items)
