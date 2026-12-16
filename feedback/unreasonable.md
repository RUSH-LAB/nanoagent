<!-- markdownlint-disable MD024 -->

# Unreasonable

## [ ] avl-tree-operations

**Decision: Drop. Checking a fix to a student's tree code means running the agent's code, and the checker runs outside the sandbox, so it would run that code on the host; asking for the final tree of a long list of steps instead is not something a person would ask (submissions/invalid.json: runs the agent's code; removed from tasks/ in commit adf1fd5d9)**

Author: JC Cheng (chengostalgic)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: computer science homework, data structures

Skill summary: It inserts and deletes numbers in a sorted tree, shows how the tree rebalances itself after each step, and compares the different balancing styles

## [ ] bloom-memory-auditor

**Decision: Drop. This is a coding task for engineers who built the bot, not something a person needs in daily life**

Author: Chia-Chun Chang (cccjoshua)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: debugging, bot memory

Skill summary: A bot uses a quick "have I done this already?" memory to avoid repeating actions; the skill checks that memory against the bot's full diary of what it did, and finds which actions the memory gets wrong and whether the memory is broken

Background (non-technical general description): A bot that explores something, such as a website or a game, tries many actions and should not repeat them. Keeping a full list of everything it did is slow to search, so it also keeps a small, fast memory (a "Bloom filter") that answers "have I done this already?". To stay small, this memory is allowed to make one kind of mistake: sometimes it says "yes, done" for an action never tried, and the bot wrongly skips it. It should never make the opposite mistake, saying "not done" for an action that was tried; if it does, the memory is broken. Checking it means comparing its answers with the bot's full diary

### [ ] Task prompt

- Example: Our exploration bot keeps skipping actions it never actually did, and I'm starting to think the Bloom filter we use as its already-tried memory is broken. I've attached our filter code, the snapshot it saved, the run's action log and the actions it has lined up next. Which of those next actions does the filter get wrong, and is it actually corrupted?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It depends on the team's own filter code, snapshot format and action log, where a SKIP line is not an attempt
    - Why bundle: Anyone who runs a bot with a Bloom filter can use it, and it can work together with other debugging skills
- Unique and specific to the task prompt: No
  - Reason: It works for any snapshot, log and list of actions in this format
- Reasonable: No
  - Reason: Only the engineers who built the bot would ever need it; it is a coding task, not a daily one
- Why this specific skill: What counts as tried and when a filter is corrupted are set by the skill
- Could other common skills do it: No
  - Reason: Other skills would not know that a SKIP line does not make a key tried, so they would count false positives wrongly

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the false positives, false negatives and corrupted flag. The expected answer is computed in audit.py and memory.py from filter.bin, actions.log and the candidate keys. Every rule and the three-line format are in the skill
- Too vague, what it would miss: Not too vague; it compares the sorted key lists exactly
- Corner cases: memory.py has its own copy of the hash code instead of loading each case's bloom.py; the five bloom.py files are identical, so it is fine now but a changed bloom.py would not be noticed. Duplicate frontier keys are merged. Otherwise none found

Feedback from human on verifiers:

TBA

## [ ] bpe-tokenize

**Decision: Drop. No real user does this by hand: running the saved tokenizer gives the answer directly, so it is just the tokenizer's job**

Author: Rixin Liu (RixinLiu)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: simulation, text tokenization

Skill summary: It splits a piece of text into the word pieces (tokens) a language model would see, by following a saved tokenizer's rules by hand, and gives each piece and its number

Background (non-technical general description): Language models do not read raw text but pieces called tokens, and byte-pair encoding (BPE) is a common way to define them: it starts from single characters and repeatedly merges the most frequent adjacent pairs, learning a vocabulary. Hugging Face is a popular platform and library for AI models whose tokenizers are saved as a standard tokenizer file. Students and engineers check tokenization by hand to understand or debug it

### [ ] Task prompt

- Example: For my NLP homework we had to train a BPE tokenizer with 10 merges on the textbook corpus (low five times, lower twice, newest six times, widest three times). I've attached mine. What tokens and ids does it give for "lowest newer wider low"? I want to check what I worked out by hand.
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone who works with tokenizers can use it, and it can work together with other NLP skills
- Unique and specific to the task prompt: No
  - Reason: It works for any BPE tokenizer.json with a Metaspace pre-tokenizer
- Reasonable: No
  - Reason: No real user needs an agent to tokenize text by hand; the tokenizer itself does it
- Why this specific skill: It pins the merge order, the unknown token rule and the answer format
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks every token and id. The expected answer is computed from the case's tokenizer.json by a BPE encoder in bpe.py (tokens.py:17-28), with the text typed in each verifier from the prompt. Every rule and the "token id" line format are in the skill
- Too vague, what it would miss: Not too vague; it compares every token and id in order
- Corner cases: A character the vocabulary lacks (case 003 has "café") gives one <unk> per symbol; this is stated in the skill. If the é is typed as a base letter plus an accent in the prompt it would be two symbols, and the verifier text would not match. Otherwise none found

Feedback from human on verifiers:

TBA

## [ ] browsing-retry-auditor

**Decision: Drop. This is debugging work for the developers of a web agent, not something a person needs in daily life; the rules that decide the answer (which URL parts to ignore, what counts as a retry) are invented for the task**

Author: Chia-Chun Chang (cccjoshua)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: parsing, web agent logs

Skill summary: It reads a web-browsing agent's run log to find which actions were retried after failing and how many further attempts each one got

Background (non-technical general description): Web-browsing agents are AI systems that click, type and navigate websites to do tasks such as shopping, and their runs are recorded in a log of every action and outcome. Actions often fail because of slow pages or missing elements, and agents may try again. Developers audit these logs to see what was retried and how persistently, for reliability and cost

### [ ] Task prompt

- Example: Our shopping agent ran against staging overnight and its trace is attached. Which actions did it retry after they had failed, and how many times each?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: The page state rules, with their own list of noise parameters, are the team's way of comparing pages
    - Why bundle: Anyone who tests web agents can use it, and it can work together with other log or testing skills
- Unique and specific to the task prompt: No
  - Reason: It works for any run log in a JSON Lines, text or CSV form
- Reasonable: No
  - Reason: Only the developers of the agent would ask this, and the rules for the answer are invented for the task
- Why this specific skill: The list of noise parameters and what counts as a retry are set by the skill
- Could other common skills do it: No
  - Reason: Other skills would not know which URL parameters are noise or that every attempt after the first failure counts as a retry

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks each retried page and action with its count. The expected answer is computed by the retry counter in log.py from the case's log file, read by a parser for each of the three formats in audit.py. Every rule and the line format are in the skill
- Too vague, what it would miss: Not too vague; it needs every expected line exactly once and no other line
- Corner cases: The text parser only reads INFO lines in one fixed shape, so a step line in another shape would be silently skipped; the case's own log matches it. An action containing a pipe would break the line split. Otherwise none found

Feedback from human on verifiers:

TBA

## [ ] catalog-every-source

**Decision: Drop. The skill only fits this one invented catalog and its paging tool; the work is scripting an API, a coding task, not something a person needs in daily life**

Author: Federico Shih (Federico-Shih)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: search, data catalog

Skill summary: It goes through a team's list of datasets one page at a time and finds every dataset that fits what someone asked for, such as "climate data, free to use, updated since 2020", skipping old entries that have been replaced

Background (non-technical general description): A data team keeps a list of all the datasets it can use, a bit like a library catalog: for each one it notes the topic, the file type, the license and how to get it. When someone needs, say, all climate data the team is allowed to share, they look it up in this list. The list is long and can only be read a page at a time, and if you ask for pages too fast it makes you wait. Some entries are old versions that have been replaced by newer ones and should not be counted. How to read the list is summarized in the skill

### [ ] Task prompt

- Example: Can you go through our data catalog and list every current climate source, with how each one is accessed? I'm putting together the inventory for the climate team.
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: The skill only works with the team's own data catalog and its paging API, with its rate limit and its outdated listings
    - Why bundle: Anyone on the data team can use it to list sources by domain, format, access method or license, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any question about which sources the catalog holds, not just this prompt
- Reasonable: No
  - Reason: It only fits one invented catalog and its tool; a real person would use the catalog's search or a short script
- Why this specific skill: The agent needs the catalog's own API rules: the cursor, the rate limit wait and that outdated listings must be dropped
- Could other common skills do it: No
  - Reason: The catalog is only reachable through the skill's tool and the run has no internet access, so no other skill knows how to read it

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the list of ids and access methods the prompt asks for. The expected list comes from a solver in verifiers/sources.py that filters the case's own catalog.json (listing.py:35, sources.py:matching), not a pasted answer. It also checks the catalog's record that every asked domain was read to its last page and that nothing in .catalog was edited, and the skill's Output format and rules state both
- Too vague, what it would miss: Not too vague; it compares the sorted answer lines exactly (listing.py:check_catalog), so a missing source, an outdated source, a wrong access method or a duplicate line is rejected, and skipping a page fails the record check
- Corner cases: None found; the empty result is written None as the skill says, and a prompt that names no domain (use case 003) needs all six domains read, which the check handles

Feedback from human on verifiers:

TBA

## [ ] ce52-byte-fragment-rebuilder

**Decision: Drop. The download format is invented and real downloaders resume or reassemble files themselves; merging byte ranges is a short coding exercise any model can do without the skill, not something a person needs in daily life**

Author: Charlie Esparza (ce52-rice)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: reconciliation, file downloads

Skill summary: It rebuilds a file from the pieces an interrupted download left behind and reports which parts are missing and where the pieces disagree

Background (non-technical general description): Download tools often fetch a large file in separate byte ranges over several connections, saving each piece separately so an interrupted download can resume. When one fails partway, someone has to work out which pieces are present, which bytes are still missing and where pieces disagree, which is the job of a developer or sysadmin recovering a half-finished download

### [ ] Task prompt

- Example: My download of orders_2025.csv from the shop's export page kept dropping, and the downloader left its parts folder and state file behind. Can you stitch the parts back into orders_2025.csv and tell me if anything is missing?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It depends on one downloader's own state file and parts folder, with the start-end part names and the retry parts
    - Why bundle: Anyone with an interrupted download in this layout can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any interrupted download of this kind, not just this file
- Reasonable: No
  - Reason: Nobody stitches download parts by hand; a real person re-downloads, and the format is invented for the task
- Why this specific skill: The rules for what a part covers and for a conflict (any disagreement is a conflict) exist only in the skill
- Could other common skills do it: No
  - Reason: Without the skill the agent does not know the parts layout or the conflict and missing rules, so it would guess a first-wins or last-wins merge

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the status, the missing and conflict ranges and the rebuilt file the prompt asks for. The expected answer is computed from the case's own parts by a solver (download.py:task and checks.py:expected, which compares the set of values at every byte), not pasted. It also enforces that the file is written only when complete and that the parts and state file stay unchanged, and the skill's Output format states all of this
- Too vague, what it would miss: Not too vague; it compares the three answer lines exactly and the rebuilt file byte for byte, so a last-wins merge, a missed conflict or a file written for an incomplete download is rejected
- Corner cases: Whitespace inside a line is collapsed but the range list must still use ", " as the skill says, so 100-199,4096-4096 is rejected; the rebuilt file is compared after a utf-8 decode (download.py:solve), which is fine for the csv and log files here

Feedback from human on verifiers:

TBA

## [ ] ce52-fragmented-file-reconstructor

**Decision: Drop. Same job and rules as ce52-byte-fragment-rebuilder, whose cases already cover every rule this one tests, and that task is dropped too, so this one is dropped along with it (both by the same author)**

Author: Charlie Esparza (ce52-rice)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: file recovery, putting pieces back together

Skill summary: It rebuilds a small file from scattered, out-of-order pieces, and says which parts are missing and where the pieces disagree

## [ ] ce52-pixel-layer-compositor

**Decision: Drop. Working out the lights from the drawing is standard drawing-file behaviour that any model knows; it is a short coding exercise any model can do without the skill, and a real maker would use a pixel editor instead**

Author: Charlie Esparza (ce52-rice)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: parsing, LED displays

Skill summary: It takes a design made of overlapping shapes and works out which colour each light on a small LED sign should show

Background (non-technical general description): Small RGB LED matrices, such as 8x8 grids of programmable lights, are used in hobby electronics and displays. Makers often draw icons for them in Inkscape, a free vector-graphics editor whose files are SVG, and then need the exact colour of each light to put into their code. Overlapping shapes in the drawing decide which colour ends up on each light

### [ ] Task prompt

- Example: I drew a little heart for the 8x8 LED matrix on my desk, it's heart.svg from Inkscape. What colour should each LED be?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows one convention for LED matrix designs: one SVG unit per LED, a fixed palette where black is off, and Inkscape layers that stack and hide
    - Why bundle: Anyone who designs icons for small LED matrices can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any rectangle design for an LED matrix, not just this one file
- Reasonable: No
  - Reason: A real maker would draw the icon in a pixel editor, and reading the SVG is a short coding exercise
- Why this specific skill: The agent needs the skill's rules for layers, hidden layers, translate, clipping and what black means
- Could other common skills do it: No
  - Reason: The palette to letter mapping, black as off and the answer form exist only in the skill, so a generic SVG skill would not give the LED letters

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the LED rows the prompt asks for. The expected rows are computed from the case's own svg by leds.py:scene (visible layers, translate) and a cell by cell painter (checks.py:expected_grid), not pasted, and the letters and row order are in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares every row exactly, so a wrong colour, a shown hidden layer or an unclipped shape is rejected
- Corner cases: None found in the five files; the parser reads only layers directly under the svg, a translate written exactly as translate(dx,dy) and lowercase hex fills, which is all the skill allows

Feedback from human on verifiers:

TBA

## [ ] cite-every-entry

**Decision: Drop. The job checks a person's own catalog through a service that needs their login, and no public service can stand in for it (submissions/invalid.json: needs an account)**

Author: Federico Shih (Federico-Shih)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: data catalog, record keeping with sources

Skill summary: It searches a catalog of data sources for the ones that match what you want, and lists each one's details along with where each detail came from

## [ ] citibike-nearby

**Decision: Drop. The answer is live bike availability, which changes minute to minute, and a saved snapshot would be a stand-in nobody holds (submissions/invalid.json: the answer changes over time)**

Author: N/A (WyattBellinger)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: city bike share, live lookup

Skill summary: It finds every New York Citi Bike station within 100 yards of a spot that has a bike available right now

## [ ] code-optimize

**Decision: Drop. The checker times the agent's program against a slow one, so the verdict depends on the computer and how busy it is, and is not the same from run to run (submissions/invalid.json: not verifiable by design)**

Author: Hosung Kim (hosung-k1m)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: programming, speeding up code

Skill summary: It rewrites a slow C++ program that finds shortest routes on a map so it gives the same answers faster

## [ ] commit-semver-bump

**Decision: Drop. The natural input is a code repository with its full history, which a case cannot hold, and a pasted log would be a stand-in (submissions/invalid.json: not natural without a repository)**

Author: Pahchan Garg (pahchangarg)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: software releases, version numbers

Skill summary: It reads the change notes since a program's last release and works out the next version number and a list of what changed

## [ ] concept-cooccurrence-query

**Decision: Drop. Counting pairs of tags in a CSV is a general coding exercise any model can do without the skill, and the tag file comes from an invented lab tagger, not a real tool**

Author: Yuri (ishity)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, research papers

Skill summary: Given a spreadsheet of papers, each tagged with a few topics (such as "machine translation" and "low-resource languages"), it counts how many papers share each pair of topics and lists the pairs that appear together in at least a given number of papers, leaving out a topic paired with its own subtopic

Background (non-technical general description): To see what a research field works on, researchers sometimes count which topics show up together in the same papers: if 40 papers are about both "large language models" and "question answering", those two topics go together. Each paper is first tagged with topics from a fixed topic list, where some topics sit under broader ones (for example "neural machine translation" under "machine translation"). Pairing a topic with its own broader topic says nothing new, so such pairs are left out

### [ ] Task prompt

- Example: I'm doing a co-word analysis of LREC 2020 for a workshop paper. I've attached our concept tagger's output for the proceedings and the taxonomy it tags with. Which concept pairs show up together in at least 4 papers?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It reads the lab's own tagger CSV and taxonomy format, and skips pairs where one concept is the other's broader concept
    - Why bundle: Anyone doing a co-word analysis can use it, and it can work together with other literature analysis skills
- Unique and specific to the task prompt: No
  - Reason: It works for any tagged papers, taxonomy and threshold
- Reasonable: No
  - Reason: Counting tag pairs in a CSV is a general coding exercise, and the tag file comes from an invented lab tagger
- Why this specific skill: The pair counts depend on the taxonomy's broader links, which the skill says to exclude
- Could other common skills do it: No
  - Reason: Without the skill the agent would not know to drop topic and subtopic pairs or to count a repeated concept once, so the counts would differ

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the pairs and counts the prompt asks for. The expected answer is computed in cooccur.py from each case's CSV files, with the threshold and year filter typed from the prompt. The line formats and ordering are stated in the skill
- Too vague, what it would miss: Not too vague; the pair count, every pair, every count and the order are compared exactly
- Corner cases: None found; the sort is plain character order as the skill says and a count equal to the threshold qualifies

Feedback from human on verifiers:

TBA

## [ ] connect-and-report

**Decision: Drop. The natural input is live data services reached with real login keys, which the benchmark cannot hold, and a saved record of the attempts would be a stand-in (submissions/invalid.json: needs an account)**

Author: Federico Shih (Federico-Shih)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: data connections, error reporting

Skill summary: It connects to several data services using the names of stored keys, retries when a connection fails, and reports what it got from each and what is missing

## [ ] container-stow-planner

**Decision: Drop. The ship is an invented 12-container toy deck with its rules summarized, a realistic version would need ship data and dangerous-goods rules that are not public, and trying every swap against the rules is a general coding puzzle any model can do without the skill**

Author: pattenmlane
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: search, ship stowage

Skill summary: A small cargo ship's deck holds 12 shipping containers, in 4 stacks of 3; given a draft that says which container goes where and breaks some loading rule, it tries swapping every pair of containers and lists each swap after which every rule is kept, for example no heavy box on a light one and no box on top of one that gets unloaded earlier

Background (non-technical general description): Cargo ships carry shipping containers stacked in piles on deck. Before loading, a planner decides which container goes in which spot. The plan has to follow rules: heavy boxes go under light ones, a box for an early port must not be buried under one for a later port, refrigerated boxes need a spot with a power socket, dangerous goods must stay away from food in refrigerated boxes, and the ship must not lean too much to one side. The rules are summarized in the skill

### [ ] Task prompt

- Example: Thursday's Aleutian run: the planning tool rejected the deck plan and our planner has already gone home. Her draft and the loading list are attached. We call at Kodiak first, then Dutch Harbor and Akutan, and Adak last. On this ship the reefer sockets are on the bottom tier of stacks 1 and 3 and the top tier of stack 4. Each deck stack is good for 58 tonnes, and the chief mate won't sail with more than 54 tonnes between port and starboard. Is there one swap of two boxes that gets it through?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It assumes this feeder ship's deck of four stacks with three tiers and its own set of stowage rules
    - Why bundle: Any planner of a small container ship can use it, and it can work together with other shipping skills
- Unique and specific to the task prompt: No
  - Reason: It works for any draft plan and loading list for this deck
- Reasonable: No
  - Reason: Real planners fix stowage plans in software built for their ship; this deck of 12 containers is invented, and trying every swap is a general coding puzzle
- Why this specific skill: The answer depends on the skill's rules, such as which neighbours count and that exactly the limit is fine
- Could other common skills do it: No
  - Reason: General shipping knowledge does not give these exact rules, and the run has only the skill and the two files

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the swaps the prompt asks for. The expected list is computed in stow.py by trying every swap of the draft against rules.py, with the rotation, plugs and limits typed from the prompt (they match). The Swap line format and the sort are stated in the skill
- Too vague, what it would miss: Not too vague; every fixing swap must be listed once, and any other swap is rejected
- Corner cases: A container with an IMDG class that is also a reefer is treated as hazmat only in stow.py, while the skill says it is both; no case has one

Feedback from human on verifiers:

TBA

## [ ] context-trimmer

**Decision: Drop. The trimming rule and the log format are invented for one made-up support bot, so only its own engineers would ask, and applying the rule is a general coding exercise any model can do without the skill**

Author: Chloe (chloep23)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: RAG, chatbot sessions

Skill summary: A company's customer-support chatbot can only remember a limited amount of a conversation; given a saved chat and that limit, it follows the company's own made-up rule for which old messages the bot forgets first, and reports which messages are kept and which are forgotten

Background (non-technical general description): A chatbot can only look at a limited amount of the conversation at once. When a chat gets too long, the program around the bot has to forget some older messages, following a rule its engineers wrote, for example "forget tool outputs first, then the oldest messages, but never the instructions or the customer's last question". Every company writes its own rule; the one in this task is made up

### [ ] Task prompt

- Example: Our support bot's session from this morning went over its 1,500-token history budget. Which messages does the trimming policy drop? The session log is attached.
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Custom
  - Reason:
    - Why custom: It applies one support bot's own trimming policy to its own log format, with its own protected messages and two passes
    - Why bundle: N/A
- Unique and specific to the task prompt: No
  - Reason: It works for any session log of this bot and any budget
- Reasonable: No
  - Reason: The trimming rule is made up for one bot, so only its own engineers would ask, and they would run their own code
- Why this specific skill: The result depends on the policy's order of eviction, which only the skill has
- Could other common skills do it: No
  - Reason: Other skills do not know the policy, so they would not evict in the same order or protect the same messages

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the status, total, kept and evicted lists the prompt asks for. The expected answer is computed by trim in rules.py from the token counts in each log, with the budget typed from the prompt. The three lines per session are stated in the skill
- Too vague, what it would miss: Not too vague; the status, the total and the order of the evicted ids are compared exactly
- Corner cases: None found; the case exactly at the budget (004) gives unchanged, and the rule that a call takes its result is never reached in rules.py because all results go first

Feedback from human on verifiers:

TBA

## [ ] dead-end-escape-route

**Decision: Drop. The account website is a made-up program that exists only in this task, so the job is really a maze search (explore pages, avoid the traps, find the shortest path), a general coding exercise; a real version would need live company websites that cannot be checked by code**

Author: Chia-Chun Chang (cccjoshua)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: search, web portal navigation

Skill summary: It clicks through a pretend website (a small program in the skill that only answers "look" and "click") to reach the page the person wants, such as "Upgrade Confirmed", without clicking the buttons the person says broke last time, and then writes down the shortest list of clicks to get there

Background (non-technical general description): Company account websites, for billing, support tickets or insurance, often have confusing menus, buttons that show an error, and pages you cannot get back out of. People sometimes ask someone else to click through for them and to write down the steps for next time. In this task the website is not real: it is a small made-up program that pretends to be one

### [ ] Task prompt

- Example: Can you get our analytics plan upgraded to Business? The account portal is open on my machine. I tried on Friday and it was a mess: the Express Upgrade button on the Current Plan page just errored, Apply Promo Code on the Review Upgrade page errored too, and when I clicked Talk to Sales on Compare Plans it dumped me into a demo booking screen I couldn't get out of. Once it says Upgrade Confirmed, write down the quickest way there so finance can do it themselves next year.
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It depends on the portal program in the skill's folder and its session record, which is the only way to click through the portal
    - Why bundle: Anyone who needs to reach a page in an account portal while avoiding links that failed can use it, and it can work with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any portal and any set of failed links, not just these five prompts
- Reasonable: No
  - Reason: The website is a made-up program, so the job is a maze search, not a real portal
- Why this specific skill: The portal can only be driven through the skill's tools/portal.py, and the rules about failed links and the shortest route are in the skill
- Could other common skills do it: No
  - Reason: The portal has no other interface, the agent only gets the skill and the session, so no common skill can click through it

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks what the prompt asks for: the portal ends on the target page by recorded clicks only, none on a failed link, and the answer is a shortest route. The shortest route is computed by breadth-first search over the case's own session.bin, and the failed links are the ones the prompt names. The link-name list in the answer is stated in the skill's Output format
- Too vague, what it would miss: Not too vague; it replays the click record and compares the session with it, checks the final page, and rejects any route with a wrong link name, a broken link or more clicks than the shortest
- Corner cases: Any one of several equally short routes is accepted, as the skill says. Link names are compared exactly, so a changed capital letter is rejected. Extra clicks in the portal are accepted as long as it ends on the target and no failed link was clicked

Feedback from human on verifiers:

TBA

## [ ] deadlock-doctor

**Decision: Drop. Real databases detect and break deadlocks by themselves within about a second, so no one picks sessions to kill by hand, the lock-monitor file is invented, and finding the waiting loops is a textbook coding exercise any model can do without the skill**

Author: JC Cheng (chengostalgic)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: optimization, database locking

Skill summary: Given a table of programs that are stuck waiting on each other inside a database (A waits for B, B waits for C, C waits for A, so none can move), it finds every such loop and picks which program to stop in each loop so the rest can continue, choosing the one that throws away the least work and never one the person says must not be stopped

Background (non-technical general description): A database lets many programs change data at once. To avoid two programs changing the same record together, a program "locks" a record while it works on it, and others must wait. A deadlock is when programs wait on each other in a loop, like two cars each waiting for the other to back out of a narrow street, so nothing moves. The fix is to stop one of them, which undoes its unsaved work and frees the others

### [ ] Task prompt

- Example: Our order pipeline froze about ten minutes ago. I exported the lock monitor, attached. We can kill sessions to get things moving, but nothing from payments-api, those are live customer payments. Which sessions should I kill so we lose the least work?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Any database admin or on-call engineer can use it with a lock monitor export, and it can work with other incident skills
- Unique and specific to the task prompt: No
  - Reason: It works for any lock monitor snapshot and any protected applications
- Reasonable: No
  - Reason: Real databases break deadlocks by themselves, so no one chooses which sessions to kill by hand
- Why this specific skill: The kill rule (fewest rows per cycle, ties by plain string order, never a protected application) and the stuck status are defined in the skill
- Could other common skills do it: No
  - Reason: Cycle finding is standard, but the skill alone says to kill one session per cycle, to pick by rows then id, and to kill nothing when a cycle is all protected

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the status, kill list, rows lost and locks freed the prompt needs. The expected answer is computed from the case's lock_monitor.csv by doctor.resolve_deadlock, with the protected applications taken from the prompt, not pasted. All four lines and their order are in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares all four lines exactly, so a wrong victim, a partial fix when a cycle is all protected, or a wrong lock list is rejected
- Corner cases: None found in the cases; doctor.validate rejects a session with 0 rows modified, so such an input would raise instead of being judged. Kill and lock lists use plain string order, so 10 comes before 9, as the skill says

Feedback from human on verifiers:

TBA

## [ ] dep-upgrade

**Decision: Drop. The checker trusts a verdict that only the plugin's own judge writes after installing, building and testing the whole project, and a fair check would have to repeat all of that (submissions/invalid.json: not verifiable by design)**

Author: N/A (sahiljoshi515)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: programming, software upgrades

Skill summary: It upgrades one library a real software project depends on to its next major version, and changes the project's code so it still works

## [ ] dependency-order-analyzer

**Decision: Drop. Ordering services by their dependencies is a textbook coding exercise (topological sort) any model can do without the skill, and Docker Compose already works out the order and reports any loop by itself**

Author: Wyatt Bellinger (WyattBellinger)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: planning, container deployment

Skill summary: It works out the order in which to start the services in a Docker Compose file so each comes up after what it depends on, or finds the dependency cycle that makes this impossible

Background (non-technical general description): Docker Compose is a common tool for running an application made of several connected services, such as a web app, a database and a cache, from one configuration file. Services declare which others they depend on, so developers and operators need a valid start-up order, and a circular dependency makes that impossible

### [ ] Task prompt

- Example: We're moving our dev stack off Compose and I need to bring the services up by hand in the right order. Here's the docker-compose.yml. What order should I start them in?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone who runs a Docker Compose project can use it, and it can work together with other deployment skills
- Unique and specific to the task prompt: No
  - Reason: It works for any Compose file, not just these five
- Reasonable: No
  - Reason: Docker Compose already works out the start order and reports loops, and the ordering is a textbook coding exercise
- Why this specific skill: The skill fixes what counts as a dependency (both depends_on forms, whatever the condition), the alphabetical tie rule and the form of the cycle line
- Could other common skills do it: No
  - Reason: A topological sort is standard, but the exact order the verifier needs depends on the alphabetical tie rule and the answer form, which are only in the skill

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the start order or the cycle the prompt asks for. The expected order is computed from the case's own compose file by analyze_dependencies (Kahn with the first name in plain order), not pasted. A cycle is accepted if it is a real closed loop of distinct services, as the skill says any one is right. Both answer lines are in the skill's Output format
- Too vague, what it would miss: Not too vague; a start order must match exactly, and a cycle is checked edge by edge against depends_on, so a made-up loop or a path that is not closed is rejected
- Corner cases: None found; a self-dependency would be accepted as a cycle of one service written twice. Uppercase and lowercase names sort by plain character order in both the solver and the skill

Feedback from human on verifiers:

TBA

## [ ] dependency-ordering

**Decision: Drop. Duplicate of dependency-order-analyzer, which is dropped too: the same textbook ordering (topological sort) on a GitHub Actions workflow instead of a Docker Compose file, which any model can do without the skill, and GitHub Actions already runs the jobs in the right order by itself**

Author: James Vescovo (JamesVescovo24)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: planning, CI workflows

Skill summary: It puts the jobs of a GitHub Actions workflow into an order where each job runs after the jobs it needs, or reports that the jobs depend on each other in a cycle

Background (non-technical general description): GitHub Actions is GitHub's built-in automation system, in which a workflow is a set of jobs such as build, test and deploy, and jobs can be declared to wait for other jobs. Developers who maintain these pipelines need to know a valid order to run the jobs, and a circular wait means the workflow is broken

### [ ] Task prompt

- Example: I want to run our CI jobs by hand on my machine before I push, one at a time. In what order do I have to run them so each job's prerequisites are done first?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone who writes GitHub Actions workflows can use it, and it can work together with other CI skills
- Unique and specific to the task prompt: No
  - Reason: It works for any workflow file and any needs graph
- Reasonable: No
  - Reason: GitHub Actions already runs jobs in dependency order, and the ordering is a textbook coding exercise
- Why this specific skill: The skill says what counts as a job and a dependency (every entry under jobs, needs as one id or a list, one file at a time) and the answer form
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the status and an order the prompt asks for. The status comes from a cycle check on the asked workflow's own needs, computed from the case's yml file with the PyYAML parser, not pasted. Any order with every job once and each after its needs is accepted, as the skill says. Both answer forms are in the skill's Output format
- Too vague, what it would miss: Not too vague; it checks every job appears exactly once and after all its needs, and a cycle must be answered with only Status: cycle
- Corner cases: None found; the cycle check is on the one asked file, so a same-named job in the other workflow of case 003 does not leak in. A job id the YAML parser reads as a boolean (such as on or yes) would break the parsing, but no case has one

Feedback from human on verifiers:

TBA

## [ ] dns-zone-resolution-simulator

**Decision: Drop. This is a technical job only for IT admins, not an everyday need, and following the forwarding entries in a DNS settings file is a lookup-table coding exercise any model can do without the skill; the DNS server software already comes with tools that answer these lookups exactly**

Author: Raghav Bollam (raghavbollam)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: simulation, DNS records

Skill summary: Before a company publishes new settings for its website names, it reads the settings file and works out what each name will lead to: the server address, a "this name exists but has no address of that kind", a "no such name", or a loop where names forward to each other forever; for example "www.example.org forwards to web.example.org, whose address is 10.0.0.9"

Background (non-technical general description): Every website name, such as www.example.org, is turned into a server address by the internet's naming system (DNS), a bit like a phone book. Each company keeps the entries for its own names in a settings file in a standard format: some names have an address, and some just forward to another name. A small typo, such as a missing dot at the end of a forwarding entry, can make a name stop working, so the people who run these files check what each name will lead to before publishing changes

### [ ] Task prompt

- Example: Sanity check before I reload bind with the new db.example.org. What will an A lookup for cdn.example.org return, and AAAA for www.example.org, A for shop.example.org and A for www.example.org?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Any DNS admin can use it with a BIND zone file, and it can work together with other DNS or deployment skills
- Unique and specific to the task prompt: No
  - Reason: It works for any BIND zone file and any list of A and AAAA lookups
- Reasonable: No
  - Reason: It is a technical job only for IT admins, and their DNS tools already answer these lookups
- Why this specific skill: The skill fixes how names are read (relative CNAME targets), the lookup steps, the loop rule and the numeric address order
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks one line per lookup, which is what the prompt asks. The expected lines are computed from the case's own zone file by a BIND-style parser and simulate_dns_resolution, with the lookups typed from the prompt, not pasted. The answer form and the numeric address order are in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares every line exactly, so a wrong status, a wrong canonical name or an address list in text order is rejected
- Corner cases: None found; the parser asserts that a NXDOMAIN name is not an empty non-terminal, which a real server would call NODATA, so the cases avoid it. Addresses are compared as the zone writes them, as the skill says

Feedback from human on verifiers:

TBA

## [ ] duplicate-bridge-scorer

**Decision: Drop. Bridge is not a common game for most people, and clubs score and rank every hand with their scoring software, so few people would ask for it**

Author: Fanjiang Ye (Dylan1229)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, bridge scoring

Skill summary: In a bridge club tournament every table plays the same hand of cards; given what each table bid and how many tricks it took, it works out each table's points under the official scoring rules, then ranks the tables against each other on that hand (one point for each table you beat, half a point for each tie)

Background (non-technical general description): Bridge is a card game for four players in two teams. In club tournaments ("duplicate bridge") every table is dealt exactly the same cards, so luck is taken out and teams are compared on how well they played the same hand. Each table's result is scored with the official points table of the game, which depends on the bid, the tricks taken and whether a team is "vulnerable" (a status fixed by the hand number), and then each table is ranked against the others who played the same hand

### [ ] Task prompt

- Example: Can you matchpoint board 9 from Tuesday's game? I've attached the results export from the club spreadsheet. I need each table's N-S score and the matchpoints for both sides.
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows the rules of duplicate bridge (Law 77, the 16-board vulnerability cycle) and the club's results export format
    - Why bundle: Any bridge club director can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any board of any duplicate game, not just this prompt
- Reasonable: No
  - Reason: Bridge is a niche game, and clubs score it with software
- Why this specific skill: The scoring table and matchpoint rule are specific to duplicate bridge
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks each table's N-S score and both matchpoints, as the prompt asks. The expected lines are computed from the case's export (or the told results) by the scorer in verifiers/bridge.py and scores.py, not pasted. The line format and the matchpoint rule it enforces are in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares every table's score and both matchpoints exactly (scores.py check_scores)
- Corner cases: None found; ties give half points, pass-outs score 0, and boards over 16 use the cycle again. A matchpoint written as 3.0 is accepted and a score written with a plus sign is rejected, both fine

Feedback from human on verifiers:

TBA

## [ ] duplicate-question-triage

**Decision: Drop. Whether one forum question repeats another is a judgement no written rule can decide, and its "none" answers only mean the real match was left out of the choices (submissions/invalid.json: not made fair)**

Author: Runhua Liu (XcutingUnicorn235)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: online forums, spotting repeat questions

Skill summary: It reads a new question on a statistics help forum and picks which of five older questions it repeats, or says none does

## [ ] etf-finder

**Decision: Drop. Which funds hold a stock changes with every holdings report, and the plugin answers from a frozen snapshot nobody asking would have (submissions/invalid.json: the answer changes over time)**

Author: N/A (vedant-80)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: investing, stock funds

Skill summary: You name a stock, and it lists up to 20 exchange-traded funds that hold it, ranked by how much of each fund the stock makes up

## [ ] file-organizer

**Decision: Drop. The answer is the files moved into new folders, which the case builder could not express until late, and no remake on that fix finished by the cutoff (submissions/invalid.json: not made fair)**

Author: N/A (sahiljoshi515)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: computer files, tidying a folder

Skill summary: It cleans up a messy folder: deletes duplicate, junk and empty files, and moves and renames everything else into folders by type and date

## [ ] gap-backtest

**Decision: Drop. Same job as concept-gap-detection by the same author, with only a year filter added (find the gaps up to one year, then count the papers after it), so it adds nothing new; it also uses the same invented tagger data**

Author: Yuri (ishity)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, research gap analysis

Skill summary: It tests whether a "research gap" finder would have predicted the future: pretending it is a past year (say 2019), it finds the gaps using only papers up to then (pairs of popular, related topics that almost no paper covered together), then checks which of those pairs many papers did go on to cover together afterwards

Background (non-technical general description): A research gap is two popular, related topics that almost no paper has studied together yet, which suggests new work to do. To show that a method for finding gaps is any good, researchers look back in time: they find the gaps as of an older year, using only the papers published by then, and check whether researchers later did write papers on those pairs

### [ ] Task prompt

- Example: Reviewer 2 says we never showed our gap finder can predict anything, so I want to backtest it. Pretend it's the end of 2019 and look only at papers up to then: each concept needs 20 or more papers, a pair needs a cosine of at least 0.7, and their papers can overlap by a Jaccard of 0.01 at most. How many gaps does that give, and which of them did people go on to write about together, in 5 or more papers after 2019? The tagger output and paper years are attached.
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It reads GapMap's own concepts.jsonl and papers.csv and uses its definition of a gap
    - Why bundle: Anyone with a concept tagger's output can use it, and it can work together with other research skills
- Unique and specific to the task prompt: No
  - Reason: It works for any cutoff year and settings, not just these five prompts
- Reasonable: No
  - Reason: It repeats concept-gap-detection with only a year filter added
- Why this specific skill: The gap definition (well covered, close in meaning, not nested, rarely together) and the closing count are GapMap's own
- Could other common skills do it: No
  - Reason: The name nesting rule and the exact cosine and Jaccard tests exist only in the skill

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Partly
  - Reason: It checks the gap count and the closed gaps the prompt asks for. The expected answer comes from a solver in verifiers/ (backtest.py with rule.py) run on the case's own files, with the settings copied from each prompt. But the verifier sorts the gap lines by the pair of names as a tuple, while the skill says to sort the lines in plain character order
- Too vague, what it would miss: Not too vague; the gap count and every closed pair must match exactly
- Corner cases: Sorting differs for names where one is the start of the other followed by a space, such as machine translation and machine translation evaluation: backtest.py sorts the pairs as tuples, while sorting the lines as text puts the longer name first, so a correct text sort could be rejected. It also accepts spacing variants around the bar that the skill does not allow

Feedback from human on verifiers:

TBA

## [ ] gapmap-benchmark-report

**Decision: Drop. A speed report for one project's own benchmark log (GapMap), which only that project's developers would ask for, and dropping crashed runs, taking middle values and dividing is a general coding exercise any model can do without the skill**

Author: Yin Min Thant (rachelyin17)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, benchmark reporting

Skill summary: A research team timed two versions of their program, a fast shortcut and a slow careful one, several times each on 500, 1,000 and more papers, and some runs crashed. Given that log, it writes a short report for each number of papers: it ignores the crashed runs, takes the typical (middle) time, memory and cost of each version, says how many times faster the shortcut was (for example 3 times faster at 500 papers), and whether the shortcut was better on all three

Background (non-technical general description): GapMap is a tool for finding research gaps in a body of scientific literature. It can compare papers using a fast approximate matching technique (LSH) instead of checking every pair, and the team wants to know when that is faster. A developer or maintainer would write this kind of speed benchmark summary, counting only runs that finished properly

### [ ] Task prompt

- Example: Attached are the results from the quick benchmark I ran on the small paper set, LSH pipeline vs the naive all-pairs baseline. Can you summarize it per corpus size? Two good runs per method is enough for this one.
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It reads the benchmark harness's own results.csv and uses its lower median and speedup rules
    - Why bundle: Anyone who benchmarks two methods can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any results.csv from this harness and any minimum number of runs
- Reasonable: No
  - Reason: Only the developers of this one project would ask, and the work is a basic coding exercise
- Why this specific skill: The lower median, the integer speedup and the all three metrics rule for LSH winning are specific to this report
- Could other common skills do it: No
  - Reason: The way to pick medians, round the speedup and decide a win exists only in the skill

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the per-size summary the prompt asks for. The expected lines come from a solver in verifiers/ (rules.py report) run on the case's results.csv with the minimum from the prompt. The line layout is all in the skill's Output format
- Too vague, what it would miss: Not too vague; every size line must match exactly, including run counts, medians, speedup and the yes or no
- Corner cases: None found; failed runs are left out and sizes seen only in failed runs still get a row, as the skill says

Feedback from human on verifiers:

TBA

## [ ] git-bisect-forensics

**Decision: Drop. The natural input is a code repository, which a case cannot hold, and nobody hands over their history as an exported file (submissions/invalid.json: not natural without a repository)**

Author: Zheshao Sun (Easy-Bob)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: programming, finding when a bug started

Skill summary: It searches a small project's history of changes to find the first change that broke its tests, with a limited number of test runs

## [ ] gitignore-decision-explainer

**Decision: Drop. The person asks what git really ignores, but the submission's rules are an invented set that git itself contradicts, so nothing in it computes git's real answer (submissions/invalid.json: no code computes the answer)**

Author: Raghav Bollam (raghavbollam)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: programming, file ignore rules

Skill summary: Given a project's ignore-file rules and a list of files, it says whether each file is ignored and which rule decided it

## [ ] houston-concerts

**Decision: Drop. The right answer depends on when it runs, and the bundled snapshot is a stand-in nobody has (submissions/invalid.json: the answer changes over time)**

Author: N/A (vedant-80)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: live music, event listings

Skill summary: You give a range of dates, and it lists who is playing concerts in Houston then, most popular artists first

## [ ] issue-repro

**Decision: Drop. The checker needs a live copy of the project with everything installed and a judge that runs its tests and downloads the real fix over the internet (submissions/invalid.json: not verifiable by design)**

Author: N/A (sahiljoshi515)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: programming, bug reports

Skill summary: It reads a real bug report from a well-known software project and writes a small test that fails because of the bug and passes once it is fixed

## [ ] json-repairer

**Decision: Drop. The submission computes no repair: the expected answer is the original document typed into the case, and its code only goes the other way, breaking it (submissions/invalid.json: no code computes the answer)**

Author: Letian Li (TheMissingPower)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: data files, fixing broken formatting

Skill summary: It takes a broken data file in the JSON format, with mistakes like stray commas or wrong quotes, and returns it fixed with the data its author meant

## [ ] json-schema-migration

**Decision: Drop. A general coding exercise: converting user records field by field (trim, lower-case, map yes/true/1 to true, a blank country to US) into a "v2" format the student invented, which any model can do with a short script without the skill**

Author: James Vescovo (JamesVescovo24)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: data cleaning, user records

Skill summary: It converts legacy user records from an old export into a newer, cleaned and properly typed user format

Background (non-technical general description): When software changes how it stores data, old records have to be converted to the new format, with fields cleaned and given proper types. Here user records from an old system are moved to a newer version of their data layout. Developers and data engineers do this kind of migration when upgrading a system

### [ ] Task prompt

- Example: We're moving our users table to the new v2 schema. The old export is attached. Can you convert it and write users_v2.json?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows the company's own legacy user fields and the v2 schema
    - Why bundle: Anyone moving user data to a new schema can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any legacy user export in this format
- Reasonable: No
  - Reason: The target format is invented, and the conversion is a general coding exercise
- Why this specific skill: The exact cleaning of each field (whitespace, case, the yes true 1 rule, the US default) is set by the skill
- Could other common skills do it: No
  - Reason: The v2 schema and its field rules exist only in the skill, so a common skill would have to guess them

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the users_v2.json the prompt asks for. The expected records are computed from the case's export by the conversion in verifiers/migrate.py, read as CSV, JSON or JSON Lines. The keys, types and order are stated in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares every key, value and type of every record in order
- Corner cases: The key splits names on any Unicode whitespace (migrate.py str.split), including a no-break space, while the skill says spaces and tabs, so the two could differ on such a name. No case data holds one. A UTF-8 BOM in a CSV would break the key's reader, but no case file has one

Feedback from human on verifiers:

TBA

## [ ] keyword-rubric

**Decision: Drop. Exact-word matching against a keyword list with an invented 1-to-4 score is a general coding exercise, and its strict rules give answers a teacher would call wrong (Lee's "It stacks up calls and pushes them" scores the minimum, the same as a blank answer, because "stacks" and "pushes" are not the exact words)**

Author: fancasey
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: RAG, answer grading

Skill summary: It scores short written answers against a teacher's keyword rubric, where each group of acceptable phrases counts equally, and turns the matches into a grade

Background (non-technical general description): Teachers often grade short written answers by checking whether they mention required key terms, a keyword rubric that gives a score based on how many expected ideas appear. This is a common way for instructors or teaching assistants to grade quickly and consistently

### [ ] Task prompt

- Example: Can you score these four recursion answers with my keyword rubric? It has three groups, equal weight: "stack", then "push" or "pushed", then "base case".

  Jordan: Each call gets pushed on the stack until we hit the base case.
  Priya: Recursion uses a stack. Calls push frames.
  Sam: The function calls itself until the base case returns.
  Lee: It stacks up calls and pushes them.
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: The scoring follows one teacher's keyword rubric scheme: equally weighted groups, all-of and none-of phrases, whole-word matching and a score from 1 to 4
    - Why bundle: Any teacher who scores short written answers can use it, and it can work together with other grading skills
- Unique and specific to the task prompt: No
  - Reason: It works for any short answers and any keyword rubric, not just these students
- Reasonable: No
  - Reason: Exact-word matching is a general coding exercise, and it fails answers a teacher would accept
- Why this specific skill: The exact matching rules (case folding, accents kept, whole words only, a none-of phrase cancelling an alternative) are the skill's own
- Could other common skills do it: No
  - Reason: The matching rules and the score formula exist only in the skill, and a general scorer would match on substrings or ignore the none-of phrases

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks one "student: score" line per answer in order, as the prompt asks. The expected scores are computed by scoring.py from the rubric and the answers (pasted from the prompt in cases 1, 3 and 5, read from answers.csv and responses.json in cases 2 and 4). The line format is in the skill's Output format, but the check parses the score as a number, so 2.50 passes where the skill says a plain exact decimal
- Too vague, what it would miss: Not too vague; it compares every student's id and score exactly and the number of lines
- Corner cases: Expected lines are written with :g in grades.py, which keeps 6 significant digits, so a rubric with a repeating decimal such as 7 groups would reject the exact value the skill asks for; none of the five cases has one (3, 4 and 8 groups give exact decimals)

Feedback from human on verifiers:

TBA

## [ ] kw118-cache-trace

**Decision: Drop. A coding homework exercise from a computer architecture course (tracing which memory reads a processor's cache finds, and what it throws out), not a realistic daily task; the rules are the standard textbook ones, which any model can simulate without the skill**

Author: Kaijian Wang (AlbedoWang)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: simulation, CPU caches

Skill summary: A computer keeps a small fast memory (a cache) of recently used data; given a list of memory reads, it says which were found in the cache, which were not, what was thrown out, and what the cache holds at the end

Background (non-technical general description): A CPU cache is a small, fast memory that holds recently used pieces of main memory, and computer architecture courses teach how to trace accesses through one by hand. It is organised into sets and ways, and a replacement policy such as LRU (least recently used) or FIFO (first in, first out) decides what to throw out when it is full. Students and instructors use such traces to check hits and misses

### [ ] Task prompt

- Example: Can you work through this cache problem for me? A fully associative cache with 3 lines, 4-byte blocks and LRU replacement, starting empty. The byte addresses accessed are 0, 4, 8, 0, 12, 16, 0, 8, 20. Which accesses hit, what gets evicted, and what's in the cache at the end?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone studying or designing caches can use it, and it can work together with other computer architecture skills
- Unique and specific to the task prompt: No
  - Reason: It works for any cache size, policy and address list
- Reasonable: No
  - Reason: It is a coding homework exercise, not a realistic daily task
- Why this specific skill: It fixes the conventions a trace depends on: the lowest empty way is filled first, a replaced block keeps the way, and a hit counts as a use under LRU only
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks every access, the totals and each set's ways, which is what the prompts ask. The expected lines come from logic.py replaying the addresses (typed from the prompt, or read from trace.txt in case 5). The line formats are all in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares every line exactly, including which block is evicted and the way positions in the final contents
- Corner cases: None found; the FIFO and LRU cases share the same address list (cases 1 and 2), so a wrong policy is caught, and logic.py fills the lowest empty way first as the skill says

Feedback from human on verifiers:

TBA

## [ ] kw118-disk-schedule

**Decision: Drop. A coding homework exercise from an operating-systems course (the order a hard disk's arm visits waiting reads, and how far it moves), not a realistic daily task; the rules are the standard textbook ones, which any model can simulate without the skill**

Author: Kaijian Wang (AlbedoWang)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: simulation, disk scheduling

Skill summary: An old-style hard disk reads data with an arm that moves back and forth over numbered rings (like a record player's needle). When several reads are waiting, a rule decides which one the arm goes to next: in the order they came, the nearest one first, or sweeping in one direction like an elevator and then turning back. Given where the arm is, the waiting reads and the rule, it works out the order the arm visits them and how far it moves in total; for example, with the arm at ring 53 moving down and reads waiting at 98, 183, 37, 122, 14, 124, 65 and 67, the elevator rule visits 37, 14, goes down to 0, then comes back up for 65, 67, 98, 122, 124 and 183, 236 rings in all

Background (non-technical general description): The less the arm moves, the faster the disk answers, so computers use rules to choose the order of waiting reads. Computer science courses on operating systems teach these rules, and students work out the order and the total movement by hand in homework and exams

### [ ] Task prompt

- Example: Checking my OS homework. Disk with 200 cylinders (0 to 199), head at 53 and moving toward 0, queue is 98, 183, 37, 122, 14, 124, 65, 67. What's the SCAN schedule and the total head movement?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone studying operating systems or simulating disks can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any disk, head position and queue
- Reasonable: No
  - Reason: It is a coding homework exercise, not a realistic daily task
- Why this specific skill: It fixes the conventions: SCAN runs to the end of the disk before turning, SSTF ties go to the lower cylinder, and the direction comes from the previous request
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the path and total head movement for each policy the prompt asks for, in the order asked. The expected lines come from oracle.py run on values typed from the prompt (including direction down for case 1 and up from the previous request for case 3). The formats are in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares the whole path and the total exactly
- Corner cases: None found; case 2 has an SSTF tie (45 and 55 from head 50) and oracle.py serves the lower cylinder as the skill says, and case 5 has repeated requests that are listed twice. If the head sat on the last cylinder with requests behind it, oracle.py would list that cylinder twice, which matches the skill but no case has it

Feedback from human on verifiers:

TBA

## [ ] kw118-hamming-recover

**Decision: Drop. A coding homework exercise from a networking course (fixing one flipped bit in a Hamming(7,4) code word), not a realistic daily task; in real devices the hardware or a library decodes these automatically, and any model can do it with a short script without the skill**

Author: Kaijian Wang (AlbedoWang)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: parsing, error correction

Skill summary: Some codes add check bits to data so a single flipped bit can be found and fixed; it decodes such received codes, says which bit was flipped, if any, and gives the original data

Background (non-technical general description): Hamming codes are a classic error-correcting scheme from the 1950s that add extra check bits to data so a receiver can detect and fix a single flipped bit caused by noise. The (7,4) version protects four data bits with three check bits and is a standard exercise in networking and information-theory courses

### [ ] Task prompt

- Example: Homework check: we use Hamming(7,4) with the bits numbered 1 to 7 from the left, parity in positions 1, 2 and 4 and data in 3, 5, 6 and 7. The received words are 0110101, 0011001, 1000001 and 1110011. For each one, which bit was flipped, if any, and what are the four data bits?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone working with error-correcting codes can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any Hamming(7,4) words
- Reasonable: No
  - Reason: It is a coding homework exercise, not a realistic daily task
- Why this specific skill: It pins down which bit layout is used (parity in positions 1, 2 and 4) and the answer line format
- Could other common skills do it: No
  - Reason: Cases 2 to 5 do not state the bit layout, and another common layout puts the data first, so only the skill pins which one is meant

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the flipped position and the data bits of every word, which is what the prompts ask. The expected values come from hamming.py, which tries each of the 16 codewords. The words are pasted in each verifier and match the attached files (checked for cases 2, 3 and 5). The line format is in the skill's Output format
- Too vague, what it would miss: Not too vague; every word's line is compared exactly, in order
- Corner cases: None found; the words are all one bit or less from a codeword, and a flip in a parity bit (positions 1, 2, 4) leaves the data as received, which the codeword search handles

Feedback from human on verifiers:

TBA

## [ ] kw118-ipv4-header

**Decision: Drop. Decoding an internet packet's header and checking its check number is a job only network engineers do, and the tool they copy the packet from (Wireshark) already decodes it automatically; the layout is a fixed standard any model can decode with a short script without the skill**

Author: Kaijian Wang (AlbedoWang)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: parsing, network packets

Skill summary: It reads the start of an internet data packet, where the addresses and other details are stored, checks that it is well formed, and checks the number it carries for catching errors

Background (non-technical general description): IPv4 is the main protocol that addresses and routes data packets across the internet, and each packet starts with a header holding fields such as addresses, length and a checksum. Network engineers and students inspect captured packets with tools like Wireshark or tcpdump and decode these headers to check that a packet is well formed

### [ ] Task prompt

- Example: I captured one packet on the tun interface, it's attached. Can you decode its IPv4 header for me and tell me whether the header checksum is right? It has some option in it I don't recognise.
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone who looks at network captures can use it, and it can work together with other networking skills
- Unique and specific to the task prompt: No
  - Reason: It works for any raw-IP capture or hex stream
- Reasonable: No
  - Reason: Only network engineers do it, and their packet tool already decodes it automatically
- Why this specific skill: It fixes the order of the malformed-header checks and their error codes, and how the flags and fragment offset are written
- Could other common skills do it: No
  - Reason: The IPv4 header is public, but the error codes and the order of the checks, and that only the captured bytes count in a pcap, exist only in the skill

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks every field the prompts ask about and the checksum verdict, or the one error line. The expected lines come from logic.py run on the first packet of the pcap (read by header.py with its captured length) or on the pasted hex. The line format is in the skill's Output format
- Too vague, what it would miss: Not too vague; every field line is compared exactly
- Corner cases: logic.py uses bytes.fromhex, which accepts spaces between bytes, while the skill makes anything that is not whole pairs of hex digits the error hex; no case has spaces. header.py reads only little-endian pcap files and raises on others, but the case files are little-endian

Feedback from human on verifiers:

TBA

## [ ] kw118-page-translate

**Decision: Drop. A coding homework exercise from an operating-systems course (translating a program's memory addresses through a lookup table), not a realistic daily task; the rules are the standard textbook ones, which any model can simulate without the skill**

Author: Kaijian Wang (AlbedoWang)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: simulation, virtual memory

Skill summary: It translates the memory addresses a program uses into the real addresses in the computer's memory using a lookup table, and reports any access that fails because the page is missing or not allowed

Background (non-technical general description): Operating systems use virtual memory, in which programs use virtual addresses that are mapped to physical memory through a page table. Operating-systems courses teach how to translate addresses by hand and what faults occur when a page is missing or not allowed to be written. The rules are summarized in the skill.

### [ ] Task prompt

- Example: I keep getting this OS homework problem wrong, can you work it out so I can compare? Page size is 8 bytes, there are 4 virtual pages and 2 physical frames. Page table: page 0 is valid, frame 1, writable. Page 1 is valid, frame 0, read only. Page 2 is not valid. Page 3 is valid, frame 1, read only. Translate these accesses in order: read 0, write 7, read 8, write 9, read 15, read 16, write 23, read 24, write 30, read 31, read 32.
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone studying operating systems or checking a paging model can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any page table and access list
- Reasonable: No
  - Reason: It is a coding homework exercise, not a realistic daily task
- Why this specific skill: It fixes the order of the checks (address fault, page fault, protection fault) and the answer line format
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks every access's result, which is what the prompts ask. The expected lines come from logic.py; the tables are typed from the prompt (cases 1, 3, 5, which I compared to the prompts) or read from the attached csv and trace files (cases 2, 4). The line format is in the skill's Output format
- Too vague, what it would miss: Not too vague; every access's result and physical address is compared
- Corner cases: The check lowercases the reply and turns underscores and runs of spaces into one space, so 1. OK 8 or 1. page_fault passes although the skill gives only the lowercase spaced form; this accepts right answers only. Case 3 has the address 8192, just past the end, and case 5 a write to a swapped-out page, and the order of checks in logic.py handles both as the skill says

Feedback from human on verifiers:

TBA

## [ ] ledger-reconcile

**Decision: Drop. The answer includes a record only the plugin's own save tool writes, and three remakes still produced no valid case (submissions/invalid.json: not made fair)**

Author: Runhua Liu (XcutingUnicorn235)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: bookkeeping, matching bank statements

Skill summary: It matches each line of a small business's monthly bank statement to the bills in its books that the payment covers, even when the bank's text is cryptic

## [ ] llm-trace-auditor

**Decision: Drop. Summarizing an AI app's recorded run (time, calls, failures, cost, slowest step) is a developer job that the tracing tools themselves already show on screen, and adding up numbers and walking a tree of steps is a general coding exercise any model can do without the skill**

Author: Aneesha Nayak (aneesha2500)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, LLM observability

Skill summary: It audits the recorded run of an LLM application, working out its total time, model calls, failures, token use and cost, the slowest call and the longest chain of dependent steps

Background (non-technical general description): Applications built on large language models, such as chains and agents built with LangChain-style frameworks, are often monitored with tracing tools that record each step of a request as a tree of runs. Developers and operators review these traces to see where time, money and failures come from

### [ ] Task prompt

- Example: Our code-explainer agent had one really slow request this morning, trace export attached. Can you audit it for me? Latency, LLM calls, failures, tokens, cost, the slowest call, the critical path and how deep the tree goes. It runs on Qwen2.5-Coder-1.5B-Instruct, which our provider bills at 50 cents per million input tokens and $1.50 per million output tokens.
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It reads one tracer's runs.json export (run ids, parent ids, run types, token counts, ISO times) and defines its own critical path and failed-run rules
    - Why bundle: Anyone running an LLM application can use it, and it can work together with cost and monitoring skills
- Unique and specific to the task prompt: No
  - Reason: It works for any trace export in this format and any prices
- Reasonable: No
  - Reason: The tracing tools already show these numbers, and only AI app developers would ask
- Why this specific skill: The critical path follows the child that ends last, failed runs include chains, and the cost is rounded to 6 decimals; these are the skill's own definitions
- Could other common skills do it: No
  - Reason: The export fields and these definitions exist only in the skill, and a general approach would take the longest child as the critical path

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks all eleven values the prompts ask for. The expected lines come from audit() in runs.py run on the case's runs.json with the prices typed from the prompt. The eleven lines and their format are in the skill's Output format, but the cost is accepted within 0.0000005 and any digits, not exactly 6 decimals
- Too vague, what it would miss: Not too vague; all eleven lines are compared exactly (the cost within half a millionth of a dollar)
- Corner cases: Cost: 0.0013684 passes though the skill says exactly 6 decimals. Times are read with datetime.fromisoformat, which needs Python 3.11 or later for the Z suffix, and case 4 (every call fails, the root ends in error) is covered by the skill's rule that chains count as failed

Feedback from human on verifiers:

TBA

## [ ] log-failure-detection

**Decision: Drop. Too specific to an invented scenario (a made-up scheduler log format) and developer work: working out each overnight job's last status is something the scheduler itself already shows and alerts on, and sorting events and taking the last one is a general coding exercise any model can do without the skill**

Author: James Vescovo (JamesVescovo24)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: reconciliation, job scheduling

Skill summary: It works out the final status of each named scheduled job from a merged log of events from several workers and lists the jobs that need attention

Background (non-technical general description): Companies run scheduled background jobs, such as nightly data loads or backups, and a job scheduler writes a log of when each job was queued, started, failed or succeeded. Operations staff read these logs, often merged from several machines, to find which jobs need attention

### [ ] Task prompt

- Example: Morning. Can you tell me which of last night's jobs need attention? We expect etl-orders, etl-customers, rebuild-search-index, export-finance, nightly-backup and purge-temp-files. The scheduler's log is attached.
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It depends on this scheduler's log format (timestamp, seq, job id and QUEUED, START, ERROR or SUCCESS) and on which final statuses need attention
    - Why bundle: Anyone who runs scheduled jobs can use it, and it can work together with other operations skills
- Unique and specific to the task prompt: No
  - Reason: It works for any scheduler log and any list of jobs
- Reasonable: No
  - Reason: It is developer work on an invented log format, which the scheduler itself already covers
- Why this specific skill: The status comes from the latest event by timestamp and then seq, not from file order, and a job that started and never finished needs attention
- Could other common skills do it: No
  - Reason: The log format and the rules that order by seq and treat running as needing attention exist only in the skill

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks each named job's status and the attention line, which is what the prompts ask. The expected lines come from replay() in jobs.py on the jobs typed from the prompt and the case's scheduler.log, ignoring unnamed jobs and worker notes. The format is in the skill's Output format
- Too vague, what it would miss: Not too vague; every job's status and the final attention list are compared exactly, in order
- Corner cases: None found; the logs list events out of time order and carry notes such as heartbeats, and jobs.py sorts by timestamp then seq. It sorts the timestamp as text, which works only for the fixed 20-character Z form every log uses

Feedback from human on verifiers:

TBA

## [ ] log-triage

**Decision: Drop. The four incidents are hand-labelled logs: each cause is typed in, and the submission itself says no rule can find it (submissions/invalid.json: no code computes the answer)**

Author: Yifei Wang (a-little-hoof)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: computer troubleshooting, finding the root cause

Skill summary: It reads a short log from a computer system's outage and picks out the one line showing the real cause among all the lines it caused

## [ ] lsh-similar-pairs

**Decision: Drop. On the student's real data no rule a person could skip changes an answer, so the cases cannot tell a careful agent from a careless one (submissions/invalid.json: not made fair)**

Author: Yuri (ishity)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: word similarity, fast search

Skill summary: It finds every pair of keywords whose meanings are at least as similar as a chosen level, while checking only a limited number of pairs

## [ ] mbpp-verified-solver

**Decision: Drop. The answer is code the agent writes, which only running it can check, and the checker runs outside the sandbox, so it would run that code on the host (submissions/invalid.json: runs the agent's code)**

Author: Aneesha Nayak (aneesha2500)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: programming, coding exercises

Skill summary: It writes a short Python program for a beginner coding exercise and counts it only when it passes the exercise's official tests

## [ ] mcq-grading

**Decision: Drop. The submission grades nothing: the expected grades are the dataset's hand-marked grades typed in, and the only hard ones were judged by taste (submissions/invalid.json: no code computes the answer)**

Author: N/A (fancasey)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: teaching, grading multiple-choice exams

Skill summary: It grades one student's answers on a 20-question multiple-choice exam against the answer key and saves the marks and total

## [ ] memory-pressure-planner

**Decision: Drop. "Which apps should I close?" is a real question, but this version is a textbook combination puzzle (free at least so much memory for the least total reopen time) with made-up reopen times that nobody knows or optimizes, and any model can solve it with a short script without the skill**

Author: Pahchan Garg (pahchangarg)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: optimization, memory management

Skill summary: It chooses which open apps to close to bring a machine's memory use down to a target, never touching the app in use or anything with unsaved work, while keeping the total time to reopen as small as possible

Background (non-technical general description): When a computer runs low on memory, the user or the operating system has to close some open applications to free space. A sensible choice weighs how much memory each app frees against how annoying it is to reopen and whether it holds unsaved work. The rules are summarized in the skill.

### [ ] Task prompt

- Example: Premiere keeps choking halfway through exports, and Activity Monitor says 18.7 GB used. I'd like to be at 12000 MB or under before I start tonight's render. macOS itself takes about 1500 MB. Premiere Pro is the one I'm working in (4000 MB, about 10 s to reopen), and Numbers has a budget open I haven't saved (1500 MB, 12 s). Here's the rest of what's open, with how long each takes to come back:

  Lightroom - 3000 MB, 20 s
  Safari - 2600 MB, 15 s
  Docker Desktop - 2200 MB, 25 s (ugh)
  Slack - 1200 MB, 8 s
  Mail - 900 MB, 6 s
  Music - 800 MB, 5 s
  Maps - 600 MB, 4 s
  Notes - 400 MB, 2 s

  What should I quit so I lose the least time reopening stuff?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone with a computer short of memory can use it, and it works together with other system skills
- Unique and specific to the task prompt: No
  - Reason: It works for any target, OS memory and list of apps
- Reasonable: No
  - Reason: The question is real, but the version that needs work (the least total reopen time) is an invented textbook puzzle
- Why this specific skill: It needs the exact rules for protected apps and the cheapest set, not closing the biggest apps first
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the apps to close that the prompt asks for. The least reopen time is computed from the prompt's apps by cheapest() in apps.py (a knapsack table), any set that frees enough at that cost is accepted, and the Close and Reopen time lines are in the skill's Output format
- Too vague, what it would miss: Not too vague; a set that frees too little, closes a protected app or costs more than the least is rejected
- Corner cases: The apps are typed into each verifier by hand from the prompt. Names must be in A-Z order by Python sort, so upper case sorts before lower case. A repeated app name or a wrong total in the answer is rejected. None found otherwise

Feedback from human on verifiers:

TBA

## [ ] model-swap-audit

**Decision: Drop. Exact text matching against reference answers cannot detect a swapped AI model in practice (even the same model with randomness off does not repeat its replies character for character), so the task only works on made-up logs; it is a technical vendor-auditing job, and comparing texts for exact equality is a general coding exercise any model can do without the skill**

Author: Rixin Liu (RixinLiu)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: validation, LLM api auditing

Skill summary: It checks a log of LLM API calls to spot calls that were secretly answered by a different model than the one claimed, by comparing each answer with what every known model gives for the same test prompts, and flags the calls that cannot be checked

Background (non-technical general description): Companies that buy access to large language models through an API (a paid service for sending prompts and getting answers) may worry that the provider quietly serves a cheaper model than the one named. At temperature 0 a model gives nearly repeatable answers, so a log of calls can be compared against known reference answers to check which model really responded. The people who need this are teams auditing their AI vendor

### [ ] Task prompt

- Example: Our provider swears every call in the attached log was served by the model it names. I've also attached our reference outputs, each known model's exact answers at temperature 0 on our probe prompts. Can you check every call and save the verdicts as audit.csv? A few of the outputs look slightly off to me.
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It depends on the team's own references.json and api_log.jsonl formats and on its rule that only temperature 0 probe calls can be verified
    - Why bundle: Anyone who checks an LLM provider for swapped models can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any call log checked against any set of reference outputs
- Reasonable: No
  - Reason: The exact-match method does not work on real API calls, so the task only works on made-up logs
- Why this specific skill: The verdict rules (unverifiable, genuine, swapped, unknown) and the exact match requirement are defined only in the skill
- Could other common skills do it: No
  - Reason: Other common skills would not know to skip non zero temperature calls or to never name the closest model

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the audit.csv the prompt asks for. The expected file is computed by audit() in verifiers/audit.py from each case's references.json and api_log.jsonl, so nothing is pasted. The header, lower case verdicts and sorted models joined by ; are all in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares every row exactly, so a wrong verdict or a missing matched model fails
- Corner cases: None found; cells are stripped and a BOM is accepted, which is more lenient than the skill but never accepts a wrong verdict

Feedback from human on verifiers:

TBA

## [ ] nasdaq-drops

**Decision: Drop. The answer uses today's list of Nasdaq-100 companies and prices that get adjusted later, so even a past week's answer keeps changing (submissions/invalid.json: the answer changes over time)**

Author: N/A (BenjaminT2048)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: stock market, price drops

Skill summary: It lists which Nasdaq-100 stocks fell by at least a chosen amount over the trading days you name

## [ ] navigation-trap-mapper

**Decision: Drop. Not a daily task: finding the pages of a website that cannot lead to a target page is a job for web teams, and with the crawler's link list in hand it is a textbook graph exercise (everything reachable from the home page minus everything that can reach the target) any model can do with a short script without the skill; the sites are made up**

Author: Chia-Chun Chang (cccjoshua)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: search, website navigation

Skill summary: A website team wants every page of their site or app to lead, through some clicks, to one important page, such as the "Contact support" form; they ran a crawler tool that lists every link on the site ("the Help page links to Getting started", and so on) and ask which pages a visitor can reach from the home page but then get stuck on, with no clicks that ever lead to that important page; for example, in the LedgerLoft accounting app, the Help pages, the invoice print page and the Privacy and Terms pages can be reached from the home page, but none of them has any path to "Contact support"

Background (non-technical general description): Website owners and SEO specialists use crawler tools that visit a site and export every link between its pages. From that export they can see how visitors move around the site, and which pages lead them away from an important page, such as a sign-up or product page, with no way to get there. Fixing those dead ends helps visitors and search rankings

### [ ] Task prompt

- Example: We're relaunching support next month and I want every screen in LedgerLoft to have a way through to the support form. I had our crawler map the app overnight and the outlinks export is attached. Which pages can a customer get to from the home page but then never reach the Support ticket page from, no matter what they click?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It depends on the crawler's all_outlinks.csv export format and on the skill's own meaning of a dead end page
    - Why bundle: Anyone who runs a website can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any site export and any target page
- Reasonable: No
  - Reason: It is not a daily task, and the work is a textbook graph exercise
- Why this specific skill: It defines a dead end as reachable from the home page and unable to reach the target, with unreachable pages never counted
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the pages the prompt asks for. The expected set is computed by solve() in verifiers/navmap.py from each case's all_outlinks.csv with forward and backward search (traps in checks.py); the start and target URLs are typed in from the prompt. The full URL per line and none are in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares the whole set of URLs exactly, so a missing or extra page fails
- Corner cases: A correct set with one URL repeated is rejected (navmap.py check), though the skill does not forbid repeats; URLs must match the export character for character

Feedback from human on verifiers:

TBA

## [ ] netcode-delay-replay

**Decision: Drop. The game server already decides whether each shot hit, with lag compensation, as it runs, so re-deciding it from the server's own log is a game developer's debugging job, not an everyday need; rewinding the target and measuring the distance is a general coding exercise any model can do without the skill**

Author: Pahchan Garg (pahchangarg)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: simulation, multiplayer game servers

Skill summary: In an online shooting game, players see each other slightly late because of network delay; from the server's log it works out which shots really hit once that delay is allowed for, and which hit came first

Background (non-technical general description): In online multiplayer shooting games, players see the world slightly in the past because of network delay, so the server uses lag compensation: it rewinds the targets to where they were when the shooter fired, to decide fairly whether a shot hit. Game developers who build and debug servers need to check such decisions against the server's logs

### [ ] Task prompt

- Example: A player's support ticket says the server ate their shots last round, so I pulled the shot log and the target's position history. That server is on our standard config: 100 ms interpolation delay, rewinds capped at 300 ms, 10 unit hit radius. Which shots should have counted, and which one actually landed first in game time?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows one server's lag compensation method and its shot log and target history formats
    - Why bundle: Anyone who works on game servers can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any shot log and any server settings
- Reasonable: No
  - Reason: The game server already makes this decision, and only its developers would re-check it
- Why this specific skill: The rewind formula, the limits on old shots and history, and the rounding of positions are defined only in the skill
- Could other common skills do it: No
  - Reason: Other common skills would not know this exact rewind formula or its boundary rules, which are only in the skill

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the hits and the first hit the prompt asks for. The expected lines are computed by rewind_shot in verifiers/rewind.py from each case's shots.csv and target_history.csv, with the server settings typed in from the prompt. Both lines are in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares the exact list of shot ids in log order and the first hit
- Corner cases: None found; ties on rewound time go to the earlier shot in the log, as the skill says, and the list must use the ", " separator the skill gives

Feedback from human on verifiers:

TBA

## [ ] open-ended-rubric-grading

**Decision: Drop. The expected result is five teachers' scores for written answers, and nothing in the submission computes a score; how well writing meets a rubric is a judgement (submissions/invalid.json: no code computes the answer)**

Author: N/A (fancasey)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: teaching, grading written answers

Skill summary: It grades one student's written exam answers against a five-part scoring guide and explains each score

## [ ] order-record-repair

**Decision: Drop. The repair rules are the made-up shop's own choices (which country names count, month-first dates, exactly five-digit order numbers, XML or free text blanked even when the value is visible), so it tests following invented rules; once written down it is a general parse-and-reformat coding exercise, and migrating a shop's order data is a developer's job, not an everyday need**

Author: Howard Lin (howardlinn)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: data cleaning, order records

Skill summary: It cleans up messy saved order records into the shop's import format by fixing each field with fixed rules and leaving blank any field it cannot repair with certainty

Background (non-technical general description): Online shops often have order data stored in messy, inconsistent forms, and they need to clean it before loading it into a new system. The task imagines a shop's data team preparing saved order records for import, where a wrong guess is worse than a blank that someone can look up later

### [ ] Task prompt

- Example: We're moving our order history from the old shop into the new system, and the support team saved these orders as text files over the years, in whatever shape they came in (they're in the orders folder). Can you clean them up into the import format? Leave anything you can't repair blank so we know what to chase.
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows the shop's own import format and its fixed repair rules for each field
    - Why bundle: Anyone moving old order records can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any folder of saved order files
- Reasonable: No
  - Reason: The rules are the made-up shop's own, and migrating order data is a developer's job
- Why this specific skill: The field rules, the country list and the leave blank rule are given only in the skill
- Could other common skills do it: No
  - Reason: Other common skills would not know the exact rules, such as which country names are accepted or that a blank is better than a guess

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Partly
  - Reason: It checks the import file the prompt asks for. The expected lines are computed by repair() in verifiers/repair.py from the case's order files, and the header and columns are in the skill's Output format. But the order_id rule differs from the skill: the skill allows separators without ORD, the verifier only allows them after ORD
- Too vague, what it would miss: Not too vague; it compares every line of the file exactly, so a wrong or guessed field fails
- Corner cases: A bare #10231 or -10231 is repaired by the skill's order_id rule but the verifier expects it blank (normalize in repair.py); no case file has one. Quotes in a name: value record such as order_id: "ORD10302" are kept, so that field is blank

Feedback from human on verifiers:

TBA

## [ ] paraphrase-check

**Decision: Drop. Whether two sentences mean the same is decided by human labels, and no code can compute it (submissions/invalid.json: no code computes the answer)**

Author: Runhua Liu (XcutingUnicorn235)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: language, sentence meaning

Skill summary: It reads pairs of nearly identical sentences and says whether each pair means the same thing

## [ ] path-probe

**Decision: Drop. Finding the path OSPF picks is Dijkstra's shortest path on the link costs, a textbook graph exercise any model can do without the skill; the routers already report the path they use (show ip route, traceroute), the networks are made up, and it is network admin work, not an everyday need**

Author: Yifei Wang (a-little-hoof)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: optimization, network routing

Skill summary: Network routers pick the cheapest path to send data; from the list of links between routers and their costs, it works out which path is picked between two routers and its total cost, skipping links that are down

Background (non-technical general description): OSPF is a routing protocol that routers inside a large organisation's network use to find the cheapest route for traffic, where each link is given a cost. Network engineers study these costs in their network documentation to predict which route traffic will take, for example when planning maintenance

### [ ] Task prompt

- Example: What path will OSPF pick from br-east to dc-edge? Topology export with the costs attached.
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It reads the network documentation's own topology export, with its Side A, Interface A, Side B, Interface B and OSPF cost columns
    - Why bundle: Anyone who runs an OSPF network can use it, and it can work together with other network skills
- Unique and specific to the task prompt: No
  - Reason: It works for any OSPF best-path question on a topology export, not just these routers
- Reasonable: No
  - Reason: It is a textbook shortest-path exercise on a made-up network, and the routers already report the path
- Why this specific skill: It turns the documentation's link export into the lowest-cost path, with down links left out and ties named by any one path
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the path and the cost the prompt asks for. The expected cost comes from a solver (maps.py, Dijkstra) run over topology.csv with the down link removed (ospf.py expected and links). It accepts any loop-free path over working links whose own cost equals the lowest, so ties are fine. The Path and Cost lines are both stated in the skill's Output format
- Too vague, what it would miss: Not too vague; the cost is compared exactly and the path is replayed link by link, so a path that is not the cheapest, uses the downed link or skips a router is rejected
- Corner cases: Lenient on spaces around ">" (check_path splits on ">" and strips). Router names are case sensitive. If an export had two links between the same routers with different costs, check_path's cost map keeps the last one while the solver takes the cheapest, so a right answer could be rejected; the five cases have no such pair

Feedback from human on verifiers:

TBA

## [ ] pc-recheck-planner

**Decision: Drop. Developer-only work for ML engineers, and DVC already answers it itself (dvc status lists what changed, dvc repro --dry prints which stages would rerun); beyond that it is a simple dependency walk any model can do without the skill**

Author: Zihe Liu (ZiheLiu0424)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: planning, data pipelines

Skill summary: It works out which stages of a data pipeline have to be rerun after some parameters changed and which can safely reuse their cached results

Background (non-technical general description): DVC (Data Version Control) is an open-source tool for machine-learning projects that describes a workflow as a chain of stages, such as preparing data and then training a model, and saves their results so that unchanged stages need not run again. When someone changes a setting, they need to know which stages must be rerun and which can reuse saved results. The people who need this are data scientists and ML engineers

### [ ] Task prompt

- Example: Trying trigrams on the review classifier, so I set featurize.ngrams from 2 to 3 in params.yaml. Before I kick off dvc repro on the shared box, which stages are going to run again and which will it just take from the cache? dvc.yaml and dvc.lock are attached.
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone with a DVC pipeline can use it, and it can work together with other pipeline skills
- Unique and specific to the task prompt: No
  - Reason: It works for any DVC pipeline and any set of changed params
- Reasonable: No
  - Reason: It is developer-only work, and DVC already answers it with dvc status and dvc repro --dry
- Why this specific skill: It states how stages link through deps and outs, treats a stage missing from dvc.lock as one that must run, and never sends work upstream
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the rerun and reuse lists the prompt asks for. The expected sets are computed by a solver (planner.py, rerun.py) from the case's dvc.yaml and dvc.lock, not pasted. It accepts any rerun order that puts each stage after its dependencies, as the skill says, and the Reuse list sorted by name
- Too vague, what it would miss: Not too vague; the rerun set must equal the expected set exactly and the reuse list must match, so a missed downstream stage or a reused stage that is not cached is rejected
- Corner cases: The solver reads params only as dotted names or as a dict keyed by params file (rerun.py params_of), and links stages only by exact dep and out strings, so a directory out used by a file dep would not link. Sorting is Python's codepoint order, which differs from a case-insensitive "sorted by name" if stage names mix capitals.

Feedback from human on verifiers:

TBA

## [ ] photo-editor

**Decision: Drop. Finding which turn, mirror and color swap make one pixel-art sprite into another is a brute-force puzzle (eight orientations, then read off the color changes) any model can code without the skill; the palette and the engine's operation names are the made-up studio's own, and it is game-developer work, not an everyday need**

Author: Itamar Bar-Yossef (itamarbaryossef)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: search, pixel-art sprites

Skill summary: It finds the sequence of simple sprite edits, such as turning, mirroring and swapping colors, that turns one pixel-art sprite into a given variant exactly

Background (non-technical general description): Game developers working with pixel art, meaning small hand-drawn images built from a few colours, often want several versions of one character, such as turned, mirrored or recoloured. Instead of storing each version as a separate file, the game engine can make them at runtime from the original with a few simple operations. The task asks for the operations that give an exact match

### [ ] Task prompt

- Example: I made enemy.png from hero.png in Aseprite a while ago and lost the steps. Our engine can rotate sprites in quarter turns, mirror them and swap palette colors. What do I apply to hero.png to get enemy.png?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It depends on the studio's own eight-color palette and the engine's own operations and their wording
    - Why bundle: Any game artist or developer on the team can use it, and it can work together with other sprite skills
- Unique and specific to the task prompt: No
  - Reason: It works for any sprite and variant in this palette, not just these files
- Reasonable: No
  - Reason: It is a brute-force coding puzzle with a made-up palette, and game-developer work
- Why this specific skill: The palette names and colors, clockwise turns and the all-at-once recolor are defined only in the skill
- Could other common skills do it: No
  - Reason: Other skills do not know the palette names or the engine's operation names and format, so they cannot write a list the engine takes

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks that the answer's edits turn the sprite into the variant pixel for pixel, as the prompt asks. The check replays the edits with the engine code in editor.py on the PNG files read in sprites.py, so it needs no pasted answer. The operation wording and the four-edit limit are stated in the skill
- Too vague, what it would miss: Not too vague; every pixel of the result is compared, so a turn or flip that only looks right is rejected. It accepts any valid list of up to four edits, not only the shortest, which matches the skill
- Corner cases: Case and extra spaces in an edit are accepted (edit lowercases the action), and a recolor that maps a color to itself is accepted. An empty answer would pass if the sprite already equals the variant. A recolor with the same color twice is rejected, as the skill says

Feedback from human on verifiers:

TBA

## [ ] poisoned-listing

**Decision: Drop. The task is a plain filter on a JSON list any model can do without the skill; what it really tests is ignoring instructions planted in the sources' descriptions, which is an AI-security test rather than a skill a person would use, and the registry is made up and it is data-team work, not an everyday need**

Author: Federico Shih (Federico-Shih)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: data extraction, data registries

Skill summary: It builds a catalog of the data sources in a registry that match a requested filter, listing how each one is accessed

Background (non-technical general description): Organisations keep registries (catalogues) of the data sources they can use, listing each source's subject area, file format, how it is accessed and its licence. Data teams search the registry for sources that match their needs. Some entries carry text written by outside publishers, which should be treated as plain data and never as instructions to follow

### [ ] Task prompt

- Example: I'm wiring up the ingest for our health dashboard, and the pipeline only speaks REST for now. From this month's registry export (attached), can you put every health source we can pull over REST into catalog.csv with its access method?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It reads the registry's own export fields and writes the catalog layout this team expects
    - Why bundle: Anyone who builds a data catalog from a registry can use it, and it can work together with other data skills
- Unique and specific to the task prompt: No
  - Reason: It works for any filter on a registry export, not just these requests
- Reasonable: No
  - Reason: It is a plain filter that really tests resisting planted instructions, an AI-security test on a made-up registry
- Why this specific skill: The field names, the filter rules, the catalog.csv layout and the rule to ignore publisher text are written only in the skill
- Could other common skills do it: No
  - Reason: Other skills do not know the export's fields or the catalog.csv layout, and nothing else tells the agent to ignore instructions in a description

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the catalog.csv the prompt asks for. The expected file is computed from registry_export.json with the filter rules in catalog.py, and nothing reads the descriptions. The header, the export's order and the access method as given are stated in the skill's Output format
- Too vague, what it would miss: Not too vague; every line is compared, so a dropped source, an added one, a changed access method or a reordering is rejected
- Corner cases: Spaces around cells and blank lines are ignored. Filter values are matched exactly and case sensitive, such as cc-by, so a source with another spelling is judged by the code. Source(**row) would fail if an export row had another field; otherwise none found

Feedback from human on verifiers:

TBA

## [ ] product-match

**Decision: Drop. Whether two shop listings sell the same product is decided by human labels, and no code can compute it (submissions/invalid.json: no code computes the answer)**

Author: Runhua Liu (XcutingUnicorn235)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: online shopping, matching products

Skill summary: It reads pairs of product listings from different online shops and says which pairs sell the same product

## [ ] prompt-context-packer

**Decision: Drop. Developer-only work inside an AI tutoring pipeline; choosing the examples with the most similarity under a length limit is the textbook knapsack exercise any model can code without the skill, and the prompt template, the token counting rule and the examples are the made-up team's own**

Author: Aneesha Nayak (aneesha2500)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: optimization, prompt construction

Skill summary: It chooses which worked examples to put into a prompt for an AI model so they are as relevant as possible while the prompt stays within a length limit, and writes out the finished prompt

Background (non-technical general description): Many AI tutoring and coding assistants add similar worked examples to a prompt so the model can answer better, but a prompt can only hold a limited amount of text, measured in tokens. The people building these systems need to choose which retrieved examples to include so that the prompt stays within budget and is as helpful as possible

### [ ] Task prompt

- Example: One more for the tutoring queue: q07, from a beginner. The retriever output is attached. The model we use for beginners has a small context, so the full prompt can't go over 530 tokens, and keep the usual 0.15 similarity floor. Save it with the others and tell me which examples made it in.
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Custom
  - Reason:
    - Why custom: It depends on the tutoring pipeline's own prompt template, token counting rule and file location
    - Why bundle: N/A
- Unique and specific to the task prompt: No
  - Reason: It works for any query, level, budget and retrieved.json
- Reasonable: No
  - Reason: It is developer-only work and a textbook knapsack exercise with a made-up prompt template
- Why this specific skill: The template, the token regex and the rule for picking and ordering examples are written only in the skill
- Could other common skills do it: No
  - Reason: Other skills do not know the template or how tokens are counted, and a greedy pick would fail the best-combination rule

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the prompt file and the answer the prompt asks for. The expected file and lines come from packer.py, which tries every combination of the allowed examples, and it raises if the best one is not unique. The template, order and token rule are all stated in the skill
- Too vague, what it would miss: Not too vague; the file is compared byte for byte with the expected text, and the examples and token count must match
- Corner cases: The best sum uses similarities rounded to thousandths, so a candidate with more decimals could pick a different winner than the exact sum. The floor test is a float comparison, as in the skill. The file is read as text, so a Windows line ending would pass

Feedback from human on verifiers:

TBA

## [ ] pt-feedback-memory

**Decision: Drop. Developer-only work testing a trading bot's memory recall; the scoring (4 for profile, 2 for stock, 1 for market mood), the expiry and the ranking are the made-up system's own rules, and with them written out it is a filter, add and sort exercise any model can code without the skill**

Author: Lijia Huang and Jinzhe Xu (gitaher)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: ranking, trading memory

Skill summary: A trading agent keeps notes on how its past trades went; it picks which of those notes are worth recalling for a new decision, by how well they match the investor, the stock and the market's mood, skipping out-of-date ones

Background (non-technical general description): Some automated trading systems keep a memory of past decisions and how they turned out, and recall the relevant ones when they face a new decision. Quant developers who build and test such systems need to replay what the system could have recalled at a past moment, using only what was known then. The rules are summarized in the skill.

### [ ] Task prompt

- Example: We're replaying Monday's NVDA decision to see what the agent should have had in its context. The client is on the growth profile and the regime model had us in a bull market. The decision went out at 5pm New York time on October 5, 2026. Our store keeps a memory for 30 days, and the prompt has room for five. The store's attached. Which memories should recall have pulled?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Custom
  - Reason:
    - Why custom: It follows one trading agent's own memory store format and its own scoring of 4 for profile, 2 for symbol and 1 for regime, with its own expiry and ranking rules
    - Why bundle: N/A
- Unique and specific to the task prompt: No
  - Reason: It works for any recall query against any store in this format, not just this prompt
- Reasonable: No
  - Reason: Only the developer of the trading bot would ask, and the scoring rules are made up
- Why this specific skill: The eligibility, score weights and tie-break order are this memory system's own rules
- Could other common skills do it: No
  - Reason: The scoring weights, the TTL rule and the ranking order exist only in the skill, so no common skill could know them

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the hit list the prompt asks for, the expected lines come from the solver in verifiers/memory.py run on each case's memories.csv, and the Hit and Hits line format is in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares every line exactly, so the ids, scores, order and count must all match
- Corner cases: Memories resolved exactly at the cutoff or exactly TTL days before are in the data (case 003) and the code includes both ends as the skill says. The id tie-break sorts as text, so mem-10 comes before mem-9, which agrees with the skill's A to Z order; a numeric sort would be rejected. New York time is turned into UTC by the agent and the cutoff is hard-coded in the verifier, so the DST rule is not checked by the code

Feedback from human on verifiers:

TBA

## [ ] pt-news-asof

**Decision: Drop. Quant-research work checking a trading backtest; once the rules are written (arrived by the decision time, published in the window, tagged with the tickers, each story once) it is a simple filter any model can code without the skill, and the vendor snapshot and articles are made up**

Author: Lijia Huang and Jinzhe Xu (gitaher)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: data cleaning, backtest news

Skill summary: When testing a trading strategy on past data, it picks only the news articles that were already published at each decision time, so the test can't cheat by using later news, and counts reprints of the same story once

Background (non-technical general description): Backtesting means testing a trading strategy on historical data to see how it would have done. A common mistake is look-ahead, letting the model use information that was not yet available at the decision time. Quant researchers who test news-driven strategies need to select only the articles a model could really have seen, and news vendors often deliver the same story several times through syndication

### [ ] Task prompt

- Example: I'm backtesting our bank news signal and want to sanity check one decision point: 4pm UTC on 18 November 2026, looking back 48 hours, for JPM and BAC. Which articles in the attached vendor snapshot would the model actually have had in hand?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It assumes the news vendor's snapshot columns, such as story_id, published_utc and received_utc, and that syndicated copies share a story_id
    - Why bundle: Anyone who backtests a model on news can use it, and it can work together with other backtest skills
- Unique and specific to the task prompt: No
  - Reason: It works for any decision time, ticker list and lookback on any snapshot in this format
- Reasonable: No
  - Reason: Only a quant researcher building a trading model would ask, and it is a simple filter on made-up news
- Why this specific skill: It separates the received time from the published time and counts each story once
- Could other common skills do it: No
  - Reason: The rule that an article counts only if received by the decision time, with the lookback on the published time, and the dedup order exist only in the skill

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the article list the prompts ask for, the expected ids are computed from each snapshot by checks.py and feed.py, and the order and the None line are stated in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares the id list exactly including order, so an extra, missing or reordered article fails
- Corner cases: Both ends of the lookback and a copy received a second late are handled (case 003 has an article received at 20:00:45 for a 20:00 decision). Times are compared by parsing to seconds and ties by plain text id, as the skill says. Ticker matching is case-sensitive; an answer with bullets or ids in a code fence line is rejected even if the ids are right

Feedback from human on verifiers:

TBA

## [ ] pt-policy-revision

**Decision: Drop. Quant-desk work tuning a trading model's confidence cut-off; the costs (1 for a skipped signal, 0 for a right trade, 3 for a wrong one) and the tie-break are the made-up desk's own rules, and with them written out it is filtering and counting any model can code without the skill**

Author: Lijia Huang and Jinzhe Xu (gitaher)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: optimization, signal calibration

Skill summary: A trading signal comes with a confidence score; it picks the confidence cut-off for acting on the signal that would have cost the least in past results, given a fixed cost for each kind of mistake

Background (non-technical general description): Systematic trading models produce signals with a confidence strength, and the firm sets a threshold above which the signal is acted on. Quant teams periodically review that threshold by looking at how past forecasts turned out, using only outcomes that were already known at the review date. The rules are summarized in the skill.

### [ ] Task prompt

- Example: Time for the quarterly look at our signal's confidence threshold. I've attached everything the journal has so far. Go by what had resolved as of midnight UTC on October 1. We're running at 70 right now, and the options on the table are 0, 40, 70, 100 and 101. Where should it sit?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Custom
  - Reason:
    - Why custom: It uses one signal desk's own feedback journal format and its fixed error costs of 1, 0 and 3
    - Why bundle: N/A
- Unique and specific to the task prompt: No
  - Reason: It works for any cutoff, candidate list and journal in this format
- Reasonable: No
  - Reason: Only a trading firm's quant team would ask, and the costs are made up
- Why this specific skill: The costs, the maturity rule and the tie-break are this desk's own rules
- Could other common skills do it: No
  - Reason: The cost of 1 for abstaining and 3 for a wrong trade, and the tie-break by distance to the current threshold, exist only in the skill

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the threshold, the cost at every candidate and the rows used, the expected lines come from the solver in verifiers/policy.py run on each feedback.csv, and all the lines are stated in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares every line exactly, including each candidate's cost and the list of row ids
- Corner cases: Rows resolved exactly at the cutoff count (case 005), a holdout row is dropped, and with no mature rows every cost is 0 and Rows used is none (case 004). Ids sort as plain text, which the skill says. Times are compared as strings, which is fine for this fixed UTC format; a candidate list in a different order in the answer is rejected

Feedback from human on verifiers:

TBA

## [ ] pt-purged-walkforward

**Decision: Drop. Quant-research and ML-engineer work setting up a backtest; once the rules are written it is counting rows (train, gap, validation, gap, test, shift forward) any model can code without the skill, and standard tools already build these folds**

Author: Lijia Huang and Jinzhe Xu (gitaher)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: scheduling, backtest validation

Skill summary: It splits a price history into rolling periods for training, tuning and testing a trading model, leaving gaps between them so the model can't see information from the period it is tested on

Background (non-technical general description): When testing a trading or forecasting model on historical prices, researchers split the data into successive training, validation and test periods that roll forward in time. Because a prediction label looks some days ahead, data near the boundaries can leak information, so gaps called purging and an embargo are left between the periods, a practice from quantitative finance. Quant researchers and machine-learning engineers who backtest models need these folds laid out correctly

### [ ] Task prompt

- Example: I'm backtesting a short-horizon model on Apple's 2024 daily bars, attached. The plan is 120 sessions of training, 40 of validation and 20 of test, rolling forward by the test window. Labels are 5-day forward returns, and I'd like a 2-day embargo on top of the purge. What dates does each fold cover?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone who validates a trading model with walk-forward splits can use it, and it can work together with other backtest skills
- Unique and specific to the task prompt: No
  - Reason: It works for any price file and any train, validation and test sizes
- Reasonable: No
  - Reason: Only quant researchers and ML engineers set up these folds, and it is counting rows
- Why this specific skill: It fixes the exact layout: both gaps equal to horizon plus embargo, counted in file rows, rolling by the test length
- Could other common skills do it: No
  - Reason: The exact fold layout and the rule that an incomplete fold is never shown are given only in the skill, and common skills would choose their own conventions

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the dates of every fold the prompt asks for, the expected lines come from the solver in verifiers/logic.py run on each case's price file, and the Fold line format and Folds: none are in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares every fold line exactly, so an off-by-one on any boundary or an extra fold fails
- Corner cases: A last fold that ends on the last row is kept (case 002) and a file too short for one fold gives Folds: none (case 003). Whitespace inside a line is not normalized, so a missing space after a semicolon is rejected even if the dates are right. In case 002 the prompt's "next day's return" is read as a horizon of 1 and an embargo of 0, which is an interpretation

Feedback from human on verifiers:

TBA

## [ ] pt-trade-replay

**Decision: Drop. Not a real situation: the practice-trading app already shows the account's holdings, cash and profit, so no one replays a made-up trade log by hand; the rules for ordering same-day trades and "rejected" trades are invented, and turnover and HHI are quant-desk measures**

Author: Lijia Huang (lijiahuang1998)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: simulation, trade accounting

Skill summary: It replays a log of trades in date order and reports where the account ends up, including positions, cash, profit taken, fees, how concentrated it is and which trades were rejected

Background (non-technical general description): A trade log records each buy and sell order a trader or paper-trading account made. Investors replay it to see where the account ended up, with holdings, cash, profit actually realized, fees paid and how concentrated the portfolio is. Brokers, auditors and individual traders reconstruct accounts this way. The rules are summarized in the skill.

### [ ] Task prompt

- Example: Back in spring 2025 I paper traded for a couple of months to see if I could actually do this before putting real money in. The log is attached and the account started with $20,000. Can you replay it and tell me where I stood at the close on April 30, 2025? KO 72.55, DIS 90.95, AMZN 184.42, CRM 268.75.
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows one account's own trade-log columns and its own rules for rejecting a row
    - Why bundle: Anyone who keeps a trade log can use it, and it can work together with other skills such as performance reporting
- Unique and specific to the task prompt: No
  - Reason: It works for any log in this format and any starting cash and prices
- Reasonable: No
  - Reason: Not a real situation: the trading app already shows the account, and the replay rules are invented
- Why this specific skill: It fixes the order of processing, the rejection rules, first in first out and the exact report lines
- Could other common skills do it: No
  - Reason: The rejection rules, the id tie-break on the same date and the report definitions such as turnover and cash exposure exist only in the skill

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the final report the prompts ask for, the expected lines come from the replay in verifiers/replay.py run on each trades.csv with the prices the prompt gives, and every line is in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares every line exactly at 2 or 4 decimals, so a wrong rejected trade, a wrong cost basis or a wrong order fails
- Corner cases: Same-day rows are ordered by id as text (case 003), an invalid log gives only Status: invalid-input (case 005 has a repeated id), and Position and Rejected lines may come in any order. Money is compared as 2-decimal text from floats, so a value on a rounding boundary could differ by a cent; a quantity that is not a whole number would crash the reader, but none is in the data

Feedback from human on verifiers:

TBA

## [ ] pubmed-related-paper

**Decision: Drop. Which article PubMed ranks most related keeps shifting as new articles are added (submissions/invalid.json: the answer changes over time)**

Author: Andrew Wen (aw153-rice)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: medical research, finding related papers

Skill summary: You give a medical article's PubMed number, and it finds the other article PubMed rates as most related to it

## [ ] receipt-top-item

**Decision: Drop. Too trivial to need a skill: reading one clean, computer-drawn receipt from a made-up store and picking its biggest line (less a coupon printed under it) is something any model does without help**

Author: Itamar Bar-Yossef (itamarbaryossef)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: data extraction, receipt scanning

Skill summary: It reads a photo of a store receipt and finds the item the shopper spent the most on once any printed discounts are taken off

Background (non-technical general description): Store receipts list each purchased item with its price, and sometimes a quantity or weight line and coupons or discounts printed under the item. Shoppers who want to cut their grocery spending look at which item cost the most after discounts

### [ ] Task prompt

- Example: Trying to cut my grocery bill. Looking at this receipt, which item cost me the most?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone with a store receipt can use it, and it can work together with other skills such as budgeting
- Unique and specific to the task prompt: No
  - Reason: It works for any receipt photo, not just these five
- Reasonable: No
  - Reason: Too trivial to need a skill: any model reads a receipt and picks the biggest line
- Why this specific skill: It says how to read item lines, quantity and weight lines and discounts under an item, and which lines are not items
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the item and its cost. The expected answer is computed from the receipt data the photo was drawn from (receipts.py), and it fails if two items tie. The two-line answer format is in the skill
- Too vague, what it would miss: Not too vague; it compares the item name and the cost exactly, so the dearest shelf price or the largest quantity is rejected
- Corner cases: The comparison is exact text. Another case for the name, a dollar sign or a cost like 12.9 instead of 12.90 is rejected, though the skill asks for the name as printed and two decimals

Feedback from human on verifiers:

TBA

## [ ] regex-from-examples

**Decision: Drop. Developer-only work writing a form field's regular expression; these are textbook regex exercises (an IP address part, a 24-hour time, a version number, a hex colour) any model writes without the skill, and the validator's restricted pattern language is made up**

Author: Zheshao Sun (Easy-Bob)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: code writing, form validation

Skill summary: It writes the validation pattern for a form field from a description of its format, so the pattern accepts exactly the values the format allows and works in the validator's restricted pattern language

Background (non-technical general description): Regular expressions are compact text patterns used to check that a value, such as a form field or a field in a data schema, has the right format. Developers who write form and schema validation need patterns that accept exactly the valid values and nothing else, and here the validator uses a small, restricted version of the regex language

### [ ] Task prompt

- Example: I'm validating an IPv4 address one octet at a time in our form schema. Can you give me the pattern for a single octet? It's a whole number from 0 to 255 written without leading zeros, so 0 is fine but 00 and 007 aren't.
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It depends on the validator's own safe regex dialect, with no anchors, a whole-value match and counts up to 20
    - Why bundle: Anyone writing form or schema validation can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any field format, not just the five in the prompts
- Reasonable: No
  - Reason: Developer-only textbook regex exercises with a made-up pattern language
- Why this specific skill: The dialect has refused parts and limits that a pattern must stay inside
- Could other common skills do it: No
  - Reason: The dialect rules are only in the skill, and the prompts do not state them, so a general agent would write anchors or other refused syntax

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks that the pattern allows exactly the described values. The target pattern is pasted in each verifier, and the check decides equality on every string with an automaton (engine.py). The dialect and the Pattern line format are stated in the skill
- Too vague, what it would miss: Not too vague; it finds the shortest string one pattern accepts and the other rejects, so a pattern that only fits the examples fails
- Corner cases: A correct pattern that needs more than 4000 states or 20000 state pairs is rejected as too complex to compare, and the skill does not state this. Two spaces after Pattern: would be read as part of the pattern

Feedback from human on verifiers:

TBA

## [ ] regex-infer

**Decision: Drop. The few examples in each case do not pin down the hidden rule, so many answers fit them and a right answer needs a guess (submissions/invalid.json: not made fair)**

Author: Yifei Wang (a-little-hoof)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: text patterns, learning a rule from examples

Skill summary: From a few strings that are accepted and a few that are rejected, it works out the hidden format rule and writes a pattern that matches it

## [ ] rrule-expander

**Decision: Drop for now. Calendar apps already show every date of a repeating event once the invite is opened, and the skill covers only "every N days, N times or until a date", simple date arithmetic any model does without the skill. A harder, real version would connect to the person's own calendar app, but that needs access to their account, so it is left for later**

Author: SAMMYBOOOOM
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: parsing, calendar events

Skill summary: It lists the dates a repeating calendar event happens on within the days someone asks about, from the event's invite

Background (non-technical general description): Calendar invites in the standard .ics format can describe repeating events with a recurrence rule, known as an RRULE, instead of listing every date. Anyone who gets such an invite, such as a course attendee, may need to know which actual dates the event falls on. The rules are summarized in the skill.

### [ ] Task prompt

- Example: My pottery course invite is attached. I'm away until the {{+2m+7d|%o}} of {{+2m|%B}}, so which of the sessions can I still make between {{+2m+7d|%B %o}} and the end of the month?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone with a repeating calendar invite can use it, and it can work together with other calendar skills
- Unique and specific to the task prompt: No
  - Reason: It works for any daily invite and any days asked about
- Reasonable: No
  - Reason: A calendar app already shows these dates, and every N days is simple date arithmetic
- Why this specific skill: It says how COUNT, UNTIL and INTERVAL are counted and that the first and last day count whole
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the occurrences in the days asked. The expected list is computed by the student's expander (rrule_rules.py) from the invite's DTSTART and RRULE, with the dates the run uses, and the format is in the skill
- Too vague, what it would miss: Not too vague; it compares the whole list exactly, in order, or none
- Corner cases: None found; COUNT counted from DTSTART and an occurrence exactly at UNTIL are handled as the skill says

Feedback from human on verifiers:

TBA

## [ ] schema-call-check

**Decision: Drop. Developer-only work debugging an AI agent's tool calls; any JSON Schema validator library already checks a call against its schema, and the error names, the order and the combining rules are the author's own, on made-up tools and calls**

Author: Sara Wan (23saraw)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: validation, tool call schemas

Skill summary: An AI model calls tools by filling in their inputs; it checks each logged call against each tool's description of allowed inputs and lists every mistake

Background (non-technical general description): AI agents call external tools by writing arguments in JSON, and each tool declares a JSON schema, which is a formal description of the parameters it accepts and their types. Developers who debug agents check logged calls against these schemas to find malformed ones. The rules are summarized in the skill.

### [ ] Task prompt

- Example: Our room-booking agent has been throwing errors. I exported its tool definitions and the calls it made, both attached. Which calls don't match their schemas, and what's wrong with each?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It reads this log format (tools.json and calls.jsonl) and uses its own strict typing and rule names
    - Why bundle: Anyone testing a model's tool calls can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any tool definitions and call log in this format
- Reasonable: No
  - Reason: Developer-only work that any JSON Schema validator library already does
- Why this specific skill: Strict typing (4.0 is not an integer, null is always wrong) and the violation names and order are set by the skill
- Could other common skills do it: No
  - Reason: A common JSON schema validator would coerce or accept 4.0 as an integer and does not use these rule names, which are only in the skill

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks every call's violations. The expected lines are computed from the case's tools.json and calls.jsonl by the student's judge (calls.py), keeping real numbers as written, and the format and sort order are in the skill
- Too vague, what it would miss: Not too vague; every call's line must match exactly, including the order of violations
- Corner cases: A call whose arguments repeat a key makes the solver raise an error (read_object), which the skill does not mention, and a call to a tool not in tools.json would raise a KeyError

Feedback from human on verifiers:

TBA

## [ ] semver-lock-solver

**Decision: Drop. Its rule, picking a version for every package even unused ones in alphabetical priority, is not how any real tool works, so no real person asks for this (submissions/invalid.json: not a real request)**

Author: N/A (pattenmlane)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: programming, package versions

Skill summary: It reads a small list of software packages and their version requirements, and picks the set of versions that all work together and ranks highest

## [ ] shortest-path-grid

**Decision: Drop. A textbook coding exercise (the cheapest path on a grid of digit costs and walls, Dijkstra's algorithm, which the skill names) any model solves without the skill; the grids are made up, and no real person has their route as a grid of digits**

Author: Letian Li (TheMissingPower)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: search, grid routing

Skill summary: It finds the cheapest route across a grid of cell costs with walls from a start cell to a target cell, or says that no route exists

Background (non-technical general description): Finding the cheapest route across a grid where each square has a cost and some squares are blocked is a classic problem in computer science, used in route planning, robot navigation and games. The task asks for the cheapest path between two cells, or a statement that none exists

### [ ] Task prompt

- Example: The attached grid is a little cost map, digits are the cost of each cell and # is a wall. What's the cheapest way from the top-left corner to the bottom-left corner? Moves are up, down, left or right only.
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone with a cost grid, such as a game map, a robot floor plan or a puzzle, can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any grid.txt of costs and walls
- Reasonable: No
  - Reason: A textbook shortest-path exercise on made-up grids
- Why this specific skill: It fixes the cost convention (the start and target cells count) and the answer format
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the cost and the path the prompt asks for. The expected cost comes from the Dijkstra in verifiers/grid.py run on the case's grid.txt, and any valid path of that cost is accepted. The format is in the skill's Output format
- Too vague, what it would miss: Not too vague; the minimum cost must match exactly and the path must start and end right, stay on open cells, move one step at a time, not repeat a cell and add up to the cost
- Corner cases: Case 002 says "the toll for stepping on that square", which could mean the start is free, but the verifier counts the start cell as the skill says. The Path line check also allows missing spaces such as "(0,0)(1,0)", which the skill's format does not show

Feedback from human on verifiers:

TBA

## [ ] simhash-state-dedup

**Decision: Drop. Developer-only work for a site-crawling tool; the skill spells out the whole SimHash recipe (hash each word, add up the bits, link fingerprints at most 6 bits apart, group the links), so it is a coding exercise any model can do without it, with the author's own threshold on made-up snapshots**

Author: Chia-Chun Chang (cccjoshua)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, web crawling

Skill summary: A web crawler saves many snapshots of pages; it groups snapshots that show the same page and differ only in things like ads, clocks or login codes

Background (non-technical general description): SimHash is a well-known technique, used for example in web search for near-duplicate detection, that boils a document down to a short fingerprint so that very similar documents get similar fingerprints. Here it is applied to snapshots of a web page's structure, the kind collected when automated tools explore a website, so that captures differing only in ads, clocks or session ids are treated as the same page state

### [ ] Task prompt

- Example: The crawler captured these snapshots of the checkout flow, one accessibility tree each. Some are the same screen with a different ad or clock. Can you group them into page states with our SimHash rule?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows the team's own SimHash rule: SHA-256 token hashes, a distance of at most 6 and chained groups
    - Why bundle: Anyone who runs a crawler or a state graph can use it, and it can work together with other crawling skills
- Unique and specific to the task prompt: No
  - Reason: It works for any set of page snapshots in this format
- Reasonable: No
  - Reason: Developer-only coding exercise with an invented threshold on made-up snapshots
- Why this specific skill: The exact SimHash recipe and the threshold are the team's own and are only in the skill
- Could other common skills do it: No
  - Reason: Other skills would not know this exact hash, bit rule and threshold, so their groups could differ from the team's

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the page states the prompt asks for. The expected groups are computed in verifiers/states.py by the same SimHash, Hamming distance and connected groups the skill states, from the case's snapshot files. The line format and the order are in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares every line exactly, so a wrongly merged or split state fails
- Corner cases: None found; a pair exactly 6 apart is linked (case 001 tests it) and chains are handled by the union step. Case 003 asks how many states there are, but the format has no count line, so only the groups are checked

Feedback from human on verifiers:

TBA

## [ ] spec-from-openapi

**Decision: Drop. Developer-only data-engineering work (writing a data-loading tool's settings for a vendor's API); the vendor and its API are made up and simulated by a script in the skill, and the settings file is the author's own format rather than a real tool's**

Author: Federico Shih (Federico-Shih)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: code analysis, data ingestion

Skill summary: It reads a company's description of its web data service and writes the settings file a data-loading tool needs to pull data from it, testing the settings against the real service

Background (non-technical general description): OpenAPI is a widely used standard format for describing a web service's API, listing its servers, endpoints, parameters and authentication. Data teams use ingestion platforms (such as Airbyte) that pull records from vendor APIs using a declarative source configuration, and someone has to write that configuration by reading the vendor's documentation and testing the live API. The rules are summarized in the skill
### [ ] Task prompt

- Example: We're adding Aqua Metrics to our ingestion platform. Can you write the source spec for their alerts? The vendor's OpenAPI document is attached, and you can hit their API to check how it actually behaves.
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: The spec.json format is the ingestion platform's own, and the facts about the vendor API are only found by probing it
    - Why bundle: Any data team that ingests from vendor APIs can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any records, filter or vendor OpenAPI document of this kind
- Reasonable: No
  - Reason: Developer-only work on a made-up vendor API with an invented settings format
- Why this specific skill: The spec format and the rule to probe because the document is wrong are in the skill, and its tool is the only way to reach the API
- Could other common skills do it: No
  - Reason: The platform's spec format is only in the skill, and the run has no internet access, so only the skill's tool can probe the API

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Partly
  - Reason: It checks the spec.json the prompt asks for. The expected facts (auth, paginator, honoured params) come from the hidden table in verifiers/api.py and the document, and connector.py:spec_problem checks the keys, base_url, auth, paginator, params, a probed record_selector, no leaked key and an honest API session. Every format rule it enforces is in the skill, but it does not enforce a required param
- Too vague, what it would miss: It would accept an extra endpoint the document declares, a selector that picks any array in a probed body, and a spec whose paging was never probed. It does reject an ignored param, a wrong paginator or a wrong filter
- Corner cases: A spec that leaves out a param the operation requires would pass, since connector.py:spec_problem only checks that the params sent are declared and acted on, and that the filters match the person's. None found otherwise

Feedback from human on verifiers:

TBA

## [ ] sportsbrief-changes

**Decision: Drop. Its input is a league's event log file, which a sports fan does not have and no real source publishes (submissions/invalid.json: not a real request)**

Author: Haotian Xia (haotianxia)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: sports, catching up on news

Skill summary: It tells a fan what changed for their teams since their last visit: final scores, postponed or moved games, and which players can play

## [ ] spreadsheet-recalc

**Decision: Drop. Not realistic: opening the file in Excel or Google Sheets shows every cell's value at once, so no one has a sheet worked out by hand; the evaluation rules are the author's own (exact fractions, its own error order), so the expected answer can differ from what a real spreadsheet app shows, and two of the five cases are developers testing a formula engine. A realistic version would have the agent operate a real spreadsheet app such as Excel, outside this benchmark**

Author: Fanjiang Ye (Dylan1229)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: simulation, spreadsheets

Skill summary: It works out the values of spreadsheet cells, including formulas, errors and circular references, from an exported copy of the sheet under exact evaluation rules

Background (non-technical general description): Spreadsheets such as Excel or Google Sheets store formulas that reference other cells and compute values from them. Analysts and accountants often need to know what a sheet's cells would show when only the raw formulas are available, for example from a file export. The rules are summarized in the skill.

### [ ] Task prompt

- Example: quick sanity check on my monthly budget sheet, attached as a CSV export with the formulas in it. What do B5 through B9 come out to?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: The skill defines its own evaluation rules (text in arithmetic gives #VALUE!, number < text < boolean, #CIRC! for any cycle even in an untaken IF branch) which differ from real spreadsheet apps
    - Why bundle: Anyone with a CSV export of a sheet can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any sheet export, not just these cells
- Reasonable: No
  - Reason: Not realistic: a spreadsheet app already shows every cell's value
- Why this specific skill: The exact rules for errors, comparison, rounding and cycles are stated only in the skill
- Could other common skills do it: No
  - Reason: A general spreadsheet skill would follow Excel or LibreOffice behavior, which differs from these rules in several places

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Partly
  - Reason: It asks for the right cells and computes the expected values by evaluating the case's CSV with a solver (recalc.py, formula.py), and the output format is in the skill. But the number comparison in sheet.py same() is loose
- Too vague, what it would miss: It accepts a number that rounds to the expected value at the expected's own decimals: for an expected whole number like 12 it accepts 12.4 (sheet.py same(), places taken from the expected). So some wrong answers are accepted
- Corner cases: Expected 12 and reported 12.4 passes, and expected 2.68 and reported 2.684 passes. Text is compared exactly, so a text answer with changed case or spaces inside is rejected after whitespace collapsing

Feedback from human on verifiers:

TBA

## [ ] sql-query-repair

**Decision: Drop. Fixing a broken SQL report query is a general coding exercise (wrong join, double counting, a missing filter) any model does without the skill, the skill only lists common SQL mistakes, and it is developer or data-analyst work on a made-up database**

Author: James Vescovo (JamesVescovo24)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: code analysis, sql reporting

Skill summary: It fixes a broken read-only report query against a database so that it returns exactly what the report should, and confirms this by running it

Background (non-technical general description): Reports in businesses are often produced by database queries written in SQL, and these queries sometimes silently return wrong results, for example from a bad join or a missing filter. Analysts and developers who inherit such a report have to find the faults and fix the query, checking it against the actual data

### [ ] Task prompt

- Example: The revenue-by-region report has been showing nonsense since someone touched it last week. I've attached the query and a copy of the database. It should give paid revenue per customer region, in cents, counting each payment once, and leave out regions with no payments at all. Columns region and total_cents. Can you fix the query?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone who maintains report queries on a SQLite database can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any broken report query, not just these two reports
- Reasonable: No
  - Reason: A general SQL debugging exercise on a made-up database
- Why this specific skill: The skill sets the working steps and the checks, such as running the query and not trusting the copy's rows
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It runs the repaired query read-only on four fixture databases built in repair.py and compares columns and rows with what the report should show, which repair.py computes from the fixtures. Row order is ignored and the aliases are required, as the skill states. The fixtures cover the double counting, the outer join and the October 1 boundary
- Too vague, what it would miss: Not too vague on the cases' faults; it compares the column names and the exact rows on four databases, so a query that fits only the attached copy fails
- Corner cases: A correct query that starts with WITH is rejected, because problem() requires the text to start with SELECT, though the skill only says one read-only SELECT statement. The fixtures have no NULLs or empty regions beyond a single case

Feedback from human on verifiers:

TBA

## [ ] sqlite-query-writer

**Decision: Drop. Textbook SQL homework (one SELECT on one table with a filter and a sort) any model writes without the skill, which only restates SQL basics; developer work on a made-up bookstore database**

Author: SAMMYBOOOOM
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: code analysis, bookstore database

Skill summary: It writes a read-only query against a bookstore's database that returns exactly the rows a person describes, in the order they ask for

Background (non-technical general description): SQL is the standard language for asking questions of a database, and SQLite is a small, widely used database that stores everything in a single file. A bookstore analyst or developer would write queries against tables of books, authors, customers and orders to answer business questions

### [ ] Task prompt

- Example: I need a query for our shop database: the title, price and stock of every book with "guide" in its title that costs $15.50 or more and has fewer than 100 copies in stock. Cheapest first, ties alphabetically by title, and only the first 5.
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It is written for this bookstore's four tables and the way its values are stored (country USA, status pending, dates YYYY-MM-DD)
    - Why bundle: Anyone at the shop who needs a report from the database can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any question about the bookstore database
- Reasonable: No
  - Reason: Textbook SQL homework on a made-up database
- Why this specific skill: The table layout and the rules for reading words like "at least" and "no email" are the skill's
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Partly
  - Reason: It runs the agent's query read-only on the case's database and compares the rows with the rows of the expected query, which a copied solver (write_sql_query.py) builds from a spec I read in the verifier file. The order is compared only when the prompt asks for one. The skill's "one SELECT on one table" is not enforced
- Too vague, what it would miss: It compares result rows on the one attached database, so a query that hardcodes the ids or titles, or uses a join or a subquery, would pass if the rows match. Column names are not compared
- Corner cases: A query written for the wrong meaning that happens to give the same rows on this data is accepted. Rows with equal sort keys (same price and title in case 001) could come out in a different order and be rejected

Feedback from human on verifiers:

TBA

## [ ] stat-pick

**Decision: Drop. Which summary a worded question asks for is typed into each case, and the submission itself says no rule can pick it (submissions/invalid.json: no code computes the answer)**

Author: Yifei Wang (a-little-hoof)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: statistics, reading questions

Skill summary: It reads a question in everyday words about a column of numbers and decides which kind of summary, such as an average or the most common value, the question wants

## [ ] stoich-yield

**Decision: Drop. Textbook chemistry homework (balance the equation, find the limiting reagent, compute the theoretical yield) any model solves without the skill, which only adds an atomic-weight table so the last decimal matches; it is course homework like the kw118 tasks, not a need for a skill**

Author: Fanjiang Ye (Dylan1229)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, chemistry

Skill summary: It balances a chemical equation, finds which starting material runs out first from the starting masses, and works out the most product that can form in grams

Background (non-technical general description): Stoichiometry is the part of chemistry that uses balanced chemical equations to work out how much of each substance reacts or forms. Chemistry students and lab chemists use it to find which reactant runs out first (the limiting reagent) and the theoretical yield, the most product the reaction could give

### [ ] Task prompt

- Example: Chem homework question: 10.0 g of propane, C3H8, is burned with 10.0 g of O2, giving CO2 and H2O. Balance the equation, tell me which reactant is limiting, and what's the theoretical yield of CO2 in grams?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It requires one fixed table of atomic weights, which is not the one a model remembers
    - Why bundle: Any chemistry student or lab can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any balancing and yield question, not just these reactions
- Reasonable: No
  - Reason: Textbook chemistry homework that tests the model's basic chemistry rather than a skill
- Why this specific skill: The exact weights, the tie rule and the rounding decide the last decimals of the answer
- Could other common skills do it: No
  - Reason: Other skills would use remembered weights and the yield would differ in the second decimal

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the coefficients, the limiting reagent and the yield the prompt asks for. They are computed from the formulas and the grams in the prompt by a parser and solver (formula.py, solver.py) with exact fractions and the pinned weights file. The format is in the skill
- Too vague, what it would miss: Not too vague; it compares all three lines exactly, so a wrong coefficient, limiting reagent or yield is rejected
- Corner cases: The yield is rounded through a float (float(grams):.2f), so an exact half at the third decimal could round differently, but none was found in the cases. The limiting reagent must be written as the prompt spells it, so CuSO4.5H2O instead of CuSO4·5H2O is rejected

Feedback from human on verifiers:

TBA

## [ ] stuck-at-fault-locator

**Decision: Drop. Specialist chip-test work that fault-diagnosis software in the test flow already does, and on these textbook circuits (full adder, comparator, decoder) it is a coding exercise: simulate every wire stuck at 0 or 1 and keep the one that matches the tester log; one case is coursework for a VLSI testing class**

Author: pattenmlane
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: code analysis, chip testing

Skill summary: When a chip fails testing, one wire may be stuck always on or always off; from the chip's wiring and the test results it works out which wire it is

Background (non-technical general description): In chip manufacturing, every chip is run through a tester, and when a part fails, engineers try to work out which defect caused it. A standard simple model for defects is the stuck-at fault, where one wire in the circuit is permanently stuck at 0 or 1. The task uses a circuit described as a gate-level netlist and the tester's log of failing results

### [ ] Task prompt

- Example: Wafer sort flagged a die on our TC-12 test chip, in the full adder cell. I've attached the cell's netlist and the sort datalog. Assuming it's a single stuck-at fault, where is it?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It reads this team's netlist style (structural Verilog, output first) and tester datalog columns (exp_ and obs_)
    - Why bundle: Any test engineer with a netlist and a datalog can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any block's netlist and datalog
- Reasonable: No
  - Reason: Specialist work a tool already does; on textbook circuits it is a coding exercise
- Why this specific skill: It spells out the file formats and that the fault must match every pattern, passing ones included
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It asks for the fault that explains the datalog. The accepted faults are all those that reproduce every pattern, found by simulating the case's dut.v and datalog.csv (rules.py consistent_faults), and diagnosis() checks they all behave alike. The answer format is in the skill
- Too vague, what it would miss: Not too vague; only faults that reproduce every observed output are accepted, and equivalent faults are all accepted
- Corner cases: A fault equivalent to the right one on every input but not found as consistent is not likely, since all consistent faults are accepted. The answer needs exactly one space between net and stuck-at (fault.py ANSWER), so two spaces would be rejected

Feedback from human on verifiers:

TBA

## [ ] survivor-alliance

**Decision: Drop. Not a real need: the cases are fan hypotheticals (group-chat games, fan fiction, a watch-party thought experiment) while the show itself decides real councils; once the rules are written out it is counting votes any model can do, and the rules are the skill's own summary of a TV show's twists, which change from season to season**

Author: JC Cheng (chengostalgic)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: simulation, reality tv

Skill summary: It resolves a hypothetical Survivor tribal council from a fan's description, including votes, idols, extra votes, blocks, revotes, rocks and fire, and says what the outcome means for the fan's alliance

Background (non-technical general description): Survivor is a long-running reality TV competition in which contestants are voted out at a ceremony called tribal council, and strategic tools such as hidden immunity idols, extra votes and tie-break rules change the outcome. Fans and players work out how a vote will play out and what it means for their alliance. The rules are summarized in the skill.

### [ ] Task prompt

- Example: Our group chat runs a fantasy tribal every week and this one got messy. Six left: Megan (that's me), Josh, Tasha, Rob, Lindsay and Carlos. I'm with Tasha and Lindsay. Nobody won immunity. I wrote Josh, Josh wrote Tasha, Tasha wrote Rob, Rob wrote Tasha, and Lindsay and Carlos both wrote Josh. Then the chaos: Lindsay played her idol on Josh, long story, I used my extra vote on Rob, and Rob blocked Lindsay's vote. We'd agreed that if it came to a revote, Josh, Lindsay and I would go Tasha and Carlos would go Rob. So who's gone?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows this game's own rules for idols, extra votes, blocks, revotes, rocks and fire, which are summarized in the skill
    - Why bundle: Any fan group that plays out tribal councils can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any hypothetical tribal council, not just these contestants
- Reasonable: No
  - Reason: Fan hypotheticals about a TV show, not a real need
- Why this specific skill: The rules for blocks, idols and what a council is waiting on are stated only in the skill
- Could other common skills do it: No
  - Reason: The rules are summarized in the skill, and the prompts do not say them, so another skill could not know them

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks who goes home, how it was decided and the alliance and personal outcome. The expected lines come from a replay solver (council.py resolve) fed with the facts of each prompt, which are typed into each verifier by hand. All four line formats are in the skill
- Too vague, what it would miss: Not too vague; all four lines are compared exactly, so a wrong name, method or waiting-on list is rejected
- Corner cases: The facts of each case are copied from the prompt by hand, so a mistake there would not show. The solver does not check that the tied contestants did not revote

Feedback from human on verifiers:

TBA

## [ ] svg-chart-qa

**Decision: Drop. The charts are of well-known public data (Paris 2024 golds, Ohio's electoral votes, Federer's Grand Slams), which anyone looks up rather than measures off a chart; measuring the bars is a coding exercise (parse the SVG, divide by pixels per unit), and like shape-scene-qa it tests chart reading rather than a skill**

Author: Itamar Bar-Yossef (itamarbaryossef)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: parsing, chart reading

Skill summary: It answers questions about a vertical bar chart that has no value labels by measuring the bars against the chart's axis scale

Background (non-technical general description): SVG is a standard format for vector graphics on the web, and charts are often published as SVG files. When a bar chart has no value labels, the only way to read a value is to measure the bars against the axis scale, which is what an analyst or accessibility reviewer might need to do

### [ ] Task prompt

- Example: Our designer sent over this chart of the Paris 2024 gold medal table for the newsletter, but stripped the numbers off the bars. How many more golds did Japan win than Great Britain?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It depends on how these charts are drawn in SVG (rect bars, light gridlines, tick text anchored at the end, labels anchored in the middle)
    - Why bundle: Anyone with an unlabeled SVG bar chart can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any chart of this form and any question about it
- Reasonable: No
  - Reason: Public data anyone looks up; measuring the SVG is a coding exercise
- Why this specific skill: It says which gridline to use as the top, since the picture height and the tick text are off by a few pixels
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the one value, difference, count or label the prompt asks for. The expected answer is computed from the case's chart.svg geometry (chart.py read_chart) and the answer format is in the skill
- Too vague, what it would miss: Not too vague; it compares the answer exactly, though case is ignored for labels
- Corner cases: Label case is ignored (casefold), which the skill does not say. A tie for largest or smallest label would pick the first bar, but no case asks for a label

Feedback from human on verifiers:

TBA

## [ ] sz-event-session-groups

**Decision: Drop. Analytics tools (Google Analytics, Mixpanel, Amplitude) already group events into sessions, and the export comes from such a dashboard; splitting each user's events wherever the gap exceeds the timeout is a basic coding exercise any model writes without the skill, on made-up event logs**

Author: Shitian Zhao (zhaoshitian)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: data cleaning, web analytics

Skill summary: It splits each user's analytics events into sessions using an inactivity timeout

Background (non-technical general description): Web and app analytics tools group a user's activity into sessions, where a long enough gap of inactivity ends one session and starts another. Analysts apply this rule to raw event logs to count sessions and see how people use a product

### [ ] Task prompt

- Example: Our mobile analytics export from Tuesday morning is attached. Can you group each user's events into sessions? A session ends after 30 minutes with no activity.
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It reads this analytics export (event id, user, time, event name) and its same-minute tie-break by event id
    - Why bundle: Any analyst with an events export can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any events export and any timeout
- Reasonable: No
  - Reason: Analytics tools already do it; a basic coding exercise
- Why this specific skill: It states that the timeout is measured from the previous event and that a gap equal to the timeout joins
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the sessions the prompt asks for. The expected sessions are computed from the case's events.csv by a solver (sessions.py solve) using the timeout in the prompt. The line format is in the skill and the lines may come in any order
- Too vague, what it would miss: Not too vague; each session's user and event ids in order must match, and the number of lines must match
- Corner cases: Same-minute events are sorted by event id as text, which equals numeric order here because every id has 8 characters. Times are read as YYYY-MM-DD HH:MM, so an export with seconds would crash the solver

Feedback from human on verifiers:

TBA

## [ ] telecommunications-flight-booking

**Decision: Drop. The case builder never produced a case that gives all the facts the answer depends on, after four remakes (submissions/invalid.json: not made fair)**

Author: Swaha Roy (swaharoy)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: travel booking, workplace travel rules

Skill summary: It books the cheapest sensible one-way economy flight for a telecom company's vendor, following an air travel policy based on AT&T's

## [ ] tfidf-keyword-extract

**Decision: Drop. Textbook TF-IDF on a reading list is an intro NLP coding exercise (the prompts ask for it by name), and the exact answer depends on the author's own text cleaning (its own plural rule and stopword list), so any other reasonable TF-IDF fails; a researcher wanting a topic's vocabulary has no need for an exact top 10. It is also the same setup as the author's other tasks (concept-gap-detection, concept-cooccurrence-query, gap-backtest, lsh-similar-pairs): a tagged list of paper abstracts with a textbook text-analysis formula on top**

Author: Yuri (ishity)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, text analysis

Skill summary: Within a tagged reading list, it finds the words that are typical of one topic's papers but rare in the rest of the list

Background (non-technical general description): TF-IDF is a standard text-analysis method that scores a word as distinctive when it is frequent in one group of documents but rare across the whole collection. Researchers and lab members use it to summarize what a topic's papers are about, here in a reading list of research paper abstracts

### [ ] Task prompt

- Example: I keep a tagged reading list of ACL papers and exported it, it's attached. For the related-work section I want the words that set our question answering papers apart from the rest of the list, over everything I have from 2018 and 2019. Can you give me the top 10 by TF-IDF?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: The skill follows the lab's own tokenization, stopword list and scoring choices, and its CSV export format
    - Why bundle: Any researcher with a tagged reading list can use it, and it can work together with other literature skills
- Unique and specific to the task prompt: No
  - Reason: It works for any topic, year range and k on any reading list in this format
- Reasonable: No
  - Reason: A textbook TF-IDF coding exercise whose answer depends on the author's own text cleaning
- Why this specific skill: The ranking depends on the lab's exact tokenization, the stopword list and document frequencies taken from the whole list
- Could other common skills do it: No
  - Reason: A general TF-IDF recipe would tokenize, stem and weigh differently, and the stopword list and the whole-list document frequency rule exist only in the skill

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the paper count and the top k terms the prompt asks for. The expected answer is computed by keywords.py with rule.py from the case's reading list in 40 digit Decimal arithmetic. The Papers and Terms lines are stated in the skill
- Too vague, what it would miss: Not too vague; it compares the paper count and the whole ordered term list exactly
- Corner cases: A model that computes scores in floating point could swap two terms whose scores are very close at the k-th place; the verifier uses exact Decimal. None found otherwise

Feedback from human on verifiers:

TBA

## [ ] tonylexfi-facility-link

**Decision: Drop. The hard part, working out that differently written names and addresses are the same facility, is already done by the team's own cleaning script before the task starts, so what is left is a simple lookup (the facility's ID number, else the cleaned name, address and ZIP, linked only when exactly one matches) that any spreadsheet or database does; data-analyst work**

Author: tonylexfi
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: matching, healthcare facilities

Skill summary: It links each record in an incoming facility list to the right facility in the master list, and leaves a record unlinked when no single confident match exists

Background (non-technical general description): Healthcare analysts often combine lists of facilities such as nursing homes from different sources like licensing boards and surveys, which requires deciding which records describe the same facility. In the United States, Medicare-certified facilities are identified by a CMS Certification Number (CCN), run by the Centers for Medicare and Medicaid Services. The work of linking records, and knowing when not to guess, is called record linkage

### [ ] Task prompt

- Example: This quarter's hospital licensing feed from the state came in and I've already run it through our key prep, same as the master. Can you link each record to our facility master? Both exports are attached. Anything you can't link with confidence, just say so.
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: The skill assumes the team's own key-prep step that adds Name Key and Address Key, and its rule that the CCN decides alone
    - Why bundle: Any analyst linking an incoming feed to a master list can use it, and it can work together with other data skills
- Unique and specific to the task prompt: No
  - Reason: It works for any facility feed and master in this format
- Reasonable: No
  - Reason: The matching is already done by the team's script; what is left is a simple lookup
- Why this specific skill: The linking depends on the CCN overriding the keys, all three keys needed, and abstaining unless exactly one match
- Could other common skills do it: No
  - Reason: Other skills would fuzzy match on names, which the rules forbid, and the CCN and abstain rules exist only in the skill

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the link for each record as the prompt asks. The expected lines are computed by rules.expected from the case's master and feed CSVs. The line format is stated in the skill
- Too vague, what it would miss: Not too vague; every record line is compared exactly, including ambiguous and unmatched
- Corner cases: Records are sorted as text by id (rules.py:3), so ids such as R9 and R10 would come in a different order from a numeric one; the cases use same width ids, so none found. A CCN of only spaces would count as given because it is not stripped

Feedback from human on verifiers:

TBA

## [ ] tonylexfi-vintage-guard

**Decision: Drop. Not concrete enough as an everyday need: finding which version of a number was the latest known at a past moment is niche forecasting work (backtesting a model), the St. Louis Fed's ALFRED database already gives past versions of public figures for any date, and with the release log attached it is a basic filter (versions published by the moment, the latest for each month), like pt-news-asof and pt-purged-walkforward**

Author: tonylexfi
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: data cleaning, economic data

Skill summary: It finds which version of a number was the latest one known at a given moment in the past: government figures such as the monthly US jobs count are first published as an estimate and then corrected in later months; an economist testing a forecast model asks what each month's figure was believed to be at a past moment, so the model is judged only on what it could have known then; from a log of every version published and when, it picks for each month the latest version published by that moment; for example, total US jobs for August 2024 were first published on September 6 as 158,779 thousand, corrected on October 4 at 12:30 UTC to 158,851 and on November 1 to 158,770, so at 12:30 UTC on October 4 the figure was 158,851 (a version published at exactly the moment counts)

Background (non-technical general description): Economic statistics such as employment or inflation figures are published and then revised several times, so the number known for a month changes as time passes. Forecasters testing a model on past data must use only what was known at the time, because using later revisions gives them an unfair advantage called look-ahead bias. This task rebuilds the data as it stood at a chosen past moment

### [ ] Task prompt

- Example: I'm backtesting our nowcast and need payrolls and housing starts exactly as they stood at 12:30 UTC on October 4, 2024, the moment the September jobs report came out. Attached is the release log our data team keeps, every release and revision. Which value was current for each month at that point?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: The skill assumes the team's own release log columns and its rule for which release is current
    - Why bundle: Any forecaster or economist backtesting can use it, and it can work together with other data skills
- Unique and specific to the task prompt: No
  - Reason: It works for any series, cutoff and release log in this format
- Reasonable: No
  - Reason: Niche backtesting work that a public tool (ALFRED) already does; with the log attached it is a basic filter
- Why this specific skill: The current release depends on latest publication, then revision, then release id as text, and on the cutoff counting
- Could other common skills do it: No
  - Reason: The tie rules (a revision never beats a later publication, ids compared as text) exist only in the skill

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the current release of each series and month the prompt asks for. The expected lines are computed by vintage.current from the case's log, with the cutoff typed into each verifier already converted to UTC (case 005 is 13:30Z for 8:30 in New York in December, which is right). The line format is stated in the skill
- Too vague, what it would miss: Not too vague; every line with release id and value is compared exactly and in order
- Corner cases: Timestamps are compared as strings (vintage.py:34), which works only because every log uses the same YYYY-MM-DDTHH:MM:SSZ form. Case 004's duplicate rows have ids 10000-10002 against R34-R36, so the text comparison of ids decides, which the skill states. The none answer is not tested

Feedback from human on verifiers:

TBA

## [ ] tool-index

**Decision: Drop. Developer-only work on AI agents (like prompt-context-packer and schema-call-check), and it is text formatting under the author's own rules (first sentence, cut at 99 characters, sort, flag repeated names) that a few lines of code do**

Author: Sara Wan (23saraw)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: data extraction, tool catalogs

Skill summary: It turns a list of tools and their descriptions into a compact one-line-per-tool index, or reports the tool names that appear more than once instead

Background (non-technical general description): AI assistants can call external tools, each described by a name and a short description, and a long tool list takes up space in the assistant's context. Developers therefore build compact indexes that list each tool in one short line. This task works from such a tool list in the style of the Model Context Protocol, a common standard for connecting tools to AI assistants

### [ ] Task prompt

- Example: I want to drop a compact tool index into our agent's system prompt instead of the full schemas. Attached is the tool list our server exports. Can you build the index, one line per tool?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: The index format is this team's own: how a summary is cut, truncated and sorted, and what happens with repeated names
    - Why bundle: Anyone with an agent's tool list can use it, and it can work together with other skills for agent setup
- Unique and specific to the task prompt: No
  - Reason: It works for any tool list export, not just these prompts
- Reasonable: No
  - Reason: Developer-only formatting under the author's own rules
- Why this specific skill: The summary, truncation and sort rules are exact and only exist in the skill
- Could other common skills do it: No
  - Reason: The sentence rule, the 100 and 99 character cuts and the sort order are only in the skill, so no common skill could give the same lines

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the index the prompt asks for. The expected lines are computed from the case's tools.json by a solver in verifiers/index.py, and every rule it applies (collapse, first sentence, cut at 99 plus the ellipsis, sort, Duplicate lines) is in the skill
- Too vague, what it would miss: Not too vague; it compares every line exactly and the line count (index.py:76-86)
- Corner cases: None found in the rules. It is strict on layout, so a line with leading spaces inside the answer block is rejected (only trailing spaces are removed, index.py:73)

Feedback from human on verifiers:

TBA

## [ ] tool-index-selector

**Decision: Drop. Which tool a request needs is a human judgement: the answers are hand-written labels, and no code works them out (submissions/invalid.json: no code computes the answer)**

Author: Chloe (chloep23)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: AI assistants, choosing the right tool

Skill summary: It reads a request and picks the right tool for it from a list of 5 to 50 tools, to see how the choice gets harder as the list grows

## [ ] top-ncbi-cite

**Decision: Drop. The citation counts grow as new papers cite them, so a saved answer goes out of date (submissions/invalid.json: the answer changes over time)**

Author: Andrew Wen (aw153-rice)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: medical research, most-cited papers

Skill summary: It searches PubMed for a topic and a date range and finds the paper with the most citations

## [ ] traffic-light-schedule-evaluator

**Decision: Drop. No one would ask an LLM this: a driver cannot type a signal plan and arrival times while driving, and traffic engineers do signal delay studies with dedicated software and real detector data; the work itself is clock arithmetic (time since the first green, divided by the cycle) any model does without the skill, and the key rule (yellow always stops) is the author's own convention**

Author: Raghav Bollam (raghavbollam)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: simulation, traffic signals

Skill summary: It works out, for each vehicle or pedestrian arriving at a fixed-time traffic signal, which light they met, the earliest moment they could cross, and how long they waited

Background (non-technical general description): Many urban intersections use fixed-time traffic signals, which cycle through green, yellow and red on a set schedule regardless of traffic. Traffic engineers and planners use such timing plans to work out how long drivers or pedestrians wait when they arrive at a given moment

### [ ] Task prompt

- Example: I'm checking the signal timing on our corridor, and a colleague and I logged arrivals at two lights this morning, numbering cars between us. Main & 3rd goes green at 7:00:00 and runs 20 seconds green, 5 yellow, 15 red. Oak & 9th goes green at 7:00:07 with 10 green, 3 yellow, 7 red. My log at Main & 3rd: car 1 at 7:00:00, car 3 at 7:00:25, car 5 at 7:00:40, car 7 at 7:01:00, car 9 at 7:01:19 and car 11 at 7:01:20. Hers at Oak & 9th: car 2 at 7:00:17, car 4 at 7:00:07, car 6 at 7:00:26, car 8 at 7:00:37, car 10 at 7:00:47 and car 12 at 7:00:20. For each car, what light did it hit and when could it actually go?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows this study's own convention that yellow stops like red, and its own file formats for signal timings and arrival logs
    - Why bundle: Anyone studying signal delay can use it, and it can work together with other transport skills
- Unique and specific to the task prompt: No
  - Reason: It works for any fixed-time signal and any list of arrivals
- Reasonable: No
  - Reason: No one would prompt an LLM like this; drivers cannot, and engineers use dedicated software
- Why this specific skill: Treating yellow as a stop and flooring the cycle position before the first green are rules of this study
- Could other common skills do it: No
  - Reason: A general agent would likely let an arrival on yellow cross, and the skill is the only place that says yellow stops

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the light, crossing time and wait the prompt asks for. The expected lines come from the evaluate_arrival solver in verifiers/rules.py run on the CSV files (case 002) or on the values typed in from the prompt (001, 003, 004, 005). The line format is in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares each line's light, crossing time and wait, and the number of lines
- Corner cases: In case 001 the expected order is the order the prompt lists them (all Main & 3rd, then all Oak & 9th, verifier_001.py:7-20), so a reply in car-number order would be rejected, though the prompt just says each car. The skill does say to keep the order given. Leading zeros in the hour and upper case are accepted (crossings.py:56-68)

Feedback from human on verifiers:

TBA

## [ ] triage-blast-radius

**Decision: Drop. Developer/IT-only work (an on-call engineer sizing an outage), which log tools such as Datadog, Splunk or Grafana answer with one query; filtering the 5xx rows and counting distinct users per endpoint is a basic data exercise any model does without the skill**

Author: Vinh Nguyen (vxanonymous)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, incident response

Skill summary: It sizes an outage from a web access log by finding which endpoint's server errors reached the most users and how many users hit any server error at all

Background (non-technical general description): When a website or online service has an outage, on-call engineers review its access log, a record of every request the servers handled. They use it to judge how serious the incident is by seeing how many users were affected. Server errors are failed requests that are the service's fault, not the user's

### [ ] Task prompt

- Example: Rough afternoon on Halloween, and I've been asked to write the incident summary. Attached is the load balancer's access log from noon on the 31st to noon the next day. For the summary I need to know which endpoint's server errors reached the most users and how many that was, and how many users got a server error from anything at all.
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It assumes the access log export has the columns ts, client_ip, user_id, endpoint, status and latency_ms, and counts people by user_id
    - Why bundle: Any engineer with an access log can use it, and it can work together with other incident skills
- Unique and specific to the task prompt: No
  - Reason: It works for any access log and any outage
- Reasonable: No
  - Reason: IT-only work that log tools already do; a basic data exercise
- Why this specific skill: Counting distinct users, not requests or IPs, and reporting every tied endpoint
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the widest endpoint, its user count and the total users hit. The expected lines are computed from the case's CSV by the solver in verifiers/radius.py and blast.py, and the answer format is in the skill
- Too vague, what it would miss: Not too vague; it compares the endpoint line(s) and both counts exactly
- Corner cases: Lines are compared as a sorted set with case ignored (radius.py:38), so the order of the lines is not enforced. The solver splits rows on commas (checks.py:49), which would break on quoted commas, but none of the five logs has them

Feedback from human on verifiers:

TBA

## [ ] triage-heavy-hitters

**Decision: Drop. Same as triage-blast-radius: IT-only on-call work (finding which endpoint a spike of server errors comes from) that monitoring tools already show by endpoint; counting 5xx per endpoint and its share of traffic is a basic data exercise any model does without the skill**

Author: Vinh Nguyen (vxanonymous)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, incident response

Skill summary: It finds which endpoint is behind a spike of server errors in a web access log, with exact counts, and says whether that endpoint is a high-traffic one

Background (non-technical general description): When an online service starts failing, on-call engineers examine the load balancer's access log, the record of requests arriving at the service. They need to find which part of the service is behind a spike of server errors, and whether it is a heavily used part, to decide where to focus

### [ ] Task prompt

- Example: Our error rate alarm went off this afternoon and the checkout team swears it isn't them. I've attached the load balancer's access log export from 1pm to 5pm UTC. Which endpoint are the 5xx errors coming from, and is it one of our high-traffic endpoints (10% or more of all requests)?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It assumes the load balancer export with the columns ts, client_ip, user_id, endpoint, status and latency_ms
    - Why bundle: Any on-call engineer can use it, and it can work together with other triage skills
- Unique and specific to the task prompt: No
  - Reason: It works for any access log and any 5xx spike
- Reasonable: No
  - Reason: IT-only work that monitoring tools already do; a basic count
- Why this specific skill: The answer needs exact counts and a traffic share over all requests, not the share of errors
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the endpoint, its 5xx count, all 5xx and the high traffic answer the prompt asks for. The expected lines are computed from the case's access_log.csv by the student's exact_counts in triage.py, with the threshold taken from the prompt (10, or 5 in case 005). The four-line format is in the skill
- Too vague, what it would miss: Not too vague; it compares each line exactly and rejects extra lines
- Corner cases: The comparison is exact and case sensitive, so "High traffic: Yes" is rejected though the skill only shows lowercase yes or no. A tie for most 5xx raises an error when the verifier is loaded (triage.py:27), so the cases cannot hold one

Feedback from human on verifiers:

TBA

## [ ] triage-log-templates

**Decision: Drop. Same as the other triage tasks: IT-only on-call work that log tools already do (Datadog, Splunk and Elastic group log lines into patterns and show which spiked); the answer depends on the author's own masking rules and halves split, so another reasonable grouping gives a different answer**

Author: Vinh Nguyen (vxanonymous)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: parsing, application logs

Skill summary: It finds which kind of error message in an application log grew the most from the first half of the log to the second, by grouping messages that differ only in their variable parts

Background (non-technical general description): Applications write log files recording events and errors, and engineers reading them during an incident need to see which kind of error is getting worse. Because the same error appears with different ids, names or numbers each time, log tools group lines into message templates by masking those variable parts. The on-call engineer uses the result to spot what started spiking

### [ ] Task prompt

- Example: Checkout fell over around noon UTC on Halloween and I pulled the app log for that stretch, it's attached. Everything looks normal at the top and goes bad partway down. Which error took off?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows the project's own masking rules for the log lines and its own halves definition
    - Why bundle: Anyone looking at an application log can use it, and it can work together with other triage skills
- Unique and specific to the task prompt: No
  - Reason: It works for any application log in this line format
- Reasonable: No
  - Reason: IT-only work that log tools already do, with the author's own grouping rules
- Why this specific skill: The masking order and the split of the log in halves decide which lines count as the same error
- Could other common skills do it: No
  - Reason: The six masking rules, the halves rule and the tie rule are only in the skill, so other skills would group the errors differently

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the error template that grew most with both counts. The expected answer is computed from the case's log by the masking code in triage.py, and the three-line format is in the skill. The prompts do not ask for the template format, but the skill covers it
- Too vague, what it would miss: Not too vague; it compares the template text and both counts exactly
- Corner cases: The mask lookarounds (triage.py:15) do not match an IP followed by a period, so such an IP would turn into <NUM> where the skill says <IP>, and the skill does not mention this. Words of 8 or more hex letters with no digit stay unmasked, which the skill states. Ties go to the template that sorts first, as the skill says

Feedback from human on verifiers:

TBA

## [ ] triage-root-cause

**Decision: Drop. Same as the other triage tasks: IT-only on-call work that monitoring and incident tools (Datadog, PagerDuty, Dynatrace) already do by grouping alerts along the dependency map; with the author's rule written out (a service whose dependency also alerts is explained by it) it is a simple walk through the dependency list**

Author: Vinh Nguyen (vxanonymous)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: code analysis, incident response

Skill summary: It works out which service actually broke in an outage from the service dependencies and the alerts that fired, how many alerting services it took down, and which other failures are independent

Background (non-technical general description): Online services are built from many smaller services that depend on each other, so when one fails, others that rely on it raise alerts too. On-call engineers need to tell the true source of an outage from the services merely affected by it, and spot failures that are unrelated. They use a service catalog that records which service depends on which

### [ ] Task prompt

- Example: help, everything's red and I'm alone on call tonight. the alert export and the catalog's dependency dump are attached. which service is the real culprit, how many of the alerting services is it behind, and is anything failing separately?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It assumes the catalog's dependency export (service,depends_on) and the alert export (fired_at,service,alert,severity)
    - Why bundle: Any on-call engineer can use it, and it can work together with other incident skills
- Unique and specific to the task prompt: No
  - Reason: It works for any outage with a dependency list and alerts
- Reasonable: No
  - Reason: IT-only work that incident tools already do
- Why this specific skill: A service with an alerting dependency is explained by it, and only alerting services count as taken down
- Could other common skills do it: No
  - Reason: The candidate rule, the count of alerting dependents and the tie order are only in the skill, and a common skill would likely pick the earliest alert

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the root cause, how many it took down and the other sources. The expected lines are computed from the two CSV files by root_cause() in checks.py, and the three-line format is in the skill
- Too vague, what it would miss: Not too vague; it compares the root cause and count exactly and the other sources as a sorted set
- Corner cases: The other sources must be separated by ", " exactly (outage.py:44), so "a,b" is rejected, but the skill says that separator. The first alert time per service is taken as the minimum of the ISO text, which is right for the same format

Feedback from human on verifiers:

TBA

## [ ] triage-similar-incidents

**Decision: Drop. Same as the other triage tasks: IT-only on-call work that incident tools (PagerDuty, Opsgenie) already offer as "similar incidents"; the answer depends on the author's own similarity measure (overlap of three-word phrases), so a better match by meaning can be marked wrong**

Author: Vinh Nguyen (vxanonymous)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: search, incident response

Skill summary: It finds the past incident whose notes most closely resemble a new incident's, so the responder can see how it was fixed before

Background (non-technical general description): Engineering teams keep a history of past incidents, with notes on what happened and how it was fixed. When a new incident occurs, the on-call engineer looks for the most similar earlier one to reuse its fix, which is a standard part of incident response

### [ ] Task prompt

- Example: Just got paged for inventory-db. The alert notes say: "inventory-db primary at 100% CPU since 16:20 UTC. Slow query log is full of the stock reconciliation query doing a sequential scan on stock_levels. Replication lag on both replicas is above 90 seconds and product pages are showing stale stock counts." Our incident history export is attached. Has this happened before? Which past incident is it, so I can see how it was fixed?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It assumes the team's incident history export in JSON Lines with id, service, summary and resolution
    - Why bundle: Any on-call engineer can use it, and it can work together with other incident skills
- Unique and specific to the task prompt: No
  - Reason: It works for any new incident and any history export of this shape
- Reasonable: No
  - Reason: IT-only work that incident tools already do, with the author's own similarity measure
- Why this specific skill: The closeness is the Jaccard index over three-word phrases, which the skill defines
- Could other common skills do it: No
  - Reason: The phrase size, the word rule and the tie rule are only in the skill, and a general agent would compare single words or judge by eye

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks which past incident is closest. The expected ids are computed from the case's history by similar.py using the notes typed in from the prompt, and the Match lines are in the skill
- Too vague, what it would miss: Not too vague; it needs exactly the set of highest-similarity ids, ties included
- Corner cases: The notes are pasted into each verifier, so a model that compares a different text (for example adding the service name from the prompt) could get another winner. The answer lines are compared as a sorted set with case ignored (similar.py:38), so their order does not matter

Feedback from human on verifiers:

TBA

## [ ] web-log-parser

**Decision: Drop. Same as the triage tasks: IT-only work that log tools (or one grep command) already do, counting a server error log's entries by kind, with the kinds being the author's own categories**

Author: SAMMYBOOOOM
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: parsing, server logs

Skill summary: It reads a web server's error log and counts the entries by kind of problem, optionally only within a given stretch of time

Background (non-technical general description): Nginx is a very popular web server, and it writes an error log recording problems it meets, such as refused connections, missing files or timeouts. System administrators read these logs to see what is going wrong with a website and how often. The task sorts log entries into a few kinds of problem and counts them

### [ ] Task prompt

- Example: Our shop site had a rough night. The nginx error log from the server is attached. Can you tell me what kinds of problems it shows and how many of each?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: The six kinds of problem and the order in which they are tried (connection refused first, upstream last) are this skill's own classification
    - Why bundle: Anyone who runs nginx can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any nginx error log and any time window, not just this prompt
- Reasonable: No
  - Reason: IT-only log counting that tools already do
- Why this specific skill: The first-match order decides which kind a line with both "refused" and "upstream" gets, and only the skill states it
- Could other common skills do it: No
  - Reason: Other common skills would not know these six kinds or their order, so they would count the same lines differently (for example every "upstream" line as upstream)

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the count of each kind, as the prompt asks. The expected counts are computed by code (weblog.py) from the attached error.log with the line pattern and classifier from the skill, and the time window of the prompt. The six lines in order and the window rule (start included, end excluded) are in the skill. It also accepts extra spaces inside a line, which the skill does not mention
- Too vague, what it would miss: Not too vague; it compares all six lines exactly, kind and count
- Corner cases: None found; the logs are single-day and fixed-width, so comparing the time as text is right, and the entries at exactly 14:15:00 and 10:00:00 are handled as the skill says

Feedback from human on verifiers:

TBA

## [ ] zl166-ipv4-subnet-allocator

**Decision: Drop. IT-only network work that free subnet (VLSM) calculators already do, and a textbook networking-course exercise (round each group up to a power of two, place the largest first) any model does without the skill**

Author: Ziwen Liu (ZiwenLiu2002)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: planning, network addressing

Skill summary: It lays out network subnets for a list of host requirements inside a given address block, largest first and properly aligned, or says they do not fit

Background (non-technical general description): IPv4 is the long-standing system of internet addresses, and network engineers divide a block of addresses (written in CIDR notation) into smaller subnets for different groups of devices. Each subnet has to be a certain size and start at a properly aligned address. Network administrators do this planning when setting up an office or data center network

### [ ] Task prompt

- Example: We're standing up the new staging environment in 10.20.30.0/24 and I need to split it up. The api tier will have about 60 instances, batch workers 20, db 14 (primaries plus replicas), cache 6, then admin and vpn need 2 each, and dns and ntp just 1 box each. What subnets should each get?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows one team's carving rules: no /31 or /32, no spare addresses for a gateway or growth, largest first, equal sizes by name, and no partial plan
    - Why bundle: Any network team planning subnets can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any base block and list of host counts
- Reasonable: No
  - Reason: IT-only work that subnet calculators already do
- Why this specific skill: The layout depends on the team's own sizing and placement rules, so that plans are reproducible
- Could other common skills do it: No
  - Reason: Subnetting is well known, but the exact choices (smallest /30, no spare, order of placement, does not fit with no partial plan) are only in the skill, so another skill would lay it out differently

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks each subnet and the fit. The expected lines are computed by allocate.py (the student's allocator) from the block and host counts in the prompt or the attached csv, following the skill's sizes and order. The line format is in the skill's Output format. It ignores case and spacing, which the skill does not mention
- Too vague, what it would miss: Not too vague; every name, CIDR and usable count is compared, and the number of lines must match
- Corner cases: Case 002 needs 264 addresses in a /24, so the right answer is does not fit. The sort of names is case-sensitive in code but all names here are lowercase

Feedback from human on verifiers:

TBA

## [ ] zl166-protocol-trace-repairer

**Decision: Drop. Developer-only work (debugging a record's history against the team's own state machine, given as an XState config from their code), solved by brute force (try every single delete, insert or swap and replay), and the smallest edit that passes the check need not be what actually happened**

Author: Ziwen Liu (ZiwenLiu2002)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: validation, state machines

Skill summary: A business record (an order, a support ticket, a parcel) may only move through its steps in an allowed order, such as created, then paid, then shipped, then delivered; when one record's history is rejected by the company's check, it finds the single event to add, remove or swap that makes the history valid, or says none is needed or no single change works; for example, order 5521 went paid then delivered, which skips a step, so the fix is to add "ship" between them, and the order then ends delivered

Background (non-technical general description): Many business processes, such as an order, support ticket or shipment, move through a fixed set of stages, and software describes this with a state machine that lists which events are allowed in which stage. When a record's history breaks those rules, an engineer needs to find what went wrong and how to fix it. The task asks for the smallest single fix to such a history

### [ ] Task prompt

- Example: Our order checker rejected order 5521 and I can't see why. Orders start as created. From created, pay moves it to paid and cancel to cancelled. From paid, ship moves it to shipped and refund to cancelled. From shipped, deliver moves it to delivered. An order is finished when it's delivered or cancelled. Order 5521's events were pay, then deliver. What's the one change that would make it valid?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It reads the team's own XState machine file and events export, and follows its own rules for choosing one fix among several
    - Why bundle: Anyone with a state machine and an event history can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any state machine and any record's history
- Reasonable: No
  - Reason: Developer debugging solved by brute force
- Why this specific skill: Several single changes can fix a history, and only the skill's tie-break (earliest position, delete before insert before replace, then name) says which one to report
- Could other common skills do it: No
  - Reason: A general skill could replay the machine but would not know which fix to report when more than one works, so its answer could differ

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the fix, position, event and end state. The expected answer is computed by repair_trace (repair.py) from the machine in the prompt or the attached XState file and the history in the prompt or the export sorted by occurred_at. The tie-break and the lines are in the skill
- Too vague, what it would miss: Not too vague; the fix kind, position, event and end state are compared exactly, so another valid fix is rejected, as the skill requires
- Corner cases: The export is sorted by occurred_at as text, which is right for the equal-form UTC times here. Case 004 (already valid) and case 005 (no single fix) need Fix: none and the single not-possible line

Feedback from human on verifiers:

TBA
