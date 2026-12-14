<!-- markdownlint-disable MD024 -->

# Technical

Tasks that are real and valuable but too technical for the released set: they are not dropped and not released. Each section starts with a bold `Decision: Technical. ...` line.

## [ ] gapmap-concept-normalize

**Decision: Technical, merge later. Valuable, but too technical for the released set and not an everyday task (one step of building an evidence gap map for a literature review), but the GapMap steps together are a valuable literature-review helper: clean the topics, group close topics, sort papers into a three-circle Venn diagram to find gaps, and check the raters agree. It is the base the other GapMap tasks in mergeable.md merge into**

Author: Yin Min Thant (rachelyin17)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: data cleaning, evidence gap mapping

Difficulty: Medium
  - Reason: The agent cleans every keyword of every study in code, in a fixed order (tidy the spelling, apply the synonym list and follow its chains, then turn the last word's plural into a singular), where small details decide the result, such as "studies" becoming "study" but "ties" and "corpus" staying, and it saves the result as a CSV file

Skill summary: A research team surveying a field has a spreadsheet of studies, each with the keywords its authors chose, such as "NLP", "Natural Language Processing" and "Datasets"; it cleans every keyword into one standard topic name (tidies the spelling, applies the team's list of synonyms, and if asked turns plurals into singulars), so "NLP" and "Natural Language Processing" both become "natural language processing", and saves each study with its cleaned topics

Background (non-technical general description): An evidence gap map is a chart used in fields such as development and health policy that shows which topics have been studied and where evidence is missing. Studies are labelled with author keywords that vary in spelling, wording and plurals, so a team cleans them into one standard set of concepts before counting. The people doing this are research teams building the map

### [ ] Task prompt

- Example: Here's the screening export for our evidence gap map and the team's synonym list. Can you turn the author keywords into clean concepts the usual way, merging plurals, and save it as concepts.csv?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone building an evidence gap map can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any screening export and synonym list
- Reasonable: Yes
  - Reason: Review teams really do clean authors' keywords into standard topics, but it is a technical step of a research method, not an everyday need
- Why this specific skill: It fixes one cleaning recipe (tidy, synonyms with their chains, plurals) so the result is the same every time, with the team's synonym list given as a file
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the saved CSV the prompt asks for. The expected file comes from a solver in verifiers/ (rules.py expected_papers) run on the case's export and synonyms, and on the three papers typed in the prompt for case 005. The header, the row order and the joining by a semicolon and space are in the skill's Output format
- Too vague, what it would miss: Not too vague; every row's concepts must match exactly and the study count must be right
- Corner cases: A study with no concepts written as just the id with no comma (E2 in case 003) gives a row of one cell and would be rejected against the two cell row. The check also ignores blank lines, spaces around cells and a BOM, which the skill does not mention

Feedback from human on verifiers:

TBA

## [ ] kv-cache-planner

**Decision: Technical. A real and valuable need, but too technical for the released set: sizing an AI model's memory on a graphics card (model size, memory per conversation, how many conversations fit) is a job for AI engineers, not an everyday need. Kept, not dropped, outside the release**

Author: Rixin Liu (RixinLiu)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, GPU memory sizing

Difficulty: Medium
  - Reason: The agent must read the right numbers from the settings file (filling in the ones it leaves out and ignoring the rest), count the model's numbers exactly (shared input and output tables, extra bias numbers), mix units correctly (GiB is 1024³ bytes, GB is 1000³), and handle a model that does not fit at all

Skill summary: Someone about to run an AI chat model on their own graphics card asks whether it fits and how many conversations it can handle at once; from the model's published settings file and the card's memory, it works out how much memory the model itself takes, how much extra memory each word of a conversation needs, and how many conversations fit at once; for example, Llama 3.1 8B (about 8 billion numbers, 16 GB) on an 80 GiB H100 with 4 GiB held back leaves room for 61 conversations of 8,192 words each, at 1 GiB per conversation

Background (non-technical general description): AI chat models run on graphics cards, which have a fixed amount of memory. The model itself takes part of it, and every conversation in progress needs more, growing with each word, to remember what was said so far. Before running a model, people check whether it fits on their card and how many conversations it can serve at the same time, using the settings file published with the model (for example on Hugging Face, where open models are shared). AI engineers and hobbyists running models on their own computers ask this

### [ ] Task prompt

- Example: I'm serving the model whose config is attached on one 80 GiB H100. vLLM keeps about 4 GiB for itself (CUDA context, activations). Each request needs room for 8192 tokens and the KV cache stays in the model's own dtype. How many concurrent sequences can I fit? Please show the sizes along the way.
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone serving a language model on a GPU can use it, and it can work together with other deployment and sizing skills
- Unique and specific to the task prompt: No
  - Reason: It works for any model config.json and any GPU, not just these five
- Reasonable: Yes
  - Reason: People running AI models do need to know whether a model fits on a graphics card and how many conversations it can serve, but only AI engineers ask
- Why this specific skill: It fixes the standard way to count a model's numbers and its memory per word from the settings file, and which units mean what, so every answer comes out the same
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the six sizes the prompts ask for. The expected values are computed by plan.py from the case's config.json and the GPU, reserved memory, context and KV dtype copied from the prompt (checked against each prompt). The six labelled lines and plain digits are stated in the skill's Output format
- Too vague, what it would miss: Not too vague; every one of the six numbers is compared exactly as text
- Corner cases: None found; case 3 has negative usable bytes and max batch 0, and plan.py keeps the sign and returns 0 as the skill says

Feedback from human on verifiers:

TBA

## [ ] lsh-ast-canonicalizer

**Decision: Technical, merge later. Valuable but too technical for the released set: one step of a copied-code checker (renaming a Python file's variables and functions to plain numbered names so copies with different names look the same). The five lsh tasks by this author together make one copied-code checker, such as "here are 30 student submissions, which pairs look copied?": name-neutral code, structure profiles, fingerprints, matching fingerprints, plus checking a document's code examples. It is the base the other lsh tasks in mergeable.md merge into. The author gets credit**

Author: Omar Dajani (omar-dajani)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: code analysis, plagiarism detection

Difficulty: TBA
  - Reason: TBA

Skill summary: It renames the variables and functions in a Python file to plain numbered names, so two copies of the same code with different names look identical, which helps catch copied code

Background (non-technical general description): Instructors and code-review teams look for copied code, and copiers often just rename variables and functions to hide it. Normalising the names to a neutral standard form makes such copies line up so they can be compared. This is a step in a plagiarism or near-duplicate code detection pipeline for Python

### [ ] Task prompt

- Example: Could you normalize the variable and function names in word_count.py? It's in this folder. I want to compare it against a few other versions of the script later.
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: The renaming follows one convention (func_N and var_N by first appearance, keeping classes, imports and dunder names) so that files can be compared
    - Why bundle: Anyone who compares code for copying or clones can use it, and it can work together with other code-analysis skills
- Unique and specific to the task prompt: No
  - Reason: It works for any Python file
- Reasonable: Yes
  - Reason: Graders and clone detectors compare code with the names removed
- Why this specific skill: The scoping rules and the numbering order are exact, and they are only written in the skill
- Could other common skills do it: No
  - Reason: A general rename would change attributes or keywords or number the names in another order, and the exact rules exist only in the skill

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Partly
  - Reason: It checks the saved _canonical.py files, as the prompts ask, and the expected text is computed from the original files by canonical.py, which follows the skill's scope and numbering rules. But case 2 also asks which files come out the same and the reply is not checked, and it ignores blank lines, trailing spaces, line endings and a BOM, which the skill says to keep exactly
- Too vague, what it would miss: It would accept a canonical file with blank lines removed or moved, or with trailing spaces or line endings changed, and a reply that does not say which of the three files match in case 2
- Corner cases: lines() in renamed.py drops blank lines and trailing spaces before comparing, so a file that lost its blank lines passes. No case tests the stop-and-say-so rule (invalid Python or an existing var_3), since canonical() would raise for such a file

Feedback from human on verifiers:

TBA

## [ ] pc-evidence-audit

**Decision: Technical. Checking that facts an AI pulled from documents are really backed by the page it cites is a real need, but it is quality control for teams that automate document processing. As written the pages are invented key=value lines and the check is exact string matching with the author's own outcome labels; a good version would use real pages (a lease, a policy, a lab report) and have the agent judge whether each extracted fact is stated on the page it cites, reading amounts and dates as written there**

Author: Zihe Liu (ZiheLiu0424)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: validation, document extraction

Difficulty: TBA
  - Reason: TBA

Skill summary: It audits facts that an extraction model pulled out of document pages by checking each fact's quoted evidence against the actual page text, and records whether each one holds up

Background (non-technical general description): Companies use AI models to extract facts, such as dates and amounts, from documents like leases and contracts. Before anyone relies on those facts, a careful reviewer checks that each one is supported by an exact quote from the source page. This is a quality-control step for teams that automate document processing

### [ ] Task prompt

- Example: Our extraction model pulled fields out of the policy-2026-0441 policy pack. The page text and the model's output are attached. Can you audit every fact against the exact source line it quotes and save the results as audit.csv?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It reads this pipeline's own extracted.jsonl and page files and uses its own outcome names and line rules
    - Why bundle: Anyone who checks an extraction model's output against its sources can use it, and it can work together with other document skills
- Unique and specific to the task prompt: No
  - Reason: It works for any extraction audit with pages and quoted evidence lines
- Reasonable: Yes
  - Reason: Teams that automate document processing do need to check that extracted facts are backed by the page they cite, but it is their quality-control step, not an everyday need
- Why this specific skill: The nine outcomes, their order and what counts as a field line are defined only in the skill
- Could other common skills do it: No
  - Reason: Other skills cannot know the outcome names, their priority or the field-line rule, and the run has no other source for them

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks every fact's outcome in audit.csv, as the prompt asks. The expected file is computed by the audit rules in audit.py from the case's pages and extracted.jsonl, not pasted. The header, the row order and the outcome names are stated in the skill's Output format
- Too vague, what it would miss: Not too vague; every row is compared, so one wrong outcome, a missing fact or a wrong order is rejected
- Corner cases: Spaces around cells and blank lines are ignored, which the skill does not allow or forbid. The file is read from workspace/audit.csv. Pages with carriage returns or unusual line breaks are split by splitlines as the skill says; otherwise none found

Feedback from human on verifiers:

TBA

## [ ] schema-mapper

**Decision: Technical. Mapping a partner's or an old system's customer export onto the company's own customer fields before an import is real work, but it is a data team's import step, not an everyday need; the headers are often foreign or meaningless, so it takes reading the values as well, and the customer lists are generated so the answer key is known**

Author: Runhua Liu (XcutingUnicorn235)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: matching, customer data

Difficulty: Medium
  - Reason: Each column must be judged from its header and its values together: foreign or meaningless headers (attr19, champ_12), a full name next to separate first and last names, money columns that are spending rather than a credit limit, and columns that look like a field but belong to something else, such as a last-login date

Skill summary: Before loading a partner's or an old system's customer list into their own customer database, someone asks which of their fields each column goes to; it reads each column's header and values together, since headers are often abbreviated, in German, Spanish or French, or meaningless, and says which field the column fills or that it should not be imported; for example, a column headed "handy" (German for mobile phone) is the phone, "Contacto" holding email addresses is the email, and "batch_ref" or "COMPANY" is not imported

Background (non-technical general description): When a company takes in a customer list from a partner or an old system, the columns rarely match its own customer database, so someone has to decide which source column feeds which standard field (name, email, phone, address and so on) and which to leave out. This is routine data-import work for CRM, data and operations teams, and headers are often abbreviated, in other languages or meaningless, so the values themselves matter

### [ ] Task prompt

- Example: We're importing a French partner's customer list into our CRM. Can you tell me which of our fields each column in their export goes to?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: The skill maps columns to one company's own customer record, with its 14 fields and its own rules for which columns are not imported
    - Why bundle: Anyone who imports customer lists into a CRM can use it, and it can work together with other data cleaning skills
- Unique and specific to the task prompt: No
  - Reason: It works for any messy customer export, not just the one in the prompt
- Reasonable: Yes
  - Reason: Mapping a partner's or an old system's columns before an import is real work, but it is a data team's step, not an everyday need
- Why this specific skill: The target fields and the rule that a header like last login or credit limit is not imported are only in the skill
- Could other common skills do it: No
  - Reason: Other skills do not know the company's field list, so they cannot say which columns to leave out or which field a vague header means

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the mapping the prompt asks for. The expected lines come from a seeded generator in verifiers/generator.py that plans each column's field, and mapping.py:expected refuses a case its careful_reading does not decide. The format (header, colon, field or unmapped, in the file's order) is stated in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares every line to the expected "header: field" exactly, so one wrong column fails the case
- Corner cases: None found

Feedback from human on verifiers:

TBA
