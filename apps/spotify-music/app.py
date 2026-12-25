"""Spotify: search music, playlists, Liked Songs and saved albums, what is playing, the queue and the devices of one account.

The tools are 33 of the 40 of marcelmarais/spotify-mcp-server (https://github.com/marcelmarais/spotify-mcp-server, commit
28d7be755f2de871cefe186a4edf0a47a3f75588, MIT, its LICENSE beside this file), with their names, descriptions, arguments and answers. Spotify's
own server shows its tools to nobody without a sign-in. Left out: getTopTracks and getTopArtists (no data holds such statistics),
reorderPlaylistItems (replacePlaylistItems sets any order), adjustVolume, seekToPosition, getSavedShows and saveOrRemoveShows. Podcasts are
refused by name wherever a tool takes them.

The rules are Spotify's own (developer.spotify.com/documentation/web-api, its reference and "Working with Playlists", read 2026-12-25):

  * controlling playback needs Premium and an active device, and a restricted device takes no command; starting or resuming goes to the
    first device when none is active (the connector). A track, album, artist or playlist can be played; an offset is for albums and playlists;
  * a search gives at most 10 results a call, up to the 1,000th. artist: and year: filter albums and tracks, album: both, genre: artists and
    tracks, isrc: and track: tracks;
  * anyone can open a public playlist, only its owner and who was invited a private one. Only the owner changes its name, description and
    status; its tracks also anyone who can open a collaborative one. A playlist is never both collaborative and public. The tracks of
    Spotify's own playlists are not given, though they play;
  * removing a track from a playlist removes every copy of it. There is no deleting: a playlist leaves the library, and stays where it was;
  * at most 100 tracks a request for a playlist, 40 for Liked Songs, 20 albums.

Where they do not settle it, the choice made here is this:

  * search finds what has any word of the query, by apps.py's rules, in its name, artists or album, a playlist in its name, description or
    owner; most words first, then in the data's order. A filter's value is one word, a phrase in quotes, or years as 1990 or 1990-1999, and must
    match. Only public playlists are found. tag:, upc: and an artist's year: are refused, as is a filter on playlists;
  * an artist plays with its tracks in the data's order, an album too. A shuffled order is fixed, made from the ids. Turning shuffle
    off goes on in the album's or playlist's own order. Changing a playlist does not change what is already playing of it;
  * added tracks play before the rest of the album or playlist, once. After the last track playback stops at the first one, or with repeat
    "context" goes on there. Going back from the first track starts it again. Nothing plays on its own: the clock stands still, so what is
    played is not added to the recently played;
  * an unknown device is refused, where the connector would take another one without a word; so is a device that is not the active one, but
    to play, resume, transfer or set its volume;
  * a removal of what is not there is refused; saving what is saved already is not. A new playlist comes first in the library;
  * an empty optional argument counts as left out, but for updatePlaylist's description, which it clears. Dates and times are UTC.
    Errors are in our own words behind the connector's, and so are the notes on what an answer leaves out.

The data file: ``user``, whose account it is (``premium`` or not); ``artists``, ``albums`` and ``tracks``, the catalogue; and maybe the other lists
of SHAPES below, which names every field. An artist, album, track or playlist has an id of 22 letters and digits. Now is midnight UTC at the
start of the run's date. Times are as 2026-02-02T10:14:09Z.

  * a list names others by id. An album's tracks are those that name it, in their order, so give all of them. ``seconds`` is a track's length;
  * ``playlists``: without an ``owner``, a name, it is the user's own; ``in_library`` ones are listed, in their order. A private one of someone
    else that is in the library is one the user was invited to. The owner "Spotify" is Spotify itself;
  * ``saved_tracks`` are the Liked Songs. ``devices`` are those that are on;
  * ``player``: the active ``device``, the ``track`` loaded, whether it is ``playing``, its ``progress`` in seconds; the ``context`` it is
    of, as album:ID, with what comes before (``past``) and after it (``rest``); ``queue``, the tracks added by hand; ``queued``, whether the
    loaded track was one of those.
"""

import functools
import hashlib
import json
import re
import string
import unicodedata
from datetime import UTC, date, datetime, time

from apps import App, ToolError, has, hits, problem

MOST, SPOTIFY = 100, "Spotify"
KINDS = {"track": "tracks", "album": "albums", "artist": "artists", "playlist": "playlists"}
FILTERS = {"track": ("track", "artist", "album", "year", "genre", "isrc"), "album": ("artist", "album", "year"), "artist": ("artist", "genre"), "playlist": ()}
FILTER = re.compile(r'(?<!\S)(track|artist|album|year|genre|isrc|upc|tag):("[^"]*"|\S*)', re.IGNORECASE)

STRING, FILLED, FLAG, COUNT = {"type": "string"}, {"type": "string", "pattern": r"\S"}, {"type": "boolean"}, {"type": "integer", "minimum": 0}
ID, TIME = STRING | {"pattern": "^[A-Za-z0-9]{22}$"}, STRING | {"pattern": "^20[0-9]{2}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$"}


def row(needed: dict, maybe: dict) -> dict:
    return {"type": "object", "properties": needed | maybe, "required": list(needed), "additionalProperties": False}


def rows(needed: dict, maybe: dict) -> dict:
    return {"type": "array", "items": row(needed, maybe)}


IDS = {"type": "array", "items": ID}
SHAPES = {
    "artists": rows({"id": ID, "name": FILLED}, {"genres": {"type": "array", "items": FILLED}}),
    "albums": rows({"id": ID, "name": FILLED, "artists": IDS | {"minItems": 1}, "release_date": STRING, "type": STRING | {"enum": ["album", "single", "compilation"]}}, {}),
    "tracks": rows({"id": ID, "name": FILLED, "artists": IDS | {"minItems": 1}, "album": ID, "seconds": COUNT | {"minimum": 1, "maximum": 86400}}, {"explicit": FLAG, "isrc": STRING | {"pattern": "^[A-Z0-9]{12}$"}}),
    "playlists": rows({"id": ID, "name": FILLED, "public": FLAG, "in_library": FLAG, "tracks": IDS}, {"owner": FILLED, "description": STRING, "collaborative": FLAG}),
    "saved_tracks": rows({"track": ID, "added_at": TIME}, {}),
    "saved_albums": IDS,
    "followed_artists": IDS,
    "recently_played": rows({"track": ID, "played_at": TIME}, {}),
    "devices": rows({"id": FILLED, "name": FILLED, "type": FILLED}, {"volume": COUNT | {"maximum": 100}, "restricted": FLAG}),
    "player": row({}, {
        "device": FILLED, "track": ID, "playing": FLAG, "progress": COUNT, "context": STRING, "past": IDS, "rest": IDS, "queue": IDS, "queued": FLAG,
        "shuffle": FLAG, "repeat": STRING | {"enum": ["off", "context", "track"]},
    }),
}
DATA = row({"user": row({"name": FILLED, "premium": FLAG}, {}), **{name: SHAPES[name] for name in ("artists", "albums", "tracks")}}, SHAPES)


class Refused(Exception):
    """What Spotify refuses, before the connector's words for the tool."""


def says(doing: str, flagged: bool):
    """A tool whose failure the connector tells as ``Error <doing>: ...``, with isError when ``flagged``."""
    def around(tool):
        @functools.wraps(tool)
        def act(*args, **options):
            try:
                return tool(*args, **options)
            except Refused as why:
                raise ToolError(f"Error {doing}: {why}", flagged=flagged) from None
        return act
    return around


def blank(text: str) -> bool:
    """Whether the text shows nothing: spaces, characters without a shape, fillers."""
    return all(char.isspace() or char in "\u115f\u1160\u2800\u3164\uffa0" or unicodedata.category(char) in ("Cc", "Cf") for char in text)


def named(name: str) -> str:
    """A playlist's name, one line of text."""
    if blank(name) or len(name.splitlines()) > 1:
        raise Refused("A playlist's name must be one line with visible text")
    return name.strip()


def whole(**numbers: float) -> list[int]:
    for name, value in numbers.items():
        if value != int(value):
            raise Refused(f"{name} must be a whole number, not {value}")
    return [int(value) for value in numbers.values()]


def one(first: str | None, other: str | None, names: str) -> str | None:
    """The value of an argument and its alias."""
    if first and other and first != other:
        raise Refused(f"{names} name two different things: pass one of them")
    return first or other


def several(count: int, thing: str) -> str:
    return f"{count} {thing}{'' if count == 1 else 's'}"


def lasts(seconds: int) -> str:
    return f"{seconds // 60}:{seconds % 60:02}"


def day(moment: datetime) -> str:
    return f"{moment.month}/{moment.day}/{moment.year}"


def shuffled(tracks: list[str]) -> list[str]:
    places = sorted(range(len(tracks)), key=lambda at: hashlib.sha256(f"{at} {' '.join(tracks)}".encode()).digest())
    return [tracks[at] for at in places]


def snapshot(playlist: dict) -> str:
    return hashlib.sha256(json.dumps(playlist, sort_keys=True).encode()).hexdigest()[:32]


class SpotifyMusic(App):
    def check_state(self) -> None:
        if wrong := problem(DATA, self.state, "the data", {}):
            raise ValueError(wrong)
        self.now = datetime.combine(self.today, time(), UTC)
        self.items = {kind: {item["id"]: item for item in self.state.get(name, [])} for kind, name in KINDS.items()}
        self.devices = {device["id"]: device for device in self.state.get("devices", [])}
        ids = [item["id"] for name in (*KINDS.values(), "devices") for item in self.state.get(name, [])]
        if len(set(ids)) != len(ids):
            raise ValueError("an id is there twice")
        player = self.state.get("player", {})
        for name, kind, used in (
            ("albums", "artist", [artist for album in self.state["albums"] for artist in album["artists"]]), ("tracks", "artist", [artist for track in self.state["tracks"] for artist in track["artists"]]),
            ("tracks", "album", [track["album"] for track in self.state["tracks"]]), ("playlists", "track", [track for playlist in self.state.get("playlists", []) for track in playlist["tracks"]]),
            ("saved_tracks", "track", [saved["track"] for saved in self.state.get("saved_tracks", [])]), ("saved_albums", "album", self.state.get("saved_albums", [])),
            ("followed_artists", "artist", self.state.get("followed_artists", [])), ("recently_played", "track", [played["track"] for played in self.state.get("recently_played", [])]),
            ("player", "track", [*([player["track"]] if "track" in player else []), *(track for field in ("past", "rest", "queue") for track in player.get(field, []))]),
        ):
            if unknown := set(used) - set(self.items[kind]):
                raise ValueError(f"{name}: no such {kind} in the data: {sorted(unknown)}")
            if name in ("saved_tracks", "saved_albums", "followed_artists") and len(set(used)) != len(used):
                raise ValueError(f"{name}: one is there twice")
        for album in self.state["albums"]:
            if not re.fullmatch("[0-9]{4}-[0-9]{2}-[0-9]{2}", album["release_date"]) or date.fromisoformat(album["release_date"]) > self.today:
                raise ValueError(f"albums: {album['id']}: release_date: must be as 1975-11-21, and not after the run's date")
        for moment in [saved["added_at"] for saved in self.state.get("saved_tracks", [])] + [played["played_at"] for played in self.state.get("recently_played", [])]:
            if datetime.fromisoformat(moment) > self.now:
                raise ValueError(f"{moment} is after the start of the run's date")
        for playlist in self.state.get("playlists", []):
            if playlist["public"] and playlist.get("collaborative"):
                raise ValueError(f"playlists: {playlist['id']}: is both public and collaborative")
            if playlist.get("owner") == self.state["user"]["name"]:
                raise ValueError(f"playlists: {playlist['id']}: owner: leave it out for the user's own")
        self.check_player(player)

    def check_player(self, player: dict) -> None:
        if player.get("device", next(iter(self.devices), None)) not in {*self.devices, None}:
            raise ValueError("player: device: is not in devices")
        if player.get("playing") and not {"device", "track"} <= set(player):
            raise ValueError("player: only a track on a device is playing")
        if "track" not in player and any(player.get(field) for field in ("progress", "context", "past", "rest", "queued")):
            raise ValueError("player: progress, context, past, rest and queued are of a track")
        if "track" in player and player.get("progress", 0) > self.items["track"][player["track"]]["seconds"]:
            raise ValueError("player: progress: is more than the track's length")
        if "context" in player:
            kind, _, key = player["context"].partition(":")
            if kind not in ("album", "artist", "playlist") or key not in self.items[kind] or not {"past", "rest"} <= set(player):
                raise ValueError("player: context: must be album:, artist: or playlist: and an id in the data, and past and rest say what is before and after the track")

    def normalize_arguments(self, tool: dict, arguments: dict) -> dict:
        kept = (*tool["inputSchema"].get("required", []), *(["description"] if tool["name"] == "updatePlaylist" else []))
        return {key: value for key, value in arguments.items() if value is not None and value not in ("", []) or key in kept and (value is not None or key != "description")}

    # The catalogue and what the account may see.

    def get(self, kind: str, key: str, uris: bool = False) -> dict:
        """The item of a Spotify ID, or, with ``uris``, of its URI."""
        if match := re.fullmatch(r"spotify:(\w+):(.*)", key, re.DOTALL):
            if match[1] in ("episode", "show"):
                raise Refused("Podcasts are not supported, only tracks")
            if not uris:
                raise Refused(f"{json.dumps(key, ensure_ascii=False)} is a URI: pass the {kind}'s ID alone, the part after the last colon")
            if match[1] != kind:
                raise Refused(f"{key} is not a {kind}")
            key = match[2]
        item = self.items[kind].get(key)
        if item is None or kind == "playlist" and not self.opens(item):
            raise Refused(f"404 Not Found: there is no {kind} with the ID {json.dumps(key, ensure_ascii=False)}")
        return item

    @staticmethod
    def opens(playlist: dict) -> bool:
        return "owner" not in playlist or playlist["public"] or playlist["in_library"]

    def tracks_of(self, kind: str, key: str) -> list[str]:
        if kind == "playlist":
            return list(self.items["playlist"][key]["tracks"])
        return [track["id"] for track in self.state["tracks"] if (track["album"] == key if kind == "album" else key in track["artists"])]

    def readable(self, playlist: dict) -> dict:
        if playlist.get("owner") == SPOTIFY:
            raise Refused("404 Not Found: Spotify does not give the tracks of its own playlists")
        return playlist

    def editable(self, key: str, details: bool = False) -> dict:
        playlist = self.get("playlist", key)
        if "owner" in playlist and (details or not playlist.get("collaborative")):
            raise Refused(f"403 Forbidden: this playlist belongs to {playlist['owner']}, and only its owner can change {'its details' if details else 'it, since it is not collaborative'}")
        return playlist

    def by(self, item: dict) -> str:
        return ", ".join(self.items["artist"][artist]["name"] for artist in item["artists"])

    def line(self, at: int, key: str, album: bool = False, explicit: bool = True, isrc: bool = True) -> str:
        track = self.items["track"][key]
        mark, of = " [E]" if explicit and track.get("explicit") else "", f" [{self.items['album'][track['album']]['name']}]" if album else ""
        return f'{at}. "{track["name"]}"{mark} by {self.by(track)}{of} ({lasts(track["seconds"])}) - ID: {key}{self.isrc(track) if isrc else ""}'

    @staticmethod
    def isrc(track: dict) -> str:
        return f" - ISRC: {track['isrc']}" if "isrc" in track else ""

    @staticmethod
    def page(items: list, limit: float, offset: float, what: str) -> tuple[list, int]:
        """The page asked for and where it begins, empty when there are no items at all."""
        limit, offset = whole(limit=limit, offset=offset)
        if items and offset >= len(items):
            raise Refused(f"there is nothing at offset {offset}: {what} {len(items)} in total")
        return items[offset:offset + limit], offset

    def matches(self, kind: str, item: dict, filters: list[tuple[str, str]]) -> bool:
        artists = [item] if kind == "artist" else [self.items["artist"][artist] for artist in item.get("artists", [])]
        album = item if kind == "album" else self.items["album"].get(item.get("album"))
        for name, value in filters:
            if name == "year":
                years = value.split("-")
                fits = years[0] <= album["release_date"][:4] <= years[-1]
            elif name == "isrc":
                fits = item.get("isrc", "").casefold() == value.strip('"').casefold()
            else:
                texts = {"track": [item["name"]], "artist": [artist["name"] for artist in artists], "album": [album["name"]] if album else [], "genre": [genre for artist in artists for genre in artist.get("genres", [])]}
                fits = has(value, *texts[name])
            if not fits:
                return False
        return True

    @says("searching", False)
    def searchSpotify(self, query: str, type: str, limit: float = 10, offset: float = 0) -> str:
        if type in ("episode", "show"):
            raise Refused("Podcasts are not supported: type must be track, album, artist or playlist")
        limit, offset = whole(limit=limit, offset=offset)
        if limit + offset > 1000:
            raise Refused("400 Bad Request: limit and offset together cannot exceed 1000")
        filters = [(name.lower(), value) for name, value in FILTER.findall(query)]
        for name, value in filters:
            if name not in FILTERS[type]:
                raise Refused(f"The filter {name}: is not supported for type {type}, which takes {', '.join(f'{known}:' for known in FILTERS[type]) or 'none'}")
            if name == "year" and not re.fullmatch("[0-9]{4}(-[0-9]{4})?", value, re.ASCII) or not re.search(r"\w", value):
                raise Refused(f"The filter {name}: needs a value right after the colon, as {'year:1990 or year:1990-1999' if name == 'year' else f'{name}:word or {name}:' + chr(34) + 'two words' + chr(34)}")
        text = FILTER.sub(" ", query)
        if not re.search(r"\w", query):
            raise Refused("400 Bad Request: No search query")
        found = []
        for item in self.state.get(KINDS[type], []):
            if type == "playlist" and not item["public"] or not self.matches(type, item, filters):
                continue
            texts = [item["name"]]
            if type == "playlist":
                texts += [item.get("description", ""), item.get("owner", self.state["user"]["name"])]
            elif type != "artist":
                texts += [self.by(item)] + ([self.items["album"][item["album"]]["name"]] if type == "track" else [])
            score = hits(text, *texts)
            if score or not re.search(r"\w", text):
                found.append((score, item))
        found.sort(key=lambda pair: -pair[0])
        lines = []
        for at, (_, item) in enumerate(found[offset:offset + limit], 1):
            if type == "track":
                lines.append(self.line(at, item["id"], album=True))
            elif type == "album":
                lines.append(f'{at}. "{item["name"]}" by {self.by(item)} - ID: {item["id"]}')
            elif type == "artist":
                lines.append(f"{at}. {item['name']} - ID: {item['id']}")
            else:
                lines.append(f'{at}. "{item["name"]} ({item.get("description") or "No description"} tracks)" by {item.get("owner", self.state["user"]["name"])} - ID: {item["id"]}')
        if not lines:
            note = f" at offset {offset} ({len(found)} in total)" if found else " (private playlists are not searched; getMyPlaylists lists those in your library)" if type == "playlist" else ""
            return f'No {type} results found for "{query}"{note}'
        return f'# Search results for "{query}" (type: {type})\n\n' + "\n".join(lines)

    @says("getting albums", False)
    def getAlbums(self, albumIds: str | list | None = None, ids: str | list | None = None) -> str:
        asked = one(albumIds, ids, "albumIds and ids")
        if not asked:
            raise ToolError("Error: albumIds is required", flagged=False)
        albums = [self.get("album", key) for key in ([asked] if isinstance(asked, str) else asked)]
        if len(albums) == 1:
            [album] = albums
            return (
                f'# Album Details\n\n**Name**: "{album["name"]}"\n**Artists**: {self.by(album)}\n**Release Date**: {album["release_date"]}\n**Type**: {album["type"]}\n'
                f"**Total Tracks**: {len(self.tracks_of('album', album['id']))}\n**ID**: {album['id']}"
            )
        return "# Multiple Albums\n\n" + "\n".join(
            f'{at}. "{album["name"]}" by {self.by(album)} ({album["release_date"]}) - {len(self.tracks_of("album", album["id"]))} tracks - ID: {album["id"]}' for at, album in enumerate(albums, 1)
        )

    @says("getting album tracks", False)
    def getAlbumTracks(self, albumId: str, album_id: str | None = None, limit: float = 20, offset: float = 0) -> str:
        tracks = self.tracks_of("album", self.get("album", one(albumId, album_id, "albumId and album_id") or "")["id"])
        shown, offset = self.page(tracks, limit, offset, "the album has")
        if not shown:
            return "No tracks found in this album"
        return f"# Album Tracks ({offset + 1}-{offset + len(shown)} of {len(tracks)})\n\n" + "\n".join(self.line(at, key, isrc=False) for at, key in enumerate(shown, offset + 1))

    # The library.

    @says("getting playlists", True)
    def getMyPlaylists(self, limit: float = 50, offset: float = 0) -> str:
        mine = [playlist for playlist in self.state.get("playlists", []) if playlist["in_library"]]
        shown, offset = self.page(mine, limit, offset, "you have")
        if not shown:
            return "You don't have any playlists on Spotify"
        return f"# Your Spotify Playlists ({offset + 1}-{offset + len(shown)} of {len(mine)})\n\n" + "\n".join(
            f'{at}. "{playlist["name"]}" ({len(playlist["tracks"])} tracks) - ID: {playlist["id"]}' for at, playlist in enumerate(shown, offset + 1)
        )

    @says("getting saved tracks", True)
    def getUsersSavedTracks(self, limit: float = 50, offset: float = 0) -> str:
        saved = sorted(self.state.get("saved_tracks", []), key=lambda item: item["added_at"], reverse=True)
        shown, offset = self.page(saved, limit, offset, "you have")
        if not shown:
            return "You don't have any saved tracks in your Liked Songs"
        return f"# Your Liked Songs ({offset + 1}-{offset + len(shown)} of {len(saved)})\n\n" + "\n".join(
            f"{self.line(at, item['track'], explicit=False)} - Added: {day(datetime.fromisoformat(item['added_at']))}" for at, item in enumerate(shown, offset + 1)
        )

    @says("saving tracks", True)
    def saveTracksToLibrary(self, trackIds: list) -> str:
        saved = self.state.setdefault("saved_tracks", [])
        keys = [self.get("track", key)["id"] for key in dict.fromkeys(trackIds)]
        have = {item["track"] for item in saved}
        # The first of them is shown first.
        saved[:0] = [{"track": key, "added_at": self.now.strftime("%Y-%m-%dT%H:%M:%SZ")} for key in keys if key not in have]
        return f"Successfully saved {several(len(keys), 'track')} to your Liked Songs"

    @says("removing tracks from Liked Songs", False)
    def removeUsersSavedTracks(self, trackIds: list) -> str:
        if not trackIds:
            raise ToolError("Error: No track IDs provided", flagged=False)
        saved, keys = self.state.get("saved_tracks", []), [self.get("track", key)["id"] for key in dict.fromkeys(trackIds)]
        self.there(keys, [item["track"] for item in saved], "your Liked Songs")
        saved[:] = [item for item in saved if item["track"] not in keys]
        return f"Successfully removed {several(len(keys), 'track')} from your Liked Songs"

    @staticmethod
    def there(keys: list, held: list, where: str) -> None:
        if missing := [key for key in keys if key not in held]:
            raise Refused(f"Nothing was removed, since these are not in {where}: {', '.join(missing)}")

    @says("checking saved tracks", True)
    def checkUsersSavedTracks(self, trackIds: list) -> str:
        saved = {item["track"] for item in self.state.get("saved_tracks", [])}
        return "# Liked Songs Status\n\n" + "\n".join(f"{at}. {key}: {'Saved' if self.get('track', key)['id'] in saved else 'Not saved'}" for at, key in enumerate(trackIds, 1))

    @says("changing saved albums", False)
    def saveOrRemoveAlbumForUser(self, albumIds: list, action: str) -> str:
        if not albumIds:
            raise ToolError("Error: No album IDs provided", flagged=False)
        saved, keys = self.state.setdefault("saved_albums", []), [self.get("album", key)["id"] for key in dict.fromkeys(albumIds)]
        if action == "save":
            saved += [key for key in keys if key not in saved]
            return f"Successfully saved {several(len(keys), 'album')} to your library"
        self.there(keys, saved, "your library")
        saved[:] = [key for key in saved if key not in keys]
        return f"Successfully removed {several(len(keys), 'album')} from your library"

    @says("checking saved albums", False)
    def checkUsersSavedAlbums(self, albumIds: list) -> str:
        if not albumIds:
            raise ToolError("Error: No album IDs provided", flagged=False)
        saved = self.state.get("saved_albums", [])
        return "# Album Save Status\n\n" + "\n".join(f"{at}. {key}: {'Saved' if self.get('album', key)['id'] in saved else 'Not saved'}" for at, key in enumerate(albumIds, 1))

    @says("getting followed artists", True)
    def getFollowedArtists(self, limit: float = 20, after: str | None = None) -> str:
        followed, [limit] = self.state.get("followed_artists", []), whole(limit=limit)
        if after and after not in followed:
            raise Refused(f"after: {json.dumps(after, ensure_ascii=False)} is not the ID of an artist you follow")
        start = followed.index(after) + 1 if after else 0
        shown = followed[start:start + limit]
        if not shown:
            return "No followed artists found." if not after else "No more followed artists: that was the last one."
        lines = []
        for at, artist in enumerate((self.items["artist"][key] for key in shown), 1):
            genres = f" - Genres: {', '.join(artist['genres'][:3])}" if artist.get("genres") else ""
            lines.append(f"{at}. {artist['name']}{genres} - ID: {artist['id']}")
        more = f'\n\nMore available — pass after: "{shown[-1]}" for the next page.' if start + limit < len(followed) else ""
        return f"# Followed Artists ({len(shown)} of {len(followed)})\n\n" + "\n".join(lines) + more

    @says("getting recently played tracks", True)
    def getRecentlyPlayed(self, limit: float = 50) -> str:
        [limit], played = whole(limit=limit), sorted(self.state.get("recently_played", []), key=lambda item: item["played_at"], reverse=True)
        if not played:
            return "You don't have any recently played tracks on Spotify"
        lines = []
        for at, item in enumerate(played[:limit], 1):
            when = datetime.fromisoformat(item["played_at"])
            lines.append(f"{self.line(at, item['track'], explicit=False)} - Played at: {day(when)}, {when.hour % 12 or 12}:{when:%M:%S} {'AM' if when.hour < 12 else 'PM'}")
        return "# Recently Played Tracks\n\n" + "\n".join(lines)

    # Playlists.

    @says("getting playlist", False)
    def getPlaylist(self, playlistId: str) -> str:
        playlist = self.get("playlist", playlistId)
        about = f"\n**Description**: {playlist['description']}" if playlist.get("description") else ""
        return (
            f'# Playlist: "{playlist["name"]}"\n\n**Owner**: {playlist.get("owner", self.state["user"]["name"])}\n**Tracks**: {len(playlist["tracks"])}\n'
            f"**Visibility**: {'Public' if playlist['public'] else 'Private'}{' | Collaborative' if playlist.get('collaborative') else ''}{about}\n"
            f"**ID**: {playlist['id']}\n**URL**: https://open.spotify.com/playlist/{playlist['id']}"
        )

    @says("getting playlist tracks", True)
    def getPlaylistTracks(self, playlistId: str, limit: float = 50, offset: float = 0) -> str:
        tracks = self.readable(self.get("playlist", playlistId))["tracks"]
        shown, offset = self.page(tracks, limit, offset, "the playlist has")
        if not shown:
            return "This playlist doesn't have any tracks"
        return f"# Tracks in Playlist ({offset + 1}-{offset + len(shown)} of {len(tracks)})\n\n" + "\n".join(self.line(at, key) for at, key in enumerate(shown, offset + 1))

    @says("creating playlist", False)
    def createPlaylist(self, name: str, description: str = "", public: bool = False) -> str:
        name, key = named(name), None
        while key is None or any(key in items for items in self.items.values()):
            digest = hashlib.sha256(f"playlist {self.new_number()}".encode()).digest()
            key = "".join((string.digits + string.ascii_letters)[byte % 62] for byte in digest[:22])
        about = {} if blank(description) else {"description": description}
        self.state.setdefault("playlists", []).insert(0, {"id": key, "name": name, **about, "public": public, "in_library": True, "tracks": []})
        return f'Successfully created playlist "{name}"\nPlaylist ID: {key}\nPlaylist URL: https://open.spotify.com/playlist/{key}\nVisibility: {"Public" if public else "Private"}'

    @says("updating playlist", False)
    def updatePlaylist(self, playlistId: str, **changes) -> str:
        if not changes:
            raise ToolError("Error: At least one field to update must be provided (name, description, public, collaborative)", flagged=False)
        playlist = self.editable(playlistId, details=True)
        if "name" in changes:
            changes["name"] = named(changes["name"])
        after = playlist | changes
        if after["public"] and after.get("collaborative"):
            raise Refused("403 Forbidden: a collaborative playlist cannot be public: pass public and collaborative together, one of them false")
        playlist.update(changes)
        return f"Successfully updated playlist (ID: {playlistId})\nFields updated: {', '.join(field for field in ('name', 'description', 'public', 'collaborative') if field in changes)}"

    @says("adding items to playlist", False)
    def addTracksToPlaylist(self, playlistId: str, trackIds: list, position: float | None = None) -> str:
        if not trackIds:
            raise ToolError("Error: No IDs provided", flagged=False)
        playlist = self.editable(playlistId)
        if len(trackIds) > MOST:
            raise Refused(f"400 Bad Request: at most {MOST} tracks can be added in one request, not {len(trackIds)}")
        [at] = whole(position=len(playlist["tracks"]) if position is None else position)
        if at > len(playlist["tracks"]):
            raise Refused(f"400 Bad Request: position {at} is out of bounds: the playlist has {several(len(playlist['tracks']), 'track')}")
        playlist["tracks"][at:at] = [self.get("track", key, uris=True)["id"] for key in trackIds]
        return f"Successfully added {several(len(trackIds), 'item')} to playlist (ID: {playlistId})"

    @says("removing tracks from playlist", False)
    def removeTracksFromPlaylist(self, playlistId: str, trackIds: list, snapshotId: str | None = None) -> str:
        playlist = self.editable(playlistId)
        if snapshotId and snapshotId != snapshot(playlist):
            raise Refused("400 Bad Request: snapshotId is not the playlist's current version: leave it out")
        keys = list(dict.fromkeys(self.get("track", key, uris=True)["id"] for key in trackIds))
        self.there(keys, playlist["tracks"], "the playlist")
        before = len(playlist["tracks"])
        playlist["tracks"][:] = [track for track in playlist["tracks"] if track not in keys]
        gone = before - len(playlist["tracks"])
        copies = f"\nSome were in it more than once: every copy was removed, {gone} items in all" if gone > len(keys) else ""
        return f"Successfully removed {several(len(keys), 'track')} from playlist (ID: {playlistId}){copies}"

    @says("replacing playlist items", False)
    def replacePlaylistItems(self, playlistId: str, trackIds: list) -> str:
        playlist = self.editable(playlistId)
        playlist["tracks"][:] = [self.get("track", key, uris=True)["id"] for key in trackIds]
        return f"Successfully replaced playlist contents with {several(len(trackIds), 'track')} (snapshot: {snapshot(playlist)})"

    @says("unfollowing playlist", False)
    def unfollowPlaylist(self, playlistId: str) -> str:
        playlist = self.get("playlist", playlistId)
        if not playlist["in_library"]:
            raise Refused("This playlist is not in your library")
        playlist["in_library"] = False
        return f"Successfully unfollowed playlist (ID: {playlistId})"

    # Playback.

    @property
    def player(self) -> dict:
        return self.state.get("player", {})

    def command(self, device: str | None, other: bool = False, start: bool = False) -> dict:
        """The player, to change it by a command to ``device``, or to the active one. ``other``: to any device. ``start``: with none
        active, it goes to the first device, as the connector does, and the device it goes to becomes the active one."""
        if not self.state["user"]["premium"]:
            raise Refused("403 Forbidden: Player command failed: Premium required")
        if start and not self.devices:
            raise Refused("No Spotify devices found. Open Spotify on any device first.")
        active = self.player.get("device")
        target = device or active or (next(iter(self.devices)) if start else None)
        if target is None:
            raise Refused("404 Not Found: Player command failed: No active device found. transferPlayback makes one of getAvailableDevices active")
        if target not in self.devices:
            raise Refused(f"404 Not Found: Device not found: {json.dumps(target, ensure_ascii=False)}. getAvailableDevices lists the devices")
        if self.devices[target].get("restricted"):
            raise Refused(f"403 Forbidden: Player command failed: the device {self.devices[target]['name']} is restricted and takes no commands")
        if target != active and not (other or start):
            raise Refused(f"404 Not Found: Player command failed: {self.devices[target]['name']} is not the active device. Leave deviceId out for the active one")
        player = self.state.setdefault("player", {})
        if start:
            player["device"] = target
        return player

    def moved(self, before: str | None) -> str:
        device = self.devices[self.player["device"]]
        return "" if device["id"] == before else f" (on {device['name']}, now the active device)"

    def loaded(self, player: dict) -> dict:
        if "track" not in player:
            raise Refused("403 Forbidden: Player command failed: nothing is loaded to play")
        return player

    @staticmethod
    def load(player: dict, track: str, past: list, rest: list, queued: bool = False) -> None:
        player.update({"track": track, "progress": 0, "past": past, "rest": rest, "queued": queued})

    def advance(self, player: dict) -> None:
        """To the next track: the queue's, the context's, or at its end its first."""
        past, rest = player.get("past", []), player.get("rest", [])
        done = past + ([player["track"]] if "track" in player and not player.get("queued") else [])
        if player.get("queue"):
            self.load(player, player["queue"].pop(0), done, rest, queued=True)
        elif rest:
            self.load(player, rest[0], done, rest[1:])
        elif done:
            self.load(player, done[0], [], done[1:])
            player["playing"] = player.get("repeat") == "context"
        else:
            player.update({"progress": 0, "playing": False})

    def upcoming(self) -> list[str]:
        player = self.player
        again = player.get("past", []) + ([player["track"]] if "track" in player and not player.get("queued") else []) if player.get("repeat") == "context" else []
        return player.get("queue", []) + player.get("rest", []) + again

    @says("getting current track", False)
    def getNowPlaying(self) -> str:
        player = self.player
        if not {"device", "track"} <= set(player):
            return "Nothing is currently playing on Spotify"
        track, device = self.items["track"][player["track"]], self.devices[player["device"]]
        code = f"**ISRC**: {track['isrc']}\n" if "isrc" in track else ""
        return (
            f'# Currently {"Playing" if player.get("playing") else "Paused"}\n\n**Track**: "{track["name"]}"\n**Artist**: {self.by(track)}\n**Album**: {self.items["album"][track["album"]]["name"]}\n'
            f"**Progress**: {lasts(player.get('progress', 0))} / {lasts(track['seconds'])}\n**ID**: {track['id']}\n{code}\n"
            f"**Device**: {device['name']} ({device['type']})\n**Volume**: {self.volume(device)}\n**Shuffle**: {'On' if player.get('shuffle') else 'Off'} | **Repeat**: {player.get('repeat', 'off')}"
        )

    @staticmethod
    def volume(device: dict) -> str:
        return f"{device['volume']}%" if "volume" in device else "N/A"

    @says("fetching queue", False)
    def getQueue(self, limit: float = 10) -> str:
        [limit], player, coming = whole(limit=limit), self.player, self.upcoming()
        now = "Nothing is currently playing"
        if "track" in player:
            track = self.items["track"][player["track"]]
            now = f'Currently {"Playing" if player.get("playing") else "Paused"}: "{track["name"]}" by {self.by(track)} ({lasts(track["seconds"])}){self.isrc(track)}'
        if not coming:
            return f"# Spotify Queue\n\n{now}\n\nNo upcoming items in the queue"
        shown = coming[:limit]
        more = f"\n\n{len(coming) - len(shown)} more after these" if len(coming) > len(shown) else ""
        return f"# Spotify Queue\n\n{now}\n\nNext {len(shown)} in queue:\n\n" + "\n".join(self.line(at, key, explicit=False) for at, key in enumerate(shown, 1)) + more

    @says("getting available devices", False)
    def getAvailableDevices(self) -> str:
        if not self.devices:
            return "No available devices found. Make sure Spotify is open on at least one device."
        return "# Available Spotify Devices\n\n" + "\n\n".join(
            f"{at}. {device['name']} ({device['type']}){' (Restricted)' if device.get('restricted') else ''}\n"
            f"   Status: {'▶ Active' if key == self.player.get('device') else '○ Inactive'} | Volume: {self.volume(device)} | ID: {key}" for at, (key, device) in enumerate(self.devices.items(), 1)
        )

    @says("playing music", False)
    def playMusic(self, uri: str | None = None, context_uri: str | None = None, type: str | None = None, id: str | None = None, deviceId: str | None = None, device_id: str | None = None, offset: float | None = None) -> str:
        what = one(uri, context_uri, "uri and context_uri")
        device = one(deviceId, device_id, "deviceId and device_id")
        if not what and not (type and id):
            raise ToolError('Error: Must provide a "uri" (e.g. spotify:track:xxx) or both "type" and "id"', flagged=False)
        what = what or f"spotify:{type}:{id}"
        kind, key = match.groups() if (match := re.fullmatch(r"spotify:(\w+):(\w+)", what)) else ("", "")
        if kind in ("episode", "show"):
            raise Refused("Podcasts are not supported, only music")
        if kind not in KINDS:
            raise Refused(f"400 Bad Request: Invalid URI {json.dumps(what, ensure_ascii=False)}: it is spotify:track:ID, or album, artist or playlist instead of track")
        if type and type != kind or id and id != key:
            raise Refused("uri and type or id name two different things: pass uri alone")
        self.get(kind, key)
        if offset is not None and kind in ("track", "artist"):
            raise Refused("400 Bad Request: offset is only for an album or a playlist")
        tracks = [key] if kind == "track" else self.tracks_of(kind, key)
        [at] = whole(offset=offset or 0)
        if not 0 <= at < len(tracks):
            raise Refused(f"400 Bad Request: this {kind} has {several(len(tracks), 'track')}: there is none at offset {at}")
        before = self.player.get("device")
        player = self.command(device, start=True)
        player.pop("context", None)
        if kind != "track":
            player["context"] = f"{kind}:{key}"
        if player.get("shuffle"):
            others = shuffled(tracks if offset is None else tracks[:at] + tracks[at + 1:])
            self.load(player, *((others[0], [], others[1:]) if offset is None else (tracks[at], [], others)))
        else:
            self.load(player, tracks[at], tracks[:at], tracks[at + 1:])
        player["playing"] = True
        return f"Now playing: {what}{self.moved(before)}"

    @says("pausing playback", True)
    def pausePlayback(self, deviceId: str | None = None) -> str:
        self.loaded(self.command(deviceId))["playing"] = False
        return "Playback paused"

    @says("resuming playback", False)
    def resumePlayback(self, deviceId: str | None = None) -> str:
        before = self.player.get("device")
        player = self.command(deviceId, start=True)
        if "track" not in player and player.get("queue"):
            self.advance(player)
        self.loaded(player)["playing"] = True
        return f"Playback resumed{self.moved(before)}"

    @says("skipping to next track", True)
    def skipToNext(self, deviceId: str | None = None) -> str:
        player = self.command(deviceId)
        if not player.get("queue"):
            self.loaded(player)
        player["playing"] = True
        self.advance(player)
        return "Skipped to next track" + ("" if player["playing"] else ". That was the last one: playback has stopped")

    @says("skipping to previous track", True)
    def skipToPrevious(self, deviceId: str | None = None) -> str:
        player = self.loaded(self.command(deviceId))
        past, rest = player.get("past", []), player.get("rest", [])
        if past:
            self.load(player, past[-1], past[:-1], rest if player.get("queued") else [player["track"], *rest])
        player.update({"progress": 0, "playing": True})
        return "Skipped to previous track" if past else "Skipped to previous track: this is the first one, so it starts again"

    @says("reading what to queue", True)
    def addToQueue(self, trackIds: list | None = None, uri: str | None = None, type: str | None = None, id: str | None = None, offset: int = 0, limit: int = MOST, deviceId: str | None = None) -> str:
        if uri:
            if not (match := re.fullmatch("spotify:(track|episode|album|playlist):([A-Za-z0-9]+)", uri)):
                raise ToolError(f"Error: Can't queue {uri}. Spotify can only queue tracks and episodes; albums and playlists are expanded into their tracks. Artists are not supported.")
            type, id = match.groups()
        if trackIds and (type or id):
            raise ToolError("Error: Pass either trackIds or a single uri/type+id, not both")
        if not trackIds and not (type and id):
            raise ToolError("Error: Must provide trackIds, a uri, or both a type and id")
        if type == "episode":
            raise Refused("Podcasts are not supported, only tracks")
        note, what = "", f"spotify:track:{id}"
        if type in ("album", "playlist"):
            self.readable(self.get(type, id))
            every = self.tracks_of(type, id)
            keys = every[offset:offset + limit]
            if not keys:
                raise ToolError(f"Error: No queueable tracks found in this {type}{f' at offset {offset}: it has {len(every)}' if every else ''}.")
            if left := len(every) - offset - len(keys):
                note = f" The {type} has {left} more; call again with offset {offset + len(keys)} to continue."
            what = f"{several(len(keys), 'item')} from {type} {id}"
        elif offset:
            raise Refused("offset is only for an album or a playlist")
        else:
            keys = [self.get("track", key, uris=True)["id"] for key in trackIds or [id]]
            what = several(len(keys), "item") if trackIds else what
        self.command(deviceId).setdefault("queue", []).extend(keys)
        return f"Added {what} to queue.{note}"

    @says("setting volume", False)
    def setVolume(self, volumePercent: float, deviceId: str | None = None) -> str:
        player = self.command(deviceId, other=True)
        device, volume = self.devices[deviceId or player["device"]], int(volumePercent + 0.5)
        if "volume" not in device:
            raise Refused(f"403 Forbidden: Player command failed: Cannot control the volume of {device['name']}")
        device["volume"] = volume
        return f"Volume set to {volume}%"

    @says("setting shuffle", True)
    def setShuffle(self, state: bool, deviceId: str | None = None) -> str:
        player = self.command(deviceId)
        if state != player.get("shuffle", False) and "context" in player:
            past, last = player["past"], player["track"]
            if player.get("queued"):
                last = past[-1] if past else None
            if state:
                before = past[:-1] if player.get("queued") else past
                player.update({"past": past[-1:] if player.get("queued") else [], "rest": shuffled(before + player["rest"])})
            else:
                tracks = self.tracks_of(*player["context"].split(":"))
                at = tracks.index(last) if last in tracks else -1
                player.update({"past": tracks[:at + 1] if player.get("queued") else tracks[:max(at, 0)], "rest": tracks[at + 1:]})
        player["shuffle"] = state
        return f"Shuffle turned {'on' if state else 'off'}"

    @says("setting repeat mode", True)
    def setRepeat(self, state: str, deviceId: str | None = None) -> str:
        self.command(deviceId)["repeat"] = state
        return f"Repeat mode set to {state}"

    @says("transferring playback", True)
    def transferPlayback(self, deviceId: str, play: bool = False) -> str:
        player = self.command(deviceId, other=True)
        if not deviceId:
            raise Refused("deviceId is empty: getAvailableDevices lists the devices")
        player["device"] = deviceId
        if play:
            self.loaded(player)["playing"] = True
        return f"Transferred playback to {deviceId}"
