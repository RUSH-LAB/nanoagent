# Specification: the simulated medical information app

Written 25 December 2026. Nobody signed in, no key was used, nothing from a cloned repository was run. Branch `app-reading`, `apps/medical-information/`.

## Connector

https://github.com/JamesANZ/medical-mcp 2.1.0 at `9e98f2e` (MIT, LICENSE kept): the one the benchmark uses. There is no maker's own, since it reads several public sources.

## Tools: 9 of 17

`search-drugs, search-drug-safety, search-clinical-trials, get-health-statistics, search-medical-literature, get-article-details, search-drug-nomenclature, search-clinical-guidelines, search-pediatric-drugs`

Left out: four tools that search papers again (Google Scholar, top journals, pediatric journals, pediatric guidelines), the reranker (a paid model), and three tools about the server itself.

## Rules and sources (read 25 December 2026)

| Rule | Source |
|---|---|
| a name may be an ingredient or a brand; only drugs and packs come back | lhncbc.nlm.nih.gov/RxNav, getDrugs |
| recall classes I to III; reports of reactions prove no cause and no rate | open.fda.gov/fields, apis/drug/event |
| words joined by AND; AND, OR, NOT from left to right; "phrases" | pubmed.ncbi.nlm.nih.gov/help |
| indicators are found by the text of their name | who.int/data/gho/info/gho-odata-api |
| latest year only, 3 indicators; reviews and trials first; texts cut at 280 and 8,000 characters | the connector's source |

ClinicalTrials.gov's pages show no text without a browser, so its rules could not be read.

## Data a case supplies

Any of the lists `products`, `labels`, `concepts`, `reactions`, `recalls`, `shortages`, `trials`, `indicators`, `articles`.

```json
{"recalls": [{"number": "D-0200-2025", "product": "Metformin HCl ER Tablets, 500 mg", "classification": "Class II", "reason": "NDMA above limit", "firm": "...", "date": "2025-09-01"}],
 "reactions": [{"drugs": ["Ozempic", "semaglutide"], "counts": {"NAUSEA": 12345}}],
 "trials": [{"id": "NCT03548935", "title": "...", "status": "COMPLETED", "conditions": ["Obesity"], "interventions": ["Semaglutide"]}],
 "indicators": [{"code": "WHOSIS_000001", "name": "Life expectancy at birth (years)", "values": [{"country": "USA", "year": 2021, "value": 76.37, "sex": "Both sexes"}]}],
 "articles": [{"pmid": "33567185", "title": "...", "authors": ["Wilding JPH"], "journal": "N Engl J Med", "date": "2021-03-18", "abstract": "...", "publication_types": ["Randomized Controlled Trial"]}]}
```

## Not documented, and our choice

- A query no item fits wholly shows the items with the most of its words, at least half. PubMed itself would show nothing.
- A drug's name must be there with all its words, strengths and forms aside. Only the data knows that Ozempic is semaglutide.
- Guidelines are papers of such a type or with such a word in the title.
- PubMed's [tags] and * are refused.

## Changed after the review

- Only a strength with its unit is passed over, so penicillin G is not penicillin V. HCl is hydrochloride, ER and XR are extended release.
- The connector's own tables are used: 12 drugs and their brands (trials only), other names of indicators, organizations and their initials.
- A status in a question for trials puts those trials first.
- A cut list says so: "Recalls: 10 of 15. Raise limit for more" (ours).
- Also refused in the data: a trial under way that starts after the run's date, a year after the run's, a value shown as 0, and repeated shortages, reactions, dois and pmc_ids.
