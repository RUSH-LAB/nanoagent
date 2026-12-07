"""Writes tasks/svg-chart-qa/verifiers/verifier_00N.py; the charts are pool/<name>/chart.svg from gen.py with seeds
1 to 6 (001 difference_1, 002 value_of_5, 003 count_above_2, 004 smallest_value_2, 005 value_of_1). Run from the repo root."""

from pathlib import Path

CASES = {
    "001": ('"difference", ("Limes", "Papayas")', "how much larger Limes is than Papayas"),
    "002": ('"value_of", ("Papayas",)', "the value of Papayas"),
    "003": ('"count_above", (), 166', "how many bars are above 166"),
    "004": ('"smallest_value"', "the smallest value"),
    "005": ('"value_of", ("Oranges",)', "the value of Oranges"),
}
for case, (question, what) in CASES.items():
    Path(f"tasks/svg-chart-qa/verifiers/verifier_{case}.py").write_text(
        f'"""Use case {case} of svg-chart-qa: {what}, read off the bar chart."""\n\nfrom chart import check_answer, expected\n\n'
        f"# The question, as the message asks it.\n"
        f'EXPECTED = expected("{case}", "chart.svg", {question})\n\n\ndef check(run):\n    return check_answer(run, EXPECTED)\n',
        encoding="utf-8")
