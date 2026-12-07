"""What every stuck-at-fault-locator verifier shares: the case's gate-level netlist (dut.v, structural Verilog) and
tester datalog (datalog.csv) read into the student's circuit, the student's rules.consistent_faults as the faults that
explain the log (equivalent, as its generator ensures), one of them as EXPECTED, and the check of the final reply."""

import csv
import json
import re
from pathlib import Path
from types import SimpleNamespace

from rules import behaviour, consistent_faults

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"
PRIMITIVES = {"and": "AND", "or": "OR", "nand": "NAND", "nor": "NOR", "xor": "XOR", "not": "NOT"}
ANSWER = re.compile(r"(\S+) stuck-at-([01])")


def circuit(case):
    """The student's circuit: inputs, outputs, gates (net, kind, inputs) in order, and the log entries."""
    text = (FILES / case / "dut.v").read_text(encoding="utf-8")
    inputs = re.search(r"^\s*input\s+([^;]+);", text, re.M).group(1).replace(" ", "").split(",")
    outputs = re.search(r"^\s*output\s+([^;]+);", text, re.M).group(1).replace(" ", "").split(",")
    gates = [SimpleNamespace(net=pins[0], kind=PRIMITIVES[kind], inputs=pins[1:])
             for kind, pins in ((m[1], m[2].replace(" ", "").split(","))
                                for m in re.finditer(r"^\s*(and|or|nand|nor|xor|not)\s+\w+\s*\(([^)]*)\);", text, re.M))]
    with open(FILES / case / "datalog.csv", newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(line for line in handle if not line.startswith("#")))
    log = [SimpleNamespace(inputs="".join(r[pin] for pin in inputs), expected="".join(r[f"exp_{pin}"] for pin in outputs),
                           observed="".join(r[f"obs_{pin}"] for pin in outputs)) for r in rows]
    return SimpleNamespace(inputs=inputs, outputs=outputs, gates=gates, log=log)


def diagnosis(case):
    """(EXPECTED, every fault that explains the log): the faults must all behave alike on every vector."""
    found = consistent_faults(circuit(case))
    if not found or len({behaviour(circuit(case), fault) for fault in found}) != 1:
        raise ValueError(f"case {case}: the log does not settle one fault")
    net, value = found[0]
    return [f"{net} stuck-at-{value}"], {f"{net} stuck-at-{value}" for net, value in found}


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()] if blocks else None


def check_fault(run, accepted):
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    if len(lines) != 1 or not ANSWER.fullmatch(lines[0]):
        return {"correct": False, "reason": f"the answer {lines} is not one line like n4 stuck-at-1"}
    if lines[0] not in accepted:
        return {"correct": False, "reason": f"{lines[0]} does not explain the datalog; {sorted(accepted)} do"}
    return {"correct": True, "reason": f"{lines[0]} explains every pattern of the datalog"}
