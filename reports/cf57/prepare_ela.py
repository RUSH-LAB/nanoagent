# /// script
# requires-python = ">=3.12"
# dependencies = ["pypdfium2==5.13.0", "pillow==13.0.0"]
# ///
"""Render NYSED practice papers without any anchor labels or commentary. Run from the repository root."""

import json
import re
import shutil
from pathlib import Path

import pypdfium2 as pdf

TASK = Path("tasks/regents-ela-grading")
CASES = [
    ("2025-06", {3: "ABCDE"}, "Our English department is calibrating short-response scoring. Can you rate the June text analyses and give me the level distribution for the meeting?"),
    ("2025-06", {2: "BCD"}, "I have three argument essays left to mark from the June workshop. Please read the sources and score these papers for my tally sheet."),
    ("2025-08", {3: "BCD"}, "We disagreed over the August text analyses, especially how much evidence is enough. Could I get an independent set of marks and a breakdown for this small group?"),
    ("2025-08", {2: "ABCDE"}, "Please prepare the scoring summary for the full batch of August argument papers. I need to see where the essays land on the state rubric."),
    (
        "2026-01",
        {2: "ABCDE", 3: "ABCDE"},
        "I am leading a January Regents scoring session covering both writing tasks. Can you mark all the practice papers and give me separate tallies for argument and text analysis?",
    ),
    ("2024-06", {2: "ABCDE"}, "How would you score these arguments about vertical farming? Our readers have been debating whether students are using enough sources. I need the results for the workshop."),
    ("2024-06", {3: "ACE"}, "I have three makeup papers on The Intelligence Test. Could you mark them and send the breakdown to me before I enter the levels?"),
    ("2024-08", {2: "BD", 3: "ACE"}, "These are the August papers our second reader missed. Could you finish the scoring for both parts so I can reconcile the two tally sheets?"),
    ("2024-08", {2: "ACE", 3: "BD"}, "We split the privacy essays and Ordinary Light responses between two tables. Please take the packet from my table and work out how many papers earned each level along with the individual marks."),
    ("2025-01", {2: "ABCDE", 3: "ABCDE"}, "For our winter practice session I’m using the booklet with the vegan diet question. Can you prepare the full scoring record for the essays and the shorter responses?"),
]


def guide(folder, suffix):
    return pdf.PdfDocument(next((folder / "scoring").glob(f"*-{suffix}.pdf")))


def main():
    annotations = {}
    for index, (date, parts, prompt) in enumerate(CASES, 1):
        case = f"{index:03}"
        folder = Path(".cache/regents") / date / "ela"
        dest = TASK / "use-cases/files" / case
        dest.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(next((folder / "exam").glob("*-exam.pdf")), dest / "exam.pdf")
        levels = {}
        for part, letters in parts.items():
            rubric = guide(folder, "rga" if part == 2 else "rgc")
            rubric[3 if part == 2 else 0].render(scale=2, rotation=90).to_pil().save(dest / f"P{part}-rubric.png")
            pages = {letter: 0 for letter in letters}
            for page in guide(folder, "rgb" if part == 2 else "rgc"):
                text = " ".join(page.get_textpage().get_text_bounded().split())
                for letter, level in re.findall(r"Practice Paper ([A-E]) . Score Level ([0-6])", text):
                    if letter in letters:
                        levels[f"P{part}-{letter}"] = int(level)
                match = re.search(rf"Part {part} . Practice Paper . ([A-E])", text)
                if match and match[1] in letters:
                    if "Score Level" in text or "Anchor" in text or len(text) > 120:
                        raise ValueError(text)
                    letter = match[1]
                    pages[letter] += 1
                    page.render(scale=1.75, grayscale=True).to_pil().save(dest / f"P{part}-{letter}-{pages[letter]}.png")
            if not all(pages.values()) or any(f"P{part}-{letter}" not in levels for letter in letters):
                raise ValueError((date, part, pages, levels))
        annotations[case] = levels
        files = {p.name: str(p.relative_to(TASK)) for p in sorted(dest.iterdir())}
        spec = {"prompt": prompt, "verifier": f"verifiers/verifier_{case}.py", "files": files}
        (TASK / f"use-cases/{case}.json").write_text(json.dumps(spec, indent=2) + "\n")
    (TASK / "verifiers/levels.json").write_text(json.dumps(annotations, indent=2) + "\n")


if __name__ == "__main__":
    main()
