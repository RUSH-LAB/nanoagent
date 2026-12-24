---
name: locate-fault
description: Diagnose which single stuck-at fault explains a failing part's tester datalog, from the gate-level netlist (structural Verilog) and the datalog.
---

# Locate a single stuck-at fault

A test engineer gives you a block's gate-level netlist (structural Verilog) and the tester's datalog for a failing part, and wants the single stuck-at fault that explains it.

## The netlist

`input` and `output` list the primary inputs and outputs; every other net is a `wire`. Each gate line is a Verilog primitive, `and`, `or`, `nand`, `nor`, `xor` or `not`, with its instance name, then its **output net first** and then the nets it reads: `nor g3 (n3, n1, c)` drives `n3` with NOR of `n1` and `c`. `xor` is 1 when its two inputs differ.

## The datalog

A CSV, after any `#` comment lines, with one row per pattern: a column per primary input holding the bit applied (headed by the input's name), then for each output what a good part gives (`exp_<output>`) and what this part gave (`obs_<output>`), and PASS or FAIL.

## The fault

Exactly one net, a primary input, a wire or an output, is stuck at 0 or 1 on every pattern: whatever drives it is ignored, and every gate reading it sees the stuck value. The answer is a fault that, simulated, gives exactly the observed outputs on **every** pattern, passing ones included. A fault that reproduces all but one pattern is wrong, however close; so is blaming the failing output itself or the gate driving it without checking. Several faults can explain the datalog equally (they behave alike on every input); any one of them is right.

Simulate each candidate on every pattern rather than reasoning it out in your head.

## Output format

Explain briefly, then end your reply with `<answer>` on a line of its own, then the fault as the net's name, a space and `stuck-at-0` or `stuck-at-1` (for example `n4 stuck-at-1`), then `</answer>` on a line of its own.
