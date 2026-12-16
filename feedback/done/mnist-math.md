# [ ] mnist-math

Author: andrewhamara
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: data extraction, handwritten digits

Difficulty: Hard
  - Reason: Every digit must be read right, and a sheet can hold over a hundred handwritten digits (the budget page has about 35 numbers of 4 to 6 digits), some of them sloppy; one misread digit changes the result, so the agent has to look at each box closely rather than read the page at a glance

Skill summary: Someone scans a page of numbers written by hand (a lemonade stand's daily takings, a household budget with the bills under it, two classes' quiz marks) and asks for the total, what is left, the average or an even split; it reads every handwritten number, then adds, subtracts, multiplies, divides or averages them and gives each number and the result; for example, a budget of 236176 pence at the top of the page minus about 34 bills written underneath

Background (non-technical general description): MNIST is a well-known public collection of handwritten digit images, widely used to train and test machine-learning systems that read digits. The task imagines someone with a scan of handwritten numbers on squared paper who wants them read and then added, multiplied or averaged

## [ ] Task prompt

- Example: Hi! My son ran a lemonade stand every day of the summer holidays and wrote down what he took each day, in pence, one line a day on a sheet of squared paper. I've scanned it, it's lemonade.png. How much did he take altogether?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: The skill depends on one sheet layout: 28 pixel boxes, one number per row starting at column 0, leading zero boxes allowed
    - Why bundle: Anyone who needs to add up or compare numbers written on paper can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any scanned sheet of digits in this box layout, not just this prompt
- Reasonable: Yes
  - Reason: People do keep tallies, budgets and marks on paper and want them added up
- Why this specific skill: The box layout, the order of the numbers and the rounding rules are given only in the skill
- Could other common skills do it: No
  - Reason: Other common skills cannot know the sheet layout, the order in which the sheets are read or the answer format, and the run has no internet access

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the numbers read and the result the prompt asks for. The expected lines are computed by solve() in verifiers/answer.py from the digits each sheet was drawn from, pasted in each verifier from the MNIST labels. Every format rule it enforces (Number K lines, Result line, no leading zeros, remainder, 2 decimals) is in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares every Number line and the Result line exactly, so one misread digit fails
- Corner cases: The sheets are generated from MNIST digits, which is what gives an exact answer key; some MNIST digits are sloppy enough that even a person could misread them (a 4 like a 9, a 1 like a 7), so a run can fail on a digit the dataset itself makes ambiguous. Lines are compared as written, so two spaces after a colon would be rejected

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #64 (andrewhamara, ah315 and itamarbaryossef, ib38): Tasks (ah315, ib38): use cases 006-010 for nine kept tasks, and cinema-seat-map, a new task
- Merged: yes (caption-writer's files left out; on the merged branch the 10-case check passes for all nine tasks)
- What changed: cases 006-010 added, each with handwritten-digit sheets made from the 100 MNIST digits bundled with the original submission: 006 three numbers multiplied; 007 spending more than was saved (a negative result, order never swapped); 008 two sheets taken in the order the prompt names, not by file name, with an average of exactly 16.125 rounded half up; 009 a fixed-box form whose leading zeros don't count, divided with a remainder; 010 one number on the first sheet less every number on the second. Skill and solver unchanged.
- Review points it touches: Task prompt: five more prompts (a delivery note, savings, two scans, a fair form, opening and sales sheets). Difficulty: per the PR's Codex pilot, 17.6 tool calls on average and 9/10 right.
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

| Field | Before (staff review, old version) | Now (current task) |
|---|---|---|
| Decision | done | Still holds: PR #64 only adds cases 006-010; SKILL.md, answer.py and 001-005 are unchanged. |
| Task prompt | Natural (lemonade takings, budget, quiz marks) | Mostly natural: "The wholesaler scribbled our delivery on the back of a form and I've scanned it, delivery_note.png." 007 gives its trap away ("I have a feeling she's spent more than she had"), and 008's "take Mr Lee's first please" exists only to fix the Number line order, since the order doesn't change an average. |
| Skills | Box layout, sheet order, five operations, output format | Unchanged. Every new case uses a rule it states: multiply (006), a negative subtract (007), the named sheet order and half-up rounding (008), leading zeros and divide with remainder (009), subtract across two sheets (010). |
| Verifier | solve() in answer.py from the MNIST labels pasted in each verifier | Unchanged and still code: each new verifier lists the digits and their MNIST test indices, and solve() computes the lines. I rendered 006, 007, 009 and 010, and the images match the listed digits. No rule beyond the skill. |
| Use cases | 001-005 | 001-010. The new cases differ in operation and trap, but they are small (2 to 6 numbers, 6 to 16 digits, against 36 to 80 numbers on 001-003) and all built from about 25 low-index MNIST samples (test 2 to 134), reused across cases (test 37, 42, 66, 101 appear in four cases each). 010 repeats 002 (one number less a list), spread over two sheets. |
| Difficulty | Hard (over a hundred digits a sheet) | Hard for 001-003; 006-010 are easy to medium. With so few digits, a single misread is the only way to fail. The PR's Codex pilot got 9/10 right with 17.6 mean tool calls. |

- Open points from the staff review: sloppy MNIST digits that even a person could misread are still open. The new cases reuse the slanted 9 of test 78 in 007's 199 and 010's 947 (`verifiers/verifier_007.py:14`, `verifier_010.py:15`). Exact line comparison, where two spaces after a colon fail, is still open (`verifiers/answer.py:47`), as the skill's Output format allows. `./run.sh check task=mnist-math` reports only the expected 001-005 count line.
- New problems: none that break a case. The new cases are weak on difficulty because the sheets are short and draw on one small set of digit images. 007's prompt states the negative result the case tests.
- **Suggested decision: done** — The new cases are deterministic, follow the skill and test its remaining rules (multiply, negative subtract, named sheet order, half-up rounding, leading zeros, remainder). Longer sheets drawn from more varied MNIST samples would keep them as hard as 001-003.
