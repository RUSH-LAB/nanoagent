# [ ] chord-chart-transpose

Author: Jack Dzialo (jackdzi)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: file conversion, music theory

Difficulty: Medium
  - Reason: The agent reads one chart file and moves every chord by the same amount, which a short script does; the care is in the spelling, such as writing E# instead of F, turning a double sharp into the next letter, and leaving the b in a chord ending like 7b9 alone

Skill summary: When a singer needs a song higher or lower, it rewrites the song's chord sheet in the new key, for example turning F, C and Dm into Eb, Bb and Cm, and names every chord the way a musician in that key would write it; the new chords follow fixed music theory rules, not taste, so there is one right answer

Background (non-technical general description): Bands write songs down as chord sheets: lines of chord names such as F, C or Dm7, one group per bar. If a song is too high or too low for the singer, the whole song is moved up or down by the same amount, which musicians call changing the key or transposing, so every chord name changes. Each new chord has to be written the way that key spells it, for example A-sharp in some keys and B-flat in others for the same note, or the other players will be confused. Music teachers, church bands and cover bands do this every week

## [ ] Task prompt

- Example: Our singer finds Long Way Home a bit high, can you put the chart in Eb for Sunday?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Any band or musician can use it to move a chart into another key, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any chart in this format and any key of the same mode
- Reasonable: Yes
  - Reason: Singers and players often need a song in a different key
- Why this specific skill: It spells every moved chord by standard music theory, so a note is written as the new key writes it (E# in F# major, not F), and keeps the chart's layout
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the whole new chart the prompts ask for. The expected lines are computed from the case's own chart file by the student's own solver (chart.py:interval and transpose_chord, used in transposed.py) that moves every chord in a bar line and the key line. The whole chart in the answer is in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares every line word by word, so a wrong spelling such as F for E# or a missed bass note is rejected
- Corner cases: Spacing is free, even around the | signs, but only lines that start with | are moved (transposed.py:27), so an indented bar line would not be moved in the expected chart; none of the five files has one

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #99 (jackdzi, jd125): add cases 006-010 for baseball-elimination-proof, chord-chart-transpose, crossword-grid-numbering, degree-audit-checker, secret-santa-matcher
- Merged: yes. ./run.sh check fails only on "use-cases/ must hold exactly 001.json ... 005.json" (expected for a 10-case task); check with its case list widened to 001-010 in memory passes every check, all 10 cases; uv run ruff check . passes
- What changed: use-cases/006-010.json with files/006-010/ (a chart .txt each) and verifiers/verifier_006-010.py added, each calling the shared transpose_chart on the case's chart and target key; skill, solver and cases 001-005 unchanged. 006 G to Gb: letters stay, accidentals move, Bbb becomes A; 007 Gb to F#: same pitch, every note respelled (Db/F to C#/E#, C## to D); 008 Am to Fm over a chromatic bass: slash basses move, a parenthesised suffix is copied; 009 Ab to E: section labels 'A' and 'B' are not chords; 010 Eb to F for a B flat trumpet: passing diminished chords keep their letter (Edim7 to F#dim7)
- Review points it touches: Verifier, Corner cases: adds double flats and double sharps (006, 007), enharmonic respelling at the same pitch (007), parenthesised suffixes (008) and section labels that look like chords (009). Task prompt: five more prompts
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

| Field | Before (staff review, old version) | Now (current task) |
|---|---|---|
| Decision | done (box not ticked) | Still holds: only cases 006-010 were added; SKILL.md, chart.py, transposed.py and 001-005 are unchanged. |
| Task prompt | Natural: "Our singer finds Long Way Home a bit high, can you put the chart in Eb for Sunday?" | Still natural, each with its own reason: "I keep running out of voice on Porch Light by the end of the night. Could you drop the chart half a step to G flat?" (006); 007 asks for an enharmonic respelling ("It should sound exactly the same"), 010 a B flat trumpet part a whole step up. |
| Skills | Bundle: move every chord by letters and semitones, double accidentals to the next letter, suffix copied | Unchanged. |
| Verifier | Expected chart computed from the case's file by chart.interval/transpose_chord (transposed.py) | Unchanged and still code-computed: each verifier_006-010.py calls transpose_chart on its own file and target key. Every new rule it exercises (bb/## to the next letter, suffix copied, only `|` lines moved) is in SKILL.md:13-16 and :20. |
| Use cases | 001-005 | 001-010, each different in substance: 006 G to Gb (Bb becomes Bbb, written A; Cm/Eb to Cbm/D), 007 Gb to F# at 0 semitones (every note respelled, Bb7/D to A#7/D), 008 Am to Fm with a chromatic slash bass and `Am(maj7)`, 009 Ab to E with section labels `A`/`B` that look like chords, 010 Eb to F with passing dim7 chords. Charts are invented songs in realistic idiom, no template. No weak case; 006 and 007 both hinge mainly on rule 3. |
| Difficulty | Medium | Medium; 006, 007 and 009 add traps (double accidentals in nearly every bar, labels mistaken for chords) that a simple pitch-shift script gets wrong. |

- Open points from the staff review: the indented-bar-line corner case is still in the code (transposed.py:27 moves only lines starting with `|`) and still untriggered: none of the ten files has an indented bar line.
- New problems: none. (`./run.sh check task=chord-chart-transpose` fails only on "use-cases/ must hold exactly 001.json ... 005.json", expected for a 10-case task; the EXPECTED charts of 006-010 were computed by importing each verifier and match the PR's description.)
- **Suggested decision: done** — the five new cases are distinct, realistic and each tests a rule the skill states, and the verifier still computes every answer from the case's own chart.
