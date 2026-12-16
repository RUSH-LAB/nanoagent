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
