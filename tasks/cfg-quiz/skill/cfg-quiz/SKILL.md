---
name: cfg-quiz
description: Write context-free grammar problems for a theory of computation course (grammars, derivations, ambiguity, Chomsky normal form) with a checkable key, rubric and handout.
---

# Writing a context-free grammar quiz with its key and rubric

A TA asks for context-free grammar problems for a quiz or homework, or hands over problems they already wrote and asks only for the key. You write the problems, an answer key, and the test strings the course's autograder runs on a student's grammar to give partial credit. Unless the TA gave their own handout, you also write the handout students get.

Work it out with code, not by eye: generate each grammar's strings, compare them with the language, and check every derivation step.

## Grammars

A grammar is written as lines in the course's plain-text notation, like JFLAP's:

    S -> aSb | ε
    B -> bB | b

The variable on the left of the first line is the start variable. A variable is a capital letter, followed by digits when the alphabet has no digits (`S0`, `A1`, as in Sipser's conversion); every other character is a terminal and must be a symbol of the TA's alphabet, except whitespace (ignored), `->`, `|` (between alternatives) and `ε` (an alternative that is the empty string, written alone). Each line has exactly one `->`; a variable may have several lines; every variable used on a right side has rules. A grammar has at most 12 variables and 30 productions (an alternative is one production), unless the TA sets lower limits.

Two grammars, or a grammar and a language, are compared on every string of length up to 10 over two symbols (16 over one, 7 over three, 6 over four): they agree when they have exactly the same strings among those. That is what "generates the language" means here.

## The kinds of problem

Each problem is one of four kinds; the TA says which kinds, how many and for how many points, and the problems go in the order the TA lists them.

- **write**: give a grammar for a language. The language is described as in the course's pumping lemma quizzes, and must be context-free:
  - **blocks**: strings x1^e1 x2^e2 ... xk^ek for given symbols x1..xk (one to four blocks, neighboring blocks different symbols, a symbol may come back later), where the exponents e1..ek ≥ 0 meet every condition; a string is in it if some choice of exponents spells it and meets the conditions;
  - **counts**: all strings over the alphabet whose numbers of each symbol meet every condition (one to three);
  - **palindromes**: strings that read the same backwards, optionally only those of even length.

  A condition is linear: coefficients times the exponents (for blocks) or the symbol counts (for counts, in the alphabet's order), added up, compared with a constant by =, <, <=, > or >=. For example, blocks a, b with 1·e1 − 1·e2 = 0 is a^n b^n. The language must have at least one string and not every string up to the comparison length.
- **cnf**: convert a grammar to Chomsky normal form (Sipser's): every rule is A -> BC with B and C variables, neither of them the start variable, or A -> a with a a terminal, and only the start variable may have ε. The converted grammar generates what the given one does.
- **derive**: give a leftmost derivation of a string in a grammar: the sentential forms from the start variable to the string, each made from the one before by replacing its leftmost variable with one of that variable's alternatives (write the empty sentential form as `ε`).
- **ambiguous**: show a grammar is ambiguous: a string with two different leftmost derivations. (Proving a grammar unambiguous has no such certificate, so problems only ever ask to show ambiguity.)

No two write or cnf problems may have the same language, no two ambiguous problems may have grammars that generate the same strings, and no two derive problems may ask for the same string. If the TA hands over an earlier set to avoid repeating, no write problem may have the language of one of its problems. When you choose a grammar to convert yourself, pick one that is not already in Chomsky normal form. Follow the TA's other wishes: string lengths for derivations, smaller grammars.

If the TA gives grammars, the key's problems use them, in the order the TA gives them (for derive problems, exactly the TA's rules). If the TA gives a handout of their own problems, the key's problems are theirs, in their order and with their points: write each language as a description that has exactly the same strings. Never edit their handout and do not write a new one.

## The rubric

Write and cnf problems get autograder test strings. The autograder runs each one through a student's grammar and gives the string's points when the grammar generates it or not the way the answer does. So for each such problem:

- Each test string is over the alphabet, at most the comparison length long, listed once, marked with whether the answer's language has it (the empty string is a fine test, written `""` or `"ε"`).
- The points are positive, in whole points or with at most two decimals, and add up exactly to the problem's points.
- The tests must catch every single mistake in the key's grammar for a write problem, and in the given grammar for a cnf problem (students who misread a rule before converting). A single mistake changes one production: the production left out (when its variable has another), one symbol left out of it, one terminal written as another terminal, one variable written as another variable of the grammar, or two neighboring different symbols swapped. For every grammar made by one such mistake that does not agree with the answer, some test string must get a different answer from it.
- If the TA hands over wrong student grammars they want caught, some test string must also get a different answer from each of those that does not agree with the answer. A student answer that is not a grammar in the notation needs no test.

## The handout

The handout is for students: each problem's question, with no answer grammar, derivation, witness or test string. Write each problem as a `problem` environment holding its points, define the environment in the preamble, and put whatever title and instructions you like around the problems.

## Output format

Write these files in the working folder:

`key.json`: one JSON object with exactly `problems`, a list of the problems in order. Each problem is an object with exactly these fields, by kind:
- every problem: `kind` (`"write"`, `"cnf"`, `"derive"` or `"ambiguous"`) and `points`, its whole points;
- write: `language`, an object with `alphabet` (the TA's symbols as one-character strings, in the order the TA gives them) and `family`, plus by family: `blocks` has `blocks` (a list of symbols) and `conditions` (zero to three); `counts` has `conditions` (one to three); `palindromes` has `even` (`true` or `false`). A condition is an object with exactly `coefficients` (one whole number from -3 to 3 per block, or per alphabet symbol for counts, not all 0), `relation` (`"="`, `"<"`, `"<="`, `">"` or `">="`) and `constant` (a whole number from -10 to 10). Then `grammar` (a list of rule lines) and `rubric`;
- cnf: `given` (the grammar to convert, a list of rule lines), `grammar` (the converted one) and `rubric`;
- rubric: a list of test strings, each an object with exactly `string`, `accept` (`true` or `false`) and `points` (a JSON number);
- derive: `grammar`, `string` and `derivation`, a list of sentential forms;
- ambiguous: `grammar`, `string` and `derivations`, a list of exactly two derivations.

```json
{"problems": [
  {"kind": "write", "points": 10,
   "language": {"alphabet": ["a", "b"], "family": "blocks", "blocks": ["a", "b"],
                "conditions": [{"coefficients": [1, -1], "relation": "=", "constant": 0}]},
   "grammar": ["S -> aSb | ε"],
   "rubric": [{"string": "ab", "accept": true, "points": 4}, {"string": "a", "accept": false, "points": 3},
              {"string": "ba", "accept": false, "points": 3}]},
  {"kind": "derive", "points": 5, "grammar": ["S -> aSb | ε"], "string": "aabb",
   "derivation": ["S", "aSb", "aaSbb", "aabb"]}]}
```

`quiz.tex`, unless the TA gave their own handout (then leave their file unchanged and write no `quiz.tex`): a LaTeX handout with each problem, in the key's order, written as `\begin{problem}[P]` or `\begin{problem}{P}` (matching how you define the environment), its question, then `\end{problem}`, where P is its points (a trailing word `points` is fine). LaTeX comments are ignored.

End your reply with `<answer>`, then one line per problem in order, then `Total: T points`, the sum of all points, then `</answer>`, each on a line of its own. A problem's line is `Problem N: P points, ` followed by: for write, `K strings of length at most 6` (how many strings of length 0 to 6 its language has); for cnf, `R rules` (the number of productions of the converted grammar); for derive, `D steps` (the derivation's number of forms minus one); for ambiguous, `witness length K`. For example:

```
<answer>
Problem 1: 10 points, 4 strings of length at most 6
Problem 2: 5 points, 3 steps
Total: 15 points
</answer>
```
