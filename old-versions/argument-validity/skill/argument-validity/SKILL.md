---
name: argument-validity
description: Checks whether a conclusion follows from stated premises under classical propositional logic, formalizing English or symbolic arguments. Use it when asked to judge logical entailment or validity.
---

# Argument validity

## Task

Decide whether a conclusion follows from the given premises under classical propositional logic, check whether the premises are consistent, and back both answers with a checkable witness or refutation. You may use a shell, Python or any other available tool to compute truth tables or satisfiability.

## The argument

- When the user gives propositions, premises and a conclusion with formulas, use them exactly as given: the same identifiers and meanings in the same order, the same premise order, and every text and formula copied character for character.
- Otherwise give each distinct atomic proposition a short identifier with its meaning, keep the user's wording as each statement's text, and translate it yourself: "P only if Q" is P -> Q, "P if Q" is Q -> P, "P unless Q" is not Q -> P. Never turn an implication into its converse and never add a premise that was not stated.
- Formulas use identifiers, parentheses, not, and, xor, or, ->, <->, TRUE and FALSE. Precedence, highest to lowest: not, and, xor, or, ->, <->; -> associates to the right.

## Evaluation

- The argument is `valid` exactly when every truth assignment that makes all premises true also makes the conclusion true; otherwise it is `invalid`.
- The premises are consistent when some assignment makes them all true. If none does, the argument is valid vacuously: report `valid` with `premises_consistent` false.
- `consistency_witness`: when the premises are consistent, one complete assignment (every proposition exactly once) that makes all premises true; otherwise empty.
- `counterexample`: when the argument is invalid, one complete assignment that makes all premises true and the conclusion false; otherwise empty.
- `validity_certificate`: when the argument is valid, a refutation (below) of the premises together with the negated conclusion; otherwise empty.
- `inconsistency_certificate`: when the premises are inconsistent, a refutation of the premises alone; otherwise empty.

## Refutations

A refutation is checked against a clause encoding of the formulas:

- Proposition number i is its 1-based position in the proposition list. Each compound subformula gets a fresh gate variable, numbered after the propositions; identical subformulas share one gate, and `not` simply negates its operand's literal, with no gate.
- Each gate g over operands a and b adds the clauses that make g equal to its operation: for and, (a or not g), (b or not g), (not a or not b or g); for or, (not a or g), (not b or g), (a or b or not g); for a -> b, the or clauses with a negated; for xor and <->, one clause for each of the four rows of the gate's truth table forcing g to that row's value. A clause holding a literal and its negation is dropped.
- Each premise adds a unit clause asserting its formula; for the validity refutation the conclusion adds a unit clause asserting its negation.

The refutation is a list of whole numbers read as a tree in prefix order, starting at the root with no values chosen. At each node, run unit propagation (repeatedly set the last unassigned literal of any clause whose other literals are all false) from the values chosen on the path to that node:

- write 0 when propagation reaches a clause with every literal false (a conflict);
- otherwise write a proposition number i that propagation has not already set, then refute the branch with i false, then the branch with i true.

Only write 0 at a node where propagation conflicts, and never split where it already conflicts. So when propagation from no choices already conflicts, the refutation is exactly one 0.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "argument": {
    "propositions": [
      {
        "name": "<the proposition's identifier>",
        "meaning": "<what the proposition means>"
      }
    ],
    "premises": [
      {
        "text": "<the premise's original wording>",
        "formula": "<the premise's formula>"
      }
    ],
    "conclusion": {
      "text": "<the conclusion's original wording>",
      "formula": "<the conclusion's formula>"
    }
  },
  "validity": "<one of valid, invalid>",
  "premises_consistent": <true or false: true or false, not text>,
  "counterexample": [
    {
      "proposition": "<a proposition's identifier>",
      "value": <true or false: true or false, not text>
    }
  ],
  "consistency_witness": [
    {
      "proposition": "<a proposition's identifier>",
      "value": <true or false: true or false, not text>
    }
  ],
  "validity_certificate": [
    <a whole number: a whole number, not text>
  ],
  "inconsistency_certificate": [
    <a whole number: a whole number, not text>
  ]
}
```

List `counterexample` and `consistency_witness` sorted by `proposition`, A to Z (plain character order, as Python's sorted() gives). Empty lists are written as `[]`.
