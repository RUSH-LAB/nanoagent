# Plan for the revise-needed tasks

Written on 2026-12-24: what is left to do on each of the 36 tasks in `tasks/revise-needed/`. "What staff asked" is each review's Decision, shortened; every other column is a proposal by Claude that staff have not checked. Nothing has been merged or changed.

Four tasks look finished. The other 32 are 29 pieces of work, since the four tc82 tasks become one: 4 small (wording or a case or two), 9 medium (several cases or the checker) and 16 large (a rebuild). A * marks work the staff Decision does not ask for.

| Task | What staff asked | Done already? | What is left | Size | Needs from staff |
|---|---|---|---|---|---|
| [complementary-or-contrastive](revise-needed/complementary-or-contrastive.md) | Real words from real languages; keep the check that the words decide every gap | yes | Staff confirm | – | Nothing |
| [concept-gap-detection](revise-needed/concept-gap-detection.md) | Real topics (such as OpenAlex) and a real, pinned embedding model | yes | Staff confirm | – | Question: are the gaps it finds believable enough? |
| [contact-deduplicator](revise-needed/contact-deduplicator.md) | Compare phone numbers with Google's libphonenumber | yes | Staff confirm | – | Nothing |
| [customs-manifest-audit](revise-needed/customs-manifest-audit.md) | Real US tariff schedule, duty rates and rules; drop the low-price check | yes | Staff confirm | – | Question: are hand-made manifests fine? |
| [identifier-validator](revise-needed/identifier-validator.md) | Remove hyphens in an IBAN and an "ISBN" label; recompute | no | Skill rule, checker, answers of 001 and 005 | small | Nothing |
| [mbpp-concept-tagger](revise-needed/mbpp-concept-tagger.md) | Same file order on every computer | no | Match lines by file name, or state plain character order | small | Nothing |
| [pt-constraint-check](revise-needed/pt-constraint-check.md) | Same real tickers in case 002's prompt and checker | no | Put the checker's tickers in the prompt | small | Nothing |
| [zl166-ranked-choice-recounter](revise-needed/zl166-ranked-choice-recounter.md) | Votes, not an invented tie rule, decide most cases | no | New tie rule; new ballots for some of 001, 003, 004 | small | Nothing |
| [debt-maturity-schedule](revise-needed/debt-maturity-schedule.md) | Compute Microsoft's "not disclosed"; write the conventions in the skill; maybe replace 010 | no | All three | medium | Nothing |
| [meal-plan-grocery](revise-needed/meal-plan-grocery.md) | Standard kitchen conversions, so the list reads sensibly | no | Conversion table; recompute all 10 cases | medium | Nothing |
| [metro-route-planner](revise-needed/metro-route-planner.md) | Rider only asks; agent downloads BART's timetable | no | New prompts and skill step; saved copy only for the checker | medium | Question: newest timetable, or one fixed by date? |
| [nasdaq100-weekly-drop](revise-needed/nasdaq100-weekly-drop.md) | Investor only asks; agent fetches members and prices | no | Find a price source; new prompts and skill step | medium | Question: which price source, if agents cannot use Nasdaq's? |
| [oscar-film-finder](revise-needed/oscar-film-finder.md) | Use the Academy's own records, not a GitHub file | no | New source in the skill; rebuild and check the answers | medium | Question: which source, if agents cannot open the Academy's site? |
| [parcel-postage](revise-needed/parcel-postage.md) | Person gives only the boxes; agent looks up USPS prices and zones | no | New prompts and skill step; prices fixed by date or refreshed | medium | Nothing |
| [prereq-semester-planner](revise-needed/prereq-semester-planner.md) | Fewest semesters; accept any valid plan; real university catalog | no | New checker; real courses in every case | medium | Nothing |
| [pt-technical-signals](revise-needed/pt-technical-signals.md) | Wilder's RSI and the plain close | no | Skill, checker, recompute all 10 cases | medium | Nothing |
| [thrift-markdown](revise-needed/thrift-markdown.md) | Typed or photographed items, or the shop's donation sheet, not a till export | no | New inputs in all 10 cases | medium | Nothing |
| [houston-crash-qa](revise-needed/houston-crash-qa.md) | Real public crash records, such as TxDOT's CRIS | no | Get an extract; fit skill and checker to its columns | large | Real data: a CRIS extract |
| [library-fines](revise-needed/library-fines.md) | Real libraries' own fines pages | no | Find the pages; rebuild all 10 cases | large | Question: may borrowing histories stay hand-made? |
| [pc-claim-allocation](revise-needed/pc-claim-allocation.md) | Does the hospital's bill match what I owe, over a year of claims? Merge pc-coverage-timeline in | no | New skill, checker and cases | large | Question: health only, or auto claims too? |
| [preference-aware-flight-booking](revise-needed/preference-aware-flight-booking.md) | Preferences as people state them; saved real search results | no | New rules; real results for every route | large | Real data: saved flight searches |
| [restatement-aware-growth-calculator](revise-needed/restatement-aware-growth-calculator.md) | Person only asks; agent finds the filings on SEC EDGAR | no | New skill steps and prompts; replace the invented companies in 006–010* | large | Question: which contact may agents give the SEC, which asks for one? |
| [rsu-next-vest](revise-needed/rsu-next-vest.md) | Real equity portals' export formats | no | Rebuild the files in all 10 cases | large | Real data: sample exports |
| [run-splits](revise-needed/run-splits.md) | Real GPX files of real runs | no | Collect runs; rebuild all 10 cases | large | Real data: runs we may publish |
| [schedule-change-reconciler](revise-needed/schedule-change-reconciler.md) | Published program and naturally written messages | no | Rebuild the inputs of all 10 cases | large | Question: must the conference be real? |
| [sportsbrief-schedule](revise-needed/sportsbrief-schedule.md) | Real teams' calendars; replace 008; prompts that do not list the outputs | no | Rebuild all 10 cases | large | Nothing |
| [tax-refund-estimate](revise-needed/tax-refund-estimate.md) | Real-form tax documents; add the earned income credit or rule it out | no | Make the forms; settle the credit (002, 003, 008) | large | Nothing |
| [tc82-dialect-corpus-filter](revise-needed/tc82-dialect-corpus-filter.md) | Merge the four tc82 tasks; real posts and chat exports | no | Becomes one task with the other three tc82 tasks; new skill, checker and cases | large | Real data: posts and chats we may publish |
| [tc82-habitual-be-tabulator](revise-needed/tc82-habitual-be-tabulator.md) | Merge the four tc82 tasks; real posts and chat exports | no | Becomes one task with the other three tc82 tasks; new skill, checker and cases | large | Real data: posts and chats we may publish |
| [tc82-text-stream-cleaner](revise-needed/tc82-text-stream-cleaner.md) | Merge the four tc82 tasks; real posts and chat exports | no | Becomes one task with the other three tc82 tasks; new skill, checker and cases | large | Real data: posts and chats we may publish |
| [tc82-transcript-normalizer](revise-needed/tc82-transcript-normalizer.md) | Merge the four tc82 tasks; real posts and chat exports | no | Becomes one task with the other three tc82 tasks; new skill, checker and cases | large | Real data: posts and chats we may publish |
| [timeclock-overtime-pay](revise-needed/timeclock-overtime-pay.md) | Real time-clock apps' export formats | no | Rebuild the files in all 10 cases | large | Real data: sample exports |
| [transcribe-exams](revise-needed/transcribe-exams.md) | A finished booklet; agent fetches the exam; check whole questions | no | New output, prompts and checker | large | Question: PDF or Word booklet? |
| [transit-fare-check](revise-needed/transit-fare-check.md) | Real networks' fares pages and trip exports | no | Pick networks; rebuild all 10 cases | large | Question: may trips be hand-made in the real format? |
| [tsp-map](revise-needed/tsp-map.md) | Real addresses and a real map | no | Pick a map service; new prompts and checker | large | Question: which map service, and how much tolerance? |
| [vc-report-generator](revise-needed/vc-report-generator.md) | Agent looks companies up; competitors by what they do; a fund's real criteria; write the memo | no | New skill, checker and cases; four vc- tasks merge in | large | Question: how can code decide who competes? |

## Open decisions

- Do staff agree that the first four are finished and can move to done?
- May a task keep 10 cases? The README and the check want exactly 5, and 23 of these tasks have 10.
- Who provides the real data: crash records, flight searches, runs, portal and time-clock exports, posts and chats?
- When an agent looks something up live, is the answer fixed to a date or refreshed? The README's fixed answers favour a date.
- How can code judge competitors in vc-report-generator, with no model as judge?
