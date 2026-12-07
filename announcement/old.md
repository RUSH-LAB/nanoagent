# Old announcement 1: benchmark review (course staff)

Hi everyone,

As discussed in class, we are sharing the evaluation paper, benchmark code, and results from five reference harnesses.

The goal is to evaluate your agent or harness improvements on a common, verifiable benchmark. Please also review your contributed tasks and verifiers, revising simple tasks or adding meaningful use cases where appropriate.

1. Review the materials

Read the attached paper in full, including the appendices. It explains the evaluation procedure, difficulty categories, efficiency metrics, and interpretation of the results.

Review the student-benchmark branch and its README:

https://github.com/RUSH-LAB/nanoagent/tree/student-benchmark

Download the attached outputs.zip containing the recorded baseline results.

2. Locate and check your tasks

Find your original submissions under submissions/ and their corresponding benchmark tasks under tasks/.

The original submissions contain the formal NanoAgent task definitions and their source information. The converted benchmark tasks contain plain-English skills, use-case prompts, and programmatic verifiers.

Check that the converted descriptions, inputs, expected answers, and verifiers accurately represent your intended requirements. Correct any errors or omissions. Changes intended to affect benchmark runs must be reflected in tasks/.

If you cannot locate your task, contact the course staff with its original name and repository link.

3. Review your baseline results

Extract outputs.zip and open the outputs/ folder. Locate your tasks' runs across the five reference harnesses.

Review:

result.json: Correctness, errors, and efficiency measurements.
transcript.json: The recorded interaction and tool calls.
workspace/: Files produced or modified by the agent.
Determine each task's difficulty using the Codex CLI–based definition in Section 3 of the paper. Inspect the traces to understand successes, failures, and differences in efficiency.

4. Fork the branch and revise your tasks

Fork the repository, ensuring that your fork includes the student-benchmark branch, and work from that branch.

Easy tasks: Please revise them to involve more meaningful work.
Medium tasks: Revision is optional.
Additional contributions: You may add new tasks or meaningful use cases.
Keep the task descriptions, use cases, expected answers, and verifiers consistent. Introduce substantive work rather than unnecessary steps intended only to increase the tool-call count.

Rerun new or revised tasks and confirm that they are no longer in the easy category.

5. Evaluate your agent or harness

Use the provided five-harness results as reference baselines.

If you want to evaluate another harness, NanoAgent, or your modified agent, add the necessary integration in your fork. Ensure that it is compatible with the benchmark's command-line interface and evaluation procedure.

You may run evaluations in your own terminal. Using the RUSH Lab app is not required.

For comparisons, keep the task version, use cases, underlying model, and evaluation settings consistent. If you revise a task, evaluate the reference harness and your agent on those same revised cases.

6. Submit your changes and outputs

Submit a pull request and provide the relevant evaluation outputs. Include:

Your name or group members' names and the affected task names.
A brief description of what you changed and why.
Instructions and settings needed to reproduce your runs.
A concise comparison with the reference baselines.
The resulting difficulty category for new or revised tasks.
If the outputs are too large to include directly, provide a download link in the pull request.

Please submit new or revised benchmark tasks before Monday, December 7, so we can include them in the compiled dataset. This deadline applies to benchmark task contributions.

Please contact the course staff if you need assistance.

Best,
Agniva

# Old announcement 2: final project (Due 15th Dec, 11:59 pm CT)

Please submit your final report through Canvas as a PDF, following the format below. Only the report PDF should be submitted through Canvas.

You must also check in your code through the repository workflow described below. If that process does not work, you may send a separate ZIP file containing your code, Makefile, instructions for running the code, and a script that generates the main plot in your report.

You will have access to the Rush Lab application to support your development and evaluation.

Final Report Due: December 15, 11:59 p.m. CT

IMPORTANT: The report MUST include the NetIDs of ALL team members.

Final Report Format
0. Explore and Evaluate the App — try the Rush Lab app on each of your five selected tasks with different LLMs; per task–model: model, cached/input/output tokens, success or failure, where/why failures happened, latency; in a table, per task.
1. Task Selection — 1–2 paragraphs: the five tasks and why they are representative.
2. Task Validation — how the validation subroutine verifies correctness without an LLM call, why it catches corner cases, how it was developed and checked, prompts used.
3. Your Idea and Hypothesis — 1–2 paragraphs, concrete hypothesis and mechanism (bad vs good examples: search module for financial tasks; structured history checker for insurance claims; Bloom filters/minwise hashing must say what is stored, where it runs, how it reduces context).
4. Dataset Design and Variation — why the small dataset suffices; variation across the five tasks; ensuring the evaluation measures the idea, not shortcuts.
5. Baseline and Fair Comparisons — identify baseline and link its code; numerical baseline results; same LLM and version, same inputs, consistent settings; compare harnesses within each model.
6. Harness Modifications — exactly what was used and modified (e.g. "a Bloom filter module and a command-line flag").
7. Evaluation Metrics — all Task 0 measurements plus 2–3 primary metrics; stability across trials; sources of variation.
8. Experimental Results — 1–2 paragraphs per use case, LLM fixed per comparison.
9. Conclusion — 1 paragraph.

Using the Rush Lab Application: download/reinstall the latest app; open the Harness section terminal; complete Task 0; develop or improve a harness (own CLI installable in the Rush Lab terminal, or improve NanoAgent; Pi/Hermes as references); run the provided tasks (plugins) with your harness against existing harnesses, same LLM per comparison; fork, develop, test, and submit a PR to the NanoAgent repository or the relevant harness repository describing contributions and evaluation results.
