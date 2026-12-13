"""The shared solver and check of listening-recap: EXPECTED is computed from the case's own Spotify export files, read
from use-cases/files/, by the skill's rules; the agent's <answer> lines must equal it line for line."""

import datetime
import json
import re
from pathlib import Path

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"
PLAY_MS = 30000


def streams(case: str) -> list[dict]:
    """Every stream in the case's export, from all its Streaming_History_Audio files."""
    out = []
    for path in sorted((FILES / case).glob("Streaming_History_Audio_*.json")):
        out.extend(json.loads(path.read_text(encoding="utf-8")))
    return out


def recap(case: str, first: str, last: str) -> list[str]:
    """The recap's lines for the period from day `first` to day `last` (ISO dates), both inclusive."""
    first_day, last_day = datetime.date.fromisoformat(first), datetime.date.fromisoformat(last)
    total = 0
    artist_ms: dict[str, int] = {}
    song_ms: dict[tuple[str, str], int] = {}
    song_plays: dict[tuple[str, str], int] = {}
    for stream in streams(case):
        day = datetime.date.fromisoformat(stream["ts"][:10])
        track, artist = stream.get("master_metadata_track_name"), stream.get("master_metadata_album_artist_name")
        if not first_day <= day <= last_day or not track or stream.get("incognito_mode"):
            continue
        ms = stream["ms_played"]
        total += ms
        artist_ms[artist] = artist_ms.get(artist, 0) + ms
        song = (track, artist)
        song_ms[song] = song_ms.get(song, 0) + ms
        if ms >= PLAY_MS:
            song_plays[song] = song_plays.get(song, 0) + 1
    lines = [f"Minutes: {total // 60000}"]
    for artist in sorted(artist_ms, key=lambda a: (-artist_ms[a], a))[:5]:
        lines.append(f"Artist: {artist}, {artist_ms[artist] // 60000} min")
    for song in sorted(song_plays, key=lambda s: (-song_plays[s], -song_ms[s], s[0], s[1]))[:5]:
        lines.append(f"Song: {song[0]} by {song[1]}, {song_plays[song]} plays")
    return lines


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_recap(run, expected: list[str]) -> dict:
    got = answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "no <answer> block in the final reply"}
    for line, right in zip(got, expected):
        if line != right:
            return {"correct": False, "reason": f"{line!r} should be {right!r}"}
    if len(got) != len(expected):
        return {"correct": False, "reason": f"the answer has {len(got)} lines, not {len(expected)}"}
    return {"correct": True, "reason": "minutes, top artists and top songs all right"}
