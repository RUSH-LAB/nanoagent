---
name: argument-validity
description: Decide whether the conclusion of an argument in plain English follows logically from its premises, and whether the premises can all be true together.
---

# Checking whether an argument is valid

Someone gives you one or more arguments, each a few premises and a conclusion, in ordinary English. For each argument you decide two things under classical propositional logic: whether it is **valid** and whether its premises are **consistent**. You judge only the logic, never whether the premises are actually true.

## 1. Formalize

Give each distinct simple claim a letter (the same claim worded two ways is one letter; its negation is "not" of that letter) and write every premise and the conclusion as a formula with not, and, or, xor (exactly one of), if-then (->) and if-and-only-if (<->). Translate exactly what is said:

- "If P, then Q", "Q if P", "P is sufficient for Q", "P guarantees Q": P -> Q.
- "P only if Q", "P requires Q", "Q is necessary for P", "P is not possible without Q": P -> Q. Never turn it around into Q -> P.
- "P if and only if Q", "P exactly when Q": P <-> Q.
- "P unless Q" means not Q -> P, and nothing more: it says nothing about what happens when Q is true. Read it as exclusive (P xor Q) only when the speaker says so outright ("but not both", "and only then").
- "Either P or Q" and "P or Q" are inclusive (P or Q, both allowed). They are exclusive (P xor Q) only when the speaker says so ("but not both", "exactly one of").
- "Neither P nor Q": not P and not Q. "Not both P and Q": not (P and Q).
- Use only the premises stated. Never add a premise from background knowledge or common sense, however obvious it seems, and never drop one.

## 2. Decide

- The argument is **valid** when every assignment of true and false to the letters that makes all the premises true also makes the conclusion true. Otherwise it is **invalid**: some assignment makes every premise true and the conclusion false. Check this with a truth table (Python in your shell is fine for many letters), not by feel.
- The premises are **consistent** when at least one assignment makes all of them true, and **inconsistent** when none does.
- An argument whose premises are inconsistent is valid, whatever its conclusion says, since no assignment makes the premises true and the conclusion false. Report it as valid and inconsistent; never call it invalid because the conclusion seems unrelated.

## 3. Your reply

Explain briefly how you formalized each argument and why it is valid or not (for an invalid one, the assignment that makes the premises true and the conclusion false). Then end the reply with the answer between `<answer>` and `</answer>`, each on a line of its own, holding one line per argument, in the order they were given, numbered from 1 (a single argument is 1), and nothing else: the number, a colon, `valid` or `invalid`, a comma, then `consistent` or `inconsistent`. For example:

```
<answer>
1: invalid, consistent
2: valid, consistent
3: valid, inconsistent
</answer>
```
