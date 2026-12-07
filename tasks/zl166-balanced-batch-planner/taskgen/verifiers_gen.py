"""Writes tasks/zl166-balanced-batch-planner/verifiers/verifier_00N.py: each case's items (name, minutes) and number
of batches as its message gives them. Run from the repo root."""

from pathlib import Path

CASES = {
    "001": ("nine test suites on three CI runners",
            '[("test_auth", 14), ("test_billing", 22), ("test_search", 9), ("test_api", 17), ("test_ui", 11),\n'
            '         ("test_export", 6), ("test_sync", 19), ("test_admin", 8), ("test_reports", 13)], 3'),
    "002": ("seven audiobook chapters between two narrators, where largest-first greedy misses the best split",
            '[("Chapter 1", 38), ("Chapter 2", 31), ("Chapter 3", 27), ("Chapter 4", 24), ("Chapter 5", 19),\n'
            '         ("Chapter 6", 16), ("Chapter 7", 13)], 2'),
    "003": ("ten render jobs on four machines, where largest-first greedy misses the best split",
            '[("intro", 12), ("flyover", 47), ("interview", 33), ("timelapse", 29), ("credits", 5), ("demo", 41),\n'
            '         ("teaser", 18), ("broll", 24), ("outro", 9), ("map", 15)], 4'),
    "004": ("seven exam questions among four graders, where the best split is above the average",
            '[("Q1", 35), ("Q2", 20), ("Q3", 50), ("Q4", 25), ("Q5", 40), ("Q6", 15), ("Q7", 30)], 4'),
    "005": ("three sessions for four rooms, each room to get at least one: no split",
            '[("keynote", 60), ("panel", 45), ("workshop", 90)], 4'),
}
for case, (what, args) in CASES.items():
    Path(f"tasks/zl166-balanced-batch-planner/verifiers/verifier_{case}.py").write_text(
        f'"""Use case {case} of zl166-balanced-batch-planner: {what}."""\n\nfrom batches import check_answer, expected\n\n'
        f"# The items (name, minutes) and the number of batches, as the message gives them.\n"
        f"ITEMS, COUNT = {args}\nEXPECTED = expected(ITEMS, COUNT)\n\n\n"
        f"def check(run):\n    return check_answer(run, ITEMS, COUNT, EXPECTED)\n", encoding="utf-8")
