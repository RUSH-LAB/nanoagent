"""The shared solver and check of kw118-ipv4-header: the packet's bytes, from a raw-IP pcap's first record or a pasted
hex stream, decoded by the submission's compute, written as the skill's answer lines."""

import json
import re
import struct
from pathlib import Path

from contract import ComputeInput
from logic import compute

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"


def from_pcap(case: str, name: str) -> str:
    """The captured bytes of the capture's first packet, as hex (a little-endian pcap of raw IP, linktype 101)."""
    data = (FILES / case / name).read_bytes()
    magic, _, _, _, _, _, linktype = struct.unpack("<IHHiIII", data[:24])
    if magic != 0xA1B2C3D4 or linktype != 101:
        raise ValueError(f"{name} is not a little-endian raw-IP pcap")
    captured = struct.unpack("<IIII", data[24:40])[2]
    return data[40:40 + captured].hex()


def lines(packet_hex: str) -> list[str]:
    r = compute(ComputeInput(packet_hex), None)
    if r.error:
        return [f"Error: {r.error}"]
    return ["Error: none", f"Version: {r.version}", f"IHL: {r.ihl}", f"Total length: {r.total_length}",
            f"Identification: {r.identification}", f"Flags: {r.flags}", f"Fragment offset: {r.fragment_offset}",
            f"TTL: {r.ttl}", f"Protocol: {r.protocol}", f"Source: {r.source}", f"Destination: {r.destination}",
            f"Checksum: {'valid' if r.checksum_valid else 'invalid'}"]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_header(run, expected: list[str]) -> dict:
    got = answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "no <answer> block in the final reply"}
    for line, right in zip(got, expected):
        if line != right:
            return {"correct": False, "reason": f"{line!r} should be {right!r}"}
    if len(got) != len(expected):
        return {"correct": False, "reason": f"the answer has {len(got)} lines, not {len(expected)}"}
    return {"correct": True, "reason": "every field and the checksum verdict"}
