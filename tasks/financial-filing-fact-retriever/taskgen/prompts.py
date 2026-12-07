"""Writes financial-filing-fact-retriever's use cases and verifiers, and checks that each case's plausible misreading
gives a different answer. Run from the repo root."""

import json
import sys
from pathlib import Path

TASK = Path("tasks/financial-filing-fact-retriever")
sys.path.insert(0, str(TASK / "verifiers"))
from filings import answer  # noqa: E402

CASES = {
    "001": ("What were Blue Harbor's total assets at the end of fiscal 2025? I dropped the statement pages from their "
            "last few reports in here.",
            ("Blue Harbor Foods", "FY2025", "Consolidated", "Total assets"),
            ["Value: 650.0", "Unit: USD million"]),
    "002": ("quick one: how much revenue did Aster Vale do in Q2 of FY2025? their report pages are in the folder",
            ("Aster Vale Robotics", "FY2025 Q2", "Consolidated", "Revenue"),
            ["Value: 1402.0", "Unit: USD million"]),
    "003": ("I'm putting together a comp table and need Cinder Peak Energy's operating income for fiscal 2025, whole "
            "company. The pages I pulled from their annual and quarterly reports are attached. Can you find it for me?",
            ("Cinder Peak Energy", "FY2025", "Consolidated", "Operating income"),
            ["Value: 88.6", "Unit: EUR million"]),
    "004": ("How big is Elmstead's films business now? I need Flexible Films revenue for fiscal 2025. The report "
            "pages are attached.",
            ("Elmstead Packaging", "FY2025", "Flexible Films segment", "Revenue"),
            ["Value: 447610", "Unit: USD thousand"]),
    "005": ("Fjordline Shipping: what was operating income in FY2025? I've saved the statement pages from their "
            "annual and quarterly reports.",
            ("Fjordline Shipping", "FY2025", "Consolidated", "Operating income"),
            ["Value: 41.30", "Unit: EUR million"]),
}
VERIFIER = '''"""Use case {case} of financial-filing-fact-retriever: {what}."""

from filings import answer, check_answer

# The fact the prompt asks for: company, period, scope and metric.
EXPECTED = answer("{case}", {key})


def check(run):
    return check_answer(run, EXPECTED)
'''
WHAT = {"001": "Blue Harbor's total assets at the end of FY2025, printed in thousands",
        "002": "Aster Vale's revenue for the second quarter of FY2025, not the year",
        "003": "Cinder Peak's FY2025 operating income, which its report does not print",
        "004": "the revenue of Elmstead's Flexible Films segment in FY2025, not the company's",
        "005": "Fjordline's FY2025 operating loss, printed in parentheses"}

for case, (prompt, key, mistake) in CASES.items():
    company, period, scope, metric = key
    scope = f"Segment: {scope.removesuffix(' segment')}" if scope != "Consolidated" else scope
    right = answer(case, company, period, scope, metric)
    assert right != mistake, case
    print(case, right, "misread:", mistake)
    files = {path.name: f"use-cases/files/{case}/{path.name}" for path in sorted((TASK / "use-cases/files" / case).glob("*.txt"))}
    body = {"prompt": prompt, "verifier": f"verifiers/verifier_{case}.py", "files": files}
    (TASK / "use-cases" / f"{case}.json").write_text(json.dumps(body, indent=2) + "\n", encoding="utf-8")
    code = VERIFIER.format(case=case, what=WHAT[case], key=", ".join(f'"{part}"' for part in (company, period, scope, metric)))
    (TASK / "verifiers" / f"verifier_{case}.py").write_text(code, encoding="utf-8")
