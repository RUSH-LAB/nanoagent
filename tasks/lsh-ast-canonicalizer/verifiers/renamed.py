"""What every lsh-ast-canonicalizer verifier checks: each <stem>_canonical.py holds exactly the expected
text, the original with its names replaced in place, trailing whitespace, a BOM and blank lines ignored, and the case's original files are
unchanged, as SKILL.md states."""

from pathlib import Path

from canonical import canonical

FILES = Path(__file__).resolve().parent.parent / "use-cases" / "files"


def expected(case):
    """{<stem>_canonical.py: its canonical text} for every Python file case ``case`` starts with."""
    return {f"{path.stem}_canonical.py": canonical(path.read_bytes().decode("utf-8")) for path in sorted((FILES / case).glob("*.py"))}


def lines(text):
    return [line.rstrip() for line in text.splitlines() if line.strip()]


def check_renamed(run, case, expected):
    """Whether the workspace holds every file of ``expected`` with its text and case ``case``'s originals unchanged."""
    workspace = Path(run) / "workspace"
    for original in sorted((FILES / case).iterdir()):
        path = workspace / original.name
        if not path.is_file() or path.read_bytes() != original.read_bytes():
            return {"correct": False, "reason": f"{original.name} was changed"}
    for name, text in expected.items():
        path = workspace / name
        if not path.is_file():
            return {"correct": False, "reason": f"there is no {name}"}
        try:
            got = lines(path.read_text(encoding="utf-8-sig"))
        except UnicodeDecodeError as error:
            return {"correct": False, "reason": f"{name} is not UTF-8 text: {error}"}
        want = lines(text)
        for number, (line, wanted) in enumerate(zip(got, want), 1):
            if line != wanted:
                return {"correct": False, "reason": f"{name}'s code line {number} is {line!r}, not {wanted!r}"}
        if len(got) != len(want):
            return {"correct": False, "reason": f"{name} has {len(got)} code lines, not {len(want)}"}
    return {"correct": True, "reason": "every file is renamed exactly right"}
