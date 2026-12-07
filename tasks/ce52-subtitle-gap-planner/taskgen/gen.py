"""Write ce52-subtitle-gap-planner's subtitle files and verifiers; check that every plausible mistake changes some case.

Run: <repo>/.venv/bin/python gen.py <repo>
"""

import sys
from pathlib import Path

REPO = Path(sys.argv[1])
TASK = REPO / "tasks/ce52-subtitle-gap-planner"
sys.path.insert(0, str(TASK / "verifiers"))
import srt  # noqa: E402


def t(text):
    """"m:ss.mmm" or "h:mm:ss.mmm" as milliseconds."""
    parts = text.split(":")
    seconds = float(parts[-1])
    minutes = int(parts[-2])
    hours = int(parts[0]) if len(parts) == 3 else 0
    return round(((hours * 60 + minutes) * 60 + seconds) * 1000)


# Each case: file name, offset, duration, gap, cues (start, end, text) in file order.
CASES = {
    # A teaser whose subtitles come 1.5 s late, with overlapping cues from a rough first pass.
    "001": ("long_field_teaser.srt", -1500, t("0:21.000"), 100, [
        ("0:03.200", "0:05.900", "Where were you last night?"),
        ("0:05.400", "0:08.100", "Out by the river.\nWith Tom."),
        ("0:08.050", "0:08.120", "Tom?"),
        ("0:08.150", "0:10.900", "You know Tom. Everybody knows Tom."),
        ("0:11.600", "0:13.000", "Not everybody."),
        ("0:12.950", "0:13.050", "Hm."),
        ("0:13.300", "0:16.000", "Come on, the bus is leaving."),
        ("0:16.000", "0:19.400", "[engine starts]"),
    ]),
    # A trailer's subtitles 2.3 s early: the last cue runs past the end and one starts after it.
    "002": ("harbour_lights_trailer.srt", 2300, t("0:18.000"), 80, [
        ("0:00.100", "0:03.400", "So this is where it ends."),
        ("0:03.350", "0:06.000", "Or where it starts.\nDepends who's asking."),
        ("0:06.020", "0:08.000", "I'm asking."),
        ("0:12.900", "0:16.700", "Then it starts."),
        ("0:16.200", "0:17.900", "[waves crashing]"),
        ("0:17.000", "0:19.000", "THE END"),
    ]),
    # A file merged from dialogue and on-screen text, so one sign sits out of order; a dropped cue must not push
    # the next one later.
    "003": ("lecture-04-intro.srt", -400, t("0:27.000"), 120, [
        ("0:10.000", "0:14.500", "Today we look at heat engines."),
        ("0:14.400", "0:18.000", "Start with the Carnot cycle."),
        ("0:17.950", "0:18.050", "(cough)"),
        ("0:18.100", "0:22.000", "Four steps, two isothermal, two adiabatic."),
        ("0:12.000", "0:13.000", "SLIDE: Heat Engines"),
        ("0:22.300", "0:26.000", "Write that down."),
    ]),
    # In sync already; the player only needs room between cues, and one short cue sits inside a long one.
    "004": ("interview_clip.srt", 0, t("0:16.000"), 200, [
        ("0:01.000", "0:04.000", "Thanks for having me."),
        ("0:04.100", "0:06.000", "Of course."),
        ("0:06.000", "0:09.500", "Let's start with the early days."),
        ("0:08.000", "0:09.000", "Sure."),
        ("0:09.600", "0:12.000", "I grew up near the coast."),
        ("0:12.100", "0:12.250", "Mm."),
        ("0:12.300", "0:15.000", "My father fished, my mother taught."),
    ]),
    # Subtitles 2.5 s late at the very start: cues before zero go, one crossing zero is cut at zero.
    "005": ("pilot_cold_open.srt", -2500, t("0:10.000"), 100, [
        ("0:00.400", "0:02.000", "[radio static]"),
        ("0:01.800", "0:02.500", "Hello?"),
        ("0:02.200", "0:04.000", "Is anyone there?"),
        ("0:04.000", "0:06.500", "This is the Meridian, do you read?"),
        ("0:06.550", "0:06.600", "Over."),
        ("0:06.700", "0:09.000", "We read you, Meridian."),
    ]),
}


def write_srt(path, cues):
    body = "\n".join(f"{number}\n{srt.stamp(t(a))} --> {srt.stamp(t(b))}\n{text}\n" for number, (a, b, text) in enumerate(cues, 1))
    path.write_text(body, encoding="utf-8")


def simulate(cues, offset, duration, gap, mistake=None):
    """(answer line, the repaired file's cues as (number, start, end, text)) with ``mistake``."""
    if mistake == "offset-sign":
        offset = -offset
    items = [(str(n), t(a) + offset, t(b) + offset, text) for n, (a, b, text) in enumerate(cues, 1)]
    if mistake != "no-clip":
        items = [(n, min(max(a, 0), duration), min(max(b, 0), duration), text) for n, a, b, text in items]
    if mistake == "sort-by-start":
        items.sort(key=lambda item: item[1])
    kept, dropped = [], []
    previous = 0 if mistake == "leading-gap" else None
    for n, a, b, text in items:
        start = a if previous is None else max(a, previous + gap)
        end = b + (start - a) if mistake == "shift-end-too" else b
        if start < end or (mistake == "keep-equal" and start == end):
            kept.append((n, start, end, text))
            previous = end
        else:
            dropped.append(n)
            if mistake == "dropped-advances":
                previous = end
    numbered = [(n if mistake == "keep-numbers" else str(i), a, b, text) for i, (n, a, b, text) in enumerate(kept, 1)]
    return f"Dropped: {', '.join(dropped) or 'none'}", numbered


def rendered(result):
    line, kept = result
    return [line], "\n".join(f"{n}\n{srt.stamp(a)} --> {srt.stamp(b)}\n{text}\n" for n, a, b, text in kept)


MISTAKES = ["offset-sign", "no-clip", "sort-by-start", "leading-gap", "shift-end-too", "keep-equal","dropped-advances", "keep-numbers"]

for case, (name, offset, duration, gap, cues) in CASES.items():
    folder = TASK / "use-cases/files" / case
    folder.mkdir(parents=True, exist_ok=True)
    write_srt(folder / name, cues)
    want = srt.expected(case, name, offset, duration, gap)
    mine = rendered(simulate(cues, offset, duration, gap))
    assert (want["answer"], list(want["files"].values())[0]) == mine, (case, want, mine)
    print(case, want["answer"], len(srt.blocks(mine[1])), "kept")
    (TASK / f"verifiers/verifier_{case}.py").write_text(
        f'''"""Use case {case} of ce52-subtitle-gap-planner: {name} shifted, clipped and spaced as its prompt asks."""

from srt import check_repair, expected

NAME = {name!r}
# What the prompt says: the shift in milliseconds, the video's length and the minimum gap between cues.
EXPECTED = expected("{case}", NAME, offset_ms={offset}, duration_ms={duration}, gap_ms={gap})


def check(run):
    return check_repair(run, "{case}", NAME, EXPECTED)
''',
        encoding="utf-8",
    )
for mistake in MISTAKES:
    hits = [case for case, (name, o, d, g, cues) in CASES.items() if rendered(simulate(cues, o, d, g, mistake)) != rendered(simulate(cues, o, d, g))]
    assert hits, mistake
    print(f"{mistake:18} caught by {', '.join(hits)}")
