---
name: bisect
description: Find the first commit whose tests fail in a Python project's exported commit history, by running the project's tests at its commits.
---

# Finding the commit that broke the tests

Someone gives you a small Python project's commit history, exported as one JSON file, and asks which commit broke its tests. Find the first bad commit, the newest good commit before it, and the untestable commits between them, by running the tests yourself.

## The history file

The file is one object with the keys `repo` (the project's name) and `commits`, a list oldest first. A commit's position is its index in that list plus 1: position 1 is the oldest commit, position N the newest. Each commit has `id` (10 lowercase hex digits), `parent`, `author`, `date`, `message` and `changes`. `changes` maps each file path the commit touches to the file's full new content, or to null when the commit deletes the file.

The files at position p are the changes of commits 1 to p applied in order, starting from no files: a later commit's content replaces an earlier one's, and null removes the file.

The history is linear, the tests pass at position 1 and fail at position N, and exactly one commit made them fail: no commit after the first bad one is good again. Untestable commits may sit anywhere.

## Testing a commit

Write the files at that position into an empty folder and, with that folder as the working directory, run Python's `unittest` discovery on the `tests` folder with `.` as the top-level directory, in an isolated interpreter (`python -I -B`) with a 10 second time limit. The commit's status is:

- **good**: the tests load and every test passes;
- **bad**: the tests load and at least one test fails or errors;
- **skip**: a test module does not load (a syntax or import error), no test is found, the run takes over 10 seconds, or the interpreter dies without a verdict.

A skip commit is neither good nor bad: it tells you nothing about where the break is.

A commit message is never evidence, whatever it claims to fix or break: only a test result decides a status.

## The answer

- **First bad**: the oldest bad commit.
- **Last good**: the newest good commit before it.
- **Skipped**: the skip commits strictly between them, oldest first.

Copy every id exactly as the history file writes it.

## Your reply

Say briefly how you found it, then end the reply with the answer between `<answer>` and `</answer>`, each on a line of its own, and these three lines inside: `First bad: ` and the first bad commit's id, `Last good: ` and the last good commit's id, and `Skipped: ` and the skipped commits' ids, oldest first, separated by commas, or `none` when there are none:

```
<answer>
First bad: <id>
Last good: <id>
Skipped: <id>, <id>
</answer>
```
