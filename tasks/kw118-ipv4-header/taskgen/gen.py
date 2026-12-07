"""Writes kw118-ipv4-header's capture files: one-packet pcaps of raw IP (LINKTYPE_RAW, as tcpdump writes on a tun
interface), each IP header's checksum filled in unless the case corrupts it.

    python3 gen.py <repo root>
"""

import struct
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]) / "tasks/kw118-ipv4-header/use-cases/files"


def checksum(header: bytes) -> int:
    total = sum(int.from_bytes(header[i:i + 2], "big") for i in range(0, len(header), 2))
    while total > 0xFFFF:
        total = (total & 0xFFFF) + (total >> 16)
    return 0xFFFF - total


def datagram(ihl_words, ident, flags, offset, ttl, proto, src, dst, options=b"", payload=b"", tos=0, bad_checksum=False):
    total = ihl_words * 4 + len(payload)
    header = struct.pack("!BBHHHBBH4s4s", 0x40 | ihl_words, tos, total, ident, (flags << 13) | offset, ttl, proto, 0,
                         bytes(map(int, src.split("."))), bytes(map(int, dst.split(".")))) + options
    value = checksum(header) ^ (0x0101 if bad_checksum else 0)
    return header[:10] + value.to_bytes(2, "big") + header[12:] + payload


def pcap(packet: bytes, snaplen=65535, seconds=1765011600):
    captured = packet[:snaplen]
    return (struct.pack("<IHHiIII", 0xA1B2C3D4, 2, 4, 0, 0, snaplen, 101)
            + struct.pack("<IIII", seconds, 125000, len(captured), len(packet)) + captured)


def write(case, name, data):
    (ROOT / case).mkdir(parents=True, exist_ok=True)
    (ROOT / case / name).write_bytes(data)


# 001: an IGMP report carrying a Router Alert option (IHL 6), checksum right.
write("001", "capture.pcap", pcap(datagram(6, 0x1c46, 0, 0, 1, 2, "10.8.0.6", "224.0.0.22", options=b"\x94\x04\x00\x00",
                                           payload=bytes.fromhex("22000c4100000001") * 3)))
# 003: a TCP SYN with options in a 40-byte header (IHL 10), captured with a 32-byte snap length.
write("003", "vpn_trace.pcap", pcap(datagram(10, 0x7a21, 2, 0, 64, 6, "10.8.0.6", "93.184.215.14",
                                             options=bytes.fromhex("8307040a080006000000000000000000000000000000"[:40]),
                                             payload=bytes.fromhex("c35001bb3b9aca0000000000a002faf0")), snaplen=32))
# 005: the second fragment of a large ICMP echo (more fragments set, offset 185 eight-byte blocks).
write("005", "frag.pcap", pcap(datagram(5, 0x3f1e, 1, 185, 57, 1, "203.0.113.45", "10.8.0.6",
                                        payload=bytes(range(256))[:120])))
