"""Writes pt-constraint-check's use cases and verifiers (proposal files from the old version), and checks that no case
is degenerate.

python3 gen.py <task folder>
"""

import json
import sys
from functools import reduce
from operator import add
from pathlib import Path

task = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(task / "verifiers"))
import rules  # noqa: E402
from constraints import UNIVERSE, answer, proposal  # noqa: E402

TWO = [("NVTX", "Tech", 0.10), ("ORBL", "Tech", 0.20), ("QNTM", "Tech", 0.15), ("HLXA", "Health", 0.30), ("PWRG", "Energy", 0.15)]
THREE = [("NVTX", "Tech", -0.10), ("ORBL", "Tech", 0.35), ("HLXA", "Health", 0.30), ("SOLR", "Energy", 0.25)]
# Each case: (max position, max sector, min cash, allowed, holdings source, cash, prompt)
CASES = {
    "001": (0.25, 0.45, 0.05, UNIVERSE, "file", None,
            "Our moderate-risk client's proposed allocation is attached (the CASH row is the cash weight). Their"
            " limits: max 25% in any one position, max 45% per sector, at least 5% cash, and they only allow NVTX, ORBL,"
            " QNTM, HLXA, MEDR, PWRG and SOLR. Does it comply? List anything it breaks."),
    "002": (0.30, 0.45, 0.10, UNIVERSE, TWO, 0.10,
            "Quick check before I send this to the client. Limits: no single position above 30%, no sector above 45%, at"
            " least 10% cash, allowed tickers NVTX ORBL QNTM HLXA MEDR PWRG SOLR.\n\nProposal:\nNVTX (Tech) 0.10\nORBL"
            " (Tech) 0.20\nQNTM (Tech) 0.15\nHLXA (Health) 0.30\nPWRG (Energy) 0.15\ncash 0.10\n\nA few of these are"
            " sitting right on the limits, I want to be sure we're OK."),
    "003": (0.40, 0.70, 0.0, UNIVERSE, THREE, 0.15,
            "Someone on the team built this allocation and I think something's off with it. Profile: max position 40%,"
            " max sector 70%, no minimum cash, allowed tickers NVTX, ORBL, QNTM, HLXA, MEDR, PWRG, SOLR. Holdings: NVTX"
            " -10% (Tech), ORBL 35% (Tech), HLXA 30% (Health), SOLR 25% (Energy), and 15% in cash. What rules does it"
            " violate, if any?"),
    "004": (0.15, 0.35, 0.10, UNIVERSE, [], 1.0,
            "client wants to sit 100% in cash for now, no holdings at all. their limits are 15% max position, 35% max"
            " sector, 10% min cash. is that compliant?"),
    "005": (0.30, 0.45, 0.02, [*UNIVERSE, "CRPT"], "file", None,
            "Same proposal as last time, attached again, but this is for a different client: an aggressive one who allows CRPT on"
            " top of the usual NVTX, ORBL, QNTM, HLXA, MEDR, PWRG and SOLR. Their limits are 30% max per position, 45% max"
            " per sector and only 2% minimum cash. Which constraints, if any, does the allocation break for them?"),
}
inputs = {}
for case, (position, sector, cash_min, allowed, holdings, cash, prompt) in CASES.items():
    use = {"prompt": prompt, "verifier": f"verifiers/verifier_{case}.py"}
    allowed_src = "UNIVERSE" if allowed == UNIVERSE else '[*UNIVERSE, "CRPT"]'
    if holdings == "file":
        use["files"] = {"proposal.csv": f"use-cases/files/{case}/proposal.csv"}
        holdings, cash = proposal(case)
        body = (f'HOLDINGS, CASH = proposal("{case}")\n'
                f"# The limits the prompt states.\nEXPECTED = answer({position}, {sector}, {cash_min}, {allowed_src}, HOLDINGS, CASH)\n")
        names = "UNIVERSE, answer, check_answer, proposal"
    else:
        body = (f"# The limits and allocation the prompt states.\nHOLDINGS = {holdings!r}\n"
                f"EXPECTED = answer({position}, {sector}, {cash_min}, {allowed_src}, HOLDINGS, {cash})\n")
        names = "UNIVERSE, answer, check_answer"
    inputs[case] = (position, sector, cash_min, allowed, holdings, cash)
    (task / f"use-cases/{case}.json").write_text(json.dumps(use, indent=2) + "\n")
    (task / f"verifiers/verifier_{case}.py").write_text(
        f'"""Use case {case} of pt-constraint-check: the verdict and every broken rule."""\n\n'
        f"from constraints import {names}\n\n{body}\n\ndef check(run):\n    return check_answer(run, EXPECTED)\n")
    print(case, answer(*inputs[case]))

right = {case: answer(*args) for case, args in inputs.items()}


def changes(label, mistake):
    found = [case for case, args in inputs.items() if mistake(*args) != right[case]]
    assert found, label
    print(f"{label}: changes cases {found}")


def patched(**names):
    def run(*args):
        saved = {name: getattr(rules, name) for name in names}
        for name, value in names.items():
            setattr(rules, name, value)
        try:
            return answer(*args)
        finally:
            for name, value in saved.items():
                setattr(rules, name, value)
    return run


changes("a value at its limit counted as a breach", patched(EPS=-1e-9))
changes("float sums compared without tolerance", patched(sector_totals=lambda case: {
    s: reduce(add, [h["weight"] for h in case["holdings"] if h["sector"] == s]) for s in {h["sector"] for h in case["holdings"]}}, EPS=0.0))
changes("cash left out of the sum", patched(total_weight=lambda case: round(sum(h["weight"] for h in case["holdings"]), 12)))
changes("one violation per holding", lambda *args: [line for i, line in enumerate(answer(*args))
                                                   if not (line.endswith(" CRPT") and "max-position" in line)])
changes("negative weights not checked", lambda *args: [line for line in answer(*args) if "negative-weight" not in line])
changes("only allowed tickers checked against limits", lambda p, s, c, a, h, cash: answer(p, s, c, a, [x for x in h if x[0] in a], cash))
