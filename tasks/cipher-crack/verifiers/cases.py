"""The shift cipher every cipher-crack verifier deciphers its prompt's ciphertext with."""

ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def shift(text: str, places: int) -> str:
    """``text`` with every letter moved on by ``places``; anything else is left alone."""
    moved = []
    for character in text:
        if character in ALPHABET:
            moved.append(ALPHABET[(ALPHABET.index(character) + places) % len(ALPHABET)])
        else:
            moved.append(character)
    return "".join(moved)


def places_of(key: str) -> int:
    """How far ``key`` moves a letter: A is 0, B is 1, and so on."""
    if len(key) != 1 or key not in ALPHABET:
        raise ValueError(f"key must be one letter A to Z, not {key!r}")
    return ALPHABET.index(key)


def decipher(ciphertext: str, key: str) -> str:
    return shift(ciphertext, -places_of(key))
