"""Writes tasks/spreadsheet-recalc/verifiers/verifier_00N.py. Run from the repo root."""

from pathlib import Path

CASES = {
    "001": ("budget.csv", ["B5", "B6", "B7", "B8", "B9"], "a monthly budget with a division that does not terminate"),
    "002": ("q3_costs.csv", ["D3", "E2", "E5", "E6", "B7", "E7"],
            "a costs export with a number typed as text and a cell that refers to itself"),
    "003": ("loop.csv", ["A2", "A3", "A4", "A5", "B6", "A7"],
            "a cycle through an IF branch never taken, and IFERROR catching it"),
    "004": ("precedence.csv", ["A1", "A2", "A3", "A4", "A5", "A6", "A7", "A8"],
            "operator precedence and grouping, comparisons across kinds and a fractional power"),
    "005": ("rounding.csv", ["B1", "B2", "B3", "B4", "B5", "B6", "B7", "B8"],
            "half-away rounding, negative digits, and ranges with text, booleans and empty cells"),
}
for case, (name, cells, what) in CASES.items():
    listed = ", ".join(f'"{cell}"' for cell in cells)
    Path(f"tasks/spreadsheet-recalc/verifiers/verifier_{case}.py").write_text(
        f'"""Use case {case} of spreadsheet-recalc: {what}."""\n\nfrom sheet import check_answer, expected\n\n'
        f"# The cells asked for, in the order the message asks.\n"
        f'EXPECTED = expected("{case}", "{name}", [{listed}])\n\n\ndef check(run):\n    return check_answer(run, EXPECTED)\n',
        encoding="utf-8")
