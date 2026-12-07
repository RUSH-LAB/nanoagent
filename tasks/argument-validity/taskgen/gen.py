"""Writes case 004's worksheet6.pdf from verifier_004's sentences and checks that no case is degenerate: every
plausible misreading changes some case's answer.

uv run --with reportlab python gen.py <task folder>
"""

import importlib
import sys
from pathlib import Path

from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

task = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(task / "verifiers"))
from validity import answer  # noqa: E402

cases = {n: importlib.import_module(f"verifier_00{n}") for n in range(1, 6)}

# Each misreading: (case, argument index, premise index, the misread formula).
MISTAKES = {
    "only-if turned around": [(1, 0, 0, "R -> V"), (1, 0, 1, "F -> R"), (4, 4, 0, "S -> L")],
    "'Q if P' read as Q -> P": [(4, 0, 0, "A -> O"), (5, 0, 3, "T -> F")],
    "unless read as exclusive": [(2, 0, 0, "O xor R"), (3, 0, 2, "not S xor C"), (4, 5, 0, "G xor I")],
    "either-or read as exclusive": [(4, 2, 0, "B xor G"), (5, 0, 0, "T xor A")],
    "necessary/sufficient swapped": [(4, 1, 0, "P -> B"), (4, 3, 0, "F -> M"), (5, 0, 2, "A -> W")],
}
for name, edits in MISTAKES.items():
    flipped = []
    for n, a, p, formula in edits:
        arguments = [(letters, list(premises), conclusion) for letters, premises, conclusion in cases[n].ARGUMENTS]
        arguments[a][1][p] = (arguments[a][1][p][0], formula)
        if answer(arguments) != cases[n].EXPECTED:
            flipped.append(f"{n}.{a + 1}")
    assert flipped, name
    print(f"{name}: changes the answer of {', '.join(flipped)}")
# Calling inconsistent premises invalid (or not noticing them) changes every answer holding 'inconsistent'.
inconsistent = [n for n, case in cases.items() if any(line.endswith(" inconsistent") for line in case.EXPECTED)]
assert inconsistent
print(f"inconsistency missed: changes cases {inconsistent}")
for n, case in cases.items():
    print(n, case.EXPECTED)

styles = getSampleStyleSheet()
story = [
    Paragraph("PHIL 140: Introduction to Logic", styles["Title"]),
    Paragraph("Worksheet 6: Validity", styles["Heading2"]),
    Paragraph(
        "For each argument below, decide whether the conclusion follows from the premises, and whether the premises "
        "could all be true together. Translate each argument into propositional logic first and show your truth "
        "tables. Due in section on Thursday.",
        styles["BodyText"],
    ),
    Spacer(1, 12),
]
for number, (_, premises, conclusion) in enumerate(cases[4].ARGUMENTS, 1):
    text = " ".join(sentence for sentence, _ in [*premises, conclusion])
    story += [Paragraph(f"{number}. {text}", styles["BodyText"]), Spacer(1, 40)]
out = task / "use-cases/files/004/worksheet6.pdf"
SimpleDocTemplate(str(out), pagesize=letter, title="Worksheet 6", author="PHIL 140", invariant=1).build(story)
print("wrote", out)
