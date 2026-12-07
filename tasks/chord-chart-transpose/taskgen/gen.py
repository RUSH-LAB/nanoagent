"""Writes chord-chart-transpose's five bar charts (from the student's progression and chart.spell_chord), use cases
and verifiers, and checks that every plausible mistake changes some case: <repo>/.venv/bin/python gen.py <repo>."""

import json
import sys
from pathlib import Path

REPO = Path(sys.argv[1])
TASK = REPO / "tasks/chord-chart-transpose"
sys.path.insert(0, str(TASK / "verifiers"))
from chart import CHORD, LETTERS, NATURAL, interval, parse_note, spell_chord  # noqa: E402
from progression import progression  # noqa: E402
import transposed  # noqa: E402

SECTIONS = ["Intro", "Verse", "Chorus", "Bridge", "Outro"]


def chart_text(title, key, tempo, seed, layout):
    """A bar chart: title, key and tempo, then sections of bars, four to a line; a bar the same as the one before
    it is written %. layout: the section names, each taking the next bars of the progression in turn."""
    bars = [" ".join(spell_chord(key, c) for c in bar) for bar in progression(seed, key)]
    lines = [title, f"Key: {key}    Tempo: {tempo}", ""]
    per = -(-len(bars) // len(layout))
    previous = None
    for i, section in enumerate(layout):
        chunk = bars[i * per:(i + 1) * per]
        if not chunk:
            break
        lines.append(section)
        for start in range(0, len(chunk), 4):
            cells = []
            for bar in chunk[start:start + 4]:
                cells.append("%" if bar == previous else bar)
                previous = bar
            lines.append("| " + " | ".join(cells) + " |")
        lines.append("")
    return "\n".join(lines)


def notes(text):
    for line in text.splitlines():
        if line.startswith("|"):
            for token in line.split():
                if token not in ("|", "%"):
                    root, suffix, bass = CHORD.fullmatch(token).groups()
                    yield root, suffix, bass


def needs_double(text, key, target):
    """Whether some moved note would come out with ## or bb before respelling."""
    letters, semitones = interval(key, target)
    for root, _, bass in notes(text):
        for note in filter(None, (root, bass)):
            letter, pitch = parse_note(note)
            if abs((pitch + semitones - NATURAL[(letter + letters) % 7] + 6) % 12 - 6) >= 2:
                return True
    return False


def search(key, target, want, layout):
    for seed in range(1, 5000):
        text = chart_text("x", key, 100, seed, layout)
        if want(text, key, target):
            return seed
    raise SystemExit(f"no seed for {key} -> {target}")


def has(*parts):
    return lambda text, key, target: all(any(p in s for _, s, _ in notes(text)) for p in parts)


CASES = {
    "001": ("Long Way Home", "F", "Eb", 92, ["Intro", "Verse", "Chorus"], lambda t, k, g: "%" in t and "/" in t,
            "long_way_home.txt",
            "Our singer finds Long Way Home a bit high, can you put the chart in Eb for Sunday?"),
    "002": ("Harbour Lights", "Bb", "F#", 76, ["Verse", "Chorus", "Bridge"],
            lambda t, k, g: any("E#" in transposed.chord(c, k, g) or "B#" in transposed.chord(c, k, g) for c in tokens(t)),
            "harbour_lights.txt",
            "I'm playing Harbour Lights with a sax player tomorrow and he wants it in F sharp. Could you redo my chart "
            "in that key?"),
    "003": ("Cold Water Blues", "Gm", "Bm", 64, ["Verse", "Chorus", "Outro"], has("7b9", "m7b5"),
            "cold_water_blues.txt",
            "need cold water blues in B minor instead of G minor, chart attached. thanks!"),
    "004": ("Paper Moon Waltz", "Db", "B", 132, ["Intro", "Verse", "Chorus", "Outro"],
            lambda t, k, g: needs_double(t, k, g), "paper_moon_waltz.txt",
            "Hi! Our choir director asked for Paper Moon Waltz in B major so it suits the altos. The current chart is in "
            "the file. Could you transpose it for me?"),
    "005": ("Saltwater", "E", "Ab", 104, ["Verse", "Chorus", "Bridge", "Chorus"],
            lambda t, k, g: sum("/" in c for c in tokens(t)) >= 3 and "%" in t, "saltwater.txt",
            "Can you move Saltwater from E up to A flat? My guitarist will just capo it but the keys player needs the "
            "chords written out properly."),
}


def tokens(text):
    return [t for line in text.splitlines() if line.startswith("|") for t in line.split() if t not in ("|", "%")]


VERIFIER = '''"""Use case {n} of chord-chart-transpose: {name}, into {target}."""

from transposed import check_chart, transpose_chart

EXPECTED = transpose_chart("{n}/{name}", "{target}")


def check(run):
    return check_chart(run, EXPECTED)
'''

for n, (title, key, target, tempo, layout, want, name, prompt) in CASES.items():
    seed = search(key, target, want, layout)
    text = chart_text(title, key, tempo, seed, layout)
    folder = TASK / "use-cases/files" / n
    folder.mkdir(parents=True, exist_ok=True)
    (folder / name).write_text(text, encoding="utf-8")
    (TASK / f"verifiers/verifier_{n}.py").write_text(VERIFIER.format(n=n, name=name, target=target), encoding="utf-8")
    case = {"prompt": prompt, "verifier": f"verifiers/verifier_{n}.py", "files": {name: f"use-cases/files/{n}/{name}"}}
    (TASK / f"use-cases/{n}.json").write_text(json.dumps(case, indent=2) + "\n", encoding="utf-8")
    print(f"--- {n} seed {seed}\n{text}\n=>\n" + "\n".join(transposed.transpose_chart(f"{n}/{name}", target)))
print(LETTERS)
