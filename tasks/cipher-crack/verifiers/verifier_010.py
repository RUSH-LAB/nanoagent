"""Use case 010 of cipher-crack: key W (+22) lowercase ciphertext inside attached chat transcript."""

from pathlib import Path

from cases import decipher
from reply import check_reply

SOURCE = Path(__file__).resolve().parent.parent / "use-cases/files/010/trivia_chat.txt"
RAW = SOURCE.read_text(encoding="utf-8").strip().splitlines()[-1].removeprefix("").strip()
CIPHERTEXT = RAW.upper()
KEY = "W"
EXPECTED = [f"Key: {KEY}", f"Message: {decipher(CIPHERTEXT, KEY)}"]


def check(run):
    return check_reply(run, EXPECTED)
