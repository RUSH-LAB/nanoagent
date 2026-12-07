"""Checks that each plausible mistake changes at least one case's answer.

    cd tasks/kw118-ipv4-header/verifiers && python3 ../taskgen/mutants.py
"""

import importlib
import sys

sys.path.insert(0, ".")
import header  # noqa: E402

CASES = ["001", "002", "003", "004", "005"]
RIGHT = {n: importlib.import_module(f"verifier_{n}").EXPECTED for n in CASES}
INPUT = {n: importlib.import_module(f"verifier_{n}") for n in CASES}


def packet(n):
    module = INPUT[n]
    return getattr(module, "PASTED", None) or header.from_pcap(n, next(iter(
        __import__("json").load(open(f"../use-cases/{n}.json"))["files"])))


def replace(lines, field, value):
    return [f"{field}: {value}" if line.startswith(f"{field}:") else line for line in lines]


def checksum_base_only(n):
    data = bytes.fromhex(packet(n))
    lines = header.lines(packet(n))
    if lines[0] != "Error: none":
        return lines
    words = sum(int.from_bytes(data[i:i + 2], "big") for i in range(0, 20, 2))
    while words > 0xFFFF:
        words = (words & 0xFFFF) + (words >> 16)
    return replace(lines, "Checksum", "valid" if words == 0xFFFF else "invalid")


MUTANTS = {
    "fragment offset in bytes": lambda n: [replace(header.lines(packet(n)), "Fragment offset",
                                                   int(line.split(": ")[1]) * 8)
                                           for line in header.lines(packet(n)) if line.startswith("Fragment offset")][0]
    if header.lines(packet(n))[0] == "Error: none" else header.lines(packet(n)),
    "checksum over the 20-byte base only": checksum_base_only,
    "reserved flag ignored": lambda n: header.lines(packet(n)[:12] + "%02x" % (int(packet(n)[12:14], 16) & 0x7F) + packet(n)[14:])
    if len(packet(n)) > 14 else header.lines(packet(n)),
    "truncated capture decoded anyway": lambda n: ["Error: none"] if header.lines(packet(n)) == ["Error: truncated"] else header.lines(packet(n)),
    "flags read as the whole top byte": lambda n: replace(header.lines(packet(n)), "Flags", int(packet(n)[12:14], 16))
    if header.lines(packet(n))[0] == "Error: none" else header.lines(packet(n)),
}
failed = False
for name, mutant in MUTANTS.items():
    wrong = [n for n in CASES if mutant(n) != RIGHT[n]]
    print(f"{name}: changes {wrong or 'NOTHING'}")
    failed |= not wrong
raise SystemExit(failed)
