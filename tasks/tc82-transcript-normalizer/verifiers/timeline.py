"""The merged timeline of a case's exports, as the skill's rules make it, and the check of a run's merged.jsonl."""

import csv
import json
import re
from datetime import UTC, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

CASES = Path(__file__).resolve().parent.parent / "use-cases/files"
ZOOM_START = re.compile(r"GMT(\d{8}-\d{6})")
CUE_TIME = re.compile(r"(\d\d):([0-5]\d):([0-5]\d)\.(\d{3}) --> \d\d:[0-5]\d:[0-5]\d\.\d{3}")
WHATSAPP = re.compile(r"(\d{1,2})/(\d{1,2})/(\d\d), (\d{1,2}):(\d\d) (AM|PM) - (.*)")
DISCORD_DATE = re.compile(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(\.\d+)?[+-]\d\d:\d\d")
STARTED = re.compile(r"# Started: (\d{4}-\d\d-\d\d \d\d:\d\d:\d\d [+-]\d\d:\d\d)")
FIELD = re.compile(r"\[(\d\d):([0-5]\d):([0-5]\d)\] (.*?): (.*)")


def zoom(path: Path) -> list[tuple[str, datetime, str]]:
    start = datetime.strptime(ZOOM_START.match(path.name).group(1), "%Y%m%d-%H%M%S").replace(tzinfo=UTC)
    turns = []
    for block in re.split(r"\n\s*\n", path.read_text(encoding="utf-8-sig").strip())[1:]:
        lines = block.strip().splitlines()
        if lines and lines[0].strip().isdigit():
            lines = lines[1:]
        timing = CUE_TIME.fullmatch(lines[0].strip()) if lines else None
        if not timing or len(lines) < 2 or ": " not in lines[1]:
            continue
        hours, minutes, seconds, millis = map(int, timing.groups())
        name, text = lines[1].split(": ", 1)
        when = start + timedelta(hours=hours, minutes=minutes, seconds=seconds, milliseconds=millis)
        turns.append((name, when, " ".join([text, *lines[2:]])))
    return turns


def whatsapp(path: Path, zone: str) -> list[tuple[str, datetime, str]]:
    messages: list[list] = []  # [name or None for a notice, time, text]
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        found = WHATSAPP.fullmatch(line)
        if not found:
            messages[-1][2] += "\n" + line
            continue
        month, day, year, hour, minute, half, rest = found.groups()
        hour = int(hour) % 12 + (12 if half == "PM" else 0)
        local = datetime(2000 + int(year), int(month), int(day), hour, int(minute), tzinfo=ZoneInfo(zone))
        name, text = rest.split(": ", 1) if ": " in rest else (None, rest)
        messages.append([name, local.astimezone(UTC), text])
    return [(name, when, text) for name, when, text in messages if name is not None and text.strip() != "<Media omitted>"]


def discord(path: Path) -> list[tuple[str, datetime, str]]:
    with open(path, encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))
    return [(row["Author"], datetime.fromisoformat(row["Date"]), row["Content"]) for row in rows if DISCORD_DATE.fullmatch(row["Date"])]


def field(path: Path) -> list[tuple[str, datetime, str]]:
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    (start,) = [datetime.strptime(found.group(1), "%Y-%m-%d %H:%M:%S %z") for line in lines if (found := STARTED.fullmatch(line.strip()))]
    turns = []
    for line in lines:
        if line.startswith("#") or not line.strip():
            continue
        if found := FIELD.fullmatch(line.strip()):
            hours, minutes, seconds, name, text = found.groups()
            turns.append((name, start + timedelta(hours=int(hours), minutes=int(minutes), seconds=int(seconds)), text))
    return turns


def roster(case: str) -> dict[tuple[str, str], str]:
    """{(platform, alias folded), speaker_id}, a blank platform as ''."""
    with open(CASES / case / "speakers.csv", encoding="utf-8-sig", newline="") as file:
        return {(row["platform"].strip(), row["alias"].strip().casefold()): row["speaker_id"].strip() for row in csv.DictReader(file)}


def timeline(case: str, zone: str | None = None) -> list[dict]:
    """The merged turns of case ``case``, its WhatsApp phones set to ``zone``."""
    speakers = roster(case)
    turns = []
    for path in (CASES / case).iterdir():
        if path.name == "speakers.csv":
            continue
        if path.suffix == ".vtt":
            platform, found = "zoom", zoom(path)
        elif path.suffix == ".csv":
            platform, found = "discord", discord(path)
        elif path.name.startswith("WhatsApp Chat"):
            platform, found = "whatsapp", whatsapp(path, zone)
        else:
            platform, found = "field", field(path)
        for position, (name, when, text) in enumerate(found):
            alias = name.strip().casefold()
            speaker = speakers.get((platform, alias)) or speakers.get(("", alias))
            text = " ".join(text.split())
            if speaker and text:
                turns.append(((when.astimezone(UTC).replace(microsecond=0), path.name, position), speaker, text))
    kept, seen = [], set()
    for (when, source, _), speaker, text in sorted(turns):
        if (speaker, when, text) not in seen:
            seen.add((speaker, when, text))
            kept.append({"time": when.strftime("%Y-%m-%dT%H:%M:%SZ"), "speaker": speaker, "source": source, "text": text})
    return kept


def expected(case: str, zone: str | None = None) -> dict[str, str]:
    return {"merged.jsonl": "".join(json.dumps(turn, ensure_ascii=False) + "\n" for turn in timeline(case, zone))}


def check_merged(run, expected: dict[str, str], case: str) -> dict:
    workspace = Path(run) / "workspace"
    for original in sorted((CASES / case).iterdir()):
        left = workspace / original.name
        if not left.is_file() or left.read_bytes() != original.read_bytes():
            return {"correct": False, "reason": f"{original.name} was changed or removed"}
    merged = workspace / "merged.jsonl"
    if not merged.is_file():
        return {"correct": False, "reason": "there is no merged.jsonl"}
    got = [line for line in merged.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
    want = expected["merged.jsonl"].splitlines()
    for number, (line, right) in enumerate(zip(got, want), 1):
        try:
            turn = json.loads(line)
        except json.JSONDecodeError:
            return {"correct": False, "reason": f"line {number} of merged.jsonl is not JSON: {line}"}
        if turn != json.loads(right):
            return {"correct": False, "reason": f"line {number} of merged.jsonl is {line} but should be {right}"}
    if len(got) != len(want):
        return {"correct": False, "reason": f"merged.jsonl has {len(got)} turns, not {len(want)}"}
    return {"correct": True, "reason": f"merged.jsonl holds the {len(want)} turns in order"}
