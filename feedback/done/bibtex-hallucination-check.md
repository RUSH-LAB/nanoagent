# [ ] bibtex-hallucination-check

Author: Zeyu Yang
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: validation, bibliographies

Difficulty: Medium
  - Reason: The agent has to read two long reference files, up to about 1,600 lines for the library, and compare every generated entry with every library entry field by field; a script does it in a few steps, but one changed letter, an added url field or a mix of a preprint and its published version is easy to overlook

Skill summary: Someone asked an AI to write their reference list; it checks each reference against the lab's hand-checked library and marks it real only if it is exactly the same as a library entry, and made up otherwise

Background (non-technical general description): Researchers keep their references in BibTeX, the file format LaTeX uses for citations. AI chatbots asked to write references often get them slightly wrong or invent them outright, with real-sounding authors, titles or journals. Many labs keep a library of references that someone has already checked by hand, and every citation in a paper must match it exactly. Checking a long AI-written list against that library, one reference at a time, is slow and easy to get wrong

## [ ] Task prompt

- Example: I asked ChatGPT to write the BibTeX for the related-work chapter of my thesis and it's in draft_refs.bib. Our lab keeps a checked library in library.bib, and my advisor wants every citation in the thesis to be exactly as it is there. Before I paste anything in, can you tell me which of the generated entries are real and which ones it made up or got wrong?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone who writes papers with an AI assistant and keeps a checked library can use it, and it can work together with other writing or citation skills
- Unique and specific to the task prompt: No
  - Reason: It works for any generated .bib file and any library .bib file
- Reasonable: Yes
  - Reason: People do need to check that an AI did not make up or change their references
- Why this specific skill: It says exactly what "the same entry" means: the citation key, the order of fields and how a value is wrapped do not count, and everything else must match character for character
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks real or hallucinated for every generated entry, in file order. The expected answer is computed by a small BibTeX reader in bibcheck.py from the case's library and generated files: each entry becomes its type plus its set of fields, with names in any case and runs of blanks as one space, and an entry is real when the same set is in the library. These are exactly the rules the skill states
- Too vague, what it would miss: Not too vague; it compares every entry's verdict exactly, so one changed letter, an extra field or a preprint and published version mixed together has to be caught
- Corner cases: The reader finds entries by every "@" in the file, so an "@" in a comment or an email address in a value would stop it; none of the five cases has one. Otherwise none found

Feedback from human on verifiers:

TBA
