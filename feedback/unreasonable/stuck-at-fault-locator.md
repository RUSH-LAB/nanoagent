# [ ] stuck-at-fault-locator

**Decision: Drop. Specialist chip-test work that fault-diagnosis software in the test flow already does, and on these textbook circuits (full adder, comparator, decoder) it is a coding exercise: simulate every wire stuck at 0 or 1 and keep the one that matches the tester log; one case is coursework for a VLSI testing class**

Author: pattenmlane
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: code analysis, chip testing

Skill summary: When a chip fails testing, one wire may be stuck always on or always off; from the chip's wiring and the test results it works out which wire it is

Background (non-technical general description): In chip manufacturing, every chip is run through a tester, and when a part fails, engineers try to work out which defect caused it. A standard simple model for defects is the stuck-at fault, where one wire in the circuit is permanently stuck at 0 or 1. The task uses a circuit described as a gate-level netlist and the tester's log of failing results

## [ ] Task prompt

- Example: Wafer sort flagged a die on our TC-12 test chip, in the full adder cell. I've attached the cell's netlist and the sort datalog. Assuming it's a single stuck-at fault, where is it?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It reads this team's netlist style (structural Verilog, output first) and tester datalog columns (exp_ and obs_)
    - Why bundle: Any test engineer with a netlist and a datalog can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any block's netlist and datalog
- Reasonable: No
  - Reason: Specialist work a tool already does; on textbook circuits it is a coding exercise
- Why this specific skill: It spells out the file formats and that the fault must match every pattern, passing ones included
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It asks for the fault that explains the datalog. The accepted faults are all those that reproduce every pattern, found by simulating the case's dut.v and datalog.csv (rules.py consistent_faults), and diagnosis() checks they all behave alike. The answer format is in the skill
- Too vague, what it would miss: Not too vague; only faults that reproduce every observed output are accepted, and equivalent faults are all accepted
- Corner cases: A fault equivalent to the right one on every input but not found as consistent is not likely, since all consistent faults are accepted. The answer needs exactly one space between net and stuck-at (fault.py ANSWER), so two spaces would be rejected

Feedback from human on verifiers:

TBA
