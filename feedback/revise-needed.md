<!-- markdownlint-disable MD024 -->

# Revise needed

## [ ] complementary-or-contrastive

**Decision: Revise. The words are random letters from made-up languages, generated so the code can compute the answer, so no real homework looks like this. Rebuild it on real words from real languages, the way linguistics courses set it (for example Korean l and r, Spanish d and the soft d, or Japanese s and sh), and keep the verifier's check that the shown words decide every gap**

Author: Letian Li (TheMissingPower)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: data extraction, phonology

Difficulty: TBA
  - Reason: TBA

Skill summary: It solves a common linguistics homework problem: given a list of words from a language and two sounds, it decides whether swapping the two sounds can turn one word into a different word (like p and b in "pat" and "bat"), or whether the two sounds never compete because each only shows up in its own fixed spot in a word; in the second case it also fills in which sound goes in some words with a gap

Background (non-technical general description): Linguistics students learn how the sounds of a language work. In English, "pat" and "bat" are different words, so p and b are two separate sounds to an English speaker. But the p in "pin" comes with a puff of air and the p in "spin" does not: English speakers hear them as the same p, because each one only appears in its own place (the puffed one at the start of a word, the plain one after s). Homework gives a list of words, each with its English meaning, and asks which of these two cases a pair of sounds is, and then asks to fill in the right sound in a few new words. Every intro linguistics course sets problems like this

### [ ] Task prompt

- Example: Can you help me with this phonology problem? It's about ʃ and s in a made-up language: I have to say whether they're contrastive or in complementary distribution, and if they're complementary, fill in the missing sound in some extra words. The words are guʔho 'star', melŋahqu 'ear', gehʃe 'cup', ŋasreŋ 'mat', ŋeʔiʔosos 'bowl', himsa 'blood', huʃi 'nose', lesul 'bird', sosoŋa 'song', ʃisor 'island', hunŋim 'water', ʔurasasʔa 'net', suŋoŋgalqer 'hill', ŋaʃenos 'tower', nehoshehʔo 'smoke', ʔiʔoʔa 'door', ʔesŋigso 'snake', laŋŋeʔras 'valley', soguhru 'milk', sosqeŋo 'cloud', higalsah 'horse', hegasamnu 'meat', sarallir 'road', soruqu 'goat', riqomoma 'garden', qunraʃigos 'sun', munnehiŋ 'leaf', roraru 'child', lirʃis 'fire', ŋiqmuq 'belt'. The words with a gap to fill are _imnaŋeŋ 'pot', qoʔahha_eʔ 'river', _uʔhe 'village', ŋelhe_e 'rain', qih_u 'tongue', nanumu_ʔa 'eye', _eŋunŋagmo 'skin', _equri 'name'.
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: The skill only allows a fixed list of environments and its own way of splitting syllables, which is how this course's problems are set
    - Why bundle: Any linguistics student can use it, and it can work together with other phonology skills
- Unique and specific to the task prompt: No
  - Reason: It works for any problem of this kind, whatever the sounds
- Reasonable: No
  - Reason: The problem is real homework, but the words are random letters from made-up languages, so the data is not realistic
- Why this specific skill: The answer depends on the skill's own list of environments and its syllable rule
- Could other common skills do it: No
  - Reason: The textbook idea is common, but which environments count and how syllables are split are only in the skill, and the held-out words depend on them

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the distribution and the filled words the prompt asks for. The expected answer is computed by the solver in rules.py and phonology.py from the words read out of the prompt or the problem set, not pasted. The two answer shapes are stated in the skill
- Too vague, what it would miss: Not too vague; the filled words are compared exactly and a minimal pair is checked against all real pairs of the shown words. It does not check an environment statement, which the skill does not ask for
- Corner cases: None found; any minimal pair is accepted in either order, as the skill says one pair is enough

Feedback from human on verifiers:

TBA

## [ ] concept-gap-detection

**Decision: Revise. The idea is real, but the data is not: the topic tags and the meaning numbers come from an invented lab tagger, so closely related topics such as few-shot and zero-shot learning share no paper at all. Rebuild it on real data, for example the topics a real public index such as OpenAlex gives real papers, and meaning vectors from a real, pinned embedding model, so the gaps it finds are believable**

Author: Yuri (ishity)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: ranking, research papers

Difficulty: TBA
  - Reason: TBA

Skill summary: Given a file listing research topics, each with the papers that mention it and a list of numbers standing for its meaning, it finds pairs of topics that are each in many papers and close in meaning, yet almost never in the same paper, as possible research gaps; the user sets the three cut-offs (how many papers, how close, how little overlap)

Background (non-technical general description): When writing a survey or a grant, researchers like to point at research gaps: two topics that are both popular and clearly related, but that almost nobody has studied together, which suggests new work to do. One way to find them is to count papers: how many papers mention each topic, how many mention both, and how similar the two topics are in meaning

### [ ] Task prompt

- Example: I'm writing the related work for a survey and want to point at some gaps. I ran our concept tagger over a sample of ACL Anthology papers, output attached. What I have in mind: both concepts in at least 10 papers, embeddings at cosine 0.8 or more, and a Jaccard over their papers of 0.03 at most. Which pairs does that give?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It reads the tagger's concepts.jsonl with its integer embeddings, and uses the skill's own nesting rule for names
    - Why bundle: Anyone looking for research gaps can use it, and it can work together with other literature skills
- Unique and specific to the task prompt: No
  - Reason: It works for any concepts.jsonl and any three settings
- Reasonable: No
  - Reason: Finding gaps is a real part of writing related work, but the tags and meaning numbers are invented, so the gaps found are not real
- Why this specific skill: The answer depends on the exact cosine, Jaccard and name nesting rules in the skill
- Could other common skills do it: No
  - Reason: Other skills would not know how names are normalized and nested, or that comparisons are exact, so borderline pairs would differ

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the pairs the prompt asks for. The expected list is computed in gaps.py and rule.py with exact fractions from each concepts.jsonl, and only the three settings are typed from the prompt (they match). The a | b lines and the sort are stated in the skill
- Too vague, what it would miss: Not too vague; it rejects any extra pair, any missing pair and a wrong order
- Corner cases: None found; a value exactly at a setting counts, and "none" is expected when no pair fits

Feedback from human on verifiers:

TBA

## [ ] contact-deduplicator

**Decision: Revise. The need and the export files are real, but the skill treats +1 212 555 0199 and 212-555-0199 as different numbers because it only strips symbols and never handles the country code, which a real user would call wrong. Compare phone numbers the real way with a standard library (Google's libphonenumber, pinned, with the region the export implies), so the same number written with or without its country code matches, and the answer stays exact**

Author: SAMMYBOOOOM
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: matching, contact management

Difficulty: TBA
  - Reason: TBA

Skill summary: Given a contacts file exported from a phone, Outlook or Google, it finds the people saved more than once: two entries are the same person when they share an email address or a phone number (names alone never count), and it lists each group of duplicates and how many entries they cover

Background (non-technical general description): Over the years the same person often ends up in an address book two or three times, for example once from an old phone as "Alice Johnson" and once from email as "A. Johnson". Before switching phones or moving a company's contacts to a new system, people want to find these doubles and merge them. Phones, Outlook and Google Contacts can all export the address book as a file, which is what the user attaches

### [ ] Task prompt

- Example: I exported my phone's contacts, the file's attached. I'm pretty sure some people are in there two or three times. Which ones are duplicates?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows its own matching rules: emails lowercased, phones reduced to digits without changing country codes, names never count
    - Why bundle: Anyone with a contacts export can use it, and it can work together with other contact or CRM skills
- Unique and specific to the task prompt: No
  - Reason: It works for any vCard or CSV export
- Reasonable: No
  - Reason: People do need to find duplicates, but the skill treats the same phone number with and without its country code as two numbers, which a real user would call wrong
- Why this specific skill: The groups depend on its normalization and chaining rules
- Could other common skills do it: No
  - Reason: Other skills would likely match on names or add country codes, and the skill's rules are not in the prompt

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the groups and total the prompt asks for. The expected answer is computed by deduplicate_contacts.py from each export, parsed in contacts.py. The Group and Total lines are stated in the skill
- Too vague, what it would miss: Not too vague; every group, every position and name and the total are compared exactly
- Corner cases: For the Outlook CSV the verifier reads only Mobile Phone (Business Phone is empty in the file), and the skill does not say which column is the phone; lines are compared with no whitespace normalizing, so a doubled space is rejected

Feedback from human on verifiers:

TBA

## [ ] customs-manifest-audit

**Decision: Revise (big). The job is real, but the data and rules are invented: a 4-row tariff table with made-up categories, a made-up "minimum believable price per kg" check, and a made-up customs notice. Rebuild it on real public data: the real US tariff schedule (the Harmonized Tariff Schedule from the US International Trade Commission, a pinned edition), real duty rates, real banned origins and the real small-shipment rule, and drop the invented low-price check, so the answer is what a real customs broker would find**

Author: pattenmlane
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: validation, customs duties

Difficulty: TBA
  - Reason: TBA

Skill summary: Before a shipment of imported goods is declared to customs, it checks the list of goods in the shipment line by line against the country's import tax table and its current import rules, flags every problem (a wrong product code, a missing import licence, a price that looks too low, goods from a banned country), and works out the import tax owed

Background (non-technical general description): When a company imports goods, each item in the shipment must be declared to customs with a product code from an international list (wool yarn has one code, cotton fabric another), its price and where it was made. The code decides the import tax. Some goods need an import licence, goods from some countries are banned, and customs gets suspicious when a price is far too low. Customs brokers check the shipment list for these problems before declaring it, to avoid fines and delays. The rules are summarized in the skill

### [ ] Task prompt

- Example: The forwarder just sent the manifest for our next container. Before I file the entry, can you check it against our tariff reference and the trade measures notice that's in force? I need every problem on it and the duty we'll actually owe.
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It depends on the importer's own manifest, tariff schedule and trade measures notice layouts, which the skill reads as given
    - Why bundle: Any customs broker or importer can use it, and it can work together with other trade-compliance skills
- Unique and specific to the task prompt: No
  - Reason: It works for any shipment manifest audited against a tariff schedule and a measures notice
- Reasonable: No
  - Reason: Brokers do check manifests before filing, but the tariff table, the low-price rule and the customs notice are invented
- Why this specific skill: The four violation tests, the duty rounding and the de minimis rule are defined in the skill
- Could other common skills do it: No
  - Reason: Without the skill the agent does not know how undervalued is computed (rate per kg times weight, rounded half up), that refused lines pay no duty, or how de minimis zeroes the total

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the flagged lines and the total duty the prompt asks for. The expected answer is computed from the case's own manifest.csv, tariff_schedule.csv and trade_measures.txt by customs.solve with exact fractions, not pasted. The line order, violation order and amount form are in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares every flagged line and the total exactly, so a missed violation, a wrong order of violations or a duty off by a cent is rejected
- Corner cases: None found in the data; the parser assumes net weights with exactly three decimals and notices worded as in the five cases, which holds for these files. Whitespace inside a line is collapsed, so extra spaces are accepted

Feedback from human on verifiers:

TBA

## [ ] houston-crash-qa

**Decision: Revise. The need is real (safety planners, journalists and residents ask questions like these about crash records), but the crash files are generated to look like an export, not real. Rebuild the cases on real public crash records for Houston freeways, such as TxDOT's Crash Records Information System (CRIS) public extracts, keeping the questions plain and the answers computed from every row, with the skill's word meanings (serious, injury crash, weekend, rates as shares) matched to the real columns**

Author: Howard Lin (howardlinn)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, traffic crashes

Difficulty: TBA
  - Reason: TBA

Skill summary: Someone attaches a spreadsheet of Houston freeway crashes (one row per crash: date, hour, road, how serious, vehicles, injuries, weather, day or night) and asks one question about it; it works out the answer from every row, for example which road had the most serious crashes (I-10), in which weather a crash is most likely to injure someone (rain), or which hour has the most weekend crashes (4pm and 7pm tie)

Background (non-technical general description): Cities and transport agencies publish traffic crash records for freeways, and analysts, journalists and safety planners use them to see when and where crashes happen and how serious they are. The task is answering plain questions about a crash dataset for Houston, Texas by counting from the records

### [ ] Task prompt

- Example: I've attached our freeway crash export for the first half of 2025. Which road had the most serious crashes?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows the Houston export's own columns and values (road names, severity levels, lighting)
    - Why bundle: Anyone with a crash export can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any question about a crash export in this format
- Reasonable: No
  - Reason: People do ask these questions about crash records, but the crash data is generated, not real
- Why this specific skill: The word meanings (serious means serious or fatal, injury crash, weekend, rates as shares) and the rounding come from the skill
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the one answer the prompt asks for. The expected answer is computed from the case's CSV by the answer key in verifiers/crashes.py, with the question picked from a fixed list in each verifier. The number rounding and the tie rule are stated in the skill's Output format
- Too vague, what it would miss: Not too vague; numbers must be equal and category answers must give the same set of values, so a near number or one of two tied values is rejected
- Corner cases: Numbers are compared as floats (ask.py:33), so 12.5 and 12.50 are both accepted, but a percent sign makes it fail. A category answer is compared case insensitively although the skill says to use the export's spelling. The key rounds with Python's round, which is bankers style at exact halves

Feedback from human on verifiers:

TBA

## [ ] identifier-validator

**Decision: Revise. The need is real (checking bank details before payroll or a refund, or an ISBN before an order), but the skill keeps hyphens in an IBAN and the word "ISBN" as characters, so three valid numbers (case 001's DE77-3705-0198-1904-2873-15, and BE79-0682-4375-1933 and "ISBN 978-1-84195-431-8" in case 005) are called invalid, which would mislead a real user. Remove hyphens and an "ISBN" label the way real checkers do, and recompute the answers**

Author: SAMMYBOOOOM
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: validation, banking and book identifiers

Difficulty: TBA
  - Reason: TBA

Skill summary: Someone asks whether a bank account number (an IBAN, used for international payments) or a book number (an ISBN, the number under a book's barcode) is real or mistyped; it checks the number's length, its country and its built-in check digits, which catch typing mistakes, says why it fails if it does, and gives the check digits it should have had; for example, ISBN 978-1-285-71455-0 for a calculus textbook fails, because its last digit should be 4, not 0

Background (non-technical general description): An IBAN is the international bank account number format used for payments across many countries, and an ISBN-13 is the standard number that identifies a book. Both end in check digits, which catch typing mistakes. Banks, payment systems, booksellers and libraries validate these numbers before using them

### [ ] Task prompt

- Example: A new contractor emailed me her bank details for payroll, and she wrote the IBAN as DE77-3705-0198-1904-2873-15. Our payroll system keeps refusing it. Is it actually valid?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone who checks IBANs or ISBN-13s can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any IBAN or ISBN-13
- Reasonable: No
  - Reason: People do check bank details and ISBNs, but the skill calls valid numbers written with hyphens or an "ISBN" label invalid, which would mislead a real user
- Why this specific skill: The order of failure reasons, the normalising rules and the check digit output are set by the skill, and the country lengths are in its CSV
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks what the prompt asks for. The expected answer is computed by the student's validate_identifier in verifiers/validate_identifier.py from the identifier pasted in each verifier or from the case's sheet. The four lines or results.csv columns are stated in the skill's Output format. The IBAN length table is copied into the code rather than read from the skill's CSV
- Too vague, what it would miss: Not too vague; it compares normalized text, valid, reason and check digits exactly
- Corner cases: results.csv is compared line by line as text (identifiers.py:57), so a CSV written with quotes or different quoting for the same cells would be rejected. Hyphens inside an IBAN stay as characters as the skill says. The expected key uses a table in the code that must match iban-lengths.csv, which nothing checks

Feedback from human on verifiers:

TBA

## [ ] mbpp-concept-tagger

**Decision: Revise (small fix). The task is realistic (a teacher labelling real MBPP solutions with the ideas they practise, by the course's rules), but the answer key's file order depends on the computer it runs on: case 004's Node.py sorts after divisor.py on Windows (capitals ignored) and first on Linux, so a right answer can fail on order alone. Match the answer lines by file name, or make the skill and the key both use plain character order**

Author: Aneesha Nayak (aneesha2500)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: code analysis, programming education

Difficulty: Medium
  - Reason: The agent must apply the course's ten rules exactly to every file, where several go against intuition (a comprehension is not a loop, an if inside a comprehension is not a conditional, importing re counts as both regex and import), which is safest by reading the code's structure in code rather than by eye

Skill summary: A teacher building a set of Python practice problems has a folder of solutions and wants each labelled with the programming ideas it uses (loops, recursion, regular expressions, classes and so on), following the course's list of ten ideas and how each is recognized in the code; for example, a solution that calls itself is labelled recursion, and one that uses Counter from the collections library is labelled dict_or_set and import

Background (non-technical general description): MBPP is a well-known public collection of about a thousand short Python problems with solutions. Teachers who reuse such problems for practice sets or a problem bank label each solution with the ideas it practises, so students can be given problems on loops, recursion and so on

### [ ] Task prompt

- Example: I'm putting together a Python practice set from MBPP and want each solution in this folder tagged with the concepts it uses, following our rubric. Can you go through them?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Custom
  - Reason:
    - Why custom: It depends on the course's own rubric of ten concepts, each defined by a syntax rule, and its own order of tags
    - Why bundle: N/A
- Unique and specific to the task prompt: No
  - Reason: It works for any folder of Python solutions
- Reasonable: Yes
  - Reason: N/A
- Why this specific skill: The tags follow a fixed rubric where each concept is decided by syntax alone
- Could other common skills do it: No
  - Reason: The rubric and the tag order exist only in the skill, so a generic skill could not know when "loop" or "dict_or_set" applies

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks one line of tags per file as the prompt asks. The expected tags are computed from each .py file by concepts() in tagger.py (ast walk), and the rubric order and none are in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares every file's exact tag list and order, and the number of lines
- Corner cases: The answer lines must be in file-name order, and the key's order depends on the computer it runs on: case 004 has Node.py, and on Windows the key sorts it after divisor.py (ignoring capital letters) while on Linux it comes first, so a right answer can fail on order alone; the skill only says "sorted by file name". The check should match lines by file name, or the skill and key should both use plain character order. Whitespace is normalized, so extra spaces pass. A call to any method named set, dict or Counter counts (self.set(...) too), which matches the skill's "as an attribute". A file the verifier's Python cannot parse would crash it. Otherwise none found

Feedback from human on verifiers:

TBA

## [ ] meal-plan-grocery

**Decision: Revise. The need is real (a week's shopping list from a meal plan and the pantry), but the skill never converts between volume, weight and counts, so the answers look wrong to a shopper: flour to buy in millilitres ("563 ml"), a 1 kg bag of flour flagged instead of "you have plenty" for 3/4 cup (case 004), and eggs flagged instead of "buy 3 more" because the custard recipe weighs them (cases 002 and 005). Use standard kitchen conversions (a cup of flour in grams, an egg about 50 g) so every ingredient can be added up, and check the answers read like a sensible shopping list**

Author: Sara Wan (23saraw)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, grocery shopping

Difficulty: TBA
  - Reason: TBA

Skill summary: Someone says what they will cook this week and for how many people, and what is already in the fridge and cupboard; from the household's recipe book it works out how much of each ingredient the week needs (a recipe for 4 cooked for 6 needs one and a half times the amounts), takes away what is at home, and lists what to buy, flagging an ingredient it cannot add up because the amounts are in different kinds of units (eggs counted in one recipe and weighed in another)

Background (non-technical general description): Households that plan meals for a week work out a shopping list from the recipes they will cook and what they already have in the pantry. This requires adding up ingredient amounts across recipes and units such as cups, grams and counts, and subtracting what is already on hand

### [ ] Task prompt

- Example: This week I'm making pancakes for 6 on Saturday and an omelette just for me. I'd put tomato soup on the plan but nobody's home that night, so zero servings. In the pantry we've got half a litre of milk, 6 eggs, a teaspoon and a half of oil, 20 g of cheese, a 500 g bag of rice and 2 tomatoes. Our recipes are attached. What do I need to buy?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows the household's own recipe book format and the units.csv table that is the only authority for unit factors
    - Why bundle: Any household that cooks from a recipe book can use it, and it works together with other meal skills
- Unique and specific to the task prompt: No
  - Reason: It works for any week plan and pantry
- Reasonable: No
  - Reason: Turning a meal plan into a shopping list is a real need, but the no-conversion rule gives answers a shopper would call wrong (flour in millilitres, a full bag of flour flagged)
- Why this specific skill: The amounts depend on the units table, the no-conversion-between-families rule and the flagging rule
- Could other common skills do it: No
  - Reason: The unit factors and the rule that flags ingredients that cannot be added up exist only in the skill

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the shopping list and flags the prompt asks for. The expected lines are computed from the case's recipes.txt, the pantry and units.csv by rules.shopping in exact fractions, and the Buy and Flag line forms are in the skill's Output format
- Too vague, what it would miss: Not too vague; every Buy amount, unit and Flag line is compared exactly, and a repeated or missing line fails
- Corner cases: Names are lower-cased in the expected lines while the skill says "as the recipe book writes it", which is only safe because every recipe name is lower case. Lines are matched as exact text, so "Buy: egg  2 count" with two spaces fails. The pantry amounts are typed into each verifier by hand from the prompt (verifier_001.py:8)

Feedback from human on verifiers:

TBA

## [ ] metro-route-planner

**Decision: Revise. The question is realistic (the fastest BART route, often around a closed station), but no rider downloads BART's timetable file (GTFS) from its developer page to ask for a route, so the prompts are too technical. Have the rider ask only the question and the agent download BART's official public timetable from bart.gov itself, keeping the closures, which map apps usually do not know about, as the reason the skill is needed; the checker uses a saved copy of the same timetable, refreshed when BART updates its schedule**

Author: Howard Lin (howardlinn)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: search, public transit

Difficulty: Medium
  - Reason: The agent has to build the network from the real BART timetable files (platforms grouped into stations, bus bridges counted as rides, the usual minutes between stations), then search for the fastest route around closed stations, which is not always the one with the fewest stops

Skill summary: A BART rider in the San Francisco Bay Area asks for the fastest way between two stations, sometimes with a station closed (police activity, weekend track work), and attaches BART's published timetable file; it works out the fastest route and its minutes from the timetable, never passing through a closed station, or says there is no way; for example, from Oakland airport to Powell Street takes 30 minutes through Coliseum, Fruitvale, Lake Merritt, West Oakland, Embarcadero and Montgomery Street, and from MacArthur to Fruitvale there is no way when 12th Street Oakland is closed

Background (non-technical general description): Transit agencies publish their timetables in a standard file format (GTFS), the same files that apps such as Google Maps read to give directions. Riders want the fastest way between two stations, and when a station is closed the usual route may no longer work

### [ ] Task prompt

- Example: 12th Street Oakland City Center is closed right now because of police activity. Can I still get from MacArthur to Fruitvale on BART, and if so what's the fastest way? I grabbed BART's GTFS file from their developer page.
- Natural or too structured: Too structured
  - Reason: A rider would not download BART's timetable file from its developer page before asking for a route

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone with a GTFS feed can use it, and it works together with other transit skills
- Unique and specific to the task prompt: No
  - Reason: It works for any two stations and any closures on the feed
- Reasonable: No
  - Reason: The question is real, but the rider attaching BART's developer timetable file is not
- Why this specific skill: It explains how to read the standard timetable files (platforms under stations, bus bridges, the usual minutes between stations) and to ignore waiting and changes, so every answer counts minutes the same way
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the fastest route the prompt asks for. The network is built from the case's google_transit.zip by trips.py and routes.py, any valid route as fast as the best is accepted, and the Minutes and Route lines are in the skill's Output format
- Too vague, what it would miss: Not too vague; it checks the total minutes, that the route is valid, avoids closed stations and ends at the right stations
- Corner cases: Case 001 expects "no route": with 12th Street closed, MacArthur cannot reach Fruitvale without passing through it. In real life trains often run through a station closed for police activity without stopping, so a rider might still get through, but the skill says a route never passes through a closed station. Case 003 goes 24th Street, Daly City, then back to Balboa Park, because the feed adds a bus bridge for the Glen Park closure. Seconds in the times are dropped when minutes are computed (trips.py:25), which the skill does not say. The first line must match Minutes exactly and station names are case-sensitive. A closed start or goal station is not handled, but no case has one A more natural version would have the agent download BART's timetable from bart.gov itself instead of the rider attaching it, at the cost of the answer key going stale whenever BART updates its schedule, so the attached file is kept for now.

Feedback from human on verifiers:

TBA

## [ ] nasdaq100-weekly-drop

**Decision: Revise. The question is realistic (which Nasdaq-100 stocks fell 5% or more over the past week, as of a given moment), but an investor asking it would not first download Nasdaq's member spreadsheet and about 100 price exports into a folder, so the prompts are too technical. Have the investor ask only the question and the agent fetch Nasdaq's member list and the price histories itself; keep the traps (the week as of a moment, holidays and early closes, not adjusting already-restated prices for a split). Past prices are restated after any later split, so the checker's saved copy must be refreshed or the cases chosen so later splits do not change them**

Author: Zeyu Yang
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, stock prices

Difficulty: TBA
  - Reason: TBA

Skill summary: It finds which Nasdaq-100 stocks fell by at least five percent over the past week as of a given moment, using the index's member list and each stock's downloaded price history

Background (non-technical general description): The Nasdaq-100 is an index of 100 of the largest non-financial companies listed on the Nasdaq stock exchange, and Nasdaq publishes its member list and each stock's historical prices. An investor or analyst might want to know which members lost a notable share of their value over the past week. Corporate events such as stock splits change share prices without changing a company's value, so they have to be handled with care

### [ ] Task prompt

- Example: Here's the Nasdaq-100 data for the week ending Friday, October 16, 2026. Which stocks dropped 5% or more that week, and by how much?
- Natural or too structured: Too structured
  - Reason: An investor would not download Nasdaq's member spreadsheet and about 100 price exports before asking the question

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It depends on Nasdaq's own file formats (the SODWeightings member list and nasdaq.com price exports) and on the team's rule for what counts as a week
    - Why bundle: Anyone who follows the Nasdaq-100 can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any as of moment and any week, not just this prompt
- Reasonable: No
  - Reason: The question is real, but the folder of Nasdaq files attached to it is not
- Why this specific skill: The session close times, the exact seven day window and the rule not to adjust for splits are defined only in the skill
- Could other common skills do it: No
  - Reason: Without the skill the agent would not know the week rules or that the exports are already split adjusted, and the run has no internet access

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the stocks and changes the prompt asks for. The expected lines are computed by weekly_drops() in verifiers/weekly_drop.py from each case's member file and price exports, with the moment typed in from the prompt (for cases 001 and 005 a moment after the Friday close and before the next open). Every format rule it enforces is in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares the full list of symbols and changes in order, so a missing or extra stock fails
- Corner cases: Whitespace inside a line is collapsed so SYM  -5.00% passes; otherwise none found

Feedback from human on verifiers:

TBA

## [ ] oscar-film-finder

**Decision: Revise. The question is realistic and the rules are right, but the skill's only source is a CSV in one person's GitHub project (DLu/oscar_data, pinned to a commit), and nothing tells the agent or the reader it is trustworthy. Point the skill at the Academy's own records, its Awards Database (awardsdatabase.oscars.org) and the ceremony pages on oscars.org, and rebuild the checker's saved answers from them, checking each case's answer against the official records**

Author: ZhouxiangFang
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: search, film awards

Difficulty: Medium
  - Reason: The agent has to download and read the full nominations table and apply every condition to every film, minding that a ceremony counts as the year of its films, that the old black-and-white and color awards count as one award, and that a nomination naming several films counts for each; memory alone usually misses or adds a film

Skill summary: A film fan asks an Oscars question such as "which films from 2000 through 2024 won Best Picture but not Best Director?"; it looks the answer up in a public copy of the Academy's full list of nominations and winners rather than answering from memory, counting each ceremony as the year of the films it honored (the March 2024 ceremony counts as 2023); for that question the answer is nine films, from Gladiator (2000) to CODA (2021)

Background (non-technical general description): The Academy Awards, or Oscars, are the annual US film awards given by the Academy of Motion Picture Arts and Sciences, with nominees and winners in categories such as Best Picture. Film fans, writers and researchers often ask which films won some awards but lost or missed others, over a span of years. Answering needs the Academy's official records, not memory

### [ ] Task prompt

- Example: Which films from 2000 through 2024 won Best Picture but didn't win Best Director? Settling an argument with my brother.
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone curious about the Oscars can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any years and any award conditions
- Reasonable: No
  - Reason: People do ask these questions, but the skill sends the agent to an unofficial copy of the records on GitHub instead of the Academy's own database
- Why this specific skill: The film year convention, the merged black and white and color awards and the pinned records are defined only in the skill
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the films the prompt asks for. The expected list is computed by expected() in verifiers/checks.py from verifiers/data.py, nominations saved once from the pinned commit's oscars.csv, with the years and awards typed in from the prompt. The Title (year) lines and none are in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares the whole set of films and years, so a missing or extra film fails
- Corner cases: Case 005 says Casting got its own Oscar "this year", which is true for a run in 2026 (the March 2026 ceremony) but no longer once the next ceremony is held in March 2027. Titles are compared ignoring case, accents, curly quotes and extra spaces, so a title written differently from the records still passes; a repeated line is rejected

Feedback from human on verifiers:

TBA

## [ ] parcel-postage

**Decision: Revise. The need is real (what each box will cost to mail at the post-office counter), but a shop owner would not copy USPS's price table into a spreadsheet and download the zone chart for their ZIP before asking, so the prompts are too technical. Have the person give only the boxes (order, ship-to ZIP, weight, size) and the agent look up USPS's current Ground Advantage retail prices, fees and zone chart itself; keep the traps (the zone and its ZIP exceptions, charging big light boxes by size, the long and bulky box fees, too heavy and too large). Prices change each January and July, so the checker's saved copy must be refreshed or pinned to a dated price list**

Author: ZhouxiangFang
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, parcel postage

Difficulty: TBA
  - Reason: TBA

Skill summary: It works out the USPS Ground Advantage retail postage for each parcel from a shipping origin using the price table and zone chart, or explains why a parcel cannot be priced

Background (non-technical general description): USPS Ground Advantage is the United States Postal Service's standard ground shipping service for parcels. Its retail price depends on the parcel's weight, size and the shipping zone, a distance band between the sending and receiving ZIP codes. Small online sellers and anyone sending many parcels need to work out the postage for each one

### [ ] Task prompt

- Example: I'm shipping today's orders from our shop in Houston (77005) by USPS Ground Advantage at the post office counter. I've attached the orders, USPS's Ground Advantage retail price table, which I copied into a spreadsheet, and the zone chart for our ZIP. What will postage come to for each box?
- Natural or too structured: Too structured
  - Reason: A shop owner would not copy USPS's price table into a spreadsheet and download the zone chart for their ZIP before asking

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It depends on USPS's own price table and zone chart formats and the Ground Advantage rules
    - Why bundle: Anyone who ships parcels by Ground Advantage can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any parcels from any origin ZIP
- Reasonable: No
  - Reason: The need is real, but the USPS price table and zone chart attached to it are not what a shop owner would have
- Why this specific skill: The order of the checks, dimensional weight, fees and zone exceptions are defined only in the skill
- Could other common skills do it: No
  - Reason: Without the skill the agent has no source for these rules, and the run has no internet access

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the postage or status per parcel that the prompt asks for. The expected lines are computed by line() in verifiers/postage.py from each case's prices.csv and zone_chart.csv, with the parcels typed in from the orders or prompt. Every status word and the order name are in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares every parcel's amount or status in order
- Corner cases: It accepts $23.8 for 23.80 (same() compares the numbers), though the skill says two decimals and no $; a weight like .5 is invalid_parcel because the number needs a digit before the point

Feedback from human on verifiers:

TBA

## [ ] pc-claim-allocation

**Decision: Revise. The situation is real, but splitting one claim is basic insurance arithmetic any model knows, and the allowed amounts come from the insurer's Explanation of Benefits, which already lists what the patient owes. Make it the patient's real question, whether the hospital's bill matches what they owe, across several claims in a year with the plan's yearly out-of-pocket maximum, instead of the insurer's per-claim cap, which health plans rarely have. pc-coverage-timeline (which terms applied on the date of loss) merges into it as the first step, see mergeable.md**

Author: Zihe Liu (ZiheLiu0424)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, insurance claims

Difficulty: TBA
  - Reason: TBA

Skill summary: It splits the allowed cost of a health or auto insurance claim between the insurer and the patient after applying the deductible, the coinsurance share and the insurer's cap per claim

Background (non-technical general description): When someone makes an insurance claim for medical care or car repairs, the cost is shared between the insurer and the policyholder through terms such as a deductible (the first amount the policyholder pays), coinsurance (a percentage split afterwards) and a cap on what the insurer pays. Claims staff and billing teams work out each side's share. The rules are summarized in the skill.

### [ ] Task prompt

- Example: Got the hospital's itemized statement for my ER visit (claim 88-4471), it's attached. My deductible is $1,500 and I'd already met $1,150 of it this year, then 20% coinsurance, and the plan pays at most $5,000 for an ER visit. The hospital billed way more than the allowed amounts. How much does the insurer pay and how much do I owe?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows this plan's own allocation steps: billed amounts ignored, auto deductible per event, cap applied to the insurer's share, whole cents with half cents rounded up
    - Why bundle: Anyone who explains a claim bill (patient, adjuster, billing office) can use it, and it can work together with other insurance skills
- Unique and specific to the task prompt: No
  - Reason: It works for any health or auto claim split from allowed amounts, not just these claims
- Reasonable: No
  - Reason: The situation is real, but splitting one claim is basic arithmetic, and the insurer's Explanation of Benefits already gives the answer
- Why this specific skill: The order of deductible, coinsurance and cap, and the auto and rounding rules, are written only in the skill
- Could other common skills do it: No
  - Reason: Plans differ on these steps, and the run has no source for this one's rules and the answer line format except the skill

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the insurer and patient amounts the prompt asks for. The expected amounts are computed by a Decimal solver in claims.py from the case's lines (CSV, or the rows its PDF was printed from) and the terms the prompt states, not pasted. The line format and two-decimal dollars are stated in the skill's Output format
- Too vague, what it would miss: Not too vague; every claim line is compared exactly, so a wrong cent, a swapped share or a missing claim is rejected
- Corner cases: Spaces inside a line are normalized, but "$1,234.56" or a thousands comma is rejected, as the skill says. Terms are typed into each verifier file, so an agent that reads a term differently from the prompt is judged against the typed one. The half cent case (case 004) is handled with ROUND_HALF_UP; otherwise none found

Feedback from human on verifiers:

TBA

## [ ] preference-aware-flight-booking

**Decision: Revise. The situation is real (a booker picks the flight and seat that fit a traveller's preferences), but the points out of 100 are invented and the flights are made up. State the preferences as people do, with real trade-offs (a window, no red-eye, up to $150 more for nonstop), and use a saved copy of real search results for each route, so the answer still follows exactly**

Author: Swaha Roy (swaharoy)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: ranking, flight booking

Difficulty: TBA
  - Reason: TBA

Skill summary: It picks the one-way flight and seat that best suit a traveller's stated preferences for seat type, departure time and nonstop travel, from a list of flight search results

Background (non-technical general description): Travel agents and booking assistants have to pick flights that fit what a traveller prefers, such as a window or aisle seat, daytime or overnight travel, and nonstop or connecting flights. The task gives these preferences as points, and asks which flight and seat fit best from an airline search export

### [ ] Task prompt

- Example: Maya Chen needs O'Hare to Heathrow on {{+58d>work|%A, %B %-d}}. I pulled up her traveller profile: window seat 45, overnight departure 30, nonstop 25. The search export is attached, can you pick her flight and seat?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows the traveller profile's own points scheme and the search export's column layout
    - Why bundle: Any travel booker can use it, and it can work together with other travel skills
- Unique and specific to the task prompt: No
  - Reason: It works for any traveller profile and any search export
- Reasonable: No
  - Reason: The situation is real, but the points out of 100 are invented and the flights are made up
- Why this specific skill: The scoring, the overnight window, the first departure rule and the fare tie break are defined only in the skill
- Could other common skills do it: No
  - Reason: Other skills do not know how the points are scored or how ties are broken, and the run has no source for them

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the flight and seat the prompt asks for. The accepted bookings are computed by rules.py solve from the case's search_results.csv and the profile typed in each verifier, not pasted. It accepts every option and seat that ties on score and fare, as the skill says. The two lines are stated in the skill's Output format
- Too vague, what it would miss: Not too vague; an option that scores lower or costs more is rejected, and the seat must reach the best score
- Corner cases: The seat word must be capitalized exactly (Window, Aisle, Middle), and extra lines in the block are rejected. A departure at 00:00 to 05:59 would count as daytime, which the skill's wording leaves open. Fares are compared in rounded cents, so equal fares tie correctly

Feedback from human on verifiers:

TBA

## [ ] prereq-semester-planner

**Decision: Revise. The situation is real (a student spreads their remaining courses over semesters, prerequisites first and under a credit limit), but the checker accepts only the one plan the made-up advisors' fill rule gives, which makes it a textbook prerequisite-ordering exercise. Make the goal the student's real one, finishing in as few semesters as possible, have the checker accept any valid plan that does, and take the courses and prerequisites from a real university's catalog**

Author: Pahchan Garg (pahchangarg)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: scheduling, course planning

Difficulty: TBA
  - Reason: TBA

Skill summary: It lays out a student's remaining courses term by term so that prerequisites come first and no term goes over the student's credit limit, or says when that cannot be done

Background (non-technical general description): At universities, degree planning software tells students which courses they still need. Many courses have prerequisites, which must be finished first, and each term has a limit on the credits a student may take. Academic advisors and students use a plan to spread the remaining courses over terms so that the degree can be completed

### [ ] Task prompt

- Example: I'm doing the CS minor part time and can only manage 8 credits a semester. Here's my remaining courses export from the degree planner. Can you lay out which courses I take each semester?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows the department's own way of filling a term and its own order of blockers, on the degree planner's export
    - Why bundle: Any student or advisor can use it, and it can work together with other course planning skills
- Unique and specific to the task prompt: No
  - Reason: It works for any remaining-courses export and credit limit
- Reasonable: No
  - Reason: The situation is real, but only the plan from a made-up fill rule passes, not any plan that finishes as soon as possible
- Why this specific skill: The audit order, the skip and try later rule and the blocker order are defined only in the skill
- Could other common skills do it: No
  - Reason: Other skills would find some valid plan, but not the one the advisors' fill rule gives, and the blocker wording is only in the skill

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the plan or the blocker the prompt asks for. The expected lines are computed by planner.py with check_catalog, ready_courses and check_plan from the case's CSV and the cap the prompt gives, not pasted. The Semester and Blocked line forms are stated in the skill's Output format
- Too vague, what it would miss: Not too vague; a plan must match term by term and in order, so another valid plan is rejected, as the skill's fill rule requires
- Corner cases: Lines are compared exactly after strip, so "Semester 1: A,B" without the space fails. Course codes are case sensitive. Duplicate course codes or a blank code would raise in the solver, not in a run

Feedback from human on verifiers:

TBA

## [ ] pt-constraint-check

**Decision: Revise. A real need (an adviser checks a proposal against the client's limits before sending it), but case 002's prompt lists NVTX, ORBL, QNTM, HLXA and PWRG while its verifier uses NVDA, AAPL, MSFT, UNH and XOM, so an agent that follows the prompt is marked wrong; make the two match, with real tickers**

Author: Lijia Huang (lijiahuang1998)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: validation, portfolio limits

Difficulty: Easy
  - Reason: Each check is a comparison with a limit given in the prompt; the only traps are adding up each industry's weights, a weight exactly at its limit being fine, a negative weight, weights that do not add up to 100%, and an all-cash portfolio

Skill summary: Before sending a client a proposed portfolio, an adviser checks it against the limits agreed with that client, such as at most 25% in any one stock, at most 45% in one industry, at least 5% kept in cash and only the stocks the client allows; it lists every limit the proposal breaks and which stock, industry or cash line breaks it; for example, 27% in Coinbase breaks the 25% cap, Coinbase is not on the allowed list, and 2% cash is under the 5% minimum

Background (non-technical general description): Investment advisers and fund managers agree limits with each client, such as how much may sit in one stock or one industry sector and how much must stay in cash, and they check each proposed portfolio against those limits before trading. A compliance analyst or portfolio manager would need this check done. The rules are summarized in the skill.

### [ ] Task prompt

- Example: Our moderate-risk client's proposed allocation is attached (the CASH row is the cash weight). Their limits: max 25% in any one position, max 45% per sector, at least 5% cash, and they only allow NVDA, AAPL, MSFT, UNH, JNJ, XOM and CVX. Does it comply? List anything it breaks.
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Any adviser or portfolio manager who checks a proposed allocation against client limits can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any allocation and any set of investor limits, not just this prompt
- Reasonable: Yes
  - Reason: Advisers really check a proposal against a client's limits before sending it
- Why this specific skill: The rule names, what each rule's subject is and the at-the-limit tolerance are fixed by this skill
- Could other common skills do it: N/A
  - Reason: This skill is already general

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Partly
  - Reason: It checks the verdict and every violation line, and the expected lines are computed by the solver in verifiers/rules.py from the limits and holdings, and every format rule it enforces is in the skill's Output format. But use case 002's prompt lists the holdings NVTX, ORBL, QNTM, HLXA and PWRG while verifier_002.py:6 uses NVDA, AAPL, MSFT, UNH and XOM, so it expects a compliant answer where the prompt's own tickers are all outside the allowed list
- Too vague, what it would miss: Not too vague; it compares the verdict line exactly and the set of violation lines exactly, and rejects a missing, extra or repeated line
- Corner cases: Use case 002 as above: an agent that follows the prompt reports five disallowed-ticker violations and is marked wrong. Otherwise at-the-limit values are handled with a 1e-9 tolerance and sums are rounded to 12 decimals, and the empty-holdings case 004 is covered; matching is case-sensitive, so "violation:" or a lower-case subject is rejected

Feedback from human on verifiers:

TBA

## [ ] pt-technical-signals

**Decision: Revise. A real need with real price downloads, but the skill uses a non-standard "simple" RSI instead of Wilder's RSI that every chart (Yahoo, TradingView, brokers) shows, and the dividend-adjusted close instead of the close charts use, so the right answer differs from what the trader sees; switch to the standard RSI and the plain close**

Author: Lijia Huang and Jinzhe Xu (gitaher)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, technical analysis

Difficulty: TBA
  - Reason: TBA

Skill summary: From a stock's daily closing prices, it works out its short-term and long-term average prices, a measure of whether it has risen or fallen too fast, and whether those suggest buying or selling on a chosen date

Background (non-technical general description): Technical analysis looks at a stock's past prices to guide trades. Common tools are moving averages (average closing prices over a set number of days), the RSI (a 0 to 100 gauge of recent buying versus selling momentum) and crossover rules, where a short average crossing a long one signals a buy or sell. Traders and analysts compute these from price history downloads such as those from Yahoo Finance. The rules are summarized in the skill.

### [ ] Task prompt

- Example: Looking back at a trade I didn't take. I pulled Coca-Cola's daily history off Yahoo Finance, it's attached. Where were the 20-day and 50-day simple moving averages and the 14-day RSI at the close on March 31, 2025, and was it a buy, sell or hold by our crossover rule?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone who looks at a stock's price history can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any ticker, date and windows
- Reasonable: Yes
  - Reason: Traders really check moving averages, RSI and the crossover at a past date
- Why this specific skill: It fixes the conventions: Adj Close for Yahoo files, the simple RSI instead of Wilder's, and the buy and sell rule
- Could other common skills do it: No
  - Reason: A common agent would use Wilder's RSI and Close, and the export formats and the signal rule are defined only in the skill

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the two averages, the RSI and the signal the prompt asks for, the expected values come from logic.py run on the case's file or the prices told in the prompt, and the four lines with 2 decimals are in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares every line as text at 2 decimals, so using Close instead of Adj Close or Wilder's RSI fails
- Corner cases: Rows after the as-of date are dropped (case 003 has a bad tick on Jan 14), the nasdaq file is newest first and is sorted, and the flat OTC stock of case 005 gives RSI 50.00 only when no price moved in the window. Numbers are compared as 2-decimal text, so a value on a rounding boundary computed a different way could be rejected; labels are matched without case

Feedback from human on verifiers:

TBA

## [ ] restatement-aware-growth-calculator

**Decision: Revise. Real filings and a real need (revenue growth as it could be known on a date, after a company restated a year), but the attached tracker export already lists every filing's figure and date, leaving a filter and a division; have the person ask only the question and the agent find the original and amended 10-K filings on SEC EDGAR itself, keeping the traps (a restatement replaces the original only once published, units in thousands or millions)**

Author: Thomas Wu (Thomas-Wu-01)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, company financials

Difficulty: TBA
  - Reason: TBA

Skill summary: It works out a company's year-over-year revenue growth as of a given date from its filings, using the restated figures published by then and putting thousands and millions on the same scale

Background (non-technical general description): Public companies file financial reports with regulators, and they sometimes later publish an amended filing that restates earlier figures. Filings may also state amounts in units, thousands or millions. Financial analysts compute year-over-year revenue growth and need to use the figures that were known as of a particular date

### [ ] Task prompt

- Example: Spire Global: revenue growth from fiscal 2023 to fiscal 2024, as things stood on July 1, 2025. The export from our filings tracker is attached.
- Natural or too structured: Too structured
  - Reason: An investor would not have a filings tracker export listing every filing's revenue and date

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It reads the tracker's filings.csv columns and follows its restatement and as-of date rules
    - Why bundle: Any analyst working with company filings can use it, and it can work together with other finance skills
- Unique and specific to the task prompt: No
  - Reason: It works for any company, years and as-of date in the export
- Reasonable: No
  - Reason: The need is real, but the attached export already does the hard part, finding each filing's figure
- Why this specific skill: The rule that a later amended filing replaces the original, and the statuses for missing or undefined cases
- Could other common skills do it: No
  - Reason: The picking rule, the status names, the rounding and the answer format are only in the skill

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks status, filings, currency and growth. The expected lines are computed from the case's filings.csv by a solver (growth.py), and the format rules are all in the skill
- Too vague, what it would miss: Not too vague; it compares every line exactly, with only the number of decimals free on Earlier and Later
- Corner cases: A tiny negative growth rounds to -0.00 in the solver (the Decimal keeps its sign) while the skill does not say how to write it. Two filings with the same published date would also pick the first row, which the skill does not say

Feedback from human on verifiers:

TBA

## [ ] schedule-change-reconciler

**Decision: Revise. The need is real (an organizer needs the final schedule, what was cancelled and what still clashes after a week of changes), but no one exports a CSV from a conference tool and writes the changes as a command list ("Swap rooms of S04 and S07."). Give the inputs as people have them, the program as published (a web page, PDF or pasted list) and the organizers' messages written naturally ("can we push Jae's pandas talk after lunch, Lakeview is taken"; "Amara is out sick, cancel her panel"), including later corrections, and let the agent work out the final schedule; the checker stays exact on the final rooms, times, cancellations and clashes**

Author: Wyatt Bellinger (WyattBellinger)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: reconciliation, conference scheduling

Difficulty: TBA
  - Reason: TBA

Skill summary: It applies a conference's posted schedule changes in order to the original session list, then reports the final sessions in universal time, the cancellations and any room or speaker clashes that remain

Background (non-technical general description): Conference organizers publish a schedule of sessions with rooms, speakers and times, and then post a stream of changes such as cancellations, moves and swaps as the event approaches. Organizers and attendees need the final schedule once all changes are applied, including any room or speaker double-booking that remains. Times are given with different time zone offsets

### [ ] Task prompt

- Example: The schedule for Thursday changed a lot this week. Attached is the export from our conference tool and the change log from the organizers' channel, in the order they were posted. Can you work out the final schedule, what's cancelled, and which clashes are still left?
- Natural or too structured: Too structured
  - Reason: No one exports a CSV from a conference tool and writes the changes as a command list

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It reads the conference tool's CSV export and the organizers' fixed change wording
    - Why bundle: Any conference or event organizer can use it, and it can work together with other scheduling skills
- Unique and specific to the task prompt: No
  - Reason: It works for any export and change log in this format
- Reasonable: No
  - Reason: The need is real, but the inputs are a tool export and an invented command list instead of the published program and natural messages
- Why this specific skill: Cancel keeps details, corrections apply in place, times convert to UTC and clashes have a set definition
- Could other common skills do it: No
  - Reason: The change wording, the cancel and reinstate rules and the clash definition are only in the skill

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the final sessions, cancellations and clashes. The expected lines come from a replay (oracle.py) of the case's schedule.csv and changes.csv, and the line formats are in the skill
- Too vague, what it would miss: Not too vague; every session, cancelled and conflict line must match exactly
- Corner cases: The oracle raises an error on a change the skill does not call invalid, such as cancelling a session that is already cancelled or reinstating an active one, so such a log would crash the verifier instead of being scored

Feedback from human on verifiers:

TBA

## [ ] thrift-markdown

**Decision: Revise. The need is real (a charity shop volunteer pricing the floor by the shop's markdown rules), but every prompt attaches an export from the shop's till, and a till that knows each tag date would already ring up the price; the volunteer should type or photograph the items on the rail, or attach the shop's own donation sheet, and the price rules stay in the skill**

Author: Chloe (chloep23)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, charity retail pricing

Difficulty: Easy
  - Reason: Work out each item's age from its tag date, take the bigger of the age and colour discounts, round half a cent up and apply the 0.50 minimum; the traps are the band edges (exactly 14, 28 and 42 days), not adding the two discounts, and a tag price already under 0.50, which keeps its price

Skill summary: A volunteer at a charity second-hand shop asks what each item on the shelves sells for today and which old items to take off; items get cheaper the longer they sit (25% off after 2 weeks, 50% after 4, taken off after 6) and this week's tag colour is half off, taking the bigger discount, never both, and nothing under $0.50; for example, with blue as the colour of the week, an $18 blue denim jacket tagged 20 days ago sells for $9.00 (half off, not 25% plus 50%) and a 75-cent blue paperback sells for $0.50

Background (non-technical general description): A charity thrift shop sells donated goods and commonly lowers the price of items the longer they sit unsold, often with a weekly coloured tag that gets an extra discount. Shop volunteers must work out each item's current price and which old items to take off the shop floor. The rules are summarized in the skill.

### [ ] Task prompt

- Example: Morning! This week's half-off tag is blue. Can you tell me what everything on the floor rings up at today, and what needs pulling? The tagged items export from the till is attached.
- Natural or too structured: Too structured
  - Reason: Every prompt attaches the till's export of tagged items, which no volunteer has: a till that knew the tag dates would already price the items

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: The skill follows one charity shop's own markdown schedule, colour of the week and 0.50 minimum, and its till export columns
    - Why bundle: Any volunteer at the shop can use it, and it can work together with other shop skills
- Unique and specific to the task prompt: No
  - Reason: It works for any day and any colour of the week with any tagged-items export
- Reasonable: Yes
  - Reason: Volunteers need to price the floor and pull old items every day
- Why this specific skill: The prices depend on the shop's own age bands, the larger-discount-only rule and the minimum price
- Could other common skills do it: No
  - Reason: The markdown rules are not attached anywhere else and the run has no internet access, so they exist only in the skill

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the price or pull of each item as the prompt asks. The expected lines are computed by shop.price_lines from the case's CSV with the run's date, using whole cent arithmetic; the RULES table in shop.py:21 is copied from the skill. Line format is stated in the skill
- Too vague, what it would miss: Not too vague; every item line is compared exactly, in the export's order, and extra lines are rejected
- Corner cases: None found; the age edges 14, 28 and 42 and tag prices under 0.50 appear in the cases and the half-up rounding is done on integers. Two spaces inside a line are not tolerated, which the skill's format already rules out

Feedback from human on verifiers:

TBA

## [ ] transcribe-exams

**Decision: Revise. A real need (a teacher turning a past state exam into a question bank or review packet), but three changes: no teacher wants a questions.json file, they want the finished end-to-end booklet or review packet (the chosen questions laid out ready to print or share); the Regents exams are published on the state education department's site, so the agent should fetch the exam itself rather than have it attached; and the checker only looks for a short phrase from each question, so a question cut short or missing its answer choices would pass**

Author: fancasey
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: data extraction, exam transcription

Difficulty: TBA
  - Reason: TBA

Skill summary: It transcribes the complete questions on a chosen range of pages of an exam booklet into a structured list of prompts, subquestions and the pages they came from

Background (non-technical general description): Instructors, teaching staff and students often need the questions from a past exam turned into text, for example to build a question bank or practice set. Exams are usually distributed as PDF booklets, with questions that may have several parts and run across pages

### [ ] Task prompt

- Example: I've attached the August 2026 Algebra II Regents. Could you transcribe the complete questions on pages 20 through 24 into questions.json? I need each question's text, its separate parts and which pages it's on, for our question bank.
- Natural or too structured: Too structured
  - Reason: Every prompt asks for a questions.json file with set keys, which is a developer's format; a teacher asks for the review packet or booklet itself

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows the question bank's own questions.json layout and its own rules for what a complete question and a subquestion are
    - Why bundle: Anyone who turns exam PDFs into question banks can use it, and it can work together with PDF skills
- Unique and specific to the task prompt: No
  - Reason: It works for any page range of any exam booklet
- Reasonable: Yes
  - Reason: Teachers and tutors do build question banks and flashcards from past exams
- Why this specific skill: The rules for complete questions, subquestions and pages are the project's own
- Could other common skills do it: No
  - Reason: A common PDF skill would read the text but not know which questions count as complete, what a subquestion is or the JSON layout

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Partly
  - Reason: It checks the right questions, their pages and the number of subquestions, and the JSON keys are in the skill. But the expected answer is pasted, not computed from the PDF (QUESTION_PAGES, PROMPT_ANCHORS and SUBQUESTION_ANCHORS in exam.py), and the transcribed text is only checked for a short fragment
- Too vague, what it would miss: It would accept a prompt that holds the anchor phrase but is cut short or wrong elsewhere, such as missing answer choices or a wrong figure text, because only a fragment like "The value of" must appear (exam.py:105). Subquestions are also checked only by one fragment each
- Corner cases: A right transcription is rejected if it splits question 36 into a different number of subquestions than 4, or if a line break hyphenates an anchor phrase (exam.py:108, 112). A prompt that only contains a fragment such as "is equivalent to" can pass for the wrong question text

Feedback from human on verifiers:

TBA

## [ ] tsp-map

**Decision: Revise. The need is real (visit a few stops, such as open houses, survey stakes or errands, by the shortest round trip), but nobody gives their stops as metres on a grid: the person should give real addresses or places, or pick them on a map, and the agent should use a real map (street distances or travel times) to find the best order**

Author: andrewhamara
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: optimization, route planning

Difficulty: TBA
  - Reason: TBA

Skill summary: It finds the shortest round trip that visits a handful of places once each and returns to the start, given their positions on a flat plan

Background (non-technical general description): This is the travelling salesman problem, a classic route-planning puzzle of finding the shortest round trip that visits every place once and returns to the start. It is relevant to anyone planning a delivery, a drone flight or a warehouse picking route over a small set of locations

### [ ] Task prompt

- Example: Planning tomorrow's drone inspection at the wind farm. The drone takes off from the base, photographs turbines T1 to T4 and comes back to the base. On the site grid, in metres east and north of the gate, the base is at 289 east 27 north, T1 at 370 east 47 north, T2 at 300 east 93 north, T3 at 30 east 157 north and T4 at 454 east 247 north. What's the shortest loop, and how long is it?
- Natural or too structured: Too structured
  - Reason: Every prompt gives the stops as coordinates in metres on a grid, which nobody has; people give addresses or point on a map

### [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone who plans a round trip over a few places can use it, and it can work together with mapping or planning skills
- Unique and specific to the task prompt: No
  - Reason: It works for any small set of places on a grid
- Reasonable: Yes
  - Reason: Drone paths, picking routes and errands are real round trip problems
- Why this specific skill: Legs are rounded to the metre before adding, which changes the lengths
- Could other common skills do it: No
  - Reason: Trying every order is general knowledge, but the leg rounding with a half rounding up is only in the skill and changes the reported length

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks a shortest round trip and its length. The expected length is computed by Held-Karp on the rounded legs in route.py from the places typed in from the prompt, any shortest route is accepted, and the Route and Length lines are in the skill
- Too vague, what it would miss: Not too vague; it recomputes the length of the route given and requires it to equal the shortest and to match the Length line
- Corner cases: Place names are compared with case and a leading "the" ignored (route.py:72), so "Stake 1" must be written as that, and a name with extra words such as "Truck (start)" is rejected. Ties and either direction are accepted. The half rounding up is done in integers (route.py:12-15)

Feedback from human on verifiers:

TBA

## [ ] vc-report-generator

**Decision: Revise. Tracking and screening YC startups is a real investor need, and this is the base for the vc- group (vc-query-evaluator, vc-yc-extractor, vc-data-normalizer and vc-graph-builder merge into it). As written the YC directory is attached as an export, competitors are companies with the same second industry tag, and the risk score is an invented rubric; the agent should look the company up itself on YC's public directory and the web, judge competitors by what the companies actually do, and apply screening criteria stated the way a fund states them, writing the screening memo for the partner meeting**

Author: as620-rgb
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: RAG, venture screening

Difficulty: TBA
  - Reason: TBA

Skill summary: It works out the facts for a fund's screening memo on a Y Combinator company, namely its industry, its competitors in the directory, a risk score and a recommendation as of a given year

Background (non-technical general description): Y Combinator (YC) is a well-known US startup accelerator that publishes a directory of the companies it has funded. Venture capital funds write short screening memos on companies they are considering, covering competitors, risk and a recommendation. The rules are summarized in the skill
### [ ] Task prompt

- Example: I'm drafting the screening memo on Amplitude for Monday's partner meeting. The YC directory export is attached. Who does it compete with in there, and what risk score and recommendation does our rubric give it for 2026?
- Natural or too structured: Too structured
  - Reason: Every prompt attaches an export of YC's public directory, and the competitors and risk score follow the author's own rules rather than how a fund judges them

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It applies the fund's own risk rubric and its own definition of a competitor to the YC export
    - Why bundle: Any analyst writing a screening memo can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any company in the export and any year
- Reasonable: Yes
  - Reason: Analysts need the competitors, score and call for a screening memo
- Why this specific skill: The rubric's points, caps and thresholds are the fund's own
- Could other common skills do it: No
  - Reason: Other skills cannot know the fund's rubric, which exists only in the skill

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the competitors, risk score and recommendation. The expected values are computed from the export by competitors() and rules.score in memo.py, and the three lines are the ones in the skill's Output format
- Too vague, what it would miss: Not too vague; the competitor set, the score to two decimals and the recommendation all must match
- Corner cases: Competitors are split on commas and compared as a set ignoring case (memo.py:fields), so a blank Competitors line is accepted as "none" and a company named "None" would be dropped; no company name in the export has a comma, so none found in the data

Feedback from human on verifiers:

TBA

## [ ] zl166-ranked-choice-recounter

**Decision: Revise. A real need (a club, a student council or a co-op board counting its own ranked-choice vote), but in 3 of the 5 cases (001, 003, 004) the winner is decided by an invented tie rule (the name last in A to Z order is dropped), not by the votes: with the opposite order the winner changes; most cases should be decided by the votes, and where a tie decides, the group should state its own tie rule (such as drawing lots) or the agent should report the tie**

Author: Ziwen Liu (ZiwenLiu2002)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: simulation, elections

Difficulty: TBA
  - Reason: TBA

Skill summary: A small group (a garden club, a student council, a co-op board) held a vote where each person ranks the options in order instead of picking one; it counts the ballots: if no option is first on more than half of them, the option with the fewest first choices is dropped and each of its ballots goes to that voter's next choice still in the race, repeating until one option has more than half, and it reports the winner and the order options were dropped; for example, a garden club choosing a tree starts at oak 3, pine 3, maple 2, willow 1, so willow is dropped and its voter's next choice, maple, gets the vote, leaving oak, pine and maple tied at 3

Background (non-technical general description): Ranked-choice voting, also called instant-runoff voting, lets voters rank candidates in order of preference, and it is used in some elections around the world. If no candidate has a majority, the weakest candidate is dropped and their votes pass to the voters' next choices, repeating until someone wins. Election officials or observers may recount an election this way. The rules are summarized in the skill.

### [ ] Task prompt

- Example: We just ran our garden club's vote for which tree to plant by the entrance, ranked choice. Options were maple, oak, pine and willow. Nine members voted:

  1. oak, pine
  2. oak, maple
  3. oak
  4. pine, maple
  5. pine, oak
  6. maple, pine
  7. maple, willow, pine
  8. willow, maple
  9. pine, willow

  Could you do the instant-runoff count and tell me which tree won and who got knocked out along the way?
- Natural or too structured: Natural
  - Reason: N/A

### [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It uses one tie rule, that the tied candidate last in A to Z is eliminated, and its own answer format
    - Why bundle: Anyone who runs a ranked-choice vote can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any ranked-choice election, not just this prompt
- Reasonable: Yes
  - Reason: Clubs, councils and co-ops run ranked-choice votes and need a recount
- Why this specific skill: A tie for fewest votes needs one fixed rule, and case 003 depends on it
- Could other common skills do it: No
  - Reason: Instant runoff is well known, but the tie rule exists only in the skill, so another skill could eliminate a different candidate and give a different order

### [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the elimination order and the winner. The expected answer is computed by recount() in rcv.py from the ballots in the prompt or the attached ballots.csv, with a strict majority of the ballots still counting and the last name out on a tie. The two lines are in the skill's Output format. It ignores case, which the skill does not mention
- Too vague, what it would miss: Not too vague; the whole elimination order and the winner are compared, so a right winner with a wrong order is rejected
- Corner cases: Case 003 has a tie for fewest (Mateo and Tobias), and the code eliminates Tobias. Case 002 is won in the first round, so Eliminated must be none

Feedback from human on verifiers:

TBA
