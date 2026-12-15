---
name: pumping-quiz
description: Write pumping lemma problems for a theory of computation course, with proofs as checkable strategies, a rubric of common wrong proofs, and a handout.
---

# Writing a pumping lemma quiz with its key and rubric

A TA asks for problems proving languages are not regular with the pumping lemma, sometimes mixed with "is this language regular?" questions, or hands over problems they already wrote and asks only for the key. You write each problem's language, a key that proves the answer, and a rubric of the wrong proofs students commonly give. Unless the TA gave their own handout, you also write the handout students get.

Check everything with code: play the pumping game below against every split, and run every DFA on every string it is compared on.

## The pumping game

The pumping lemma says: if L is regular, there is a pumping length p such that every string s in L of length at least p can be split as s = xyz, with |xy| at most p and |y| at least 1, so that x y^i z is in L for every i ≥ 0. To prove L is not regular, you win this game: for every p, choose a string s in L with |s| ≥ p; then for every such split, choose an i with x y^i z not in L.

A proof here is a strategy written as data:

- **the string**: a list of blocks, each a short word repeated a number of times that depends on p as c0 + c1·p + c2·p² (so `a` repeated p times, then `b` repeated p + 1 times, is s = a^p b^(p+1));
- **the pumping values**: one to three values of i from 0 to 5. For each split, at least one of them must take the string out of L.

A strategy proves L is not regular when it wins for every p from 1 to 8: for each such p its string is in L and at least p long, and for every split with |xy| at most p and |y| at least 1, one of its pumping values takes x y^i z out of L. Pumping down (i = 0) is the move when pumping up can stay in the language, as in "more a's than b's".

## The languages

Each language is over the TA's alphabet and is one of these families:

- **blocks**: strings x1^e1 x2^e2 ... xk^ek for given symbols x1..xk (one to four blocks, neighboring blocks different symbols, a symbol may come back later), where the exponents e1..ek ≥ 0 meet every condition. A string is in the language if some choice of exponents spells it and meets the conditions (with blocks a, b, a, the string `aa` can be e1 = 2 or e3 = 2).
- **counts**: all strings over the alphabet whose numbers of each symbol meet every condition (one to three conditions).
- **palindromes**: strings that read the same backwards, optionally only those of even length.
- **copies**: strings ww, some string written twice.
- **squares**: strings of one symbol whose length is a perfect square (0, 1, 4, 9, ...). The alphabet is still the TA's whole alphabet, so over a and b, `a^(n²)` has strings of a's only, and no string with a b.

A condition is linear: coefficients times the exponents (for blocks) or the symbol counts (for counts, in the alphabet's order), added up, compared with a constant by =, <, <=, > or >=. With a modulus, the condition is instead that the sum minus the constant is divisible by the modulus. For example, blocks a, b with 1·e1 − 1·e2 = 0 is a^n b^n; counts over a and b with 1·#a − 1·#b = 0 modulus 3 is "#a and #b leave the same remainder divided by 3".

Some of these languages look non-regular but are regular (a^n b^n with n ≤ 3 is finite; a modulus condition only needs a counter that wraps around). For a regular language there is no winning strategy; the answer is "regular", and the key gives a complete DFA (every state has exactly one transition on each symbol) that agrees with the language on every string of length up to 14 over two symbols, 9 over three, or 30 over one.

## Problems

- Give exactly the problems the TA asks for, with their points, in whole points. A "prove it is not regular" problem must have a non-regular language; for "regular or not" problems, answer each correctly.
- No two problems may have the same language. Two languages count as the same when they agree on every string of length up to 8; an earlier set the TA hands over to avoid repeating counts too.
- Follow the TA's other wishes: a mix of families, a problem that needs pumping down (its proof pumps only with i = 0), how many problems are secretly regular.
- If the TA gives a handout of their own problems, the key's problems are theirs, in their order and with their points: write each as a language description that has exactly the same strings. Never edit their handout and do not write a new one.

## The rubric: pitfalls

Each non-regular problem's key lists pitfalls: wrong strategies students commonly give (a string that is too short, one that is not in the language, a string whose blocks a split can pump without leaving the language, the wrong pumping value), at least two of them, each different, unless the TA asks for a set number. Each comes with its refutation, the p where it loses:

- if at that p its string is not in the language or is shorter than p, that is the refutation, with no split;
- otherwise a split at that p, given by |x| and |y| (|xy| at most p, |y| at least 1), for which every one of its pumping values keeps x y^i z in the language.

Each pitfall has the points a student loses for it: positive, at most the problem's points, in whole points or with at most two decimals. If the TA wants the deductions to add up to the problem's points, they must add up exactly.

## The handout

The handout is for students: each problem's language and question, without the key's strategies or pitfalls. Write each problem as a `problem` environment holding its points, define the environment in the preamble, and put whatever title and instructions you like around the problems.

## Output format

Write these files in the working folder:

`key.json`: one JSON object with exactly `problems`, a list of the problems in order. Each problem is an object with exactly:
- `kind`: `"nonregular"` or `"regular"`; and `points`, its whole points;
- `language`: an object with `alphabet` (the TA's symbols as one-character strings, in alphabetical order) and `family`, plus by family: `blocks` has `blocks` (a list of symbols) and `conditions` (a list of zero to three); `counts` has `conditions` (one to three); `palindromes` has `even` (`true` or `false`); `copies` has nothing more; `squares` has `symbol`. A condition is an object with exactly `coefficients` (one whole number from -3 to 3 per block, or per alphabet symbol for counts, not all 0), `relation` (`"="`, `"<"`, `"<="`, `">"` or `">="`) and `constant` (a whole number from -10 to 10), and optionally `modulus` (2 to 6, with `"="` only);
- for a non-regular problem, `proof` and `pitfalls`. `proof` is an object with exactly `string`, a list of one to six blocks, each an object with exactly `word` (1 to 4 symbols) and `count` (`[c0, c1, c2]`, whole numbers from -10 to 10 with c0 + c1·p + c2·p² never negative for p from 1 to 8), and `pump`, a list of one to three different whole numbers from 0 to 5. Each pitfall has the same `string` and `pump`, plus `p` (1 to 8), `x` and `y` (|x| and |y| of the split, or both `null` when its string is not in the language or shorter than p), and `points`;
- for a regular problem, `dfa`: an object with exactly `states` (distinct state names), `start`, `accept` (a list of state names) and `transitions`, giving each state an object that maps every symbol to a state name.

```json
{"problems": [{"kind": "nonregular", "points": 10,
  "language": {"alphabet": ["a", "b"], "family": "blocks", "blocks": ["a", "b"],
               "conditions": [{"coefficients": [1, -1], "relation": "=", "constant": 0}]},
  "proof": {"string": [{"word": "a", "count": [0, 1, 0]}, {"word": "b", "count": [0, 1, 0]}], "pump": [2]},
  "pitfalls": [
    {"string": [{"word": "ab", "count": [1, 0, 0]}], "pump": [0], "p": 2, "x": 0, "y": 2, "points": 5},
    {"string": [{"word": "a", "count": [0, 1, 0]}], "pump": [2], "p": 1, "x": null, "y": null, "points": 5}]}]}
```

`quiz.tex`, unless the TA gave their own handout (then leave their file unchanged and write no `quiz.tex`): a LaTeX handout with each problem, in the key's order, written as `\begin{problem}[P]` or `\begin{problem}{P}` (matching how you define the environment), its text, then `\end{problem}`, where P is its points. LaTeX comments are ignored.

End your reply with `<answer>`, then one line per problem in order, `Problem N: P points, not regular` or `Problem N: P points, regular, S states` with S the number of states of the smallest DFA equivalent to the key's DFA, then `Total: T points`, the sum of all points, then `</answer>`, each on a line of its own. For example:

```
<answer>
Problem 1: 10 points, not regular
Problem 2: 6 points, regular, 3 states
Total: 16 points
</answer>
```
