---
name: locate-fault
description: Finds the single stuck-at fault in a circuit that explains a faulty device's test log. Use it when asked to identify the fault from a seed, circuit, and test results.
---

# Locate fault

## Circuit and test log

- The circuit is combinational: AND, OR, NAND, NOR, and XOR gates take two inputs; NOT takes one. XOR outputs 1 when its inputs differ. Each gate drives its own net.
- A test log entry gives input bits in the circuit's input order and output bits in the circuit's output order, plus the expected fault-free outputs and the observed faulty outputs.
- An entry fails when expected and observed outputs differ. An output bit is failing if it differs in any failing entry.

## Fault model

- Exactly one net is stuck at 0 or 1 on every vector. The stuck net's driver is ignored, and every gate reading that net sees the stuck value. Primary inputs may also be stuck.
- On a vector where the net's fault-free value already equals the stuck value, the fault changes nothing.

## Finding candidates

- Use the provided per-net traces: each character of a trace is that net's fault-free value on that log entry, and its reaches list tells which outputs the net can influence.
- A candidate net must reach every failing output and must have the same fault-free value on every failing entry. Its stuck value is the opposite of that value.
- There are at most six such candidates.

## Selecting the fault

- Simulate the circuit with each candidate fault and count the log entries whose outputs match the observed faulty outputs.
- The correct fault is one whose match count equals the total number of log entries. Exactly one candidate does this.
- A fault with fewer matches is wrong, however close.

## Files

- In addition to `answer.json`, write a report JSON file at `faults/<seed>.json`, where `<seed>` is the case's seed number.
- The report JSON must contain exactly the keys `seed`, `net`, and `stuck_value`: respectively the case number, the suspected stuck net, and the stuck value (0 or 1).
- Use the same saved report path, case number, net, and stuck value in the answer file.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "seed": <a whole number: the case number, 1 to 100000>,
  "path": "<the path of the file you wrote besides answer.json, relative to your working directory, such as reports/x.json (never absolute)>",
  "net": "<the net suspected of being stuck>",
  "stuck_value": <a whole number: the value the net is stuck at, 0 or 1>
}
```

Its fields:

- `seed` (whole number): The case number, 1 to 100000
- `path` (text): The saved report, relative to your working directory
- `net` (text): The net suspected of being stuck
- `stuck_value` (whole number): The value the net is stuck at, 0 or 1
