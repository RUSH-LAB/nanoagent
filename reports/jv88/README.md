# Combining Workspace Inspections in Pi

James Vescovo · jv88 · COMP 580

**Open [report.pdf](report.pdf) for the assembled review copy.** The 21 pages follow the course template from Sections 0 through 9. The GitHub permalink on page 12 names commit `b00a57613` of the harness branch, which adds the verifier prompts and the diagram. It works once that branch is pushed.

## What changed

- **Section 1, page 9.** The difficulty table reports the final task hashes, Codex success counts, total tool calls, means and classifications. All five tasks met the requirement. The underlying tool calls were checked against the 50 final Codex pilot records.
- **Section 2.2, page 11.** The final JSON validation is documented as a post-experiment rerun. The unchanged suite passed 729 of 734 checks. Only the five prompt comparisons failed. With the reference wording from the archived pilot, the same script passed 734 of 734 checks, covering 4,136 answers.
- **Section 2.4, page 12.** The diagram and [development prompt index](verifier-prompts/README.md) accompany the report. The index describes the JSON shortening without assuming a request was sent to Claude Code. The wording of the recovered prompts is unchanged.
- **Section 3, page 12.** One sentence clarifies why comparing the two variants matters. The research question, hypothesis and attribution are unchanged.
- **Reproduction.** [REPRODUCTION.md](REPRODUCTION.md) records the settings, code versions, baseline, four smoke commands, three sweeps and run accounting. [COMP580-Preassembly-Checks.md](COMP580-Preassembly-Checks.md) contains the completed checks, per-case tool counts and submission reminders.

## Build the report

The portable report sources and generated tables are together in this directory. Use a recent TeX Live installation with the LaTeX extra packages and Latin Modern fonts, or select `report.tex` as the main document in Overleaf. From this directory a local build needs only the following command.

```bash
latexmk -pdf -no-shell-escape report.tex
```

The PDF uses the existing report data. Compiling it does not run the model or access the network. The two `review-8*.tex` files are partial previews.

| File | Purpose |
|---|---|
| `report.tex` | Main document, layout, author and loading of generated numbers |
| `section0.tex` | Narrative, commands and notes for Task 0. The five generated tables and all 163 unsuccessful results come from `task0.tex`. The recording notes are in `task0_notes.tex`. |
| `sections1-7.tex` | Updated task selection, validation, research question, study design and methods |
| `section8.tex`, `section9.tex` | Approved findings and conclusion. Each comparison plot appears once. |
| `COMP580-Section-0-Revised.md`, `COMP580-Sections-1-7.md`, `COMP580-Section-8.md`, `COMP580-Section-9.md` | Editable drafts. The Section 0 draft summarizes individual failure messages. The PDF includes the generated reasons. |
| `numbers.tex`, `failure_numbers.tex`, `mechanism_numbers.tex` | Generated measurements, with exploratory evidence kept separate from official verdicts |
| `assembly_numbers.tex` | Additional report values, and the `\NumberWord` helper, written by `assembly.py` from the run records, the tasks' starting files and the validation evidence. See [NUMBERS.md](NUMBERS.md). |
| `figures/`, `verifier-prompts/` | Workflow diagram in PDF and PNG, its source, the index and the five prompt records |
| `make_numbers.py`, `mechanism.py`, `assembly.py`, `report.yaml`, CSVs and supporting tables | Report preparation files. These need the integrated checkout and the original local run records to regenerate. `assembly.py` also needs the private JSON validation evidence. |
| `SHA256SUMS.txt` | Checksums for the delivered files. Verify immediately after extraction with `sha256sum -c SHA256SUMS.txt` from this directory. |

## Integration in the restarted checkout

1. Extract the ZIP outside the repository. Compare its files with the current `reports/jv88/` folder before merging them. Preserve newer local work. The review package includes the generator scripts and their settings. `assembly.py` now writes `assembly_numbers.tex`, and `make_numbers.py` numbers the two tables of `task0_notes.tex`. [NUMBERS.md](NUMBERS.md) retains the instructions from the earlier report README and documents the supplemental values.
2. Keep the Markdown sources, figure and prompt paths together. Use the current report sources in `reports/jv88/` on the harness branch. The original task and harness implementations belong to their respective branches. The local integrated checkout is used for analysis. The ZIP contains no benchmark checkout, run directories or credentials.
3. Preserve the 500 Task 0 memberships and 450 comparison memberships. They share 50 Pi runs, for 900 unique eligible runs. Baseline mean input is 58,904 for the first 50 Pi runs and 30,824 across the 150 Pi comparison runs. Keep the exploratory failure analysis separate.
4. The index and diagram are in commit `b00a57613780f10dd6a366fa5326fc8c5156190d` of the harness branch. Section 2.4 links to `reports/jv88/verifier-prompts/README.md` at that commit, in `sections1-7.tex` and in `COMP580-Sections-1-7.md`. Once the branch is pushed, test the PDF hyperlink, all five task links and the diagram. Also check the two upstream links in Section 5 with course staff access.
5. Refresh the delivery manifest if publishing it after edits. Review the latest PDF and the two pull request diffs before submission. Follow the course handoff and wait for explicit approval before publishing. The included PDF is a review copy.
