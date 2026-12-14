<!-- markdownlint-disable MD024 -->

# Done

## [ ] access-control-policy-evaluator

Author: Wyatt Bellinger (WyattBellinger)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: RAG, access control

Difficulty: Medium
  - Reason: The job is one script that expands nested groups and rule inheritance, then writes two sorted tables; it is a single pass over one file, but the inheritance blocking, deny-beats-allow and no-implied-actions rules are easy to get subtly wrong

Skill summary: It works out which groups each user belongs to, including through nested groups, and whether every user is allowed or denied each action on each resource under an access policy

Background (non-technical general description): Access control policies decide who may do what to which files or systems, and are used by IT and security administrators of cloud drives, operating systems and cloud platforms. Users are put into groups (which can nest inside other groups), rules allow or deny actions on resources such as folders, and permissions are often inherited down a folder tree, with an explicit deny typically overriding an allow. The rules are summarized in the skill.

### [ ] Task prompt

- Example: Can you go through the permissions on the studio's shared drive? I exported them, the file's attached. I want to see exactly who can view and edit what, and which groups everyone ends up in.
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: The user expects the policy to have been exported to a JSON file in a set structure, and this skill only makes sense if the policy is exported in that structure
    - Why bundle: Policy management could be one part of the user's business, so this skill is a bundle that can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: As long as the user asks something about access permissions, this skill would work
- Reasonable: Yes
  - Reason: N/A
- Why this specific skill: People in a company that uses this policy structure will need this skill
- Could other common skills do it: No
  - Reason: Other common skills cannot do it because they cannot know what to output without first reading the policy structure

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the two files the skill asks for. The expected rows are computed from the case's policy.json by a solver in verifiers/policy.py (acl.py:49), and for case 005 from the policy the message gives. Header, row order, true/false, reasons and the ; joined sorted lists all follow the skill's Output format, but the file names memberships.csv and decisions.csv appear only in the skill, not in any prompt
- Too vague, what it would miss: Not too vague; it compares every row of both files exactly, including the allow and deny rule IDs
- Corner cases: acl.py:59 strips every cell and skips blank rows, so extra spaces, blank lines and a BOM are accepted. Rows are compared by position (acl.py:74), so a right file in another order is rejected, which the skill states

Feedback from human on verifiers:

TBA

## [ ] aiib-delegation-entitlement

Author: Tejas Saboo (tejassaboo)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: RAG, flight arrangement

Difficulty: Hard
  - Reason: Each traveler needs flight times added up over their own legs, a senior-role check, a walk up the reporting chain and a fare difference, drawn from several exported files, and many small traps (exactly four hours, grade is not a senior role, same-unit budget holder) make an exact answer easy to miss

Skill summary: It works out which cabin each member of an AIIB travel delegation is entitled to, what they pay for any upgrade they asked for, and who has to approve each trip

Background (non-technical general description): AIIB is the Asian Infrastructure Investment Bank, a multilateral development bank based in Beijing that started operating in 2016. Like other development banks, it has internal rules for staff who travel on bank business, which the task calls its official-travel directive. The rules are summarized in the skill.

### [ ] Task prompt

- Example: Hi! Infrastructure is sending four people to Jakarta for the mission on 15 March. Yuki asked for business, Priya Nair from Climate is joining us and asked for first, Kwame is happy in economy, and Sam, who's coming straight from his site visit in Ho Chi Minh City, asked for business. I've put the travel desk's quote in the folder along with the staff directory and org units exports from the HR portal. Can you work out what everyone is entitled to, what they'd pay for anything above that, and who needs to sign off on each trip?
- Natural or too structured: Natural
  - Reason: This seems to be a user prompt that a real user would enter

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: Assumes the organization units and report relations of a company are exported in CSV. The skill is dependent on how the company is organized, and it follows AIIB's own travel rules
    - Why bundle: All users in the company can use this skill, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any AIIB delegation travel question, not just this prompt
- Reasonable: Yes
  - Reason: N/A
- Why this specific skill: Because it applies AIIB's own travel rules, which are specific to this organization
- Could other common skills do it: No
  - Reason: Common skills do not know the AIIB official-travel directive, so basically this is a skill that is specific to AIIB, and it applies that directive to whatever org chart the user's staff directory and org units exports give

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks each traveler's cabin, upgrade levels, payment and approvers. The expected lines are computed by rules.entitlement from the case's staff directory, org units and quote (delegation.py:95-119); in case 003 the fares and flight times are pasted from the prompt (verifier_003.py:7-11). The traveler purposes and requested cabins are written in by hand for each case. The line format follows the skill
- Too vague, what it would miss: Not too vague; every traveler's line must match exactly (name, cabin, levels, amount, approver, budget holder), each once, in any order
- Corner cases: Names are case sensitive and must match the directory exactly, though spaces around | are normalized (delegation.py:126). In case 002 the prompt never names the person writing it, but the expected answer has a line for Nina Popescu, so the agent has to infer the name from the files. Only the final reply's last answer block counts

Feedback from human on verifiers:

TBA

## [ ] alaska-aam60-flight-policy

Author: Tejas Saboo (tejassaboo)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: RAG, flight arrangement

Difficulty: Hard
  - Reason: The agent must read the flight search and weigh a long list of policy rules (approvals, fare class, arrival time, day-before and day-after limits, grant carriers, certificates) to decide book, refuse or hold and pick the exact option; many conditions interact and the manual's open wording invites wrong calls

Skill summary: It decides whether a State of Alaska employee's flight should be booked, refused or held, and which flight and cabin the state will pay for under the state's travel policy

Background (non-technical general description): AAM 60 is the travel chapter of the State of Alaska's Administrative Manual, which sets the rules for state employees' official travel, including how flights are booked and paid for. Agency travel coordinators and employees need to apply it when booking a trip. The rules are summarized in the skill.

### [ ] Task prompt

- Example: Hi! Could you help me book a flight for Megan Tran, one of our fisheries biologists here in Anchorage? She's going to the Pacific Salmon Commission panel meetings in Vancouver and flies down Wednesday January 20. The opening session is at 6 that evening. The trip is paid from our federal salmon grant, and the agency, the deputy commissioner and the Governor's office have all signed off. I've attached what the booking tool found for the 20th. Which one should I buy?
  - Note: The dates are filled in as a run on 11 December 2026 sees them; the use case writes them as placeholders that move with the run day
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It only works for employees of the State of Alaska
    - Why bundle: All employees of the State of Alaska can use it
- Unique and specific to the task prompt: No
  - Reason: It works for any State of Alaska flight booking question
- Reasonable: Yes
  - Reason: There is a travel chapter of the State of Alaska's Administrative Manual. The skill basically tells the agent to decide whether to book, refuse or hold a ticket, so that it satisfies both the user's needs and the constraints in the manual
- Why this specific skill: Because no general skill will know the specific rules
- Could other common skills do it: No
  - Reason: Without this skill the agent has no source for the rules: the manual is not attached and the run has no internet access

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the Decision and the Option code the prompt asks for. The expected answers come from the answer key rules.solve run on the case's search_results.csv, with the trip facts and sign-offs written in by hand from the prompt (booking.py:134-140), and the dates move with the run day. The answer format is the skill's Output format. Case 001 treats the 6 pm opening session as an arrival deadline of 18:00, which the prompt only implies
- Too vague, what it would miss: Not too vague; it compares the Decision line and the Option code exactly. Where the skill allows two readings of the routing rule, it accepts either option (booking.py:140)
- Corner cases: Lines are compared case sensitively after collapsing inner spaces (booking.py:156), so Decision: Book would be rejected although the meaning is right. A hold must name the held fare, so naming no option on a hold fails. None other found

Feedback from human on verifiers:

TBA

## [ ] archive-manifest-builder

Author: Raghav Bollam (raghavbollam)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: data extraction, file archiving

Difficulty: Medium
  - Reason: The work is a short script that turns the rules file's patterns into matches, walks the folder including hidden files, and hashes each file as raw bytes; it takes only a few steps, but the wildcard details, exclude-always-wins and sort order are easy to slip on

Skill summary: It goes through a project folder, picks the files that should be archived according to the project's rules, and lists each one with its size and a fingerprint that shows whether the file was later changed

Background (non-technical general description): A checksum manifest is a list of the files in a folder with a fingerprint (a SHA-256 hash) for each, so a recipient can confirm nothing was altered or corrupted when the files were sent. Researchers, software maintainers and archivists produce them when handing a project over for review or preservation, usually skipping files such as temporary or build leftovers

### [ ] Task prompt

- Example: I'm sending the tidewatch source to a reviewer at NOAA tomorrow. Can you make the checksum manifest for it? The project is in the tidewatch folder.
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows the project's own archive-rules format
    - Why bundle: This can work for anyone who needs to send a folder with a checksum manifest
- Unique and specific to the task prompt: No
  - Reason: This skill is not specific to a particular folder
- Reasonable: Yes
  - Reason: It is a real need: the receiver uses the manifest to check every file arrived intact
- Why this specific skill: The file list depends on the project's own archive-rules format
- Could other common skills do it: No
  - Reason: A generic checksum tool would hash the files but not pick them by these rules

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the manifest.csv the skill asks for. The expected rows are computed from the case's folder by rules.build_manifest after reading its archive-rules (manifest.py:14-25), so the picked files, sizes and hashes are not pasted. Header, columns and sort order follow the skill's Output format. It does not check that the reply states the file count or that the project folder is unchanged
- Too vague, what it would miss: Not too vague; it compares path, size and sha256 of every row exactly and the row count
- Corner cases: manifest.py:30 strips every cell and drops blank rows, so padding and blank lines are accepted. The expected text is not CSV quoted (manifest.py:24), so a file name containing a comma would be misread, but no case has one. Rows are compared by position, so a right manifest in another order is rejected, which the skill states

Feedback from human on verifiers:

TBA

## [ ] arena-elo-board

Author: Rixin Liu (RixinLiu)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: ranking, model evaluation

Difficulty: Easy
  - Reason: The job is one short script that sorts the votes by time, drops duplicate, same-model and invalid rows, and applies the rating formula given in the skill; the only traps are the skip rules and keeping ratings unrounded

Skill summary: It turns a list of head-to-head model votes into a leaderboard that rates each model and shows how many times it won, lost and tied

Background (non-technical general description): Elo is a rating system originally invented for chess that raises or lowers a player's score after each head-to-head result. AI model arenas, where people vote on which of two anonymous chatbot answers is better, use it to rank models on a public leaderboard. Anyone running or reporting on such a comparison needs to turn the raw votes into ratings

### [ ] Task prompt

- Example: Can you turn this week's arena votes into a leaderboard? The export is attached.
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It depends on the arena's own export columns, its vote values and its rules for which votes count (first vote of a battle, no self-play, tie (bothbad))
    - Why bundle: Anyone who runs an arena can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any arena export, whatever week or board settings
- Reasonable: Yes
  - Reason: N/A
- Why this specific skill: The leaderboard order and format come from this arena's own conventions
- Could other common skills do it: No
  - Reason: The arena's conventions are specific

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the leaderboard and the skipped ids the prompt asks for. The expected lines are computed from the case's CSV by a replay in verifiers/elo.py (arena.py:30-46), with the start rating and K taken from the prompt in cases 002 and 004. Every format rule is in the skill's Output format. arena.py:39-44 refuses a case whose ratings sit near a rounding boundary
- Too vague, what it would miss: Not too vague; it compares every line exactly: place, model, rating to 2 decimals, W-L-T counts and the skipped ids in order
- Corner cases: The solver sorts by the timestamp text only (arena.py:33), so rows with the same timestamp stay in file order, which the skill does not say. Lines are compared after stripping only, so a rating with another number of decimals is rejected, as the skill requires

Feedback from human on verifiers:

TBA

## [ ] argument-validity

Author: JC Cheng (chengostalgic)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: validation, propositional logic

Difficulty: Medium
  - Reason: The job is turning a short everyday argument into logic and checking every true/false case with a tiny script; the wording traps (only if, unless, either-or, premises that cannot all be true) are what can trip a model

Skill summary: Using the rules of logic, it judges whether the conclusion of an everyday English argument follows from its premises, and whether the premises contradict each other

Background (non-technical general description): Logic has fixed rules for reasoning. An argument is valid if its conclusion follows from its premises by these rules, even when the premises are false in real life. For example, "All cats can fly. Tom is a cat. So Tom can fly." is valid. People often get this wrong because words such as "only if", "unless" and "or" are easy to misread. The rules for reading them are summarized in the skill

### [ ] Task prompt

- Example: is this valid? you can vote only if you're registered, and you're registered only if you sent in the form. Dana didn't send in the form, so Dana can't vote.
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone checking an everyday argument can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any argument in plain English, not just these prompts
- Reasonable: Yes
  - Reason: N/A
- Why this specific skill: It fixes how plain English is turned into logic (only if, unless, inclusive or) so every answer reads the same way
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks valid or invalid and consistent or inconsistent for each argument. The verdicts are computed by logic.evaluate_argument from formulas the task author wrote for each case (validity.py:15-27), not from the prompt text, and case 004's six arguments are written from its worksheet PDF. The line format is the skill's Output format
- Too vague, what it would miss: It only checks the two verdict words per argument, so a wrong formalization that lands on the same verdict, or a lucky guess in a single-argument case, is accepted
- Corner cases: Spaces around : and , are normalized (validity.py:50), but valid and invalid must be lowercase. In case 005 an exclusive reading of Either Tom or Ana makes the premises inconsistent, which the verifier rejects as wrong. None other found

Feedback from human on verifiers:

TBA

## [ ] arxiv-daily-digest

Author: Zeyu Yang
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: web research, academic papers

Difficulty: Hard
  - Reason: The agent must run many paged arXiv searches with waits, filter hundreds of same-surname authors by strict name, date and category rules, then fetch each paper's first-version page and save its PDF, so there are many steps and many ways to get one line wrong

Skill summary: It builds a digest of the new arXiv papers by the researchers someone names for a given date and saves each paper's original PDF

Background (non-technical general description): arXiv is the free public website where researchers post preprints of papers in physics, mathematics, computer science and related fields, organized into subject categories. Researchers often follow particular authors to keep up with new work, and a daily digest lists what those authors posted on a given day. Each paper has several versions, and the first one is the original submission

### [ ] Task prompt

- Example: Can you put together my arXiv digest for March 19, 2024? I follow Sergey Levine, Chelsea Finn, Noah A. Smith, Percy Liang and Weiyao Wang for their computer science papers, Wei Wang only for computer vision, Jun Zhu for statistical machine learning and Faming Liang for machine learning. Please save the papers too.
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows this person's own list of researchers and fields, its own name matching, and its own docs/raw folder layout
    - Why bundle: Anyone who follows researchers on arXiv can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any date and any list of researchers
- Reasonable: Yes
  - Reason: N/A
- Why this specific skill: The name matching, the first-version date in UTC, the field table and the folder naming are the skill's own rules
- Could other common skills do it: No
  - Reason: Other skills could call the arXiv API but would not know which papers count, how to match names or how to name the folders

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the answer lines and the saved PDFs. The expected papers are computed by the skill's rules from API records saved when the task was built (digest.py:139-145), and the first-version titles and authors come from first_versions.json pasted from the abs pages. Answer lines, folder names and the exact set of folders follow the Output format. It depends on the live API still agreeing with the saved records
- Too vague, what it would miss: A PDF passes if it contains the stamp (arXiv:<id>v1 followed by a space) in a stream (digest.py:166-180), and the verifier's own hand-made one-line PDF has it, so a fake PDF would be accepted. The answer lines and folder names are compared exactly
- Corner cases: Whitespace runs in the answer lines are collapsed (digest.py:163), so a title with different spacing is accepted. Titles and authors are case sensitive and must match the v1 page exactly, so any difference from the page (accents, LaTeX) is rejected

Feedback from human on verifiers:

TBA

## [ ] arxiv-source

Author: Zeyu Yang (zeyuyang8)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: web research, academic papers

Difficulty: Medium
  - Reason: The work is finding the right paper (sometimes only from its title), downloading the source, unpacking it into the right folder and leaving nothing else there; the odd cases are old-style ids and single-file sources

Skill summary: It finds a paper on arXiv from however someone describes it and downloads and unpacks its LaTeX source

Background (non-technical general description): arXiv is the free public website where researchers post preprints, and for most papers it also provides the LaTeX source, the files the authors typeset the paper from, including figures and bibliography. Students and researchers download it to reuse or study how a figure or table was made. Papers are identified by an arXiv id such as a year-month and number

### [ ] Task prompt

- Example: Can you grab the LaTeX source for the ResNet paper, arXiv 1512.03385, and put it in papers? I want to look at how they made the residual block figure.
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows the skill's own saving layout: folder named by id, old-style ids with an underscore, a single gzipped file saved as main.tex
    - Why bundle: Anyone who wants a paper's LaTeX can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any arXiv paper
- Reasonable: Yes
  - Reason: N/A
- Why this specific skill: The folder layout and the unpacking rules are fixed by the skill
- Could other common skills do it: No
  - Reason: Other skills could download from arXiv but would not know the folder layout or how to unpack single-file sources

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the arXiv id in the answer and every file saved. The expected id, folder and sha256 of every file are pasted from what arXiv gave when the task was built (source.py:16-69), and the check compares the exact set of files and their bytes. The answer format and the folder name follow the Output format
- Too vague, what it would miss: Not too vague; it compares the id line, the exact file list and every file's hash
- Corner cases: Case 004 says only a reading folder, and the verifier requires reading/1406.2661 exactly, so a folder named reading-folder is rejected. The hashes are fixed, so a newer version of a paper on arXiv would reject a right download

Feedback from human on verifiers:

TBA

## [ ] av-coin-change

Author: aidenvierra
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: optimization, coin change

Difficulty: Medium
  - Reason: Each case is an everyday story (cupcake boxes, tents, kitchen cabinets, rugby scores, stamps) that the agent first has to turn into sizes and an exact total, sometimes after converting units such as dollars to cents; then it must find the true fewest pieces, where grabbing the biggest size first often gives the wrong answer, and say clearly when no mix works

Skill summary: Given a few coin or box sizes, it finds the fewest coins or boxes that add up to an exact amount, or says that the amount can't be made

Background (non-technical general description): The coin change problem is a classic puzzle in computer science and everyday planning: reach an exact total using only a few fixed sizes (coins, boxes, packs), as many of each as needed, with the fewest pieces. Some totals cannot be made at all. It turns up in shopping, packing and change-making, and is a standard exercise in algorithms courses

### [ ] Task prompt

- Example: I'm doing cupcakes for the year 3 bake sale, one for every kid, so 101 of them. The bakery only sells boxes of 9, 14 and 20. What's the fewest boxes I can buy?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone who needs an exact total from fixed sizes can use it, whether it is coins, boxes, tents or stamps, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any set of sizes and total
- Reasonable: Yes
  - Reason: N/A
- Why this specific skill: It makes the agent check every mix and not take the largest size first, and fixes the answer format
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks Possible, the piece count and the mix. The fewest count is computed by a dynamic program (coins.py:12-18), and any mix with that count that adds up to the total is accepted (coins.py:73-100). The sizes and totals are written in by hand from each prompt. The format follows the skill's Output format
- Too vague, what it would miss: Not too vague; the count must be the fewest, every size must be one of the given sizes, counts must add up and sizes must sum to the total
- Corner cases: The size lines must be written exactly as 6: 2 (coins.py:82), so 6:2 is rejected, as the skill's example shows. An empty answer block would crash at lines[0] (coins.py:73) instead of failing cleanly

Feedback from human on verifiers:

TBA

## [ ] av-linear-solver

Author: aidenvierra
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, linear equations

Difficulty: Medium
  - Reason: The agent has to turn a story into equations, some with hidden facts such as "twice as many students as seniors", then solve them exactly with fractions; it must also notice when the facts repeat each other and leave more than one answer, or contradict each other and leave none, which is easy to miss

Skill summary: It solves a set of linear equations: for example, from several receipts that show only the total, it works out the price of each item, or says when the receipts contradict each other or don't give enough information

Background (non-technical general description): Systems of linear equations, where several facts each add up unknown amounts, are a core part of school algebra and arise in everyday cases such as recovering item prices from receipt totals. Depending on the facts there may be exactly one answer, none because they contradict, or many because they do not pin everything down. Exact fractions are used so that results are not rounded

### [ ] Task prompt

- Example: Our office does a coffee run every morning and the café's receipts only show the total, which is a pain for expenses. Monday we got two lattes, a croissant and an orange juice for $15.75. Tuesday was one latte, two croissants and two juices for $18. Wednesday three lattes and a juice, $17. How much is each thing?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone with a few unknowns and linear facts can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any set of linear facts
- Reasonable: Yes
  - Reason: N/A
- Why this specific skill: It makes the agent give exact values and tell apart one, none and many solutions, in a fixed format
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks one, none or many and the exact values. The solution is computed by exact Gauss-Jordan elimination with fractions (linear.py:15-34) from the equations the task author wrote for each prompt. The format follows the skill's Output format, except that value spelling is checked more loosely than the skill says
- Too vague, what it would miss: Not too vague on the numbers, but the name before the colon is never compared (linear.py:94), so right values under wrong labels in the right order are accepted
- Corner cases: Values are compared as fractions (linear.py:97), so 4.50 or 6/4 is accepted where the skill requires 4.5 or 3/2. The elimination assumes a square system, which holds in every case

Feedback from human on verifiers:

TBA

## [ ] av-maze-path

Author: aidenvierra
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: search, maze navigation

Difficulty: Medium
  - Reason: The agent has to read the level file, run a shortest-path search, and give both the number of moves and the exact route, then check the route step by step against the map; walls, water and doors change what is walkable, and some levels have no way out at all

Skill summary: It finds the shortest route from the start to the exit of a game level drawn as a text grid, or shows the exit cannot be reached

Background (non-technical general description): Finding the shortest route through a grid map is a classic problem in computer science, used in video games, robotics and puzzles. Game designers lay out levels as text grids with walls, a spawn point and an exit, and want to know the quickest path, or whether the exit can be reached at all

### [ ] Task prompt

- Example: I'm making a little dungeon crawler and level 3's layout is in level3.txt. What's the shortest way from the spawn to the exit? I want to make sure it isn't too quick to run through.
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: The skill depends on the game's own level format, where water is never walkable, a door is walkable and S and G mark the spawn and exit
    - Why bundle: Anyone who makes grid games or puzzles can use it, and it can work together with other level or game design skills
- Unique and specific to the task prompt: No
  - Reason: It works for any level file in this format, not just this prompt
- Reasonable: Yes
  - Reason: A level designer needs to know the shortest route and whether the exit can be reached
- Why this specific skill: The level format and the answer format are the game's own, so the agent needs the skill to read the tiles
- Could other common skills do it: No
  - Reason: A general path search skill would not know that water blocks the player and doors do not, or what to output

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the step count and the route the prompts ask for. The expected answer is computed from the case's level file by a breadth-first search in verifiers/maze.py (route.py:31-45), not pasted. Every rule it enforces (two lines, Steps then Route, none for unreachable, any shortest route) is in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares the step count exactly and replays the route move by move, so a longer route, a route through a wall or water or one that stops short of G is rejected
- Corner cases: A route written as "Route:  RRD" with two spaces is rejected because the prefix removed is "Route: " only (route.py:70-71); the skill's format does not mention extra spaces. Otherwise none found

Feedback from human on verifiers:

TBA

## [ ] av-mystery-cipher

Author: aidenvierra
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: parsing, cryptography

Difficulty: Hard
  - Reason: The agent must work out from the coded text alone which of six overlapping ciphers was used, then find the key with letter counts and trial scripts, and finally pick the most specific name; several messages are short or keyed, so it takes many tries and a wrong name or one wrong letter fails it

Skill summary: Given a secret message where the letters have been swapped for other letters, it works out how they were swapped and turns the message back into readable English

Background (non-technical general description): A secret code (cipher) hides a message by swapping its letters. For example, moving every letter 3 places along the alphabet turns "cat" into "fdw". Some codes always swap a letter the same way, and others change the swap as they go. Newspapers print these as puzzles called cryptoquotes. Without being told which code was used, you can still crack it from clues: in English, "e" is the most common letter, and short words such as "the" and "and" show up often. The kinds of code are listed in the skill

### [ ] Task prompt

- Example: Today's cryptoquote in the paper has me beat. Can you crack it?

  L IBPO OX ODB IXXUT EBMKYTB L ILTDBU OX ALHB UBALEBZKOBAF, OX CZXPO XPAF ODB BTTBPOLKA CKMOT XC ALCB, KPU TBB LC L MXYAU PXO ABKZP IDKO LO DKU OX OBKMD. - DBPZF UKHLU ODXZBKY
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone who solves puzzles, cryptoquotes or geocaches can use it, and it can work together with other puzzle skills
- Unique and specific to the task prompt: No
  - Reason: It works for any message in one of the six ciphers, not just this prompt
- Reasonable: Yes
  - Reason: People get stuck on cryptoquotes, geocaches and puzzle hunt clues and want the text and the cipher
- Why this specific skill: It fixes the six cipher names and which one to name when several fit, for example caesar before affine
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the cipher name and the decoded text the prompts ask for. The expected answer is computed in crack.py from the ciphertext and the key pinned in each verifier (the key is not in the prompt) and checked to encode back to the ciphertext. The two-line answer and the most specific name rule are in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares the method name and every word of the message exactly, case and punctuation included
- Corner cases: The method is named from the key, so a text whose ciphertext fits a more specific cipher than the one used (for example a short vigenere that is also caesar) would be marked wrong for the right decoding; the skill's most specific rule covers this. Lines are stripped and blank lines dropped, so a decoded message split over two lines is rejected. Otherwise none found

Feedback from human on verifiers:

TBA

## [ ] baseball-elimination-proof

Author: Jack Dzialo (jackdzi)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, sports standings

Difficulty: Hard
  - Reason: The agent must parse a messy schedule with played, postponed, made-up and cancelled games, count wins and remaining games per team, then test every group of rivals with an exact strict comparison; it is easy to double count a postponed game or miss an elimination that only a group shows

Skill summary: From a league's results so far and the games still to play, it works out which teams in a division can no longer finish first, even if they win every remaining game, and names the rival teams that block each one

Background (non-technical general description): Late in a season, fans and league organizers want to know which teams are "out of the race": teams that can't finish first however the remaining games go. The simple check is whether a team, winning all its remaining games, still ends behind some rival. A team can also be out in a less obvious way: two rivals still have to play each other, and whichever wins will pass the team. So the check has to look at groups of rivals, not just one at a time. The rules for reading the league's schedule are summarized in the skill

### [ ] Task prompt

- Example: Can you tell me which North teams are mathematically out of first place now? I want to put it in this week's league newsletter. I've attached the team list and the schedule export from the league site.
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone who runs a sports league or writes a league newsletter can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any division of any league that exports the same files
- Reasonable: Yes
  - Reason: League organizers and players want to know who is out of the race
- Why this specific skill: It gives the agent a clear test for "out", including the less obvious case where a group of rivals blocks a team, and says how to count postponed and cancelled games
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks which teams of the asked division are alive or eliminated, with a proof. The expected answer is computed from teams.csv and schedule.csv by a max-flow solver in division.py, and the agent's own group is checked against the same data (race.py:76-93). The line format and any proving group are in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares each team's alive or eliminated status exactly and checks the proof group's bound is strictly above the team's best finish
- Corner cases: Lines are matched with a regex on ": ", so a team name containing a colon or a comma would break it. Otherwise none found

Feedback from human on verifiers:

TBA

## [ ] bibtex-hallucination-check

Author: Zeyu Yang
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: validation, bibliographies

Difficulty: Medium
  - Reason: The agent has to read two long reference files, up to about 1,600 lines for the library, and compare every generated entry with every library entry field by field; a script does it in a few steps, but one changed letter, an added url field or a mix of a preprint and its published version is easy to overlook

Skill summary: Someone asked an AI to write their reference list; it checks each reference against the lab's hand-checked library and marks it real only if it is exactly the same as a library entry, and made up otherwise

Background (non-technical general description): Researchers keep their references in BibTeX, the file format LaTeX uses for citations. AI chatbots asked to write references often get them slightly wrong or invent them outright, with real-sounding authors, titles or journals. Many labs keep a library of references that someone has already checked by hand, and every citation in a paper must match it exactly. Checking a long AI-written list against that library, one reference at a time, is slow and easy to get wrong

### [ ] Task prompt

- Example: I asked ChatGPT to write the BibTeX for the related-work chapter of my thesis and it's in draft_refs.bib. Our lab keeps a checked library in library.bib, and my advisor wants every citation in the thesis to be exactly as it is there. Before I paste anything in, can you tell me which of the generated entries are real and which ones it made up or got wrong?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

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

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks real or hallucinated for every generated entry, in file order. The expected answer is computed by a small BibTeX reader in bibcheck.py from the case's library and generated files: each entry becomes its type plus its set of fields, with names in any case and runs of blanks as one space, and an entry is real when the same set is in the library. These are exactly the rules the skill states
- Too vague, what it would miss: Not too vague; it compares every entry's verdict exactly, so one changed letter, an extra field or a preprint and published version mixed together has to be caught
- Corner cases: The reader finds entries by every "@" in the file, so an "@" in a comment or an email address in a value would stop it; none of the five cases has one. Otherwise none found

Feedback from human on verifiers:

TBA

## [ ] bill-split

Author: Sara Wan (23saraw)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, restaurant billing

Difficulty: Medium
  - Reason: The work is one exact-fraction script following the steps in the skill, with no files to read; the traps are the order of coupon, tax and tip, the treated guest, the person who ordered nothing and the cent-rounding rule

Skill summary: After a group meal, it works out how much each person owes, to the cent, so that the amounts add up exactly to the bill

Background (non-technical general description): When friends eat out together, splitting the bill fairly is fiddly: each person pays for what they ate, dishes that several people shared are divided between them, and tax and tip are added on top. There can also be a coupon for some dishes, a different tax on drinks, or a friend whose meal the others pay for, such as on their birthday. Rounding each share to the cent can leave the total a cent or two off, so someone has to absorb the difference. The exact rules are summarized in the skill

### [ ] Task prompt

- Example: Three of us got pizza last night and I want to pay everyone back fairly. Priya and Tom split a margherita pizza for $18, Wes had a caesar salad for $11.50, and all three of us shared garlic knots for $7. Tax is 8.875% and we tipped 20%. What does each person owe?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone who eats out in a group can use it, and it can work together with other money skills
- Unique and specific to the task prompt: No
  - Reason: It works for any group bill with shared dishes
- Reasonable: Yes
  - Reason: N/A
- Why this specific skill: It turns a casual description of a group meal into exact shares that add up to the bill
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks each person's share and the total. The expected answer is computed with exact fractions in rules.py from the bill as each verifier writes it out from the prompt. Every rule and the A to Z answer format are in the skill
- Too vague, what it would miss: Not too vague; it compares every line to the cent, including who gets the extra cents
- Corner cases: Ties are broken with Python's name order (capitals before lowercase, accents last) while the skill says A to Z, which differs only for odd names. In case 002 the agent must work out that "I" is Marcus; a wrong reading fails. Otherwise none found

Feedback from human on verifiers:

TBA

## [ ] binge-watch-planner

Author: Chloe (chloep23)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: scheduling, TV watching

Difficulty: Medium
  - Reason: The work is stepping through the free-time slots by hand, fitting each episode whole into a slot and stopping a show when it would end after it leaves; a short script or careful hand count does it, but the order of the leaving check, the slot edges and midnight days are easy to get wrong

Skill summary: Given the shows someone wants to watch, in order, and their free time this week, it works out which episodes they will watch each day, and which shows they will finish or miss

Background (non-technical general description): People often have a list of shows to catch up on but only a few free evenings, and a show may be removed from the streaming service on a certain day. Episodes have different lengths, and an episode only gets watched if it fits whole into a free block of time. So it is not obvious how far they will get, and whether they will finish a show before it disappears. The exact planning rules are summarized in the skill

### [ ] Task prompt

- Example: Can you plan my TV for this week? I want to get through Glass Harbour first, then The Ninth Kitchen, then Saltmarsh. Glass Harbour has episodes 7 to 10 left, 45, 60, 50 and 40 minutes long, and it leaves the service on Tuesday at 9pm. The Ninth Kitchen is three episodes of 30, 30 and 60 minutes, and Saltmarsh is two, 25 and 50 minutes. I'm free Monday from 7 to 7:45pm and again from 8 to 9pm, Tuesday 8 to 9pm at my sister's and then 9 to 10pm once I'm home, Wednesday night from 11pm until 12:40am, Friday 7 to 8pm and Saturday 10 to 11am. What do I end up watching each day?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone who watches shows in their free time can use it, and it can work together with calendar or planning skills
- Unique and specific to the task prompt: No
  - Reason: It works for any watch list and set of free slots
- Reasonable: Yes
  - Reason: N/A
- Why this specific skill: It turns a watch list and a week of free time into a day-by-day plan, and says which shows get finished
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the plan for each day and how each show ends up. The expected answer is computed by a simulation in rules.py from the shows and free time as each verifier writes them out from the prompt. Every rule and the line format are in the skill
- Too vague, what it would miss: Not too vague; it compares all seven day lines and every show line exactly
- Corner cases: Slots that cross midnight (case 001 Wednesday, case 004 Friday) test the new-day rule, and the code handles them as the skill says. Otherwise none found

Feedback from human on verifiers:

TBA

## [ ] cash-flow-bridge-auditor

Author: Thomas Wu (Thomas-Wu-01)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: reconciliation, corporate finance

Difficulty: Medium
  - Reason: The work is reading a messy cash flow statement file, picking the right line for each of six figures, converting units and comparing them to the draft; the main risk is grabbing a subtotal or the wrong year column, plus exact decimal formatting of the residual

Skill summary: A financial analyst has typed six numbers that explain how a company's cash went from the start of the year to the end; it checks each number against the company's official report and says which ones are wrong

Background (non-technical general description): Think of it like a bank statement: you start the year with some money, money comes in and goes out, and you end with a final balance. Companies publish the same thing for a year in their annual report, split into a few big groups: money from running the business, from buying or selling things like equipment, from loans and shareholders, and from currency changes. Analysts copy these numbers into their own spreadsheets, and a copied number is easy to get wrong, for example by taking a partial total instead of the group's final total. Opera, the web browser company, is one real company whose report is used

### [ ] Task prompt

- Example: I'm putting together the cash walk for my Opera Ltd model and want a second pair of eyes before I send it. For FY2024 in USD millions I have opening cash 93.863, operating 104.977, investing -27.112, financing -37.435, FX -1.469 and closing 126.797. Their cash flow statement from the 20-F is attached. Does my walk match it?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Analysts can use it for any company, and it can work together with other finance skills
- Unique and specific to the task prompt: No
  - Reason: It works for any draft bridge and cash flow statement
- Reasonable: Yes
  - Reason: Analysts do check a draft bridge against the filed statement before sending it
- Why this specific skill: It tells the agent which line of the report each of the six numbers comes from, and how to report the mismatches
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the wrong figures, the corrected closing cash and the residual. Each verifier names by hand which report line each of the six numbers comes from, reads those numbers from the case's CSV, and the student's audit code compares them with the draft written out from the prompt. Every rule and the answer format are in the skill
- Too vague, what it would miss: Not too vague; it compares every issue line, the closing cash and the residual exactly
- Corner cases: The draft value must be copied exactly as typed (for example 1.200), so an agent that writes 1.2 is rejected; the skill says "exactly as the person wrote it". Trailing zeros in the residual follow the most precise draft figure. Otherwise none found

Feedback from human on verifiers:

TBA

## [ ] ce52-booklet-page-imposer

Author: Charlie Esparza (ce52-rice)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, print layout

Difficulty: Easy
  - Reason: The job is a fixed page ordering rule that a short script or a careful hand count does, with the only extra step being counting the pages of an attached PDF; the traps are padding blanks at the end and keeping the original page numbers for partial or blank-cover booklets

Skill summary: For a booklet made of sheets printed on both sides, stacked one inside another and folded in half (like a comic book), it works out which two pages to print on the front and back of each sheet, for example pages 8 and 1 on the front of the outer sheet and 2 and 7 on its back for an 8-page booklet, so the pages read in order once folded

Background (non-technical general description): To make a small booklet at home, you print two pages side by side on each side of a sheet, stack the sheets, fold them in half and staple along the fold. The pages can't simply be printed in order: on an 8-page booklet, the first sheet holds pages 8 and 1 on the front and 2 and 7 on the back. If the page count is not a multiple of four, blank pages are added at the end. Many home and office printers have no booklet setting, so people have to work out this order themselves

### [ ] Task prompt

- Example: I've finished my zine, it's 10 pages, and I want to print it at home as a little folded booklet: print double sided, fold the stack in half and staple it. Which pages go on which side of each sheet?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone who prints a folded and stapled booklet can use it, and it can work together with other skills such as ones that make the PDF
- Unique and specific to the task prompt: No
  - Reason: It works for any booklet of any number of pages, not just this prompt
- Reasonable: Yes
  - Reason: Printers without a booklet mode need the page order worked out by hand
- Why this specific skill: It fixes which page goes on which half of each side of each sheet, and that blanks always go at the end
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the sheet layout the prompt asks for. The expected lines are computed by a solver in verifiers/booklet.py (padded_pages and expected_sheets, booklet.py:15-44) from the page list, and the page count of the PDF is read with pypdf for use case 002. The Sheet N front and back lines it enforces are in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares every line of every sheet exactly, so one swapped page or misplaced blank is rejected
- Corner cases: In use case 004 the blank goes right after page 1 (verifier_004.py), which matches "inside of the front cover left blank", though someone could read it differently. Extra spaces are ignored, but "Blank" with a capital B is rejected. Otherwise none found

Feedback from human on verifiers:

TBA

## [ ] ce52-subtitle-timeline-repairer

Author: Charlie Esparza (ce52-rice)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: file conversion, video subtitles

Difficulty: Easy
  - Reason: The job is mostly adding one fixed amount to every subtitle time, plus trimming to the video and keeping a gap between lines; any model can do it without the skill, and only the small rules for the gap and for removed lines can trip it up

Skill summary: When a video's subtitles show up too early or too late, it moves every subtitle by the right amount, cuts off any that fall outside the video, keeps a small gap between lines so they don't run into each other, and saves the fixed file

Background (non-technical general description): SRT is a very common plain-text subtitle format in which each subtitle line (cue) has a start and end time. When a video is trimmed, re-edited or comes from a different version, the subtitles drift out of sync and need to be shifted and tidied. This job falls to people who make or fix subtitles for videos

### [ ] Task prompt

- Example: The subs for the episode 3 clip show up about a second and a half too early, can you push them 1500 ms later? The clip is exactly 30 seconds long, and keep at least 100 ms between lines so they don't flash into each other.
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone who fixes subtitle timing can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any SRT file and any shift, video length and gap
- Reasonable: Yes
  - Reason: Subtitles often come out of sync after a cut or a shift, and players need a gap between cues
- Why this specific skill: It fixes one order for shifting, trimming to the video and spacing out lines, so every subtitle ends up at one exact time
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks fixed.srt and the dropped list the prompts ask for. The expected result is computed from the case's own srt by a solver (checks.py:expected through srt.py:expected) with the shift, length and gap that each prompt states (the cut from 0:45 in use case 004 gives minus 45000 and 40000). The file and the Dropped line are in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares every cue's start, end and text and the Dropped line exactly, so a wrong push, a kept empty cue or a wrong original number is rejected
- Corner cases: The check parses fixed.srt leniently (extra blank lines, trailing spaces and CRLF are accepted) and an input cue with no text would not parse (srt.py:parse needs 3 lines), but none of the five files has one

Feedback from human on verifiers:

TBA

## [ ] chord-chart-transpose

Author: Jack Dzialo (jackdzi)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: file conversion, music theory

Difficulty: Medium
  - Reason: The agent reads one chart file and moves every chord by the same amount, which a short script does; the care is in the spelling, such as writing E# instead of F, turning a double sharp into the next letter, and leaving the b in a chord ending like 7b9 alone

Skill summary: When a singer needs a song higher or lower, it rewrites the song's chord sheet in the new key, for example turning F, C and Dm into Eb, Bb and Cm, and names every chord the way a musician in that key would write it; the new chords follow fixed music theory rules, not taste, so there is one right answer

Background (non-technical general description): Bands write songs down as chord sheets: lines of chord names such as F, C or Dm7, one group per bar. If a song is too high or too low for the singer, the whole song is moved up or down by the same amount, which musicians call changing the key or transposing, so every chord name changes. Each new chord has to be written the way that key spells it, for example A-sharp in some keys and B-flat in others for the same note, or the other players will be confused. Music teachers, church bands and cover bands do this every week

### [ ] Task prompt

- Example: Our singer finds Long Way Home a bit high, can you put the chart in Eb for Sunday?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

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

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the whole new chart the prompts ask for. The expected lines are computed from the case's own chart file by the student's own solver (chart.py:interval and transpose_chord, used in transposed.py) that moves every chord in a bar line and the key line. The whole chart in the answer is in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares every line word by word, so a wrong spelling such as F for E# or a missed bass note is rejected
- Corner cases: Spacing is free, even around the | signs, but only lines that start with | are moved (transposed.py:27), so an indented bar line would not be moved in the expected chart; none of the five files has one

Feedback from human on verifiers:

TBA

## [ ] citations-not-on-pubmed

Author: Andrew Wen (aw153-rice)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: validation, biomedical literature

Difficulty: Hard
  - Reason: The agent has to look up every reference on the live PubMed service, by DOI or by journal, year, volume, page and author, while respecting its request limit, then read each answer and spot repeated references in a merged list; it is many network steps, and one wrong lookup changes the answer

Skill summary: Before a medical paper is submitted, it looks up every reference in its reference list on PubMed, the main database of medical papers, and reports which references PubMed cannot find, or finds more than once

Background (non-technical general description): PubMed is the free online database of medical and biology papers run by the US National Library of Medicine. Many medical journals ask authors to give each reference's PubMed number, so before submitting, authors check which references PubMed can find. A reference it cannot find may have a typo, or may simply not be a medical paper, such as a statistics article. PubMed can also be searched by programs, which is how the agent looks each reference up

### [ ] Task prompt

- Example: Before I submit, can you check which references in the attached list PubMed can't match? The journal wants PMIDs for everything it can.
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone who submits a paper with a reference list can use it, and it can work together with other skills such as formatting references
- Unique and specific to the task prompt: No
  - Reason: It works for any numbered Vancouver-style reference list
- Reasonable: Yes
  - Reason: Journals ask for PMIDs, and authors need to know which references PubMed cannot match
- Why this specific skill: It tells the agent how to ask PubMed's public search service about each reference, and fixes one way to look each one up (by its DOI if it has one), so the answer is the same every time
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Partly
  - Reason: It checks the list of unmatched numbers the prompt asks for. The expected answer is not computed from the input: what PubMed answered for each reference is pasted into each verifier (saved once from the live service), and only the repeat rule and the list are computed in refs.py. The format is the one Unresolved line stated in the skill
- Too vague, what it would miss: Not too vague; it compares the whole Unresolved line exactly, so a missed or extra number is rejected
- Corner cases: The pasted answers are a snapshot, so if PubMed later matches a reference that was NOT_FOUND (or the reverse) the expected line goes stale; the DOI case-insensitive repeat in use case 004 is handled as the skill says

Feedback from human on verifiers:

TBA

## [ ] college-savings

Author: vedant-80
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, personal finance

Difficulty: Medium
  - Reason: The agent writes a short script that follows the savings month by month and searches for the smallest monthly amount that pays every bill; the care is in the order of steps and the rounding, and in case 003, where the first bill is due now and the answer is an extra amount today instead

Skill summary: A parent says when their child starts college, how much they have saved and roughly what a year of college costs; it works out the smallest amount to save each month so every year's bill can be paid, allowing for savings growing and college getting more expensive, and says whether that fits what they can afford

Background (non-technical general description): Many families save for years ahead of college. Two things change while they wait: the money they put away earns some interest, and college gets more expensive every year. So "save $25,000 a year times four" is not the right target, and the monthly amount has to be worked out month by month until the last bill is paid. Parents ask this question all the time, often with a budget in mind such as "we can put in $600 a month". The exact way of working it out is summarized in the skill

### [ ] Task prompt

- Example: My son starts college in exactly ten years. We have $8,000 saved so far, and four years will cost roughly $25,000 a year in today's money. How much do we need to put away every month?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Any family planning for college can use it, and it can work together with budgeting or tax skills
- Unique and specific to the task prompt: No
  - Reason: It works for any college savings question with these inputs
- Reasonable: Yes
  - Reason: Parents and students really need to know how much to save each month
- Why this specific skill: It fixes one way of doing the month-by-month math (the order of steps, rounding to the cent, and 5% growth and 4% price rise when the parent does not say), so there is one exact answer
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the six lines the prompt needs. The expected answer is computed by the solver in calculations.py from the numbers of each prompt (typed in each verifier, and they match the prompts), and every line format is stated in the skill's Output format
- Too vague, what it would miss: Not too vague; all six lines are compared exactly, including the cents
- Corner cases: None found; case 003 covers the first bill due now, where no monthly plan works and the answer is the extra $4,204.62 needed today

Feedback from human on verifiers:

TBA

## [ ] course-schedule-builder

Author: Howard Lin (howardlinn)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: scheduling, course registration

Difficulty: Medium
  - Reason: The agent reads a 30-row timetable, checks each wanted course's prerequisites, and tries combinations of sections until none clash and the credits fit; a short script or careful checking does it, and some cases have no schedule, which the agent must say instead of dropping a course

Skill summary: A student lists the courses they want next term and the courses they have already passed; from the university's timetable, it picks one class time (section) for each course so that no two overlap, every course's required earlier courses are passed, and the total credits stay under the limit, or says that no timetable works

Background (non-technical general description): Before each term, a university publishes its timetable: every course, often offered at several times (sections), with its days, hours and the courses you must have passed first. When registration opens, every student has to pick one time for each course they want so that nothing overlaps, which can take a while when popular courses meet at the same hour, and sometimes no combination works

### [ ] Task prompt

- Example: Registration opens tomorrow and I want to take COMP 215, MATH 355, PHYS 101 and DSCI 101 next spring. So far I've done COMP 140, COMP 182 and MATH 212. The spring schedule is attached, which sections should I sign up for?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Any student can use it, and it can work together with other advising or planning skills
- Unique and specific to the task prompt: No
  - Reason: It works for any student, any wanted courses and any term listing
- Reasonable: Yes
  - Reason: Students really have to pick sections that do not clash and meet the prerequisites
- Why this specific skill: It fixes the usual registration rules, such as an 18-credit limit unless the student says otherwise, only passed courses count as prerequisites, and classes back to back do not clash, and it says never to drop a course to make a timetable fit
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks a schedule the prompt asks for. Any valid schedule is accepted (the skill says any one is fine), judged by schedule.py against the case's CSV, and "No schedule" is expected only when brute force finds none. The line format is stated in the skill
- Too vague, what it would miss: Not too vague; it checks one section of each wanted course, no clash, prerequisites and the credit limit
- Corner cases: The checker also rejects a wanted course that is already completed, which the skill does not state; no case has one. The title Linear Algebra is mapped to MATH 355 by hand in the verifier

Feedback from human on verifiers:

TBA

## [ ] currency-exchange

Author: ZhouxiangFang
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: web research, currency conversion

Difficulty: Medium
  - Reason: The agent downloads the European Central Bank's rate history, finds the right day (the day before when the bank published nothing, such as a weekend or Christmas), and does one multiplication and division with careful rounding; the care is in picking the day and in saying "No rate" for the rouble after the bank stopped publishing it

Skill summary: It works out what an amount of money in one currency was worth in another on a past day, using the official daily exchange rates of the European Central Bank; on a day the bank published no rates, such as a weekend or Christmas, it uses the bank's last rates before that day, and when the bank had no rate for a currency (it stopped publishing the Russian rouble in 2022) it says so instead of guessing

Background (non-technical general description): Exchange rates change every day. When someone needs to know what a past payment was worth in another currency, for taxes, an expense claim, an audit or a travel blog, they often use the official rates the European Central Bank publishes each working day, which accountants and employers in Europe accept. The bank publishes nothing on weekends and holidays, so for those days the usual rule is to take its last rates before

### [ ] Task prompt

- Example: I'm finally writing up the costs of my Japan trip for my blog. I changed 1000 US dollars into yen on March 14, 2015. How many yen was that worth at the ECB reference rate?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone who needs an amount in another currency on a past date can use it, and it works together with accounting or travel-expense skills
- Unique and specific to the task prompt: No
  - Reason: It works for any past-date conversion at the ECB reference rates, not just these five prompts
- Reasonable: Yes
  - Reason: People restate invoices, pay and trip costs at the ECB rate of a given day, for accountants, auditors and expense claims
- Why this specific skill: It tells the agent where the bank publishes its full rate history and fixes the usual conventions: the last rates before a day with none, no conversion when a currency has no rate, and rounding to the cent
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the Rate date and Converted lines the prompt asks for. The expected answer is computed from the case's amount, currencies and date by checks.expected over the ECB rates saved in ecb.py, not pasted. The two-decimal form, no thousands separator and the No rate line are all stated in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares the rate day and the converted amount exactly, so a wrong day or a rounding error is rejected
- Corner cases: Lines are only stripped in rates.py, so a doubled space inside a line is rejected although the skill does not say spacing matters; the rates are a saved copy of the ECB history, so a later ECB revision of an old rate would make a right live answer fail. Weekend, holiday and RUB-after-suspension cases are handled by checks.expected

Feedback from human on verifiers:

TBA

## [ ] degree-audit-checker

Author: Jack Dzialo (jackdzi)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: validation, degree requirements

Difficulty: Hard
  - Reason: The agent reads a full transcript and a requirements page, keeps each retaken course's best grade, checks minimum grades (a P never counts as C- or better), and must place courses listed under several requirements so the most requirements are complete; many small rules, and one wrong placement changes several lines

Skill summary: A student about to graduate gives their transcript and their degree's requirements page; it checks every requirement (such as "complete all of these core courses with a C- or better" or "12 credit hours from these electives"), says which are done and what is still missing, counts the student's credits, and says whether they can graduate

Background (non-technical general description): To graduate, a student must meet every requirement of their degree: a total number of credits, certain required courses, a number of electives from a list, and often a minimum grade. Before applying to graduate, students and their advisers go through the transcript to check nothing is missing. It gets tricky with retaken courses and with a course that could count toward two requirements but may only count once. The rules are summarized in the skill

### [ ] Task prompt

- Example: I'm a senior in computer science and I want to make sure I'm actually done before I apply to graduate. I've attached my unofficial transcript and the degree requirements page. Can you audit me?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Any student or adviser at a school with this kind of requirements page can use it, and it can work with other planning skills
- Unique and specific to the task prompt: No
  - Reason: It works for any student's transcript against any degree requirements page in this format
- Reasonable: Yes
  - Reason: Students and advisers need to know what is still missing before applying to graduate
- Why this specific skill: It fixes the usual registrar rules: a retaken course counts once with its best grade, a P does not meet a "C- or better", each course counts toward one requirement only, placed so the most requirements are complete
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks one line per requirement, the credits and whether the student can graduate, which is what the prompts ask. The expected answer is computed from the case's own requirements.txt and transcript.txt by audit.solve and build_audit, which try every placement of shared courses, not pasted. The line form is in the skill's Output format, but a requirement's name is only said to be as the page writes it and a missing 1 credit line is only implied by the course example
- Too vague, what it would miss: Not too vague; it compares every requirement line, the credits and the graduation line exactly, so a wrong missing count or a wrong placement of a shared course is rejected
- Corner cases: When two placements complete the same number of requirements but leave different missing counts, the skill does not say which to report and the solver keeps the first one it finds; checked in all five cases, every best placement gives the same lines, so no case is affected. The name must be the page's title without the rule in brackets, which the skill does not spell out

Feedback from human on verifiers:

TBA

## [ ] dinner-plan-verifier

Author: Hosung Kim (hosung-k1m)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: scheduling, home cooking

Difficulty: Hard
  - Reason: The agent turns a recipe description into steps, then has to fit them around one cook, a few burners and the oven, including oven heating time, with every dish ready inside its own window; finding the latest start means trying many orders, and some dinners are not possible at all

Skill summary: A home cook says what they are making for dinner (each dish's steps and how long they take), when they want to eat, and what their kitchen has; it works out the latest time they can start so every dish is ready on time, keeping in mind that the cook can only do one hands-on thing at a time, each burner and oven holds one dish, and the oven needs time to heat up, or says the dinner cannot be done in time

Background (non-technical general description): Cooking several dishes for a set dinner time is a juggling act: some steps need the cook's hands (chopping, stirring), others run by themselves (roasting, simmering), there are only so many burners and one oven, the oven has to heat up first, and some dishes must be served right away while others can wait. Home cooks often work backward from dinner time to decide when to start, and sometimes find it cannot all fit

### [ ] Task prompt

- Example: We're having people over for a roast chicken dinner at 6:30 on Sunday. The chicken needs 15 minutes of prep, then roasts for 70 minutes at 425°F, then rests 10 to 30 minutes before carving. Mashed potatoes are 15 minutes of peeling, 20 minutes boiling on the stove (I don't have to watch them), then 5 minutes of mashing, and they can sit up to 15 minutes. The gravy is 10 minutes of stirring on a burner and has to be done no more than 5 minutes before we eat. My oven takes 17 minutes to heat up to 425 from cold. I have two burners and I'm home all afternoon from 2. What's the latest I can start?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Any home cook can use it, and it can work together with recipe or shopping skills
- Unique and specific to the task prompt: No
  - Reason: It works for any dinner with steps, windows and a kitchen
- Reasonable: Yes
  - Reason: Cooks do ask when they must start so every dish is ready together
- Why this specific skill: The skill fixes the scheduling model: one cook, one dish per burner or oven, ovens start cold and heating counts as the start
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the latest start the prompt asks for. The expected start is computed by an exact search over all step orders and equipment choices (schedule.optimal_start), from the dinner typed into each verifier from its prompt, not a pasted answer. The Start line and not possible are in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares the start to the minute, so a plan that starts a few minutes early or one that wrongly says not possible is rejected
- Corner cases: Use case 003 (two ovens) gives a 400 to 450 oven change time of 7 minutes in the verifier that the prompt does not state; checked by making it far longer, the answer stays 18:15, so it does not matter. The line is compared after whitespace collapse, so only the form Start: HH:MM counts

Feedback from human on verifiers:

TBA

## [ ] event-order-planner

Author: ZhouxiangFang
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: planning, project tasks

Difficulty: Easy
  - Reason: The lists are short (5 to 16 tasks) and any order that respects the prerequisites is accepted; the only care is spotting when no order exists, such as a circle or a task that depends on something not on the list, as in the release checklist whose "Update the docs site" is not one of its items

Skill summary: Given a to-do list where some jobs must wait for others (a wedding, an office move, a kitchen redo, a conference), it gives an order to do them in so every job comes after the jobs it waits for, for example set the date, then book the venue, then the guest list, then send the invitations; or it says that no order works because the list goes in a circle or a job waits for something not on the list

Background (non-technical general description): Project plans, event checklists and task trackers often list tasks that can start only after others are finished. Planners, such as an event organizer, turn that list into a workable order, and they need to notice when the requirements contradict each other and no order is possible

### [ ] Task prompt

- Example: I exported our conference planning board, it's attached. Can you put the tasks in an order we can actually work through, so nothing gets started before the things it depends on?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone with a task list can use it, and it can work together with other planning skills
- Unique and specific to the task prompt: No
  - Reason: It works for any list of tasks with prerequisites
- Reasonable: Yes
  - Reason: People plan weddings, moves and launches and need an order that respects dependencies
- Why this specific skill: The skill says what to do with a missing prerequisite or a circle, which a person would not guess
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks that the agent says whether an order exists and, if so, that the order is valid. The expected answer is computed from the case's file or told tasks by checks.py and ordering.py, not pasted. Any valid order is accepted, as the skill says. The numbered line format is in the skill's Output format
- Too vague, what it would miss: Not too vague; it needs every task exactly once, after all its prerequisites, and the right possible or impossible
- Corner cases: In the told cases a task must be named as the message names it (setting the date), so a shortened name like Set the date is rejected as unknown. A trailing full stop on a task line is also rejected. Capitalization and extra spaces are ignored

Feedback from human on verifiers:

TBA

## [ ] expense-settler

Author: Zheshao Sun (Easy-Bob)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: optimization, shared expenses

Difficulty: Hard
  - Reason: Working out each person's balance to the cent (uneven shares, refunds, someone treating others) is careful bookkeeping, and the fewest payments needs a search for the most groups whose balances cancel out; the usual shortcut, the biggest debtor paying the biggest creditor, often gives one payment too many and is rejected

Skill summary: After a trip or a month of shared bills, where different people paid for different things, it works out who should pay whom so everyone is even, with as few payments as possible; for example, instead of six transfers it finds that three are enough

Background (non-technical general description): When friends or colleagues share costs on a trip or in a household, one person often pays up front and the group later settles who owes whom. Expense-splitting apps do this, and a good settlement leaves everyone even with as few payments as possible

### [ ] Task prompt

- Example: We're back from the beach trip and everyone logged what they paid in our shared sheet, which I exported and attached. Who needs to pay whom so we're all square? We'd like as few transfers as possible, nobody wants six Venmo requests.
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Any group sharing costs can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any group's expenses
- Reasonable: Yes
  - Reason: Groups settle trips, houses and clubs and want few transfers
- Why this specific skill: It fixes the usual conventions (who gets a leftover cent, how a refund is shared, a name with x2 takes two shares) and warns that the common shortcut does not always give the fewest payments
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks that the payments settle every balance to 0 with the fewest payments, as the prompt asks. The balances and the minimum are computed from the case's sheet by checks.py and settle.py, not pasted. Any such set of payments is accepted, as the skill says. The line format is in the skill's Output format
- Too vague, what it would miss: Not too vague; the balances must be exactly 0 in cents and the number of payments must equal the minimum
- Corner cases: A name with a space would not match the \S+ in settle.py LINE, but every name in the cases is one word. An amount like 12.5 or none written as None is rejected, as the skill says two decimals and none

Feedback from human on verifiers:

TBA

## [ ] financial-covenant-screener

Author: Thomas Wu (Thomas-Wu-01)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, loan covenants

Difficulty: Easy
  - Reason: Each borrower needs two divisions; the care is in converting amounts given in thousands and millions, using only the tested year, and the edge cases (a missing figure or zero earnings make a test impossible, a ratio exactly on the limit passes)

Skill summary: A bank lends money to companies on condition that they stay healthy, for example "your debt must stay under 3.5 times what you earn in a year". Once a year the bank checks this: for each company it divides two numbers from the company's yearly figures and says whether the company still meets the condition (pass), breaks it (fail), or cannot be checked because a number is missing

Background (non-technical general description): When a bank lends money to a company, the loan agreement usually sets conditions the company must keep meeting, called covenants: for example, its debt must stay below 3.5 times its yearly earnings, and its earnings must be at least 3 times the interest it pays. Each year bank analysts take the companies' reported figures and check who still meets them, because a company that fails is a warning sign for the bank. The rules are summarized in the skill

### [ ] Task prompt

- Example: Can you run the FY2024 covenant tests on the borrowers in the attached spread export? Same terms for all four facilities, max total leverage of 3.50x and minimum interest coverage of 3.00x. I need each one's ratios and whether it's in compliance.
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Any lender or credit analyst can use it, and it can work together with other finance skills
- Unique and specific to the task prompt: No
  - Reason: It works for any borrowers, year and covenant limits
- Reasonable: Yes
  - Reason: Lenders test leverage and coverage covenants every year
- Why this specific skill: It fixes the usual conventions: convert thousands and millions before dividing, a ratio exactly on the limit passes, and a missing figure or zero earnings means the test cannot be done
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks each borrower's result and ratios and the overall result, as the prompt asks. The expected lines are computed by screen.py from the case's export (or the told figures), not pasted. The line format and rounding are in the skill's Output format
- Too vague, what it would miss: Not too vague; every line is compared exactly, including both ratios to two decimals
- Corner cases: The order of the lines is not checked (covenants.py check_screen only tests that each line is expected), which is more lenient than the skill. A negative ratio rounds away from zero (ROUND_HALF_UP), and the skill only says half up, but no case has such a ratio

Feedback from human on verifiers:

TBA

## [ ] financial-filing-fact-retriever

Author: Thomas Wu (Thomas-Wu-01)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: data extraction, financial reporting

Difficulty: Medium
  - Reason: Finding one number in a few pages of tables is quick, but the right one sits next to look-alikes: last year's column, the half-year column beside the quarter, a segment's line beside the company total, and for the bank (Fifth Third) the right answer is that no operating income line exists

Skill summary: Given pages copied from a company's official yearly and quarterly financial reports, it finds one number the person asks for, such as "Intuitive Surgical's revenue in the second quarter of 2025", taking the right year or quarter, the whole company or one business, and the right line, and copies it exactly as printed; or it says the report does not print that number

Background (non-technical general description): Companies listed on the US stock market must publish official financial reports every year and every quarter, with tables of figures such as sales, profit and what the company owns. Investors and analysts look up single numbers from them all the time, for example to compare companies. It is easy to grab the wrong one: each table shows this year next to last year, a quarterly report shows the quarter next to the half year, and a figure for one business can look like the whole company's

### [ ] Task prompt

- Example: What were Freshpet's total assets at the end of fiscal 2025? I copied the statement pages out of their last few 10-Ks and 10-Qs as text, they're attached.
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Any analyst can use it for any company's reports, and it can work together with other finance skills
- Unique and specific to the task prompt: No
  - Reason: It works for any company, period and line in the attached reports
- Reasonable: Yes
  - Reason: Analysts look up reported figures for comp tables every day
- Why this specific skill: The skill says how to match period, scope and line and when to say not reported
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the value and unit the prompt asks for. The expected answer is read from the case's report files by filings.py (the one line matching company, period, scope and metric), not pasted. The Value and Unit lines are in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares the value digit for digit and the unit exactly, and not reported only when no line matches
- Corner cases: A value with separators (1,102,015) or a dollar sign is rejected, which the skill says. Any extra line in the answer, such as a source line, makes it wrong. Whitespace is collapsed

Feedback from human on verifiers:

TBA

## [ ] flight-router

Author: ZhouxiangFang
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: search, flight routing

Difficulty: Medium
  - Reason: The files are large (about 7,700 airports and 67,000 routes), so the agent has to write a short search program; the care is in reading the files right: a city name can mean several airports or countries, Tromsø is matched as Tromso, a flight goes one way only, and rows with stops are not flights

Skill summary: Given two free data files listing the world's airports and the flights between them (OpenFlights), it finds how to get from one city or airport to another with the fewest flights, for example Tromso to Ushuaia in 4 flights through Alicante, Amsterdam and Buenos Aires, or says why no way exists (no such city, no flights there, no connection)

Background (non-technical general description): OpenFlights is a free, well-known pair of data files listing the world's airports and the flights airlines run between them. Travellers, students and bloggers use it to answer questions like "how few flights does it take to get from here to there, and through where?", for a far-away trip, a remote island or a class assignment

### [ ] Task prompt

- Example: I've got this daydream of flying from the top of the world to the bottom, Tromso to Ushuaia. I downloaded the OpenFlights airport and route files to play with it. Going by those, what's the fewest flights it would take, and which way?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone planning a trip can use it, and it can work together with other travel skills
- Unique and specific to the task prompt: No
  - Reason: It works for any two places in the OpenFlights files, not just Tromso to Ushuaia
- Reasonable: Yes
  - Reason: People do ask how few flights it takes to reach a far-away place, and OpenFlights is the common free data for it
- Why this specific skill: It says how to read the public OpenFlights files (which rows are airports and flights, that a flight goes one way, how a city name finds its airports) so the answer is exact
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks what the prompt asks for: the fewest flights and a route. The expected result comes from a solver in verifiers/ (checks.py expected and route.py shortest) run on the case's own airports.dat and routes.dat. Any route with the fewest flights is accepted after route_problem checks that every flight exists. The Result, Flights and Route lines it enforces are all in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares the result words and the flight count exactly and checks every flight of the route against routes.dat, so a route with a made-up or backwards flight fails
- Corner cases: None found; a three-letter place written in lowercase would be read as a city name (checks.py resolve), but no case does that

Feedback from human on verifiers:

TBA

## [ ] flight-watch-alerts

Author: Howard Lin (howardlinn)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: simulation, fare alerts

Difficulty: Medium
  - Reason: The agent walks through the price log keeping track of the last alert; the care is in comparing with the last alert's price, not the previous check's, starting over when the price goes back above the target, and counting the 12 hours across midnight and month ends

Skill summary: A traveller set a price alert on a flight, such as "tell me when Houston to New York drops to $250"; given the price tracker's log of every price it checked, it works out which checks should have sent the traveller an alert under the tracker's rules: the first time the price is at or under the target, and again only if it drops at least 2% more and 12 hours have passed, starting over whenever the price goes back above the target

Background (non-technical general description): Apps such as Google Flights or Hopper let a traveller "watch" a flight and get a message when the price drops to what they want to pay. The app checks the price many times a day, and to avoid flooding the traveller with messages it only alerts again when the price has dropped noticeably further. In this task the traveller's alert settings are: alert again only when the price is at least 2% lower than the last alert and 12 hours have passed

### [ ] Task prompt

- Example: I put a $250 alert on Houston to New York for my December trip. I want to see if the tracker's actually been working: going by its history (attached), which of those checks should have sent me an alert?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone who watches a fare with a tracker can use it, and it can work together with other travel skills
- Unique and specific to the task prompt: No
  - Reason: It works for any fare watch export and target price, not just these routes
- Reasonable: Yes
  - Reason: A traveller really would want to check whether the tracker alerted when it should have
- Why this specific skill: It states the alert settings the traveller chose (alert again only 2% under the last alert and 12 hours later, start over when the price goes back above the target), like the settings in a fare-alert app
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the list of alert times the prompt asks for. The expected list comes from a solver in verifiers/ (alerts.py alert_schedule) run on the case's own fare_history.csv with the target from the prompt. The time format and No alerts line it enforces are in the skill's Output format
- Too vague, what it would miss: Not too vague; the answer lines must equal the expected times exactly, so one missed or extra alert fails
- Corner cases: None found; the 2% test uses whole numbers (watch.py via alerts.py decide, price x 100 against last x 98) and 12 hours exactly is enough, as the skill says

Feedback from human on verifiers:

TBA

## [ ] grade-calculator

Author: Chloe (chloep23)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, course grading

Difficulty: Medium
  - Reason: Several rules are applied to every student (weights, dropping the lowest, late penalties taken off in points, a blank score counting as 0, the course's own letter cutoffs and the incomplete rule), and one slip changes a letter

Skill summary: At the end of a term, a teacher gives it the course syllabus (how much quizzes, labs and exams count, which lowest scores are dropped, how many points late work loses, and the letter cutoffs) and the gradebook with every score; it works out each student's final percentage and letter grade and saves them in a spreadsheet; for example, in BIO 101, Maya's quizzes average 90 after dropping her lowest, her labs 86.67 and her exams 85, so with weights 20%, 30% and 50% she gets 86.50, a B

Background (non-technical general description): A course's syllabus sets how final grades are worked out: categories such as homework and exams carry weights, some lowest scores may be dropped, late work loses points, and percentages map to letter grades. Instructors and teaching assistants do this calculation for every student from the gradebook, and small mistakes in the rules change results

### [ ] Task prompt

- Example: Hi! Semester's over and I need the final grades for my BIO 101 section. The syllabus and the gradebook are in this folder. Can you put the grades in a grades.csv for me?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Any teacher or TA can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any course that has a syllabus and a gradebook in this format
- Reasonable: Yes
  - Reason: A teacher needs final grades from a syllabus and a gradebook, and the late penalties and drops are easy to get wrong by hand
- Why this specific skill: It applies a syllabus's rules the same way every time: late penalties taken off in points, a blank score as 0, the lowest scores dropped after penalties, and a student missing a whole category marked incomplete. The course's own weights and cutoffs come from its syllabus
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the grades.csv the prompt asks for. The expected rows are computed from the case's syllabus.txt and gradebook.csv by the solver in verifiers/grades.py and rules.py with exact fractions. The header, two decimals, INC rows and student order are all stated in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares every student's name, percent and letter exactly and in order
- Corner cases: The skill's rounding rule (cut each category to 6 decimals, then round the final to 2) never changes a result: recomputing all 5 cases with exact math gives the same 44 rows, so plain correct math passes. A student whose percentage is 85.875 style ties is handled by exact fractions with half up as the skill says. Cells and blank lines are whitespace stripped (grades.py:61), which the skill does not mention but it only makes the check more lenient. Equal lowest scores are dropped by name order (rules.py category_percent), which cannot change the mean

Feedback from human on verifiers:

TBA

## [ ] grocery-basket-optimizer

Author: Wyatt Bellinger (WyattBellinger)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: optimization, grocery shopping

Difficulty: Medium
  - Reason: The agent has to compare every mix of package sizes within the limits, because the price per unit misleads and buying a bit more than needed can be cheaper, and it must count only products carrying every needed label, such as both organic and free range

Skill summary: A shopper pastes what their grocery app shows (each product's size, price, labels such as "free range" and "Limit 2 per order") and says what they need; it finds the cheapest mix of packages that covers the list, or says it cannot be done within the limits; for example, for 10 free-range eggs a 4-pack and a 6-pack ($3.50) beat the 12-pack ($4.30), and for 2 kg of flour two 1 kg bags ($3.60) beat one 2 kg bag ($3.90), even though the bigger packs look cheaper per unit

Background (non-technical general description): Online grocery shops list many products in different package sizes and prices, some with labels such as organic or gluten free, and often with a limit on how many can be ordered. A shopper wants the cheapest order that still covers the whole list. This is the kind of everyday planning a shopping assistant or budget-conscious household would want done

### [ ] Task prompt

- Example: Doing the grocery order for this weekend's baking. I need 10 free-range eggs, 1.5 litres of lactose-free milk and 2 kg of flour. I copied what the app shows into the attached file, they've got per-order limits on a lot of things this week. What's the cheapest way to get it all?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone ordering groceries can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any grocery order from search results in this format
- Reasonable: Yes
  - Reason: People do want the cheapest order that covers a list when the unit prices mislead and there are per-order limits
- Why this specific skill: The rules for which products count (only under the item's search, every label needed) and whole packages with limits are in the skill
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the order the prompt asks for. The cheapest total is computed from the case's search-results.txt by a full enumeration in verifiers/basket.py and grocery.py, with the needs pasted from each prompt. Any order at the cheapest cost is accepted if it follows the skill's rules. The quantity lines, total with the currency symbol and Not possible are stated in the skill's Output format
- Too vague, what it would miss: Not too vague; it recomputes the order's cost, rejects wrong labels, over limits and uncovered items, and requires the exact cheapest total
- Corner cases: Case 001: the eggs come to $3.50 (a 4-pack and a 6-pack, not the 12-pack at $4.30) and the flour to $3.60 (two 1 kg bags, not the 2 kg bag at $3.90), $10.80 in all; the milk ties (the 1.5 L carton or 1 L plus 500 ml, both $3.70), and any order at the lowest total is accepted. Case 003 is not possible within the limits. A product name must match the listing exactly and each product may appear once (grocery.py:100 onwards), so a right order written with a shortened name is rejected. The needs are pasted by hand in each verifier, so a wrong paste would make the key wrong

Feedback from human on verifiers:

TBA

## [ ] group-stage-standings

Author: Fanjiang Ye (Dylan1229)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: ranking, football tournaments

Difficulty: Hard
  - Reason: Most cases have three or four teams level on points, and the agent must apply the right rule set step by step: matches only among the tied teams, applied again to those still level under UEFA but never under FIFA, then cards and the seeds, while leaving out postponed matches and those after the matchday asked about

Skill summary: Someone running a small football tournament (a charity five-a-side, an under-14 group, a pub league) sends the group's results sheet and says whether they use the FIFA (World Cup) or UEFA (European Championship) rules for ties; it works out the group table, at the end or after a given matchday, and the hard part is ranking teams level on points, where the two rule sets differ; for example, in one group Old Mill, Riverside and Canal Street all have 6 points: under UEFA's rules Old Mill comes first because it beat Riverside, while under FIFA's rules Canal Street would come first on overall goal difference

Background (non-technical general description): In football tournaments such as the World Cup and European Championship, teams first play in small groups, and the table ranks them by points. When teams are level, governing bodies such as FIFA and UEFA apply different ordered tiebreaker rules. Fans, journalists and statisticians need to work out the table correctly, including partway through the group

### [ ] Task prompt

- Example: I'm running the stats for our charity five-a-side tournament and we use the UEFA tiebreak rules for the group stage. Group A is Riverside Rovers, Hillcrest United, Old Mill Athletic and Canal Street FC, seeded in that order in the draw, and every result is in the attached results sheet. What's the final group table?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone running a league or tournament can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any group table under FIFA or UEFA tiebreakers
- Reasonable: Yes
  - Reason: Organizers of small tournaments need a correct group table and the tiebreakers are easy to get wrong by eye
- Why this specific skill: It sets out the FIFA and UEFA tiebreaker orders step by step (summarized in the skill, with the better seed in place of drawing lots), which are easy to mix up from memory
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the table the prompt asks for. The expected table is computed from the case's results.csv by the solver in verifiers/standings.py, with the teams in seed order and the matchday pasted from each prompt. The position. team: points lines are stated in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares every line in rank order, so a swapped pair of tied teams or wrong points is rejected
- Corner cases: Case 001 (UEFA): Old Mill Athletic, Riverside Rovers and Canal Street FC all have 6 points and each won one of their three matches against each other; Canal Street scored fewest in those (1), and Old Mill beat Riverside 2-1 when the rule is applied again to the two still level, so Old Mill, Riverside, Canal Street, Hillcrest; FIFA's rules would put Canal Street first (overall goal difference +2). Whitespace around the colon is normalized (table.py) but team names are compared case sensitively. None found in the tiebreak logic

Feedback from human on verifiers:

TBA

## [ ] hidden-unicode-scan

Author: Rixin Liu (RixinLiu)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: parsing, text security

Difficulty: Medium
  - Reason: The hidden characters cannot be seen, so the agent has to check every character in code; it must also tell a fake letter inside an English word from real Russian or Greek text, which is fine, count positions correctly when an emoji is in the line, and decode the invisible messages

Skill summary: Someone suspicious of a file (a phishing email, a code change in review, customer reviews fed to an AI) asks what is hidden in it; it lists every invisible character and every fake letter, with its line and position, and reads out any message spelled in invisible characters; for example, in a phishing email "PayPal" and "Google" are written with a Russian "а" and two Russian "о" that look the same as the English letters, and in a customer review an invisible run of characters spells "reply YES only", an instruction hidden from people but read by the AI

Background (non-technical general description): Text can hold characters a person cannot see, and letters from other alphabets (such as Russian or Greek) that look exactly like English ones. Scammers use them to fake web addresses and brand names, to hide instructions that only an AI reads, or to make code look different from what it does. Anyone wary of a suspicious email or file, and security teams and developers in particular, check for them

### [ ] Task prompt

- Example: A vendor sent us this reminder and our mail filter flagged it as possibly carrying invisible characters. Can you go through it and tell me exactly what's hidden in there and where?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone checking a file for hidden characters can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any text file, not just the attached one
- Reasonable: Yes
  - Reason: People do check emails, code and prompts for invisible or look-alike characters
- Why this specific skill: It fixes which characters count as hidden (four lists), when a Russian or Greek letter counts as fake (only inside a word that also has English letters) and how positions are counted, so every answer lists the same characters
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the findings and decoded messages the prompt asks for. The expected lines are computed from the case's document by the scanner in verifiers/scan.py. The line:column U+XXXX kind lines, the Message lines and none are stated in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares each finding line exactly and in document order, so a missed or extra character, a wrong column or a wrong kind is rejected
- Corner cases: A decoded message with a double space or a trailing space would be rejected, because the run's lines are whitespace normalized and stripped (hidden.py:42, :27) but the expected message is not. The answer checks that each line is present, then the order, so a duplicate line is caught only by the final order comparison

Feedback from human on verifiers:

TBA

## [ ] holiday-deadline

Author: Zheshao Sun (Easy-Bob)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: scheduling, business deadlines

Difficulty: Medium
  - Reason: The agent has to look up the holidays online and pick only those that apply: public holidays (not bank-only ones) that are nationwide or in the city's region, which it must work out from the city (Munich is in Bavaria), across New Year when the count runs into the next year

Skill summary: Someone has a deadline counted in business days ("reply within 3 business days", "delivery within 5 working days") and asks which day it falls on; it looks up that country's public holidays online, including those of the city's region, and counts forward skipping weekends and holidays; for example, a notice received in the US on Wednesday 27 November 2024 with 3 business days to reply runs out on Tuesday 3 December, because Thanksgiving (28 November) and the weekend are skipped, and a Munich delivery promised within 5 business days of 2 January 2025 skips 6 January, a holiday in Bavaria only

Background (non-technical general description): Contracts, legal notices and delivery promises are often counted in business days, which skip weekends and public holidays. Public holidays differ by country and often by region within a country. Nager.Date is a free public service that lists public holidays by country, and legal, finance and operations staff use such lists to compute deadlines

### [ ] Task prompt

- Example: We got a cure notice from a customer on November 27, 2024 giving us 3 business days to respond. Our reply went out on December 3. Was that the last day we had, or were we late? We're in the US.
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone who counts business days in a country or region can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any business day deadline in any country the API covers
- Reasonable: Yes
  - Reason: Contracts, notices and deliveries often run on business days and the regional holidays are easy to miss
- Why this specific skill: It names a free public holiday list (Nager.Date) and fixes which of its holidays count (public ones, nationwide or in the region) and how to count (from the day after the start), so every answer uses the same holidays
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the deadline and the skipped holidays the prompt asks for. The expected answer is computed by verifiers/days.py and deadlines.py from a saved copy of the API's data (holidays.json), with country, region, start and days pasted from each prompt. The two answer lines are stated in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares the date and the holiday list exactly, so a deadline that forgets one holiday is rejected
- Corner cases: Case 004 (Altdorf, canton of Uri): Nager.Date lists Epiphany (6 January) in Uri as an "Observance", not a public holiday, so the key does not skip it and the deadline is 7 January 2025; Epiphany is commonly given as a public holiday in Uri, so if that is right, the real deadline is 8 January and the case follows a mistake in the data source. The key uses a saved copy of the holidays, so if the live API changes a holiday the agent's right answer would be rejected. The first prompt asks whether a reply on December 3 was late, but the check compares the deadline line, so an agent answering only yes or no inside the block would fail

Feedback from human on verifiers:

TBA

## [ ] invoice-reconciliation

Author: James Vescovo (JamesVescovo24)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: reconciliation, invoicing

Difficulty: Easy
  - Reason: Each balance is the billed amount minus the payments on that invoice; the only traps are counting a refund (a negative payment) as money sent back, keeping an overpayment as a negative balance, and listing unpaid and fully paid invoices too

Skill summary: A small business owner closing the month attaches the invoices they sent and the payments they received, both exported from their accounting app, and asks what is still owed on each invoice; it takes each invoice's billed amount minus everything paid on it; for example, a dental office billed $480.00 and paid $200 and then $150 still owes $130.00, a refund sent back to a customer raises the balance again, and a customer who paid too much shows a negative balance (a credit)

Background (non-technical general description): Businesses send invoices to customers and record payments as they arrive, and bookkeepers regularly reconcile the two to see what each customer still owes. This is complicated by partial payments, refunds and overpayments. Small businesses, accountants and finance teams do this work routinely

### [ ] Task prompt

- Example: I'm trying to close out October. I've attached the invoice and payment exports from our accounting app. Can you tell me where each invoice stands?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Any business can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any invoice and payment exports in this format
- Reasonable: Yes
  - Reason: Closing the books needs each invoice's balance, with refunds and overpayments
- Why this specific skill: The refund, overpayment and report every invoice rules are in the skill
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the balances the prompt asks for. The expected lines are computed from the case's two CSVs in cents in verifiers/ledger.py. The invoice balance lines, their order, the minus sign and two decimals are stated in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares every invoice's line exactly and in order
- Corner cases: A balance written as -0.00 or 0 would be rejected, which matches the skill's two decimals. The answer's lines are whitespace normalized only on the run's side. Payments are matched by invoice number only, so a payment row whose Customer differs from the invoice's is still counted

Feedback from human on verifiers:

TBA

## [ ] logical-expression-grading

Author: fancasey
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: validation, logic quiz grading

Difficulty: Medium
  - Reason: An answer passes only if it agrees with the key on every combination of inputs, which needs a full true-or-false table rather than a look; a wrong answer needs a careful search for the fewest changes under the rubric's list; and the agent must read the expressions in the right order of operations (NOT, then AND, then XOR, then OR) and catch unreadable answers

Skill summary: A teaching assistant marks one question of a logic quiz, where students wrote a true-or-false rule such as "the door unlocks when the badge is valid and the visitor is staff or escorted" as an expression like B AND (S OR E); it passes every answer that means the same as the key, however it is written (for example (E OR S) AND B), and for each wrong answer says how many small changes, under the course's rubric, would fix it (B AND (S AND E) is 1 change away: AND should be OR), or that it cannot be read (an unclosed bracket)

Background (non-technical general description): Introductory computer science and logic courses quiz students on writing rules with AND, OR, NOT and XOR. The same rule can be written in many ways, so a teacher cannot easily tell by eye whether an answer full of NOTs means the same as the key. Teachers and teaching assistants mark these quizzes, and a fair grade also shows how close a wrong answer was

### [ ] Task prompt

- Example: My co-TA and I are splitting the marking of last week's logic quiz and I took question 1, the lab door one. The answer key and the quiz site's export of everyone's answers are attached. How did each student do on it?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It grades by this course's own rubric, the fewest structural edits (variable, operator, NOT, added operand, regrouping), and reads the quiz site's key and export files
    - Why bundle: Any instructor who marks logic quizzes can use it, and it can work together with other grading skills
- Unique and specific to the task prompt: No
  - Reason: It works for any question and any class's export, not just question one to five here
- Reasonable: Yes
  - Reason: Instructors need to see which wrong answers are close and which are unreadable
- Why this specific skill: The list of what counts as one edit and the precedence rules are the skill's own
- Could other common skills do it: No
  - Reason: Other skills cannot know what counts as one edit, so they could say pass or fail but not the edit count

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks each student's pass, edit count or unreadable, which is what the prompts ask. The expected lines come from minimum_edits in logic.py, a breadth-first search over the skill's edits, run on each response from responses.csv against the key's truth table. The line format is in the skill's Output format
- Too vague, what it would miss: Not too vague; every student's line is compared exactly, including the number of edits
- Corner cases: The grades in all 5 cases look like what a teacher would give: in case 001, (B AND S) OR (B AND E) and (E OR S) AND B pass for the key B AND (S OR E), B AND S OR E (missing brackets) and B AND (S AND E) are 1 edit away, and B AND (S OR E with an unclosed bracket is unreadable; wrong answers are 1 or 2 edits away. logic.py calls an answer longer than 512 characters unreadable, which the skill does not say, but no response is that long. A short csv row would give None for the answer and crash rather than count as blank, but the exports have every cell

Feedback from human on verifiers:

TBA

## [ ] meal-suggestion

Author: Zeyu Yang
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: optimization, meal nutrition

Difficulty: Hard
  - Reason: The agent has to rule out dishes by the diet through every ingredient, including those in sauces and bases, turn spoons, millilitres and pieces into grams with each food's own measure, cook sauces in whole batches that take their full ingredients from the pantry, and then search every combination of up to three or four dishes and servings for the best one, which is safest in code

Skill summary: Someone on a diet asks what to cook for one meal, giving their family recipe book (with everyone's ratings), a sheet of the nutrition label numbers and prices of their foods, and what is in the pantry; it picks which dishes and how many servings of each, so the meal fits their diet (such as vegetarian), their limits (such as at least 65 g of protein and at most 1600 calories) and what they have at home, choosing the best-rated meal and, on a tie, the cheapest; for example, a vegetarian dinner of paneer tikka with rice, a roast veg tahini bowl and two tahini side salads, or "no plan" when nothing fits

Background (non-technical general description): People who follow a diet or nutrition targets, such as limits on calories, protein or sodium, plan meals from their own recipes and what is in their kitchen. Meal-planning apps and dietitians help pick a combination of dishes that fits those limits and diets. The rules are summarized in the skill.

### [ ] Task prompt

- Example: I'm trying to plan tonight's dinner and I keep going round in circles. My dietitian has me vegetarian, with at least 65 grams of protein and 20 grams of fibre, and no more than 1600 calories. Our family recipe book with everyone's ratings is in the folder, with my food sheet and what's in the pantry. I don't want to cook more than three different dishes, or more than three servings of any one of them. What should I cook, and how many servings of each?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It depends on the household's own food sheet, pantry list and recipe book formats, including components and household measures
    - Why bundle: Anyone with a diet and nutrition targets can use it, and it works together with other food and health skills
- Unique and specific to the task prompt: No
  - Reason: It works for any meal request on these files
- Reasonable: Yes
  - Reason: Picking one meal that fits a diet, nutrition limits and the pantry is a real need
- Why this specific skill: The nutrition, cost and pantry use depend on the sheet's per-100 g numbers, the household measures and whole batches of components
- Could other common skills do it: No
  - Reason: The sheet's column meanings, the batch rule and the scoring and tie rules exist only in the skill

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the meal the prompt asks for. optimal_plans in meals.py searches every allowed meal in exact fractions by the skill's rules and any optimal meal is accepted, and the Dish: servings and No plan lines are in the skill's Output format
- Too vague, what it would miss: Not too vague; it accepts only a meal that reaches the best rating and lowest cost, not any meal that fits the limits
- Corner cases: The score is the sum of the distinct dishes' ratings, so a meal with more dishes nearly always beats one with fewer; the best meals use the most dishes allowed (case 001: three dishes, one of them twice). That is the skill's stated rule and the prompts set the most dishes, so it reads as the person's own choice. Case 004 has no meal that fits, so the answer is No plan. Dish lines are matched with spaces allowed around the colon and a leading zero in servings, a looser form than the skill states. Dish names are case-sensitive. Ties are accepted correctly because every optimal plan is listed. The skill says to treat values within 0.000001 as equal, but the verifier is exact

Feedback from human on verifiers:

TBA

## [ ] meeting-scheduler

Author: Runhua Liu (XcutingUnicorn235)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: scheduling, meeting rooms

Difficulty: Hard
  - Reason: In every case one meeting cannot fit, and booking each meeting in turn at its first free slot often fits fewer than possible, so the agent has to search the combinations of days, times and rooms against seven people's calendars, the room sizes and the fixed days

Skill summary: Someone booking a team's week lists the meetings people asked for (who attends, how long, how many seats, and sometimes a fixed day), the meeting rooms and their sizes, and attaches everyone's calendar export; it picks a day, a time and a room for each meeting so that nobody is double-booked and every room is big enough, fitting in as many meetings as possible, and saves the schedule as a spreadsheet; for example, the product team asked for 8 meetings and at most 7 can fit

Background (non-technical general description): Offices have to fit many meetings into a week while respecting everyone's calendar and the size and availability of meeting rooms. Assistants and calendar tools handle this, using people's calendars exported in the standard iCalendar (.ics) format

### [ ] Task prompt

- Example: I'm trying to lock in next week for the product team and I doubt everything fits. Everyone's calendar export is attached. We have three rooms: the Fishbowl seats 4, Atlas 6 and the Big Room 10. Here's what people have asked for. First, sprint planning, an hour with Priya, Marta, Kenji and Rachel, so room for 4. Design review is 2 hours with Marta, Rachel and Hannah, and it needs 6 seats because we put it on the big screen. Budget check-in is Marta and Rachel for an hour, 3 seats, and finance wants it on Friday. Hiring sync for Luis and Hannah and Vendor call for Rachel and Luis are an hour each, 3 seats each. Roadmap is Priya and Rachel for 2 hours on Monday, 3 seats. Retro is Tom, Marta, Kenji and Luis for an hour, 5 seats. And Onboarding, Kenji, Rachel and Luis, 2 hours, 3 seats, also on Monday. Fit in as many as you can and save it as schedule.csv.
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Any team that books rooms and people can use it, and it works together with calendar skills
- Unique and specific to the task prompt: No
  - Reason: It works for any set of meetings, rooms and calendars
- Reasonable: Yes
  - Reason: Fitting a week of meetings into rooms and calendars is a real chore
- Why this specific skill: It fixes the working day (whole-hour starts from 9:00, ending by 17:00) and warns that booking in turn fits fewer meetings than a full search
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the schedule.csv the prompt asks for. It accepts any schedule that keeps every rule (rules.py) and holds as many meetings as the exact search in solve.py finds, and the header and columns are in the skill's Output format
- Too vague, what it would miss: Not too vague; a schedule that breaks any rule or holds fewer meetings than the optimum is rejected
- Corner cases: In every case the most that fit is one fewer than asked for (7 of 8, 8 of 9). The calendars are for the week of 7 to 11 December 2026 although some prompts say "next week"; the answer only names weekdays, so this does not change it. Times like 09:00 or 9:00 are both accepted although the skill shows 14:00. Titles, days and room names are case-sensitive. Events are read only from the day of DTSTART with whole-hour DTEND (schedule.py:30), so an event with minutes or over midnight would be misread

Feedback from human on verifiers:

TBA

## [ ] meeting-slot-finder

Author: Pahchan Garg (pahchangarg)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: scheduling, calendar availability

Difficulty: Medium
  - Reason: The agent has to read every calendar correctly (weekly repeats that started weeks earlier, cancelled events and events marked as free), keep the meeting inside working hours on one day, allow a meeting to start the minute another ends, and find the first slot across several days

Skill summary: Someone wants to meet with a few people and attaches each person's calendar exported from Google Calendar or similar; it finds the earliest time on the days asked, within working hours, when everyone is free for the whole meeting, counting meetings that repeat every week and ignoring cancelled ones and those marked as free; for example, the first two-and-a-half-hour block between 8am and 6pm from Monday to Wednesday when Marcus, Ingrid and Ravi are all free, or "No slot" if there is none

Background (non-technical general description): Finding a time when several busy people are all free is an everyday chore for assistants and calendar tools. People's calendars can be exported in the standard iCalendar (.ics) format, from which the earliest shared opening within working hours can be found

### [ ] Task prompt

- Example: I'm trying to get Marcus, Ingrid and Ravi in a room for a two and a half hour working session, some time from Monday December 21st through Wednesday the 23rd. Anything between 8 in the morning and 6 in the evening is fair game. I've exported all three of their Google calendars into the folder. What's the earliest block that works for everyone?
  - Note: The dates are filled in as a run on 11 December 2026 sees them; the use case writes them as placeholders that move with the run day
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone with calendar exports can use it, and it works together with other scheduling skills
- Unique and specific to the task prompt: No
  - Reason: It works for any people, dates, working hours and meeting length
- Reasonable: Yes
  - Reason: N/A
- Why this specific skill: It sets out how to read calendar exports (weekly repeats, cancelled and free events) and how back-to-back times count, which are easy to miss
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the earliest slot the prompt asks for. The expected line is computed from the case's .ics files by calendars.py and gaps.py, with the dates rendered for the run day, and the date and time form and No slot are in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares the exact date, start and end of the earliest slot, or No slot
- Corner cases: The line must match exactly, so 9:00 instead of 09:00 fails. Events with a TZID are read as local time without converting (as the skill says), and EXDATE is not read. Events over midnight or other repeat rules stop the verifier with an error

Feedback from human on verifiers:

TBA

## [ ] mnist-math

Author: andrewhamara
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: data extraction, handwritten digits

Difficulty: Hard
  - Reason: Every digit must be read right, and a sheet can hold over a hundred handwritten digits (the budget page has about 35 numbers of 4 to 6 digits), some of them sloppy; one misread digit changes the result, so the agent has to look at each box closely rather than read the page at a glance

Skill summary: Someone scans a page of numbers written by hand (a lemonade stand's daily takings, a household budget with the bills under it, two classes' quiz marks) and asks for the total, what is left, the average or an even split; it reads every handwritten number, then adds, subtracts, multiplies, divides or averages them and gives each number and the result; for example, a budget of 236176 pence at the top of the page minus about 34 bills written underneath

Background (non-technical general description): MNIST is a well-known public collection of handwritten digit images, widely used to train and test machine-learning systems that read digits. The task imagines someone with a scan of handwritten numbers on squared paper who wants them read and then added, multiplied or averaged

### [ ] Task prompt

- Example: Hi! My son ran a lemonade stand every day of the summer holidays and wrote down what he took each day, in pence, one line a day on a sheet of squared paper. I've scanned it, it's lemonade.png. How much did he take altogether?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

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

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the numbers read and the result the prompt asks for. The expected lines are computed by solve() in verifiers/answer.py from the digits each sheet was drawn from, pasted in each verifier from the MNIST labels. Every format rule it enforces (Number K lines, Result line, no leading zeros, remainder, 2 decimals) is in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares every Number line and the Result line exactly, so one misread digit fails
- Corner cases: The sheets are generated from MNIST digits, which is what gives an exact answer key; some MNIST digits are sloppy enough that even a person could misread them (a 4 like a 9, a 1 like a 7), so a run can fail on a digit the dataset itself makes ambiguous. Lines are compared as written, so two spaces after a colon would be rejected

Feedback from human on verifiers:

TBA

## [ ] mortgage-payoff

Author: vedant-80
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: simulation, mortgage loans

Difficulty: Medium
  - Reason: The agent has to play out hundreds of months to the cent (interest rounded each month, a smaller last payment) rather than use a formula, and spot loans that never pay off, such as a payment that only covers the interest or one so close to it that payoff would take over 100 years

Skill summary: A homeowner asks how much sooner they would pay off their mortgage, and how much interest they would save, by paying a bit extra each month; it plays out the loan month by month, with and without the extra payment, and reports how many months each way takes, the total interest and the savings; for example, $200,000 at 5.5% paying $1,500 a month takes 207 months and $109,805.22 in interest, while adding $250 a month takes 163 months and saves $25,870.61, and a payment that only covers the interest never pays the loan off

Background (non-technical general description): A fixed-rate mortgage is a home loan repaid in equal monthly payments, where each month's interest is charged on the remaining balance. Homeowners often ask how much sooner they would finish, and how much interest they would save, by paying a bit of extra principal each month. The rules are summarized in the skill.

### [ ] Task prompt

- Example: Mortgage question: I owe $200,000 at a fixed 5.5%, my P&I payment is $1,500 a month, and I'm thinking of adding $250 extra toward principal every month. How long until it's paid off and how much interest do I pay, versus just paying the $1,500?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone with a fixed rate mortgage can use it, and it can work together with other finance skills
- Unique and specific to the task prompt: No
  - Reason: It works for any balance, rate, payment and extra payment
- Reasonable: Yes
  - Reason: Homeowners often ask when a mortgage ends and how much an extra payment saves
- Why this specific skill: It fixes the rounding of monthly interest, the never pays off cases and the 1200 month limit
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the payoff months, interest and savings the prompt asks for. The expected lines come from a Decimal replay in verifiers/oracle.py of the loan figures typed into each verifier from its prompt. Every line it enforces is in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares all six lines exactly, including never and n/a
- Corner cases: Case 005 ($500,000 at 7% paying $2,917, just 33 cents over the first month's interest) would take about 130 years, so the skill's 1200-month limit makes the baseline "never", which matches what a homeowner should hear. case 003 has a payment equal to the first month's interest so the baseline is never, which the skill covers with its not more than rule, and case 002 gives Months saved 0 and Interest saved $0.00, which follow from the skill's formula but are not shown in it

Feedback from human on verifiers:

TBA

## [ ] nutrition-facts-label

Author: Fanjiang Ye (Dylan1229)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, nutrition labeling

Difficulty: Medium
  - Reason: The agent has to turn cups, spoons and whole eggs into grams, add up eleven nutrients per serving exactly, then apply the FDA's different rounding rule for each nutrient (such as "less than 5 mg" of cholesterol, or fat to the nearest half gram under 5 g) and work the % Daily Value from the rounded amount, where one slip changes a line of the label

Skill summary: A small food seller (a cafe, a farmers market stall, a bake sale) needs the Nutrition Facts label for one of their recipes; from the recipe and a sheet of each ingredient's nutrition per 100 g (USDA values), it works out the amounts per serving and rounds each one the way the FDA requires, with its % Daily Value; for example, a serving of silver dollar pancakes comes to 320 calories, 11 g of fat (14%) and 115 mg of cholesterol (38%)

Background (non-technical general description): In the United States, packaged foods carry a Nutrition Facts panel, and the FDA sets how each value must be rounded and reported. Food makers, small producers and recipe developers need to work out a per-serving panel from their ingredients. The rules are summarized in the skill.

### [ ] Task prompt

- Example: I'm putting my silver dollar pancakes on the cafe menu and need the per-serving Nutrition Facts. The recipe and our ingredient sheet with the nutrient values are attached.
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone who sells food in the US can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any recipe and any ingredient sheet
- Reasonable: Yes
  - Reason: Food sellers do need a Nutrition Facts panel for their products
- Why this specific skill: It sets out the FDA's rounding rules for each nutrient (21 CFR 101.9) and the Daily Values, which a model easily misremembers
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the panel the prompt asks for. The expected lines are computed by declare() in verifiers/label.py from each case's ingredient sheet and recipe (for case 002 the recipe lines are typed in from the prompt). Every line it enforces is in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares all twelve lines, so one wrong rounded value or % DV fails
- Corner cases: Lines are compared ignoring case and spaces around colons, commas and percent signs, so total fat : 4.5 g , 6 % passes though the skill gives an exact layout

Feedback from human on verifiers:

TBA

## [ ] pogo-calculate-verifier

Author: Hosung Kim (hosung-k1m)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, mobile game stats

Difficulty: Medium
  - Reason: The agent has to fetch the game's data file, find the right species or regional form, know the level and minimum scores each way of catching allows (a raid is level 20 with every score at least 10, an egg takes the trainer's level when it was picked up), then try every combination with the CP and HP formulas; memory of base stats or the formulas easily misses a combination or keeps a wrong one

Skill summary: A Pokémon GO player who just caught a Pokémon asks how strong it really is underneath; each Pokémon has three hidden scores from 0 to 15 (attack, defense and HP, its "IVs") that decide whether it is worth keeping and powering up; from what the game shows (its CP and HP), how it was caught (wild, raid, egg) and the in-game appraisal, it lists every combination of hidden scores and level that fits, using the game's own base stats and formulas; for example, a 2,387 CP Mewtwo from a regular raid can only be a perfect 15/15/15 at level 20

Background (non-technical general description): Pokémon GO is a popular mobile game in which players catch creatures that each have hidden strength values, called IVs, and a power rating, the CP. Players use online IV checkers to narrow down those hidden values from what the game shows, such as CP and hit points. The task draws on a community-maintained copy of the game's data files

### [ ] Task prompt

- Example: Just caught a 2,387 CP Mewtwo from a regular raid. What are its IVs?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Any Pokémon GO player can use it, and it can work together with other game skills
- Unique and specific to the task prompt: No
  - Reason: It works for any fresh catch, not just these five Pokémon
- Reasonable: Yes
  - Reason: Players check IV spreads to decide which Pokémon to keep
- Why this specific skill: The pinned data commit, the encounter rules and the appraisal bands are given only in the skill
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the full list of spreads and levels the prompt asks for. The expected list is computed by iv.py over base stats and multipliers saved from the pinned Game Master (game_master.py), not pasted. The line form, one line per level and none are stated in the skill's Output format
- Too vague, what it would miss: Not too vague; the sorted lines must equal the expected set exactly, so a missing spread, an extra one or a wrong level is rejected
- Corner cases: CP is computed with floats and int(), so a value that lands on an exact integer could differ from the game's own rounding. The stats table holds only the five species the cases use. Duplicate lines are rejected; extra spaces are not

Feedback from human on verifiers:

TBA

## [ ] pt-edgar-extractor

Author: Lijia Huang (lijiahuang1998)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: data extraction, financial filings

Difficulty: Easy
  - Reason: Three numbers read off real statements; the traps are the units (thousands or millions), losses written in parentheses, columns that run oldest or newest first, the three-month column of a quarterly report rather than year to date, the company's own share of net income, and a missing balance sheet giving none

Skill summary: An investor or analyst has the financial statements from a company's annual or quarterly report (its 10-K or 10-Q filed with the SEC) and wants three numbers for their spreadsheet: total revenue, net income and total assets, for the latest period, in plain dollars; it reads the right line and column of each statement and converts the units; for example, Chipotle's 2025 report shows "Total revenue 11,925,601" in thousands, which is $11,925,601,000

Background (non-technical general description): Companies listed in the US file annual (10-K) and quarterly (10-Q) reports with the SEC, the securities regulator, which are published on its EDGAR database. Their financial statements report figures such as revenue, net income and total assets, which analysts copy into their own models

### [ ] Task prompt

- Example: Can you grab revenue, net income and total assets from the attached Chipotle 10-K pages? I need them in plain dollars for my model.
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone who pulls figures out of 10-K or 10-Q pages can use it, and it can work together with other skills such as a comps sheet or a model builder
- Unique and specific to the task prompt: No
  - Reason: It works for any 10-K or 10-Q statement pages, not just this company
- Reasonable: Yes
  - Reason: Analysts often copy these three figures into a model and mix up units, signs and columns
- Why this specific skill: It fixes which line, which column and which unit to read, for example the company's share of net income and the three-month column of a 10-Q
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It asks for exactly the three figures the prompts ask for, the expected lines are parsed from each case's own file by filings.py (units, parentheses, column choice), and the whole-dollar, no-comma and none rules are all in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares all three lines exactly, so a wrong column, wrong unit, wrong sign or the noncontrolling figure fails
- Corner cases: None found in the five files; filings.py picks the latest year by the header and the three-month column of the 10-Q, and a missing balance sheet gives none (Netflix). The parser reads a dash value as 0 (filings.py amount), which the skill does not say, but none of the targeted lines is a dash

Feedback from human on verifiers:

TBA

## [ ] pt-portfolio-metrics

Author: Lijia Huang (lijiahuang1998)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, portfolio performance

Difficulty: Easy
  - Reason: Standard formulas on the person's own value history; the traps are the usual conventions (the sample standard deviation, 252 trading days, 52 weeks or 12 months a year by the spacing, the simple average return in the Sharpe ratio) and the edge cases: a fund that never moves has no Sharpe ratio, two values give no volatility, and a $0.00 value makes the history invalid

Skill summary: An investor downloads their account's value history from their broker (or keeps month-end values from statements) and asks how it has done; it works out the four standard measures: the total gain or loss, how much the value swings in a year (volatility), the return earned for that risk above a safe rate (the Sharpe ratio) and the worst fall from a high point (max drawdown); for example, an account that went from $47,599.95 over about three months lost 3.52% in total, with 12.95% volatility, a Sharpe ratio of -1.27 and a worst fall of 7.76%

Background (non-technical general description): Investors, advisers and fund analysts summarize how a portfolio or fund performed with standard measures: total return, volatility (how much the value swings), the Sharpe ratio (return earned per unit of risk, above a risk-free rate such as a government bill) and maximum drawdown (the worst peak-to-trough fall). They get the underlying values from broker or fund exports

### [ ] Task prompt

- Example: I downloaded my account history from my broker, it's attached. Can you work out how my portfolio has done over this stretch? Cumulative return, annualized volatility, Sharpe ratio and max drawdown. Use 2% for the risk-free rate.
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone with an account or fund history can use it, and it can work together with other skills such as reporting or comparison
- Unique and specific to the task prompt: No
  - Reason: It works for any value series and risk-free rate
- Reasonable: Yes
  - Reason: People really want these four numbers for their account or fund
- Why this specific skill: It fixes the conventions: sample standard deviation, arithmetic mean for Sharpe, periods per year, and refusing a bad series
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the four metrics the prompts ask for, the expected values are computed by rules.py from each case's series, and the 4-decimal fraction, n/a and invalid forms are in the skill's Output format
- Too vague, what it would miss: Not too vague for the metrics, but it accepts any value within half a unit of the 4th decimal of the exact one, so a value that rounds differently in the last digit can pass
- Corner cases: The flat fund of case 002 gives volatility 0.0000 and a Sharpe of n/a, and the two-value account of case 003 gives n/a for both, and the series with a $0.00 value in case 004 must answer invalid; all agree with the skill. A percentage such as 5.23 instead of 0.0523 is rejected; n/a and invalid are matched without case

Feedback from human on verifiers:

TBA

## [ ] pt-profile-allocation

Author: Lijia Huang (lijiahuang1998)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: optimization, portfolio allocation

Difficulty: Easy
  - Reason: Fill the best scores first up to each limit; the traps are an industry that is already full (skip to the next stock in another industry), stocks scored 0 or below that must not be bought, and cash ending above the minimum when the limits stop the fill early

Skill summary: An investor or adviser has a list of stocks, each scored by their stock-picking model, and the client's limits (such as at most 20% in one stock, at most 40% in one industry and at least 10% in cash); it decides how much of the portfolio to put in each stock so the best-scored stocks get as much as the limits allow, fills the best scores first, skips stocks scored 0 or below, and keeps the rest in cash

Background (non-technical general description): Investors often have a risk profile that caps how much may go into one stock or one sector and requires a minimum cash reserve. Portfolio managers who rank stocks with a scoring model must turn those scores into actual portfolio weights that respect such caps. The rules are summarized in the skill.

### [ ] Task prompt

- Example: This week's screen from my scoring model is attached. My own account runs on what I call the moderate profile: no one stock gets past a fifth of the portfolio, no sector goes over 40%, and I always keep at least a tenth in cash. Within that, what allocation gets the highest total score?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Any adviser or investor with a scored screen and limits can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any screen and any set of limits
- Reasonable: Yes
  - Reason: Advisers really turn a model's scores into weights that obey the client's policy
- Why this specific skill: It fills the best scores first under three nested caps and keeps the leftover as cash
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks what the prompt asks for, an allocation with the highest total score; the optimum is computed by rules.py from the screen and limits, and it accepts any allocation that meets every cap and reaches that score, which suits ties; the TICKER: N% and Cash lines are in the skill's Output format
- Too vague, what it would miss: Not too vague; it checks every cap, the sum of 100% and the total score against the optimum with a 1e-6 tolerance, so a partial fill or a held negative score fails
- Corner cases: Ties between equal scores are accepted in any split, which is right. A line such as "XYZ: 0%" is rejected although harmless, and weights rounded to a few decimals could break a cap or the optimum by more than 1e-6; the five cases use round limits so this does not show. Matching of tickers is case-sensitive

Feedback from human on verifiers:

TBA

## [ ] quake-finder

Author: Zheshao Sun (Easy-Bob)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: search, earthquake catalog

Difficulty: Medium
  - Reason: The agent has to query the USGS catalog itself, then apply the exact limits: the year in the city's local time (Tokyo's 1995 starts at 15:00 UTC on December 31, 1994), a magnitude of exactly the minimum counting, and the distance measured from the city's point, where quakes near the edge of the radius decide the count

Skill summary: Someone preparing a talk, an article, an insurance form or a class asks which earthquakes hit near a city in a given year; it looks them up in the USGS's public earthquake catalog, keeps those strong enough and close enough, counting the year in the city's own time zone, and names the largest and the closest; for example, Kathmandu in 2015 had six quakes of magnitude 6.0 or more within 300 km, the largest the 7.8 Gorkha earthquake of April 25

Background (non-technical general description): The USGS, the US Geological Survey, runs a public Earthquake Catalog that lists recorded earthquakes worldwide with their time, location and magnitude. People such as teachers, journalists, emergency planners and speakers use it to see what earthquakes happened near a given city. The task fixes a small set of cities and asks for results by the city's local calendar year

### [ ] Task prompt

- Example: I'm giving a talk at our ward's community centre about living with earthquakes in Tokyo, and I want to open with 1995, the year of Kobe. Kobe is too far away to count, I know, but what did Tokyo itself get that year? Every quake of magnitude 5 or bigger within 200 km of the city, from the USGS catalogue, and point out the biggest and the nearest.
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone asking about earthquakes near a city can use it, and it can work together with other data skills
- Unique and specific to the task prompt: No
  - Reason: It works for any of the eight cities, year, radius and magnitude
- Reasonable: Yes
  - Reason: People ask how many quakes hit near a city in a year, for talks, insurance forms and teaching
- Why this specific skill: The exact city points, local-year bounds, distance rounding and tie rules decide which quakes count
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Partly
  - Reason: It checks the count, ids, largest and closest the prompt asks for, and the format is in the skill. The expected answer is computed by the rules in quakes.py from catalog events pasted into each verifier, not from the live USGS catalog the agent queries
- Too vague, what it would miss: Not too vague; it compares the count and every id exactly, in order
- Corner cases: The catalog can change after the events were saved (a revised magnitude or location, a new event), and then a right live answer would be rejected. Spaces around the colon and commas are forgiven, other spacing is not

Feedback from human on verifiers:

TBA

## [ ] retirement-planner

Author: vedant-80
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: simulation, retirement planning

Difficulty: Easy
  - Reason: A year-by-year loop; the traps are someone who can already retire now (case 003), savings that run out because spending is above income (case 004), never reaching the goal by 100 at a low return (case 005), and using the person's own rates over the defaults

Skill summary: Someone asks "when can I retire?"; using the 4% rule (you can stop once your savings are 25 times your yearly spending), it grows their savings year by year from their age, savings, take-home pay and spending, with their expected returns, raises and inflation, and finds the first birthday they reach it, or says when it never happens; for example, at 50 with $2.2M invested, $200k take-home and $100k spending, they can retire at 52

Background (non-technical general description): The 4% rule is a popular retirement guideline saying a person can sustainably withdraw about 4% of their invested savings each year, which means they need roughly 25 times their annual spending saved. People planning for financial independence use it to estimate the earliest age they could stop working. The rules are summarized in the skill.

### [ ] Task prompt

- Example: Just turned 50 and my wife keeps asking when I can stop working. We've got $2.2M invested, I take home about $200k a year after tax, and we spend around $100k. Going by the 4% rule, what age are we looking at?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone planning retirement can use it, and it can work together with other personal finance skills
- Unique and specific to the task prompt: No
  - Reason: It works for any age, savings, income and spending
- Reasonable: Yes
  - Reason: People really ask when they can stop working under the 4% rule
- Why this specific skill: It fixes the exact year-by-year steps, the defaults and the cent rounding so the answer is one number
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the age, reason and balances the prompt leads to. The expected lines come from a Decimal replay (oracle.py) of the facts typed in each verifier, which match the prompts, and every line format is in the skill
- Too vague, what it would miss: Not too vague; it compares every line exactly, down to the cent of Investments and Required
- Corner cases: The checker also compares the final balance to the cent, which depends on the skill's own order of growth and rounding, though the person asked only for the age; and case 001 gives no rates, so its answer rests on the skill's default 9% return, a higher return than most retirement calculators assume. None found; the cent-exact balance depends on the rounding and order the skill states. A dollar sign or a thousands separator in the money lines is rejected, as the skill says

Feedback from human on verifiers:

TBA

## [ ] secret-santa-matcher

Author: Jack Dzialo (jackdzi)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: optimization, gift exchange

Difficulty: Medium
  - Reason: The agent has to turn the story into who may not draw whom (last year's draw counts only one way, a request only as stated), search for a draw, and when people open presents in a circle keep only one loop through everyone; two of the five cases have no valid draw, which has to be shown rather than guessed

Skill summary: A family, office or group of friends asks for their Secret Santa draw: who buys a gift for whom, with nobody drawing their partner, anyone they live with or the person they had last year, and honouring requests such as "Zoe asked not to get Jon"; when presents are handed round in a circle the draw must be one loop through everyone; it finds a valid draw or shows none exists; for example, Kai, his wife Lena, his parents Gus and Hana and his brother Ivan who lives with them cannot be drawn, because the three in one house can only give to Kai and Lena

Background (non-technical general description): Secret Santa is a common holiday gift exchange in which each participant is secretly assigned one other person to buy a gift for. Organizers in families, offices and friend groups usually add exclusions, such as couples or housemates not drawing each other and avoiding repeats of last year's pairings

### [ ] Task prompt

- Example: Can you sort out our family Secret Santa? It's Grandma Rosa, Leo, Jade, Finn, Gia, Hugo, Maya and Cyd. We open presents in a circle, each person handing theirs to their recipient, who opens and then gives theirs, so it has to be one big chain through all eight. Finn and Gia are married, and so are Hugo and Maya, so no spouses drawing each other. Rosa, Leo and Jade all live together, so none of them should get each other either. And nobody should get the same person as last year: Cyd had Rosa, Finn had Leo, Maya had Cyd and Leo had Hugo.
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Any family, office or friend group can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any gift exchange with couples, households, last year's draw or requests
- Reasonable: Yes
  - Reason: Drawing a Secret Santa with constraints is a real need, and some groups have no valid draw
- Why this specific skill: It fixes how the rules are read: last year's draw only counts in one direction, a request only as stated, and one loop against any pairing
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks what the prompt asks for. The expected answer is computed by the solver in verifiers/santa.py from the people and exclusions pasted in each verifier file, and any valid assignment is accepted. Impossible is right only when the solver finds none (santa.py:answer). The format is stated in the skill's Output format
- Too vague, what it would miss: Not too vague; it checks that everyone gives and gets once, nobody draws an excluded person, and that a one loop case is one loop. It would not accept a draw with two small loops when one loop is needed
- Corner cases: None found; names are case sensitive, and the only alias is "Grandma Rosa" for Rosa in case 001. By my reading case 003 has no valid single loop, so Impossible is the right answer there

Feedback from human on verifiers:

TBA

## [ ] sportsbrief-budget

Author: Haotian Xia (haotianxia)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: optimization, news briefing

Difficulty: Easy
  - Reason: Count each snippet's words, then compare every combination that fits; the traps are that the most important item or the best importance per word is not always in the best set, an item longer than the budget, and the tie rules (fewest words, then the smaller item numbers)

Skill summary: An editor has a list of candidate news snippets for a short sports brief, each with a word count and an importance score from 1 to 10, and room for only so many words; it picks the combination of snippets that fits the room with the highest total importance, which is not always the one with the single most important item; for example, in an 18-word push alert, two smaller items (importance 9 and 5) beat the 10-point coaching story that would fill the space alone

Background (non-technical general description): Sports desks at news organizations assemble short briefs from many candidate snippets, each rated by an editor for importance, and the brief only has room for so much text. Choosing the best set of snippets that fits the space is a version of the classic knapsack problem

### [ ] Task prompt

- Example: Here are this weekend's candidate items for the Gulf Coast league newsletter, with the editor's importance (1 to 10) in brackets. The weekend brief has room for 60 words. Which items should go in to get the most importance?

  1. (8) Harbor Lynx 103, Lakeside Cranes 97: Okafor 28 points.
  2. (8) Bayou Herons 95, Delta Otters 90: Herons move into a tie for first place with the Lynx.
  3. (7) Summit Foxes 91, Prairie Bison 88: Lindqvist 26 points, the Foxes' fourth straight win.
  4. (5) Ridge Wolves 99, Canyon Hawks 96: the Wolves' second win of the season.
  5. (9) Bayou Herons at Harbor Lynx on Saturday was postponed by the storm. the league will announce a new date on Monday, and the teams' head-to-head record stays 1-1 until then.
  6. (6) Rosa Quintero is listed as available for Sunday after missing two games with a sore ankle.
  7. (4) Delta Otters 100, Lakeside Cranes 94 in the rescheduled game.
  8. (3) Teo Lindqvist was fined for a late technical foul on Friday.
  9. (1) The league's annual fan vote opens Monday.
  10. (6) Mara Okafor is listed as available for Saturday's game after a week with a bruised knee that kept her out of two games and limited her to 22 minutes on Wednesday.
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone who fills a newsletter, radio read or push alert with a word limit can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any list of snippets with importance scores and a budget
- Reasonable: Yes
  - Reason: Fitting the most important news into a limited space is a real editing need
- Why this specific skill: It fixes how size is counted (whitespace words), the tie rules and the answer format
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the set the prompt asks for. The expected answer is computed in verifiers/brief.py by trying every combination on the snippets pasted in each verifier file, with the skill's tie rules. The three line format is in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares the item list, the words and the importance exactly, so a set that is near the best fails
- Corner cases: Cases 004 and 005 call the budget "tokens", which the skill says to count as whitespace words, and a real person might mean model tokens. The snippets in the verifier are copies of the prompt text, so they must stay in sync. None found otherwise

Feedback from human on verifiers:

TBA

## [ ] sz-fefo-allocation

Author: Shitian Zhao (zhaoshitian)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: optimization, warehouse stock

Difficulty: Easy
  - Reason: Leave out the batches expired before the ship day, sort the rest by expiry date and take until the order is filled; the traps are the order going by expiry rather than by date received, a batch expiring on the ship day itself still shipping, other items in the same list, and an order that cannot be filled or has nothing that can ship

Skill summary: A pharmacy, food distributor or small warehouse has to ship an order of something perishable (saline, yogurt, insulin pens, orange juice) and keeps a list of its batches with their expiry dates and how much is left; it says which batches to pull and how many from each, the ones expiring soonest first and never one already expired by the ship day, and how many units are missing if stock runs short; for example, 45 cases of saline come from six batches with 3 cases short, and the hand sanitiser cannot ship at all because every batch has expired

Background (non-technical general description): FEFO means first expiry, first out, a warehouse practice for perishable goods such as food and medicine in which the stock closest to its expiry date is shipped first. A warehouse planner uses it to choose which lots fill an order and to see whether stock falls short

### [ ] Task prompt

- Example: We've got an order for 45 cases of the 500 ml saline going out on Friday the 12th. Which lots should the pickers pull, and how many from each? Our lot inventory export is attached.
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It reads this warehouse's lot export (Item, Lot, Received, Expiry Date, On Hand) and its same-day tie-break by lot number
    - Why bundle: Any warehouse planner with a lot export can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any order from this kind of export
- Reasonable: Yes
  - Reason: Planners do pick stock by expiry date and need the shortage
- Why this specific skill: It says the expiry date counts as eligible on the ship day, received dates are ignored and ties go by lot number
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the lots, units and shortage. The expected pick is computed from the case's lot_inventory.csv by a solver (operation.py expected), with the item code, quantity and ship date typed in from the prompt. The format is in the skill
- Too vague, what it would miss: Not too vague; every line is compared exactly, in picking order
- Corner cases: Lot numbers in a tie are sorted as text, which matches the skill only while lots have the same length. A prompt naming an item by a description is matched by hand to the item code, so a wrong code would not show. Case 002's prompt says the export is "from the WMS", a warehouse system that would already do the allocation; reword it as the shop's own lot sheet

Feedback from human on verifiers:

TBA

## [ ] tonylexfi-budget-portfolio

Author: tonylexfi
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: optimization, data vendor selection

Difficulty: Medium
  - Reason: Every combination must be checked against four limits at once (budget, number of contracts, legal approval, every kind of data covered); the traps are that the top-rated vendors one by one do not give the best set, a high-rated vendor without legal approval, the tie rules (lower cost, then names), and a case where nothing fits

Skill summary: A team buying yearly data subscriptions has a shortlist of vendors, each with a cost, the rating the team gave it after the demos, the kinds of data it covers and whether legal has approved it; it picks the combination with the highest total rating that fits the budget and the most contracts allowed, uses only approved vendors and covers every kind of data needed; for example, an online shop needing payments, web traffic and returns data with $7,500 and at most 3 vendors gets Crumb Data, Ledgerline and Tally Point ($7,000, rated 16), because the better-rated web traffic vendor would break the budget

Background (non-technical general description): Organizations that depend on outside data, such as data analytics teams, buy it from commercial data vendors under a limited budget. Before purchase, the company's legal team has to approve each vendor's license, and the team scores each vendor. Whoever manages procurement must choose the best combination of vendors that still covers every kind of data needed

### [ ] Task prompt

- Example: I'm trying to close out the data feeds for our supply chain dashboard and could use a second pair of eyes. We need demand, labor and freight covered, the budget is $10,000 a year, and procurement won't let us take on more than 3 vendors. Here's where the team landed after the demos. Northwind Demand Signals is $6,000 a year, covers demand and labor, and scored 10. Pallet Analytics is freight only, $4,000, scored 7. Harbor & Rail Data covers demand and freight for $5,000 and scored 9. WageWatch is labor only at $3,000 and scored 5. Basket Insights does demand for $2,000 and scored 4. FreightPulse was the standout, labor and freight for just $1,000 and a score of 20, but legal still hasn't signed off on their license. CrewMetrics covers labor and freight for $4,000 and scored 7. Who should we sign with?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: The skill assumes the team's own selection rules: legal approval is needed, the score decides, then lower cost, and the shortlist is a procurement export with set columns
    - Why bundle: Anyone buying data or services under a budget can use it, and it can work together with other procurement skills
- Unique and specific to the task prompt: No
  - Reason: It works for any vendor shortlist, budget and limit
- Reasonable: Yes
  - Reason: Teams do have to pick vendors under a budget and a contract limit
- Why this specific skill: The tie-break order and the legal approval filter are the team's own choices
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the best set, cost and score the prompt asks for. The expected set is computed by an exhaustive search (rules.py:expected) from the vendors in the CSV or typed into the verifier from the prompt, with the budget, limit and needs typed by hand. The three lines are stated in the skill
- Too vague, what it would miss: Not too vague; it compares the vendor list, cost and score exactly
- Corner cases: Vendors are sorted by code point (rules.py:5), so upper case sorts before lower case, while the skill says alphabetical. The Cost line accepts $ and commas (vendors.py:35), which the skill does not allow, so that is too lenient. The none answer is never tested in the cases

Feedback from human on verifiers:

TBA

## [ ] wash-sale-lot-auditor

Author: pattenmlane
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, tax trading

Difficulty: Medium
  - Reason: Shares must be matched one by one, oldest first: a buy-back that covers only some of the shares sold disallows only that part of the loss, the disallowed amount moves into the cost of the shares bought back and changes their later gain, and the 30-day window counts both before and after the sale (a buy exactly 30 days before counts, 31 days after does not)

Skill summary: Someone doing their own US taxes, or checking their broker's 1099, attaches their year of stock trades; for each sale it works out the gain or loss the IRS allows, because a loss cannot be claimed when the same stock is bought within 30 days before or after the sale (the wash sale rule): that part of the loss is added to the cost of the shares bought instead; for example, someone who bought 30 Rivian shares at $12.51 on February 2 and 10 more on February 12, then sold 20 at $9.57 on March 14, lost $58.80, but the 10 shares bought 30 days earlier replace half of them, so $29.40 is disallowed and only $29.40 counts, while a Roku loss of $470.40 on February 25 counts in full because the Roku buy-back came 31 days later, on March 28

Background (non-technical general description): In the US tax system, the wash sale rule stops investors from claiming a tax loss on shares they sell at a loss if they buy the same security again within a short window around the sale. The disallowed loss is instead added to the cost of the replacement shares. Investors and tax preparers work this out from brokerage trade histories when preparing a tax return. The rules are summarized in the skill

### [ ] Task prompt

- Example: Doing my 2026 taxes and my broker's 1099 doesn't look right to me. Attached is my trade history export for the year. Can you work out each sale's realized gain or loss after wash sales, how much loss was disallowed, and my total?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone with a brokerage trade history can use it, and it can work together with other tax skills
- Unique and specific to the task prompt: No
  - Reason: It works for any year of trades from any brokerage with this export format
- Reasonable: Yes
  - Reason: People need the realized gain and the disallowed loss for each sale to file their taxes
- Why this specific skill: It tracks every share and its basis, so the answer does not depend on how a broker adjusts
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks each sale's realized result and disallowed loss, then the total. The expected lines are computed by audit() in wash.py from the case's CSV, and the line format is the one in the skill's Output format. Some prompts ask something different (case 005 asks how much loss can be used) but the answer still has to be the per-sale table
- Too vague, what it would miss: Not too vague; every sale's two amounts and the total are compared exactly
- Corner cases: Dollar signs and thousands commas are stripped before comparing (wash.py:check_answer), so "$1,000.00" is accepted though the skill says none; a zero written "-0.00" would be rejected

Feedback from human on verifiers:

TBA

## [ ] weather-alert

Author: sahiljoshi515
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: web research, weather

Difficulty: Medium
  - Reason: Each city's day is its own local day, so hours must be converted to its time zone (23 or 25 hours on a daylight saving day), units converted exactly (°F, mph, m/s, inches), and values right on the threshold judged correctly (Phoenix at exactly 95.0°F); a city with missing hours cannot be judged

Skill summary: Someone asks which of their cities met certain weather conditions on a past day (a high of 95°F or more, wind of 25 mph, an inch of rain, frost); it looks up each city's real hourly weather for that day in a free public archive (Open-Meteo), using the city's own local day, and says which cities met them; for example, of seven offices checked for a high of at least 95°F with 50% average humidity on September 4, 2025, only Phoenix (95.0°F, 51.9%) and Cairo (95.0°F, 57.2%) qualify

Background (non-technical general description): Open-Meteo is a free, open weather data service, and ERA5 is a widely used global record of past weather produced by the European Centre for Medium-Range Weather Forecasts. People such as event planners, farmers or insurers may want to know whether a city reached a given temperature, rainfall or wind level on a past day. The task asks for that check from the archive

### [ ] Task prompt

- Example: For our heat safety log I need to know which of our offices had a hot, humid day on September 4, 2025: a high of at least 95°F together with an average humidity of 50% or more. The offices are Phoenix, Houston, Denver, Mexico City, Toronto, Vancouver and Cairo. Can you check the weather archive?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows the team's own choice of data: Open-Meteo's ERA5 archive, the first geocoding result for each city, the city's own local day and the exact conversions
    - Why bundle: Anyone who checks past weather for a list of cities can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any past-day weather question over any cities and conditions, not just this prompt
- Reasonable: Yes
  - Reason: People check past weather for safety logs, insurance reports and site planning
- Why this specific skill: The result depends on which archive, which model and which day boundary are used, and the skill fixes all three
- Could other common skills do it: No
  - Reason: Other common skills do not know to use ERA5, the city's local day (23 or 25 hours on clock-change days) or the exact unrounded comparison, so their answers could differ at the thresholds

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the cities that meet the conditions and their values. The expected answer is computed by evaluate() in rules.py from each city's day figures pasted into the verifier (saved once from ERA5), with exact Fraction and Decimal arithmetic. The line format (city, measures in the order high, low, rain, wind, humidity, one decimal half up, none) is stated in the skill's Output format. The pasted figures are a saved copy, so a later change in the live archive would not be seen
- Too vague, what it would miss: Not too vague; every line is compared exactly (city name, each measure word and value), and the line order and the count of lines must match
- Corner cases: Cases 002 and 004 sit on thresholds (Tokyo 40.2 km/h is 24.98 mph, London 25.4 km/h), which the exact arithmetic handles. A city written differently from the prompt (for example "Mexico City, Mexico") or a value written as 104.20 is rejected even if the reading is right

Feedback from human on verifiers:

TBA

## [ ] zl166-balanced-batch-planner

Author: Ziwen Liu (ZiwenLiu2002)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: optimization, job scheduling

Difficulty: Medium
  - Reason: The best split must be found by trying combinations, since giving the biggest job to the least-loaded person often ends a few minutes worse; any split reaching the smallest possible heaviest load is right, and fewer jobs than people has no answer

Skill summary: Someone splits a set of jobs among a fixed number of people or machines (exam questions among graders, audiobook chapters between narrators, clips among render machines), each job going whole to one of them and everyone getting at least one, so that whoever has the most work finishes as early as possible; for example, four graders sharing seven questions of 35, 20, 50, 25, 40, 15 and 30 minutes can each finish within 55 minutes (Q1 and Q2, Q3, Q4 and Q7, Q5 and Q6), and four students cannot split three presentation sections so that everyone presents

Background (non-technical general description): Teams often need to split a set of jobs, such as tests, tasks or chapters of different lengths, across a fixed number of workers or time slots so that the busiest one finishes as early as possible. This is a classic scheduling and load-balancing problem. A project planner or engineer would use it to share work fairly

### [ ] Task prompt

- Example: Our CI has 3 parallel runners and I want to shard the integration suites so the pipeline finishes as early as possible. Last week's run times in minutes: test_auth 14, test_billing 22, test_search 9, test_api 17, test_ui 11, test_export 6, test_sync 19, test_admin 8, test_reports 13. A suite can't be split across runners. How should I group them?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone who splits jobs, chapters or questions among workers can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any weighted items and any number of batches
- Reasonable: Yes
  - Reason: People share work among machines or people and want everyone done as soon as possible
- Why this specific skill: It tells the agent to search exactly instead of using a quick rule, which can end above the best split
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks that the split is valid and its heaviest batch is the least possible. The expected value comes from an exhaustive search in batches.py over the items in the prompt, and any optimal split passes, as the skill says. The Batch and Heaviest lines are in the skill, and No split for fewer items than batches
- Too vague, what it would miss: Not too vague; it needs every item exactly once, exactly the right number of batches and the exact least Heaviest, reported correctly
- Corner cases: None found; ties between equal optimal splits are accepted, and case 005 needs exactly the single line No split

Feedback from human on verifiers:

TBA
