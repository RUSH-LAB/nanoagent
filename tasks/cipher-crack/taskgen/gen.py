"""Enciphers cipher-crack's five invented messages with the student's cipher, checks no other key gives common English
words, and writes the use cases and verifiers. Run from the repo root."""

import json
import sys
from pathlib import Path

sys.path.insert(0, "tasks/cipher-crack/verifiers")
from cases import ALPHABET, decipher, places_of, shift  # noqa: E402

TASK = Path("tasks/cipher-crack")


def encipher(message, key):
    return shift(message, places_of(key))


COMMON = {"THE", "AND", "TO", "OF", "A", "IN", "IS", "IT", "AT", "ON", "BE", "BY", "OR", "AN", "WE", "HE", "NO", "SO",
          "DO", "GO", "UP", "IF", "MY", "ME", "US", "AS", "FOR", "ARE", "YOU", "NOT", "BUT", "ALL", "CAN", "HAD"}
# case: (key, message, prompt with {cipher} where the ciphertext goes)
CASES = {
    "001": ("K", "LOOK UNDER THE THIRD BENCH FROM THE BRIDGE",
            "The final hint on this geocache page is encrypted, and the cache description says it's a Caesar shift. "
            "Here it is: {cipher}. What does it say?"),
    "002": ("E", "MEET AT THE TREEHOUSE AFTER SCHOOL AND BRING THE FLASHLIGHT",
            "found this note in my son's backpack lol, he and his friends have a secret code. {cipher} can you crack "
            "it?"),
    "003": ("T", "THE CODE IS 4719, TRY THE GREEN DOOR FIRST",
            "We're stuck in round three of our office puzzle hunt. The clue card just says \"Julius would know\" and "
            "then \"{cipher}\". Any idea what it decodes to?"),
    "004": ("D", "THE PARTY IS MOVED TO SATURDAY AT NOON",
            "decode? {cipher}"),
    "005": ("Z", "BRING TWO EXTRA ROPES AND THE OLD MAP",
            "My grandfather used to send my dad letters with lines in a shift cipher, and I just found one in a box. "
            "The line is {cipher}. Could you figure out the key he used and what it says?"),
}
VERIFIER = '''"""Use case {case} of cipher-crack: the ciphertext in the prompt and the one key that turns it into English."""

from cases import decipher
from reply import check_reply

CIPHERTEXT = "{cipher}"
# The key under which the ciphertext reads as English: the one fact code cannot work out from the input.
KEY = "{key}"
EXPECTED = [f"Key: {{KEY}}", f"Message: {{decipher(CIPHERTEXT, KEY)}}"]


def check(run):
    return check_reply(run, EXPECTED)
'''

for case, (key, message, prompt) in CASES.items():
    cipher = encipher(message, key)
    assert decipher(cipher, key) == message
    for other in ALPHABET:
        if other != key:
            words = set(decipher(cipher, other).replace(",", "").replace(".", "").split())
            assert len(words & COMMON) <= 1, (case, other, words & COMMON)
    print(case, key, cipher)
    body = {"prompt": prompt.format(cipher=cipher), "verifier": f"verifiers/verifier_{case}.py"}
    (TASK / "use-cases" / f"{case}.json").write_text(json.dumps(body, indent=2) + "\n", encoding="utf-8")
    (TASK / "verifiers" / f"verifier_{case}.py").write_text(VERIFIER.format(case=case, cipher=cipher, key=key),
                                                            encoding="utf-8")
