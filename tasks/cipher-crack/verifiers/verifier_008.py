"""Use case 008 of cipher-crack: key R (+17) with apostrophes and exclamation inside attached sticky note."""

from pathlib import Path

from cases import decipher
from reply import check_reply

SOURCE = Path(__file__).resolve().parent.parent / "use-cases/files/008/boardgame_note.txt"
RAW = SOURCE.read_text(encoding="utf-8").strip().splitlines()[-1].removeprefix("").strip()
CIPHERTEXT = RAW.upper()
KEY = "R"
EXPECTED = [f"Key: {KEY}", f"Message: {decipher(CIPHERTEXT, KEY)}"]


def check(run):
    return check_reply(run, EXPECTED)
