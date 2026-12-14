"""Use case 006 of cipher-crack: ROT13 symmetric key N inside an attached boarding pass note."""

from pathlib import Path

from cases import decipher
from reply import check_reply

SOURCE = Path(__file__).resolve().parent.parent / "use-cases/files/006/boarding_pass.txt"
RAW = SOURCE.read_text(encoding="utf-8").strip().splitlines()[-1].removeprefix("Footer code: ").strip()
CIPHERTEXT = RAW.upper()
KEY = "N"
EXPECTED = [f"Key: {KEY}", f"Message: {decipher(CIPHERTEXT, KEY)}"]


def check(run):
    return check_reply(run, EXPECTED)
