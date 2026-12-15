---
name: mark-noisy-choices
description: Grade a single-choice exam when the export mixes letters, spelled-out choices, typos and changes of mind.
---

# Mark a single-choice exam

Use exam.txt for the printed options, key.csv for the correct letters and responses.csv for the class export. Each numbered column corresponds to that question in the booklet. Award one point for choosing the keyed option and zero otherwise. Use the supplied key even if you would write the question differently.

Read each cell separately. Ignore case and collapse whitespace. If a student wrote `final:`, take only the text after the last such marker. Accept a single letter, a position written as first, second, third or fourth in printed order, or the full wording of one option. For a letter followed by a period and wording, both must identify the same option. A lone letter with a period also counts.

Match wording exactly first. Allow one spelling slip in one printed word of at least five letters if the full response then identifies only one choice. A slip is one inserted, omitted or substituted letter, or two adjacent letters swapped. Preserve punctuation, digits and symbols. For formulas, ignore spacing around symbols. Do not infer a choice from a paraphrase, partial wording or explanation. Blanks, invalid labels, conflicting selections and unresolved alternatives earn zero.

## Output format

Write grades.csv as a UTF-8 CSV with the same header and row order as responses.csv. Keep each Student ID unchanged and replace every response with its mark, the single digit 0 or 1. Do not add totals or extra columns.
