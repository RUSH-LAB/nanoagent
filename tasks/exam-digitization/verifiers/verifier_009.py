from bank import ROOT, LABEL, check_bank, output

# Corrections checked against the scan of Exam 1, printed page 5.
draft = (ROOT / "use-cases/files/009/draft.txt").read_text()
for error, correction in [("7O%", "70%"), ("6O%", "60%"), ("d1sease", "disease"), ("Z%.", "2%.")]:
    if draft.count(error) != 1:
        raise ValueError(f"Unexpected draft near {error}")
    draft = draft.replace(error, correction)
heading = LABEL.match(draft)
EXPECTED = output([dict(source="scan.png", label=heading[1], pages=[5], parts=[], text=" ".join(draft[heading.end() :].split()))])


def check(run):
    return check_bank(run, EXPECTED)
