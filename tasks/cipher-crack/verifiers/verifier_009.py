"""Use case 009 of cipher-crack: key G (+6) with parentheses and comma inside attached postcard."""

from pathlib import Path

from cases import decipher
from reply import check_reply

SOURCE = Path(__file__).resolve().parent.parent / "use-cases/files/009/postcard.txt"
RAW = SOURCE.read_text(encoding="utf-8").strip().splitlines()[-1].removeprefix("").strip()
CIPHERTEXT = RAW.upper()
KEY = "G"
EXPECTED = [f"Key: {KEY}", f"Message: {decipher(CIPHERTEXT, KEY)}"]


def check(run):
    return check_reply(run, EXPECTED)
