"""Use case 007 of cipher-crack: identity shift key A (0 places) inside an attached clue card."""

from pathlib import Path

from cases import decipher
from reply import check_reply

SOURCE = Path(__file__).resolve().parent.parent / "use-cases/files/007/hunt_clue.txt"
RAW = SOURCE.read_text(encoding="utf-8").strip().splitlines()[-1].removeprefix("").strip()
CIPHERTEXT = RAW.upper()
KEY = "A"
EXPECTED = [f"Key: {KEY}", f"Message: {decipher(CIPHERTEXT, KEY)}"]


def check(run):
    return check_reply(run, EXPECTED)
