---
name: regex-quiz
description: Write a regular expressions quiz for a theory of computation course, with an answer key, autograder test strings and a student handout.
---

# Writing a regular expressions quiz with its key and rubric

A TA asks for regular expression problems for a quiz or homework, or hands over problems they already wrote and asks only for the key. You write the problems, an answer key, and the test strings the course's autograder runs on a student's regex to give partial credit. Unless the TA gave their own handout, you also write the handout students get.

Work it out with code, not by eye: turn regexes into automata, compare them, and check every test string by running it.

## The notation

Regexes use the course's notation over the TA's alphabet (single lowercase letters or digits):

- a symbol of the alphabet matches itself; `ε` matches the empty string; `∅` matches nothing;
- `R|S` is union, `RS` (written side by side) is concatenation, `R*` is zero or more copies of R and `R+` is one or more (RR*);
- parentheses group. `*` and `+` bind tightest, then concatenation, then `|`. Whitespace is ignored and nothing else is allowed (no `?`, character classes or anchors).

A regex's length is its number of characters, whitespace not counted (`ε` and `∅` are one character each). An answer regex is at most 200 characters, and a regex given to students in a problem at most 30, unless the TA sets a shorter limit for answers. If the TA does not allow `+`, no regex in the key may use it. Mind the identities students forget: `∅*` is `ε`, `R∅` is `∅`, `(ε|R)*` is `R*`.

## The kinds of problem

Each problem is one of four kinds; the TA says which kinds they want, how many and for how many points, and the problems go in the order the TA lists them.

- **write**: give a regex for a language described in words. The language is one to three conditions on a string, combined so that a string must meet all of them (`all`) or at least one (`any`):

  | kind | meaning | wording |
  |---|---|---|
  | `contains` | the word appears somewhere as consecutive symbols | contain W |
  | `starts_with` | the string begins with the word | start with W |
  | `ends_with` | the string ends with the word | end with W |
  | `count_mod` | the number of times the symbol occurs, divided by the modulus, leaves the remainder | have a number of X's that leaves remainder R when divided by M |
  | `length_mod` | the length, divided by the modulus, leaves the remainder | have a length that leaves remainder R when divided by M |
  | `at_least` | the symbol occurs at least that many times | have at least K X's |

  Any condition may be negated, which means its opposite; its wording then starts with "do not". A word has 1 to 6 symbols, a modulus is 2 to 6, a remainder 0 up to one less than the modulus, and a count 1 to 5. The language's sentence, which the handout states word for word, is `all strings of A that C.`, where A names the alphabet's symbols in order as `a's and b's` (or `0's and 1's`, `a's, b's and c's`) and C is the conditions' wordings in order, joined by ` and ` for `all` or ` or ` for `any`; for example: all strings of a's and b's that contain aba and do not end with b. Use straight apostrophes.
- **convert**: give a regex for the language of a DFA. The DFA is complete: every state has exactly one transition on each symbol.
- **complement**: give a regex for the complement of a given regex's language, the strings over the alphabet it does not match.
- **equivalence**: say whether two given regexes match exactly the same strings and, if not, give a witness: a string matched by exactly one of them, as short as any such string. The two must be different regexes (not the same regex up to whitespace), and the point is that they look alike.

The answer language of a write, convert or complement problem must have at least one string and must not have every string. No two of these problems may have the same answer language, even written differently, and no two equivalence problems may ask about the same two languages. If the TA hands over an earlier quiz to avoid repeating, no problem may repeat one of its answer languages or equivalence pairs either. Follow any other wish of the TA, such as how many equivalence pairs are equivalent.

If the TA gives DFAs for convert problems, the key's DFAs have their languages, in the order the TA gives them. If the TA gives a handout of their own problems, the key's problems are theirs, in their order and with their points: translate each into a language description that has exactly the same strings, never edit their handout and do not write a new one.

## The rubric

Write, convert and complement problems get autograder test strings. The autograder runs each one on a student's regex and gives the string's points when the student's regex matches it or not the way the answer language does. So for each such problem:

- Each test string is over the alphabet, listed once, marked with whether the answer language has it (the empty string is a fine test).
- The points are positive, in whole points or with at most two decimals, and add up exactly to the problem's points.
- The tests must catch every single mistake in the key's regex. Read the regex with a run of concatenations, or of unions, as one list of parts however it is parenthesized (`(ab)c` is the parts a, b and c). A single mistake changes one place in it: a symbol written as another symbol of the alphabet; `ε` written as `∅` or `∅` as `ε`; a `*` or `+` left off, or one written as the other; a `*` added to a part that has no `*` or `+` of its own, or to the whole regex; one part of a concatenation or union left out; or a concatenation written as a union of the same parts, or a union as a concatenation. For every regex made by one such mistake that does not have the answer language, some test string must get a different answer from it.
- If the TA hands over wrong student answers they want caught, some test string must also get a different answer from each of those that does not have the answer language.

## The handout

The handout is for students, so it gives away nothing of the key: no answer regexes, test strings or verdicts. Write each problem as a `problem` environment holding its points and its question: a write problem states its language's sentence, a convert problem shows its DFA (a transition table or a drawing), and complement and equivalence problems show their given regexes in the notation above (in `\texttt{...}` or math; `\varepsilon`, `\emptyset`, `\cup`, `\mid` and `^*` may stand for `ε`, `∅`, `|` and `*`). Define the environment in the preamble and put whatever title and instructions you like around the problems.

## Output format

Write these files in the working folder:

`key.json`: one JSON object with exactly `problems`, a list of the problems in order. Each problem is an object with exactly these fields, by kind:
- every problem: `kind` (`"write"`, `"convert"`, `"complement"` or `"equivalence"`) and `points`, its whole points;
- write: `language`, an object with exactly `alphabet` (the TA's symbols as one-character strings, in alphabetical order), `match` (`"all"` or `"any"`) and `conditions`, a list of 1 to 3 objects, each with `kind` and that kind's fields (`contains`, `starts_with` and `ends_with` have `word`; `count_mod` has `symbol`, `modulus` and `remainder`; `length_mod` has `modulus` and `remainder`; `at_least` has `symbol` and `count`) and optionally `"negated": true`;
- convert: `dfa`, an object with exactly `states` (distinct state names), `start`, `accept` (a list of state names) and `transitions`, giving each state an object that maps every symbol to a state name;
- complement: `given`, the regex whose complement is asked for;
- write, convert and complement: `regex`, the answer, and `rubric`, a list of test strings, each an object with exactly `string`, `accept` (`true` or `false`) and `points` (a JSON number);
- equivalence: `left` and `right`, the two regexes, `equivalent` (`true` or `false`), and `witness`, the witness string, or `null` when they are equivalent.

```json
{"problems": [
  {"kind": "write", "points": 10,
   "language": {"alphabet": ["a", "b"], "match": "all", "conditions": [{"kind": "ends_with", "word": "b"}]},
   "regex": "(a|b)*b",
   "rubric": [{"string": "b", "accept": true, "points": 4}, {"string": "", "accept": false, "points": 3}, {"string": "ba", "accept": false, "points": 3}]},
  {"kind": "equivalence", "points": 5, "left": "(ab)*", "right": "a*b*", "equivalent": false, "witness": "a"}]}
```

`quiz.tex`, unless the TA gave their own handout (then leave their file unchanged and write no `quiz.tex`): a LaTeX handout with each problem, in the key's order, written as `\begin{problem}[P]` or `\begin{problem}{P}` (matching how you define the environment), its question, then `\end{problem}`, where P is its points. A write problem's question contains its sentence exactly as above (line breaks in it are fine); a complement or equivalence problem's question contains each of its given regexes. Once those sentences and given regexes are taken out, nothing in the file is an answer regex of five or more characters, and no word of its own (letters and digits between other characters) is a test string of four or more symbols from the key.

End your reply with `<answer>`, then one line per problem in order, then `Total: T points`, the sum of all points, then `</answer>`, each on a line of its own. A problem's line is `Problem N: P points, S states` for write, convert and complement problems, where S is the number of states of the smallest complete DFA for its answer language, counting a dead state when it needs one; and for equivalence problems `Problem N: P points, equivalent`, or `Problem N: P points, not equivalent, shortest witness length K` with K its witness's length. For example:

```
<answer>
Problem 1: 10 points, 2 states
Problem 2: 5 points, not equivalent, shortest witness length 1
Total: 15 points
</answer>
```
