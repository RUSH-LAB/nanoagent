---
name: tm-quiz
description: Write Turing machine and computability problems (deciders, computing machines, traces, debugging, decidability with Rice's theorem) with a checkable key, rubric and handout.
---

# Writing a Turing machine quiz with its key and rubric

A TA asks for Turing machine and computability problems for a quiz or homework, or hands over problems they already wrote and asks only for the key. You write the problems, an answer key, and the test inputs the course's autograder runs on a student's machine to give partial credit. Unless the TA gave their own handout, you also write the handout students get.

Work it out with code: simulate every machine on every input it is judged on.

## The machine model

Machines are Sipser's single-tape deterministic Turing machines. The tape is infinite to the right and holds the input from its first cell, blanks (`_`) after it; the head starts on the first cell (a blank for the empty input). A transition, for a state and the symbol under the head, gives the next state, the symbol written and a move, `L` or `R`; moving `L` on the first cell leaves the head there. The machine halts when it enters its accept or its reject state, which have no transitions. A missing transition sends the machine to its reject state in one step, leaving the tape and the head as they are.

A machine is judged on every input of length up to 12 over one symbol, 6 over two, or 6 over three, with a limit of 1000 steps: a run still going after 1000 steps counts as not halting. Every machine in the key has at most 20 states.

## The kinds of problem

Each problem is one of five kinds; the TA says which kinds, how many and for how many points, and the problems go in the order the TA lists them.

- **decide**: give a machine that decides a language: on every judged input it halts within the limit, accepting exactly the inputs in the language. The language is over the TA's alphabet and is one of these families:
  - **blocks**: strings x1^e1 ... xk^ek for given symbols (one to four blocks, neighboring blocks different) whose exponents e1..ek ≥ 0 meet every condition; a string is in it if some choice of exponents spells it and meets the conditions;
  - **counts**: strings whose numbers of each symbol meet every condition (one to three);
  - **palindromes** (optionally only even length), **copies** (ww), **squares** (one symbol, length a perfect square) and **powers** (one symbol, length a power of two: 1, 2, 4, 8, ...).

  A condition is linear: coefficients times the exponents (blocks) or the symbol counts (counts, in the alphabet's order), added up, compared with a constant by =, <, <=, > or >=.
- **compute**: give a machine that computes a function: on every input in the function's domain up to the judged length it halts in its accept state with the tape holding exactly the output, from the first cell up to its last non-blank cell. The functions, with their input symbols in this order:
  - `unary_add`, symbols `1` and `+`: 1^m+1^n becomes 1^(m+n);
  - `unary_double`, symbol `1`: 1^n becomes 1^(2n);
  - `unary_monus`, symbols `1` and `-`: 1^m-1^n becomes 1^(m−n), or nothing when n > m;
  - `binary_increment`, symbols `0` and `1`, a nonempty binary number becomes its value plus one in binary, as wide as the input (leading zeros kept) unless it needs one digit more;
  - `copy`, symbols `a` and `b`: w becomes w#w;
  - `reverse`, symbols `a` and `b`: w becomes w backwards.
- **trace**: give the configurations of a machine on an input, from the start configuration to the halting one. A configuration is the tape left of the head (every cell from the first, blanks included), the state, and the tape from the head up to the last non-blank cell (empty when the head is past it). The machine must halt on the input; if you choose the input yourself, give it at least 3 symbols.
- **debug**: a machine that should decide a language does not. Find a shortest judged input it gets wrong (it does not halt on it within the limit, or answers it wrongly) and give a fixed machine that decides the language.
- **classify**: is a language of machine descriptions {⟨M⟩ : M has the property} **decidable**, **semi-decidable** or **neither**? The three do not overlap: semi-decidable means semi-decidable but not decidable, and neither means neither decidable nor semi-decidable (its complement may still be semi-decidable, as for an empty L(M)). The properties:

  | name | fields | M has the property when |
  |---|---|---|
  | `states_at_most` | `k` | M has at most k states |
  | `states_even` | | M has an even number of states |
  | `halts_within` | `input`, `steps` | M halts on the input within that many steps |
  | `halts_on` | `input` | M halts on the input |
  | `rejects` | `input` | M halts on the input and rejects it |
  | `accepts` | `input` | M accepts the input |
  | `accepts_at_least` | `k` | L(M) has at least k strings |
  | `accepts_at_most` | `k` | L(M) has at most k strings |
  | `language_finite` | | L(M) is finite |
  | `language_infinite` | | L(M) is infinite |
  | `language_all` | | L(M) is every string |

  `k` is 0 to 5, `input` a string over the TA's alphabet of at most 6 symbols, `steps` 1 to 10000. Say also whether Rice's theorem applies: it does exactly when the property depends only on L(M), so two machines with the same language both have it or both lack it, and some machine has it and some does not. When it applies, give two witnesses: a machine whose language has the property and one whose language does not, each plain from its table: either it can never reach its accept state from its start state (its language is empty), or its start state goes to its accept state on every input symbol and on the blank (its language is every string).

No two decide problems may have the same language (two languages count as the same when they agree on every judged input), no two compute problems the same function, no two trace problems the same input, and no two classify problems the same property. Follow the TA's other wishes: a mix of language families, how many classify problems have each answer, how many use Rice's theorem.

If the TA gives machines, inputs or functions, the key uses them, in the order the TA gives them (a given machine with exactly its transitions, though you may name its states as you like and may write its rejecting moves out as transitions to the reject state; a JFLAP file's state names are its `name` attributes, its empty read or write is the blank, its final state is the accept state, and its missing transitions reject). If the TA gives a handout of their own problems, the key's problems are theirs, in their order and with their points: write each language or property as a description that means exactly the same. Never edit their handout and do not write a new one.

## The rubric

Decide and compute problems get autograder test inputs, each a judged input (in the function's domain, for compute) listed once, with points that are positive, in whole points or with at most two decimals, and add up exactly to the problem's points.

- Decide: each test is marked with whether the language has it; a student's machine earns its points when it accepts a test in the language and does not accept (rejects or runs past the limit on) a test outside it.
- Compute: each test gives its correct output; a student's machine earns its points when it halts in its accept state with exactly that output.

The tests must catch every single mistake in the key's machine. A single mistake changes one transition: the transition left out, or its next state, written symbol (another tape symbol) or move changed. For every machine made by one such mistake that no longer decides the language (or computes the function) on the judged inputs, some test must not earn its points on it. If the TA hands over wrong student machines they want caught, some test must also not earn its points on each of those that does not decide the language.

## The handout

The handout is for students: each problem's question, with no answer machine, configurations, failing input, answer or witness. Write each problem as a `problem` environment holding its points, define the environment in the preamble, and put whatever title and instructions you like around the problems.

## Output format

Write these files in the working folder:

`key.json`: one JSON object with exactly `problems`, a list of the problems in order. A machine is an object with exactly `states` (distinct names), `start`, `accept`, `reject`, `input` (its input symbols, one character each, in the alphabet's order, never `_`), `tape` (every symbol it uses, the input symbols and `_` among them) and `transitions`: an object keyed by state, each an object keyed by the symbol read whose value is `[next state, symbol written, "L" or "R"]`. Each problem is an object with exactly these fields, by kind:
- every problem: `kind` (`"decide"`, `"compute"`, `"trace"`, `"debug"` or `"classify"`) and `points`, its whole points;
- decide: `language`, an object with `alphabet` (the TA's symbols, in the order the TA gives them) and `family`, plus: blocks has `blocks` (a list of symbols, like `["a", "b"]`) and `conditions` (a list of zero to three); counts has `conditions` (a list of one to three); palindromes has `even` (`true` or `false`); squares and powers have `symbol` (one symbol); copies nothing more. A condition is an object with exactly `coefficients` (whole numbers from -3 to 3, not all 0), `relation` and `constant` (a whole number from -10 to 10). Then `machine`, and `rubric`, a list of objects with exactly `input`, `accept` (`true` or `false`) and `points`;
- compute: `function` (its name), `machine` (with the function's input symbols) and `rubric`, a list of objects with exactly `input`, `output` and `points`;
- trace: `machine`, `input`, and `configurations`, a list of objects with exactly `left`, `state` and `right` (strings);
- debug: `machine` (the TA's), `language`, `input` (the shortest failing input) and `fixed` (the fixed machine);
- classify: `property` (an object with `name` and its fields), `answer` (`"decidable"`, `"semi-decidable"` or `"neither"`), `rice` (`true` or `false`) and `witnesses`: an object with exactly `yes` and `no`, two machines over the TA's alphabet, when Rice's theorem applies, else `null`.

```json
{"problems": [{"kind": "classify", "points": 5, "property": {"name": "accepts", "input": "ab"},
  "answer": "semi-decidable", "rice": true,
  "witnesses": {
    "yes": {"states": ["q0", "qa", "qr"], "start": "q0", "accept": "qa", "reject": "qr", "input": ["a", "b"],
            "tape": ["a", "b", "_"], "transitions": {"q0": {"a": ["qa", "a", "R"], "b": ["qa", "b", "R"], "_": ["qa", "_", "R"]}}},
    "no": {"states": ["q0", "qa", "qr"], "start": "q0", "accept": "qa", "reject": "qr", "input": ["a", "b"],
           "tape": ["a", "b", "_"], "transitions": {}}}}]}
```

`quiz.tex`, unless the TA gave their own handout (then leave their file unchanged and write no `quiz.tex`): a LaTeX handout with each problem, in the key's order, written as `\begin{problem}[P]` or `\begin{problem}{P}` (matching how you define the environment), its question, then `\end{problem}`, where P is its points (a trailing word `points` is fine). LaTeX comments are ignored.

End your reply with `<answer>`, then one line per problem in order, then `Total: T points`, the sum of all points, then `</answer>`, each on a line of its own. A problem's line is `Problem N: P points, ` followed by: for decide, `K strings of length at most 4 in the language`; for compute, `S states` (its machine's); for trace, `D steps` (configurations minus one); for debug, `shortest failing input length K`; for classify, its answer (`decidable`, `semi-decidable` or `neither`). For example:

```
<answer>
Problem 1: 10 points, 3 strings of length at most 4 in the language
Problem 2: 5 points, semi-decidable
Total: 15 points
</answer>
```
