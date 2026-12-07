"""The student's contract.py, cut to the types the copied solver uses, as plain dataclasses."""

from dataclasses import dataclass
from typing import Annotated


@dataclass
class Event:
    event_id: str
    title: str
    room: str
    speakers: list[str]
    start: Annotated[str, "YYYY-MM-DDTHH:MM:SS followed by Z or an explicit numeric UTC offset"]
    end: str


@dataclass
class Announcement:
    message_id: str
    text: Annotated[str, "One exact announcement sentence; list order is authoritative, including corrections"]
