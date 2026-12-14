"""Use case 006 of bloom-memory-auditor: the v2 filter code: 256 bits, 4 probes from one MD5 digest, saved little-endian."""

from audit import audit, check_answer

EXPECTED = audit("006")


def check(run):
    return check_answer(run, EXPECTED)
