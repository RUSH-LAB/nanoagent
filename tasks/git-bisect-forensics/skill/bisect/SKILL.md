---
name: bisect
description: Find, for each test failing at the newest commit of a Python project's exported history, the commit that broke it, by running the tests at its commits.
---

# Finding the commits that broke the tests

Someone gives you a small Python project's commit history, exported as one JSON file, and asks which commit broke its tests. Several tests may fail at the newest commit, broken by different commits. For each of them, find the commit that broke it, the newest commit where it still passed, and the commits between them that tell you nothing about it, by running the tests yourself.

## The history file

The file is one object with the keys `repo` (the project's name) and `commits`, a list ordered by date, oldest first. Each commit has `id` (10 lowercase hex digits), `parents`, `author`, `date`, `message` and `changes`. `parents` lists the ids of its parent commits: none for the first commit, one for an ordinary commit, and two for a merge commit, whose first parent is the branch it was merged into and whose second is the merged branch's last commit.

`changes` maps each file path the commit touches to the file's full new content, or to null when the commit deletes the file. The files at a commit are the files at its first parent with its changes applied (the first commit starts from no files). A merge commit's changes are relative to its first parent, so they hold everything the merged branch brought in.

Because the list is ordered by date, the commits of side branches are interleaved with those of the main branch, and applying the list's changes one after another does not give the files at a commit. The main branch is the newest commit (the last one in the list), its first parent, that commit's first parent, and so on back to the first commit. Only main-branch commits count: commits that only a side branch holds are never tested and never reported, and a side branch's work reaches the main branch in its merge commit.

Every test you report passed at some earlier main-branch commit. A test can break, be fixed and break again.

## Running the tests at a commit

Write the files at that commit into an empty folder and, with that folder as the working directory, run

`python -I -B -m unittest discover -s tests -t . -v`

with a 10 second time limit. A test's id is the dotted name `unittest` prints in parentheses in its verbose line, such as `tests.test_core.CoreTest.test_round` in `test_round (tests.test_core.CoreTest.test_round) ... ok`.

The run is **complete** when it ends within 10 seconds and its output ends with unittest's summary: the `Ran N tests in ...` line followed by `OK` or `FAILED (...)`. A run that takes over 10 seconds, or whose interpreter exits or dies without that summary (whatever its exit code), is incomplete, even if it printed some test results before it stopped.

## A test's status at a commit

- **good**: the run is complete and the test passed (`ok`);
- **bad**: the run is complete and the test failed or errored (`FAIL` or `ERROR`);
- **skip**: anything else. The run is incomplete; or the test was skipped (`skipped ...`); or it did not run, because its test module failed to load (unittest then reports an error for the module, not for its tests), or because the test does not exist at that commit.

A skip tells you nothing about the test. A commit message is never evidence, whatever it claims to fix or break: only a test result decides a status.

## The answer

Report every test that is bad at the newest commit. For each of them, walking the main branch from its first commit to the newest:

- **Last good**: the newest main-branch commit where the test is good.
- **First bad**: the oldest main-branch commit after the last good one where the test is bad. An earlier break that was later fixed does not count.
- **Skipped**: the main-branch commits strictly between the last good and the first bad where the test's status is skip, oldest first.

Copy every id exactly as the history file writes it.

## Your reply

Say briefly how you found it, then end the reply with the answer between `<answer>` and `</answer>`, each on a line of its own, holding one line per test bad at the newest commit, in A to Z order of test id:

`<test id>: first bad <id>, last good <id>, skipped <ids>`

where `<ids>` is the skipped commits' ids, oldest first, separated by commas, or `none` when there are none. For example:

```
<answer>
tests.test_core.CoreTest.test_parse: first bad 1a2b3c4d5e, last good 0f9e8d7c6b, skipped none
tests.test_core.CoreTest.test_round: first bad 5e4d3c2b1a, last good 6b7c8d9e0f, skipped 99aa88bb77, 77cc66dd55
</answer>
```
