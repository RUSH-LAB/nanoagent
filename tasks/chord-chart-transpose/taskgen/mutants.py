"""Checks that every plausible mistake changes some chord-chart-transpose case:
<repo>/.venv/bin/python mutants.py <repo> (run after gen.py)."""

import importlib
import json
import sys
from pathlib import Path

TASK = Path(sys.argv[1]) / "tasks/chord-chart-transpose"
sys.path.insert(0, str(TASK / "verifiers"))
import transposed  # noqa: E402
from chart import CHORD, LETTERS, NATURAL, interval, parse_note, signature  # noqa: E402

SHARPS = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
FLATS = ["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"]


def by_pitch(note, letters, semitones, target):
    """The usual shortcut: the moved pitch named from a sharp or flat chromatic scale, by the new key's signature."""
    _, pitch = parse_note(note)
    return (FLATS if signature(target) < 0 else SHARPS)[(pitch + semitones) % 12]


def raw(note, letters, semitones, target):
    """The letter rule without respelling double accidentals."""
    letter, pitch = parse_note(note)
    new = (letter + letters) % 7
    acc = (pitch + semitones - NATURAL[new] + 6) % 12 - 6
    return LETTERS[new] + ("#" * acc if acc > 0 else "b" * -acc)


def letter_rule(note, letters, semitones, target):
    from chart import move
    return move(note, letters, semitones)


def moved(word, key, target, note_rule=letter_rule, move_bass=True, move_suffix=False):
    letters, semitones = interval(key, target)
    root, suffix, bass = CHORD.fullmatch(word).groups()
    if move_suffix:
        suffix = suffix.replace("b9", "#9").replace("b5", "5")  # a flat in the suffix read as a note and moved
    out = note_rule(root, letters, semitones, target) + suffix
    if bass:
        out += "/" + (note_rule(bass, letters, semitones, target) if move_bass else bass)
    return out


def chart(n, name, target, key_line=True, **kw):
    lines = (TASK / "use-cases/files" / n / name).read_text().splitlines()
    key = next(transposed.KEY.search(x).group(1) for x in lines if transposed.KEY.search(x))
    out = []
    for line in lines:
        words = line.split()
        if not words:
            continue
        if line.startswith("|"):
            words = [w if w in ("|", "%") else moved(w, key, target, **kw) for w in words]
        elif transposed.KEY.search(line) and key_line:
            words = [target if p == "Key:" else w for p, w in zip(["", *words], words)]
        out.append(" ".join(words))
    return out


MISTAKES = {"notes named by the key's sharps or flats": {"note_rule": by_pitch}, "## and bb kept": {"note_rule": raw},
            "bass notes left": {"move_bass": False}, "suffix flats moved": {"move_suffix": True},
            "key line left": {"key_line": False}}
cases = {}
for case in sorted((TASK / "use-cases").glob("*.json")):
    n = case.stem
    name = next(iter(json.loads(case.read_text())["files"]))
    verifier = importlib.import_module(f"verifier_{n}")
    target = verifier.__doc__.rsplit("into ", 1)[1].rstrip(".")
    assert chart(n, name, target) == verifier.EXPECTED, n
    cases[n] = (name, target)
bad = False
for mistake, kw in MISTAKES.items():
    changed = [n for n, (name, target) in cases.items() if chart(n, name, target, **kw) != chart(n, name, target)]
    print(f"{mistake:42} {' '.join(changed) or 'NONE'}")
    bad |= not changed
sys.exit(1 if bad else 0)
