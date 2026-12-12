"""The rule of SKILL.md as code: a generated entry is real only if the library holds an entry with exactly its content.
Every bibtex-hallucination-check verifier computes its EXPECTED with case_verdicts()."""

import json
import re
from pathlib import Path

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"
HEAD = re.compile(r"@([A-Za-z]+)\s*\{\s*([^\s,{}]+)\s*,")
NAME = re.compile(r"([A-Za-z][A-Za-z0-9_-]*)\s*=\s*")
BARE = re.compile(r"[A-Za-z0-9]+")


def skip(text, i):
    while i < len(text) and text[i].isspace():
        i += 1
    return i


def value(text, i):
    """The text of the value starting at text[i], inside its braces or quotes, and the index after it."""
    if text[i] in "{\"":
        depth, j = 0, i
        while j < len(text):
            if text[j] == "{":
                depth += 1
            elif text[j] == "}":
                depth -= 1
                if depth == 0 and text[i] == "{":
                    return text[i + 1:j], j + 1
            elif text[j] == '"' and depth == 0 and j > i:
                return text[i + 1:j], j + 1
            j += 1
        raise ValueError(f"a value never ends at {text[i:i + 40]!r}")
    match = BARE.match(text, i)
    if not match:
        raise ValueError(f"no value at {text[i:i + 40]!r}")
    return match.group(0), match.end()


def content(kind, fields):
    """What two entries must share to be the same: the type and every field, names in any case, each value with its
    runs of blanks as one space and none at its ends. The citation key and the order of the fields are left out."""
    return kind.lower(), frozenset((name.lower(), " ".join(text.split())) for name, text in fields)


def entries(path):
    """[(key, content)] of a .bib file, in file order."""
    text = Path(path).read_text(encoding="utf-8")
    found, i = [], 0
    while (at := text.find("@", i)) != -1:
        head = HEAD.match(text, at)
        if not head:
            raise ValueError(f"no entry head at {text[at:at + 40]!r} in {path}")
        fields, i = [], head.end()
        while True:
            i = skip(text, i)
            if text[i] == "}":
                i += 1
                break
            name = NAME.match(text, i)
            if not name:
                raise ValueError(f"no field at {text[i:i + 40]!r} in {path}")
            got, i = value(text, name.end())
            fields.append((name.group(1), got))
            i = skip(text, i)
            if text[i] == ",":
                i += 1
            elif text[i] != "}":
                raise ValueError(f"no comma after {name.group(1)} of {head.group(2)} in {path}")
        if len({field.lower() for field, _ in fields}) != len(fields):
            raise ValueError(f"{head.group(2)} gives a field twice in {path}")
        found.append((head.group(2), content(head.group(1), fields)))
    return found


def verdicts(library_path, generated_path):
    """The answer's lines, "<key>: real" or "<key>: hallucinated", one per generated entry in file order."""
    library = {entry for _, entry in entries(library_path)}
    generated = entries(generated_path)
    if len({key for key, _ in generated}) != len(generated):
        raise ValueError(f"{generated_path} repeats a key")
    return [f"{key}: {'real' if entry in library else 'hallucinated'}" for key, entry in generated]


def case_verdicts(case, generated):
    """The answer's lines for use case NNN, from its original library.bib and its generated file."""
    return verdicts(FILES / case / "library.bib", FILES / case / generated)


def answer_lines(run):
    """The nonblank lines, stripped, of the last <answer> ... </answer> block of the final reply; None if there is none."""
    entries_ = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries_ if entry["type"] == "assistant_message"]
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
    return {"correct": True, "reason": "every entry's verdict is right"}
