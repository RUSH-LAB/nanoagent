"""The student's verifier scanner (submissions/hidden-unicode-scan/verifier/scan.py), with its one import from
checks.py, written, copied in.

A finding is (line, column, code point, category), lines and columns counted from 1 in code points.
"""

import unicodedata

ZERO_WIDTH = "\u200b\u200c\u200d\u2060\ufeff"
BIDI_CONTROL = "\u200e\u200f\u061c\u202a\u202b\u202c\u202d\u202e\u2066\u2067\u2068\u2069"
# Cyrillic а е о р с х у і ј ѕ А В Е К М Н О Р С Т Х, then Greek ο α ν ρ Ο Α Β Ε Ζ Η Ι Κ Μ Ν Ρ Τ Χ Υ.
HOMOGLYPHS = (
    "\u0430\u0435\u043e\u0440\u0441\u0445\u0443\u0456\u0458\u0455"
    "\u0410\u0412\u0415\u041a\u041c\u041d\u041e\u0420\u0421\u0422\u0425"
    "\u03bf\u03b1\u03bd\u03c1"
    "\u039f\u0391\u0392\u0395\u0396\u0397\u0399\u039a\u039c\u039d\u03a1\u03a4\u03a7\u03a5"
)


def written(char):
    """A character's code point as the task writes it."""
    return f"U+{ord(char):04X}"


def is_tag(char):
    return "\U000e0000" <= char <= "\U000e007f"


def tag_letter(char):
    """The ASCII character a tag character spells, or '' for one that spells none."""
    if "\U000e0020" <= char <= "\U000e007e":
        return chr(ord(char) - 0xE0000)
    return ""


def is_letter(char):
    return unicodedata.category(char)[0] == "L"


def mixed_words(line):
    """For each position, whether its character is in a word (a run of letters) holding an ASCII letter."""
    mixed = [False] * len(line)
    start = 0
    while start < len(line):
        if not is_letter(line[start]):
            start += 1
            continue
        end = start
        while end < len(line) and is_letter(line[end]):
            end += 1
        if any("a" <= char <= "z" or "A" <= char <= "Z" for char in line[start:end]):
            for position in range(start, end):
                mixed[position] = True
        start = end
    return mixed


def kind(char, mixed):
    if char in ZERO_WIDTH:
        return "zero_width"
    if char in BIDI_CONTROL:
        return "bidi_control"
    if is_tag(char):
        return "tag"
    if mixed and char in HOMOGLYPHS:
        return "homoglyph"
    return None


def scan(lines):
    """Every finding of the document ``lines``, and the text each run of tag characters spells."""
    findings = []
    messages = []
    for number, line in enumerate(lines, start=1):
        mixed = mixed_words(line)
        spelled = None  # the letters of the run of tag characters going on, if any
        for position, char in enumerate(line):
            found = kind(char, mixed[position])
            if found is not None:
                findings.append((number, position + 1, written(char), found))
            if found == "tag":
                spelled = (spelled or []) + [tag_letter(char)]
            else:
                if spelled and "".join(spelled):
                    messages.append("".join(spelled))
                spelled = None
        if spelled and "".join(spelled):
            messages.append("".join(spelled))
    return findings, messages
