---
name: dfa-quiz
description: Write a DFA design quiz for a theory of computation course, with an answer key, autograder test strings and a student handout.
---

# Writing a DFA quiz with its key and rubric

A TA asks for DFA design problems ("design a DFA for the language of ...") for a quiz or homework, or hands over problems they already wrote and asks only for the key. You write each problem's language, an answer DFA, and the test strings the course's autograder runs on a student's DFA to give partial credit. Unless the TA gave their own handout, you also write the handout students get.

Work it out with code, not by eye: build the DFAs, compare them, and check every test string by running it.

## The languages

Every problem's language is described by one to three conditions on a string over the TA's alphabet, combined so that a string must meet all of them (`all`) or at least one of them (`any`). The kinds of condition:

| kind | meaning | sentence wording |
|---|---|---|
| `contains` | the word appears somewhere as consecutive symbols | contain W |
| `starts_with` | the string begins with the word | start with W |
| `ends_with` | the string ends with the word | end with W |
| `count_mod` | the number of times the symbol occurs, divided by the modulus, leaves the remainder | have a number of X's that leaves remainder R when divided by M |
| `length_mod` | the string's length, divided by the modulus, leaves the remainder | have a length that leaves remainder R when divided by M |
| `at_least` | the symbol occurs at least that many times | have at least K X's |

Any condition may be negated, which means its opposite; its wording then starts with "do not" (do not contain W, do not have at least K X's). A word has 1 to 6 symbols, a modulus is 2 to 6, a remainder 0 up to one less than the modulus, and a count 1 to 5. The empty string has length 0, contains no word, and has zero of every symbol. A language with no strings at all, or with every string, is not a problem: never set one.

Each language has a sentence, which the handout states word for word:

    all strings of A that C.

where A names the alphabet's symbols in the key's order as `a's and b's` (or `0's and 1's`, `a's, b's and c's`), and C is the conditions' wordings in the key's order, joined by ` and ` for `all` or ` or ` for `any`. For example: all strings of a's and b's that contain aba and do not end with b. Use straight apostrophes.

## Problems

- Give exactly as many problems as the TA asks for, each worth the points they say, in whole points.
- No two problems may have the same language, even written differently (`contain a` and `have at least 1 a's` are the same language). If the TA hands over an earlier quiz to avoid repeating, no problem may have the same language as any of its problems either.
- A problem's size is the number of states of the smallest complete DFA for its language, counting the dead state when it needs one (`start with a` over a and b needs 3 states). When the TA wants problems of a certain difficulty in states, every problem's size must be in that range.
- Follow any other wish of the TA about the languages: which kinds of condition the class has covered, how many conditions each problem combines, problems that are each other's complement (two languages are complements when each string is in exactly one of them).
- If the TA gives you a handout of their own problems, the key's languages are theirs, in their order and with their points: translate each problem into a language description that has exactly the same strings. Never edit their handout and do not write a new one.

## The answer DFA

Each problem's key has one DFA for exactly its language. It must be complete: every state has exactly one transition on each symbol of the alphabet, so any dead state is drawn. Any number of states is fine, unless the TA asks for proof that the keys are minimal: then the DFA must be the smallest one and the key gives a fooling set, one string for each of its states, no two of them equivalent (for every two of them, some suffix makes one string in the language and the other not). That set proves no smaller DFA exists.

## The rubric

The autograder runs each test string on a student's DFA and gives the string's points when the student's DFA accepts or rejects it the way the language does. So for each problem:

- Each test string is over the alphabet, listed once, marked with whether the language accepts it (the empty string is a fine test).
- The points are positive, in whole points or with at most two decimals, and add up exactly to the problem's points.
- The tests must catch every single mistake in the answer DFA: for every DFA made from the key by sending one transition to a different state, or by making one state accepting instead of rejecting or the other way, if that DFA does not have the same language, some test string gets a different answer from it.
- If the TA hands over wrong student answers they want caught, some test string must also get a different answer from each of those that does not have the language. Student DFAs in JFLAP files may leave out transitions; a missing transition rejects the string, as in JFLAP.

## The handout

The handout is for students, so it gives away nothing of the key: no answer DFA and no test strings. Write each problem as a `problem` environment holding its points and stating its language's sentence, define the environment in the preamble, and put whatever title and instructions you like around them.

## Output format

Write these files in the working folder:

`key.json`: one JSON object with exactly `problems`, a list of the problems in order. Each problem is an object with exactly:
- `points`: its whole points.
- `language`: an object with exactly `alphabet` (the TA's symbols as one-character strings, in alphabetical order), `match` (`"all"` or `"any"`) and `conditions`, a list of 1 to 3 objects. Each condition has `kind` and that kind's fields, and may have `"negated": true` (leaving it out means false): `contains`, `starts_with` and `ends_with` have `word`; `count_mod` has `symbol`, `modulus` and `remainder`; `length_mod` has `modulus` and `remainder`; `at_least` has `symbol` and `count`. Numbers are whole numbers and symbols and words are strings.
- `dfa`: an object with exactly `states` (a list of distinct state names), `start` (a state name), `accept` (a list of state names) and `transitions`, an object giving each state an object that maps every symbol of the alphabet to a state name.
- `rubric`: a list of test strings, each an object with exactly `string`, `accept` (`true` or `false`) and `points` (a JSON number).
- `fooling_set`: only when the TA asks for proof that the keys are minimal, a list with one string per state of the problem's DFA.

```json
{"problems": [{"points": 10,
  "language": {"alphabet": ["a", "b"], "match": "all", "conditions": [{"kind": "ends_with", "word": "b"}]},
  "dfa": {"states": ["q0", "q1"], "start": "q0", "accept": ["q1"],
          "transitions": {"q0": {"a": "q0", "b": "q1"}, "q1": {"a": "q0", "b": "q1"}}},
  "rubric": [{"string": "b", "accept": true, "points": 5}, {"string": "", "accept": false, "points": 2.5},
             {"string": "ba", "accept": false, "points": 2.5}]}]}
```

`quiz.tex`, unless the TA gave their own handout (then leave their file unchanged and write no `quiz.tex`): a LaTeX handout with each problem, in the key's order, written as `\begin{problem}[P]` or `\begin{problem}{P}` (matching how you define the environment), its text, then `\end{problem}`, where P is its points. Its text contains its language's sentence exactly as above (line breaks in it are fine). Once those sentences are taken out, nothing in the file is a test string of four or more symbols from the key standing as a word of its own (letters and digits between other characters).

End your reply with `<answer>`, then one line per problem in order, `Problem N: P points, S states`, where S is its size (the smallest complete DFA's states, as above), then `Total: T points`, the sum of all points, then `</answer>`, each on a line of its own. For example:

```
<answer>
Problem 1: 10 points, 3 states
Problem 2: 10 points, 4 states
Total: 20 points
</answer>
```
