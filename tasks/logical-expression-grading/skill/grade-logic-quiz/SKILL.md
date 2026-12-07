---
name: grade-logic-quiz
description: Grade students' Boolean-expression answers to a logic quiz question against the answer key, with the fewest structural edits that would fix each wrong answer.
---

# Grading a logic quiz question

You have the quiz's answer key (`quiz_key.txt`: each question, its variables in order and the key expression) and the quiz site's export of the answers (`responses.csv`: a `Student` column, then one column per question, `Q1`, `Q2`, ...). You grade one question for every student in the export.

## Reading an expression

- Variables are the question's uppercase letters; the operators are `NOT`, `AND`, `XOR` and `OR`.
- Precedence, highest first: `NOT`, then `AND`, then `XOR`, then `OR`. So `A OR B AND C` means `A OR (B AND C)`. Binary operators of the same precedence group left to right: `A AND B AND C` is `(A AND B) AND C`.
- `NOT` applies to what immediately follows it: `NOT A AND B` is `(NOT A) AND B`.
- Parentheses only group. Whitespace and redundant parentheses never matter.
- An answer that is blank or cannot be read under these rules (an unclosed parenthesis, a stray symbol, a letter that is not one of the question's variables) is **unreadable**.

## Pass or fail

An answer **passes** when it gives the same value as the key on every row of the truth table, every combination of the variables. How it is written does not matter: `(E OR S) AND B` passes for the key `B AND (S OR E)`.

## Edits for a wrong answer

A readable answer that fails is graded by the fewest edits that turn it into some expression with the key's truth table (not necessarily the key itself). Each of these is one edit, at one place in the expression's tree:

- replace one variable with another of the question's variables;
- replace one binary operator with another (`AND`, `XOR`, `OR`);
- add or remove a `NOT` on any subexpression;
- add a binary operator with a single variable on either side of an existing subexpression (`A` becomes `A AND B` or `B AND A`), or remove a binary operator together with an operand that is a single variable;
- regroup three adjacent operands by one rotation, keeping their order and operators: `(A AND B) OR C` becomes `A AND (B OR C)`, and back.

Nothing else is an edit; in particular, swapping two operands is not one. Search exhaustively: try every single edit, then every pair, and so on, until one gives the key's truth table. The count is the grade's number of edits.

## Output format

Explain briefly, then end the reply with `<answer>`, one line per student in the export's order, and `</answer>`, each on a line of its own. A line is `<Student>: pass`, `<Student>: fail, 1 edit`, `<Student>: fail, <n> edits` for two or more, or `<Student>: fail, unreadable`, with the student's name as the export gives it. For example:

```
<answer>
Ana Costa: pass
Ben Hale: fail, 2 edits
Cleo Diaz: fail, unreadable
</answer>
```
