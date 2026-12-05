"""The rules of SKILL.md as code: parse a reference and a raw .bib file into the registered schema and give each raw key
its verdict, real or hallucinated. Every bibtex-hallucination-check verifier computes its EXPECTED with verdicts()."""

import json
import re
import unicodedata
from pathlib import Path

SCHEMA = {
    "article": (("author", "title", "journal", "year"), ("volume", "number", "pages", "month", "doi")),
    "inproceedings": (("author", "title", "booktitle", "year"), ("pages", "publisher", "month", "doi")),
    "book": (("author", "title", "publisher", "year"), ("isbn", "doi")),
    "phdthesis": (("author", "title", "school", "year"), ("month", "doi")),
}
ALIASES = {"conference": "inproceedings"}
MONTHS = ["january", "february", "march", "april", "may", "june", "july", "august", "september", "october", "november", "december"]
MONTH_MACROS = {name[:3]: name.capitalize() for name in MONTHS}
ACCENTS = {"'": "\u0301", "`": "\u0300", "^": "\u0302", '"': "\u0308", "~": "\u0303", "=": "\u0304", ".": "\u0307",
           "c": "\u0327", "v": "\u030c", "u": "\u0306", "H": "\u030b", "k": "\u0328"}


class Unparseable(Exception):
    pass


def chunks(text):
    """The text of each entry: from a line whose first non-blank character is @ up to the next such line."""
    found, current = [], None
    for line in text.splitlines():
        if line.lstrip().startswith("@"):
            if current is not None:
                found.append("\n".join(current))
            current = [line]
        elif current is not None:
            current.append(line)
    if current is not None:
        found.append("\n".join(current))
    return found


def entry_key(chunk):
    match = re.match(r"\s*@\s*[A-Za-z]+\s*\{\s*([^\s,{}]+)\s*,", chunk)
    if not match:
        raise ValueError(f"no key in {chunk[:60]!r}")
    return match.group(1)


def braced(text, i):
    """The content of the braced group opening at text[i], and the index after its closing brace."""
    depth, j = 0, i
    while j < len(text):
        if text[j] == "{":
            depth += 1
        elif text[j] == "}":
            depth -= 1
            if depth == 0:
                return text[i + 1:j], j + 1
        j += 1
    raise Unparseable("unbalanced braces")


def quoted(text, i):
    depth, j = 0, i + 1
    while j < len(text):
        if text[j] == "{":
            depth += 1
        elif text[j] == "}":
            depth -= 1
            if depth < 0:
                raise Unparseable("unbalanced braces in a quoted value")
        elif text[j] == '"' and depth == 0:
            return text[i + 1:j], j + 1
        j += 1
    raise Unparseable("unterminated quoted value")


def skip(text, i):
    while i < len(text) and text[i].isspace():
        i += 1
    return i


def value(text, i, macros):
    """A field value: pieces joined by #, each braced, quoted, a number or a macro name."""
    parts = []
    while True:
        i = skip(text, i)
        if i >= len(text):
            raise Unparseable("the entry ends inside a value")
        if text[i] == "{":
            part, i = braced(text, i)
        elif text[i] == '"':
            part, i = quoted(text, i)
        else:
            match = re.compile(r"[A-Za-z0-9_:.-]+").match(text, i)
            if not match:
                raise Unparseable(f"no value at {text[i:i + 20]!r}")
            word, i = match.group(0), match.end()
            if word.isdigit():
                part = word
            elif word.lower() in macros:
                part = macros[word.lower()]
            else:
                raise Unparseable(f"undefined macro {word!r}")
        parts.append(part)
        i = skip(text, i)
        if i < len(text) and text[i] == "#":
            i += 1
            continue
        return "".join(parts), i


def fields(text, i, macros):
    """The fields of an entry from text[i] (just after the key's comma) to its closing brace, then nothing but blanks."""
    found = {}
    while True:
        i = skip(text, i)
        if i >= len(text):
            raise Unparseable("the entry has no closing brace")
        if text[i] == "}":
            if text[i + 1:].strip():
                raise Unparseable("text after the closing brace")
            return found
        match = re.compile(r"[A-Za-z][A-Za-z0-9_-]*").match(text, i)
        if not match:
            raise Unparseable(f"no field name at {text[i:i + 20]!r}")
        name = match.group(0).lower()
        i = skip(text, match.end())
        if i >= len(text) or text[i] != "=":
            raise Unparseable(f"no = after {name}")
        content, i = value(text, i + 1, macros)
        if name in found:
            raise Unparseable(f"{name} given twice")
        found[name] = content
        i = skip(text, i)
        if i < len(text) and text[i] == ",":
            i += 1
        elif i >= len(text) or text[i] != "}":
            raise Unparseable(f"no comma after {name}")


def read_bib(path):
    """[(key, entry type, {field: raw value}) or (key, None, None) if unparseable], in file order."""
    macros = dict(MONTH_MACROS)
    entries = []
    for chunk in chunks(Path(path).read_text(encoding="utf-8")):
        kind = re.match(r"\s*@\s*([A-Za-z]+)", chunk)
        kind = kind.group(1).lower() if kind else ""
        if kind == "comment":
            continue
        if kind == "string":
            start = chunk.index("{") + 1
            defined = fields(chunk, start, macros)
            if len(defined) != 1:
                raise ValueError(f"a @string defines {len(defined)} names: {chunk!r}")
            macros.update(defined)
            continue
        key = entry_key(chunk)
        try:
            entries.append((key, kind, fields(chunk, chunk.index(",", chunk.index("{")) + 1, macros)))
        except Unparseable:
            entries.append((key, None, None))
    return entries


def delatex(text):
    """LaTeX accents to Unicode letters and \\& to &, in NFC."""
    text = re.sub(r"\\([" + re.escape("'`^\"~=.") + r"])\s*(?:\{([A-Za-z])\}|([A-Za-z]))",
                  lambda m: (m.group(2) or m.group(3)) + ACCENTS[m.group(1)], text)
    text = re.sub(r"\\([cvuHk])(?:\{([A-Za-z])\}|\s+([A-Za-z]))", lambda m: (m.group(2) or m.group(3)) + ACCENTS[m.group(1)], text)
    return unicodedata.normalize("NFC", text.replace("\\&", "&"))


def norm_text(text):
    return " ".join(delatex(text).replace("{", "").replace("}", "").split()).casefold()


def split_top(text, pattern):
    """text split at the matches of pattern that lie outside braces."""
    parts, depth, start, i = [], 0, 0, 0
    while i < len(text):
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
        elif depth == 0:
            match = re.compile(pattern).match(text, i)
            if match and match.end() > i:
                parts.append(text[start:i])
                start = i = match.end()
                continue
        i += 1
    parts.append(text[start:])
    return parts


def family_and_given(name):
    if len(split_top(name, ",")) == 2:
        family, given = split_top(name, ",")
        return family, given
    words = [word for word in split_top(name.strip(), r"\s+") if word]
    cut = len(words) - 1
    while cut > 1 and delatex(words[cut - 1])[:1].islower():
        cut -= 1
    return " ".join(words[cut:]), " ".join(words[:cut])


def initials(given):
    pieces = [piece for piece in re.split(r"[\s.\-]+", norm_text(given)) if piece]
    return tuple(piece[0].upper() for piece in pieces)


def norm_authors(text):
    names = [name.strip() for name in split_top(" ".join(text.split()), r"\s+[aA][nN][dD]\s+")]
    if names[-1].lower() == "others":
        return None
    people = []
    for name in names:
        family, given = family_and_given(name)
        people.append((norm_text(family), initials(given)))
    return tuple(people)


def norm_pages(text):
    parts = re.split(r"\s*[-\u2013\u2014]+\s*", text.strip())
    if len(parts) == 2 and parts[0].isdigit() and parts[1].isdigit() and len(parts[1]) < len(parts[0]):
        parts[1] = parts[0][:len(parts[0]) - len(parts[1])] + parts[1]
    return tuple(parts)


def norm_doi(text):
    return re.sub(r"^(https?://(dx\.)?doi\.org/|doi:)", "", text.strip(), flags=re.I).lower()


def norm_month(text):
    word = norm_text(text)
    if word.isdigit():
        return int(word)
    for number, name in enumerate(MONTHS, 1):
        if word in (name, name[:3]):
            return number
    return word


def norm_number(text):
    word = norm_text(text)
    return int(word) if word.isdigit() else word


NORMALISE = {"author": norm_authors, "pages": norm_pages, "doi": norm_doi, "month": norm_month, "year": norm_number,
             "volume": norm_number, "number": norm_number, "isbn": lambda text: re.sub(r"[\s-]", "", text).upper()}


def record(kind, given):
    """The entry in the schema, (type, {field: normalised value}), or None if it is not in the schema."""
    kind = ALIASES.get(kind, kind)
    if kind not in SCHEMA:
        return None
    required, optional = SCHEMA[kind]
    if any(name not in given for name in required):
        return None
    normalised = {name: NORMALISE.get(name, norm_text)(given[name]) for name in required + optional if name in given}
    if normalised["author"] is None:
        return None
    return kind, normalised


def matches(raw, reference):
    """Every required field equal, and every optional field the raw entry gives equal to the reference's."""
    return raw[0] == reference[0] and all(name in reference[1] and reference[1][name] == got for name, got in raw[1].items())


def verdicts(reference_path, raw_path):
    """The answer's lines, "<key>: real" or "<key>: hallucinated", one per distinct raw key (case ignored), in the
    order of first appearance."""
    references = []
    for key, kind, given in read_bib(reference_path):
        normalised = record(kind, given) if kind else None
        if normalised is None:
            raise ValueError(f"reference entry {key} is not in the schema")
        references.append(normalised)
    raw = read_bib(raw_path)
    counts = {}
    for key, _, _ in raw:
        counts[key.lower()] = counts.get(key.lower(), 0) + 1
    result, seen = [], set()
    for key, kind, given in raw:
        if key.lower() in seen:
            continue
        seen.add(key.lower())
        normalised = record(kind, given) if kind else None
        real = counts[key.lower()] == 1 and normalised is not None and any(matches(normalised, ref) for ref in references)
        result.append(f"{key}: {'real' if real else 'hallucinated'}")
    return result


def answer_lines(run):
    """The nonblank lines, stripped, of the last <answer> ... </answer> block of the final reply; None if there is none."""
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    if not blocks:
        return None
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()]


def check_verdicts(run, expected):
    """Whether the answer's lines are exactly expected, in its order, blanks inside a line ignored."""
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    for got, want in zip(lines, expected):
        if " ".join(got.split()) != want:
            return {"correct": False, "reason": f"the answer has {got!r} where {want!r} belongs"}
    if len(lines) != len(expected):
        return {"correct": False, "reason": f"the answer has {len(lines)} lines, not {len(expected)}"}
    return {"correct": True, "reason": "every key's verdict is right"}


def case_verdicts(case):
    """The answer's lines for use case NNN, from its original files."""
    files = Path(__file__).resolve().parent.parent / "use-cases/files" / case
    return verdicts(files / "reference.bib", files / "raw.bib")
