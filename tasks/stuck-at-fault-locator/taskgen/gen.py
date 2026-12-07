"""Writes stuck-at-fault-locator's five cases from the student's seeded circuits (circuit.build_case): the netlist as
structural Verilog and the tester's datalog, the verifiers, and checks the plausible mistakes (an output or the first
gate feeding a failing output blamed, a near miss, the stuck value flipped) are wrong: .venv/bin/python gen.py <repo>"""

import json
import sys
from pathlib import Path

REPO = Path(sys.argv[1])
TASK = REPO / "tasks/stuck-at-fault-locator"
SUB = REPO / "submissions/stuck-at-fault-locator"
sys.path[:0] = [str(SUB / "src"), str(SUB)]
from plugin.circuit import build_case  # noqa: E402
from verifier.rules import log_matches, naive_guesses  # noqa: E402

PARTS = {"001": (1, "QX-4417"), "002": (2, "QX-4418"), "003": (3, "MB-2071"), "004": (4, "MB-2090"), "005": (5, "LT-0533")}
PROMPTS = {
    "001": "One of our parts failed final test. I've attached the gate-level netlist and the tester's datalog. Which "
           "single stuck-at fault explains the failures?",
    "002": "Can you diagnose this failing die? Netlist and datalog from the tester are attached, and we're assuming a "
           "single stuck-at fault.",
    "003": "This unit passes most patterns but fails a couple. Assuming one stuck-at fault, which net is it and stuck "
           "at what? Netlist and datalog attached.",
    "004": "Before we send this part for failure analysis I'd like a fault hypothesis. Here's the netlist and the ATE "
           "datalog. Which single stuck-at fault fits every pattern?",
    "005": "Which stuck-at fault would explain this datalog? The netlist of the block is attached too. Only one fault, "
           "please, the one that matches every pattern.",
}
VERILOG = {"AND": "and", "OR": "or", "NAND": "nand", "NOR": "nor", "XOR": "xor", "NOT": "not"}

VERIFIER = '''"""Use case {n} of stuck-at-fault-locator."""

from fault import check_fault, diagnosis

EXPECTED, ACCEPTED = diagnosis("{n}")


def check(run):
    return check_fault(run, ACCEPTED)
'''

sys.path.insert(0, str(TASK / "verifiers"))
import fault  # noqa: E402

bad = False
for n, (seed, part) in PARTS.items():
    case = build_case(seed)
    folder = TASK / "use-cases/files" / n
    folder.mkdir(parents=True, exist_ok=True)
    internal = [g.net for g in case.gates if g.net not in case.outputs]
    lines = [f"// {part} gate-level netlist", f"module dut ({', '.join([*case.inputs, *case.outputs])});",
             f"  input {', '.join(case.inputs)};", f"  output {', '.join(case.outputs)};", f"  wire {', '.join(internal)};"]
    lines += [f"  {VERILOG[g.kind]} g{i} ({', '.join([g.net, *g.inputs])});" for i, g in enumerate(case.gates, 1)]
    (folder / "dut.v").write_text("\n".join([*lines, "endmodule"]) + "\n", encoding="utf-8")
    pins, outs = "".join(case.inputs), "".join(case.outputs)
    rows = [f"# {part} lot 7 wafer 12 die 31, final test, site 2", f"pattern,{pins},expected_{outs},observed_{outs},result"]
    rows += [f"{i},{e.inputs},{e.expected},{e.observed},{'PASS' if e.expected == e.observed else 'FAIL'}"
             for i, e in enumerate(case.log, 1)]
    (folder / "datalog.csv").write_text("\n".join(rows) + "\n", encoding="utf-8")
    (TASK / f"verifiers/verifier_{n}.py").write_text(VERIFIER.format(n=n), encoding="utf-8")
    use = {"prompt": PROMPTS[n], "verifier": f"verifiers/verifier_{n}.py",
           "files": {name: f"use-cases/files/{n}/{name}" for name in ("dut.v", "datalog.csv")}}
    (TASK / f"use-cases/{n}.json").write_text(json.dumps(use, indent=2) + "\n", encoding="utf-8")

    expected, accepted = fault.diagnosis(n)
    assert f"{case.net} stuck-at-{case.stuck_value}" in accepted, (n, case.net, accepted)
    naive = [f"{net} stuck-at-{v}" for net, v in naive_guesses(case)]
    flipped = [f"{a.split()[0]} stuck-at-{1 - int(a[-1])}" for a in accepted]
    near = [f"{net} stuck-at-{v}" for net in [*case.inputs, *(g.net for g in case.gates)] for v in (0, 1)
            if log_matches(case, (net, v)) == len(case.log) - 1]
    wrong = {"naive": set(naive) & accepted, "flipped": set(flipped) & accepted, "near": set(near) & accepted}
    print(n, seed, expected, sorted(accepted), "near misses", near)
    bad |= any(wrong.values()) or not near
for cache in (TASK / "verifiers").glob("__pycache__"):
    import shutil
    shutil.rmtree(cache)
sys.exit(1 if bad else 0)
