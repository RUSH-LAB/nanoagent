---
name: write-memo
description: Writes an investment memo for a YC company, including competitors, a rule-based risk score, and a recommendation, and saves it. Use it when asked to produce and save such a memo.
---

# Write memo

## Job

Write a short investment memo for the YC company described in the task message. The memo must cover the company's overview, its competitors, a rule-based risk score, and a recommendation. Save the memo as a Markdown file, then provide the required answer fields.

Look the company up in the directory snapshot below by its slug. Compute and write files with your own tools, such as a shell or Python.

## Company facts

Use the directory entry facts by their plain-English roles:

- The company's slug is the lowercase identifier used in the memo file path.
- The company's name is the display name.
- The batch label is the exact text such as a season and year.
- The location is the exact location string.
- The tagline is the company's tagline.
- A company's industry is its first industry tag and its sub-industry its second tag; a company with one tag has an empty sub-industry.
- Its competitors are the other directory companies with the same sub-industry when its sub-industry is not empty; when it is empty, they are the other directory companies with the same industry and an empty sub-industry. Never the company itself.
- List competitors by name, sorted A to Z in plain character order (as Python's sorted() gives), and use that order everywhere.

## Risk score and recommendation

Compute the inputs:

1. Competitor count: the number of competitors.
2. Years since batch: the task's as-of year minus the directory entry's batch year, as a whole number.
3. Has sub-industry: true if the directory entry's sub-industry is not empty, otherwise false.

Compute the risk score in hundredths:

`clamp(30 + 10 * min(competitor_count, 4) - 2 * min(years_since_batch, 15) + (10 if the company has no sub-industry else 0), 0, 100)`

Clamp means: if the result is below 0, set it to 0; if it is above 100, set it to 100. Divide the clamped value by 100 to get the risk score. Format the risk score to two decimal places.

Recommendation:

- `INVEST` if the risk score is less than 0.35.
- `FURTHER_DD` if the risk score is less than 0.55.
- `PASS` otherwise.

Use exactly those strings.

## Memo file

The memo file path is `memos/<slug>.md`, where `<slug>` is the directory entry's slug exactly as given.

The file must contain exactly this structure:

- First line: `# Investment memo: <name>` where `<name>` is the company's name exactly as in the directory entry.
- A blank line.
- `## Overview`
- A blank line.
- The overview body: plain prose naming the company, its batch label exactly as in the directory entry, its location exactly as in the directory entry, and its tagline.
- A blank line.
- `## Competition`
- A blank line.
- The competition body: plain prose naming every competitor exactly as spelled in the directory, in sorted order, and no other directory company. If there are no competitors, write exactly `No direct competitors in the directory.`
- A blank line.
- `## Risk`
- A blank line.
- The risk body: exactly two lines:
  `Risk score: <risk score with two decimals>`
  `Recommendation: <INVEST, FURTHER_DD or PASS>`
- End with a newline.

Section bodies are plain prose, not headings or lists. Do not add extra sections, headings, or text beyond this structure. If the competitor list has entries, write the competition body as a single prose sentence using normal English commas and "and", with no other company names.

## Reference data

The YC directory snapshot, the same for every case; use these values exactly:

```
[
 {
  "slug": "doordash",
  "name": "DoorDash",
  "location": "San Francisco, CA, USA",
  "tagline": "Restaurant delivery.",
  "batch": "Summer 2013",
  "industries": [
   "Consumer",
   "Food and Beverage"
  ]
 },
 {
  "slug": "airbnb",
  "name": "Airbnb",
  "location": "San Francisco, CA, USA",
  "tagline": "Book accommodations around the world.",
  "batch": "Winter 2009",
  "industries": [
   "Consumer",
   "Travel, Leisure and Tourism"
  ]
 },
 {
  "slug": "coinbase",
  "name": "Coinbase",
  "location": "Los Angeles, CA, USA",
  "tagline": "Buy, sell, and manage cryptocurrencies.",
  "batch": "Summer 2012",
  "industries": [
   "Fintech",
   "Banking and Exchange"
  ]
 },
 {
  "slug": "groww",
  "name": "Groww",
  "location": "Bengaluru, KA, India",
  "tagline": "Making financial services simple, transparent and delightful. ",
  "batch": "Winter 2018",
  "industries": [
   "Fintech",
   "Asset Management"
  ]
 },
 {
  "slug": "instacart",
  "name": "Instacart",
  "location": "San Francisco, CA, USA",
  "tagline": "Marketplace for grocery delivery and pickup",
  "batch": "Summer 2012",
  "industries": [
   "Consumer",
   "Food and Beverage"
  ]
 },
 {
  "slug": "meesho",
  "name": "Meesho",
  "location": "Bengaluru, KA, India",
  "tagline": "Democratizing internet commerce for everyone in India",
  "batch": "Summer 2016",
  "industries": [
   "B2B",
   "Retail"
  ]
 },
 {
  "slug": "gitlab",
  "name": "GitLab",
  "location": "San Francisco, CA, USA",
  "tagline": "A complete DevOps platform delivered as a single application.",
  "batch": "Winter 2015",
  "industries": [
   "B2B",
   "Engineering, Product and Design"
  ]
 },
 {
  "slug": "oklo",
  "name": "Oklo",
  "location": "San Francisco, CA, USA",
  "tagline": "Emission free, always on power from advanced fission power plants.",
  "batch": "Summer 2014",
  "industries": [
   "Industrials",
   "Energy"
  ]
 },
 {
  "slug": "dropbox",
  "name": "Dropbox",
  "location": "San Francisco, CA, USA",
  "tagline": "Backup and share files in the cloud.",
  "batch": "Summer 2007",
  "industries": [
   "B2B",
   "Productivity"
  ]
 },
 {
  "slug": "billiontoone",
  "name": "BillionToOne",
  "location": "San Francisco, CA, USA",
  "tagline": "The genetic testing platform detecting and measuring disease.",
  "batch": "Summer 2017",
  "industries": [
   "Healthcare",
   "Diagnostics"
  ]
 },
 {
  "slug": "rigetti-computing",
  "name": "Rigetti Computing",
  "location": "San Francisco, CA, USA",
  "tagline": "Quantum coherent supercomputing.",
  "batch": "Summer 2014",
  "industries": [
   "Industrials",
   "Manufacturing and Robotics"
  ]
 },
 {
  "slug": "equipmentshare",
  "name": "EquipmentShare",
  "location": "Columbia, MO, USA",
  "tagline": "Cloud solutions for the construction industry.",
  "batch": "Winter 2015",
  "industries": [
   "Real Estate and Construction",
   "Construction"
  ]
 },
 {
  "slug": "matterport",
  "name": "Matterport",
  "location": "San Francisco, CA, USA",
  "tagline": "Turn physical objects and environments into 3D models in seconds.",
  "batch": "Winter 2012",
  "industries": [
   "Consumer",
   "Virtual and Augmented Reality"
  ]
 },
 {
  "slug": "amplitude",
  "name": "Amplitude",
  "location": "San Francisco, CA, USA",
  "tagline": "Digital Analytics Platform",
  "batch": "Winter 2012",
  "industries": [
   "B2B",
   "Analytics"
  ]
 },
 {
  "slug": "pagerduty",
  "name": "PagerDuty",
  "location": "San Francisco, CA, USA",
  "tagline": "Real-time visibility into critical apps and services all in one place.",
  "batch": "Summer 2010",
  "industries": [
   "B2B",
   "Engineering, Product and Design"
  ]
 },
 {
  "slug": "ginkgo-bioworks",
  "name": "Ginkgo Bioworks",
  "location": "Boston, MA, USA",
  "tagline": "Our mission is to make biology easier to engineer.",
  "batch": "Summer 2014",
  "industries": [
   "Healthcare",
   "Industrial Bio"
  ]
 },
 {
  "slug": "weave",
  "name": "Weave",
  "location": "Lehi, UT, USA",
  "tagline": "Customer communication and payments platform.",
  "batch": "Winter 2014",
  "industries": [
   "B2B",
   "Office Management"
  ]
 },
 {
  "slug": "pardes-bio",
  "name": "Pardes Biosciences",
  "location": "San Francisco, CA, USA",
  "tagline": "We break viruses",
  "batch": "Summer 2020",
  "industries": [
   "Healthcare",
   "Drug Discovery and Delivery"
  ]
 },
 {
  "slug": "embark-trucks",
  "name": "Embark Trucks",
  "location": "San Francisco, CA, USA",
  "tagline": "Self-driving semi trucks.",
  "batch": "Winter 2016",
  "industries": [
   "Industrials",
   "Automotive"
  ]
 },
 {
  "slug": "momentus",
  "name": "Momentus",
  "location": "San Francisco, CA, USA",
  "tagline": "The space infrastructure services company",
  "batch": "Summer 2018",
  "industries": [
   "Industrials",
   "Aviation and Space"
  ]
 },
 {
  "slug": "lucira-health",
  "name": "Lucira Health",
  "location": "Emeryville, CA, USA",
  "tagline": "Next generation infectious disease test kits",
  "batch": "Winter 2015",
  "industries": [
   "Healthcare",
   "Diagnostics"
  ]
 },
 {
  "slug": "segment",
  "name": "Segment",
  "location": "San Francisco, CA, USA",
  "tagline": "Software and APIs to collect, clean, and control customer data.",
  "batch": "Summer 2011",
  "industries": [
   "B2B",
   "Analytics"
  ]
 },
 {
  "slug": "algolia",
  "name": "Algolia",
  "location": "San Francisco, CA, USA",
  "tagline": "A developer-friendly and enterprise-grade search API.",
  "batch": "Winter 2014",
  "industries": [
   "B2B",
   "Engineering, Product and Design"
  ]
 },
 {
  "slug": "truebill",
  "name": "Truebill",
  "location": "Silver Spring, MD, USA",
  "tagline": "Live your best financial life",
  "batch": "Winter 2016",
  "industries": [
   "Fintech",
   "Consumer Finance"
  ]
 },
 {
  "slug": "twitch",
  "name": "Twitch",
  "location": "San Francisco, CA, USA",
  "tagline": "A global community creating the future of live entertainment.",
  "batch": "Winter 2007",
  "industries": [
   "Consumer",
   "Content"
  ]
 },
 {
  "slug": "plangrid",
  "name": "PlanGrid",
  "location": "San Francisco, CA, USA",
  "tagline": "Mobile applications for the construction industry.",
  "batch": "Winter 2012",
  "industries": [
   "Real Estate and Construction",
   "Construction"
  ]
 },
 {
  "slug": "bellabeat",
  "name": "Bellabeat",
  "location": "San Francisco, CA, USA",
  "tagline": "Tech-powered women's wellness.",
  "batch": "Winter 2014",
  "industries": [
   "Consumer",
   "Consumer Electronics"
  ]
 },
 {
  "slug": "cruise",
  "name": "Cruise",
  "location": "San Francisco, CA, USA",
  "tagline": "Self-driving cars.",
  "batch": "Winter 2014",
  "industries": [
   "Industrials",
   "Automotive"
  ]
 },
 {
  "slug": "benchling",
  "name": "Benchling",
  "location": "San Francisco, CA, USA",
  "tagline": "Unlocking the power of biotech with modern software for modern science",
  "batch": "Summer 2012",
  "industries": [
   "B2B"
  ]
 },
 {
  "slug": "casetext",
  "name": "Casetext",
  "location": "San Francisco, CA, USA",
  "tagline": "We make the world's laws free and understandable. ",
  "batch": "Summer 2013",
  "industries": [
   "B2B",
   "Legal"
  ]
 },
 {
  "slug": "bird",
  "name": "Bird",
  "location": "Amsterdam, NH, Netherlands",
  "tagline": "The world’s largest omnichannel communications platform",
  "batch": "Summer 2016",
  "industries": [
   "B2B",
   "Engineering, Product and Design"
  ]
 },
 {
  "slug": "brex",
  "name": "Brex",
  "location": "San Francisco, CA, USA",
  "tagline": "Business accounts, corporate cards, and spend management software.",
  "batch": "Winter 2017",
  "industries": [
   "Fintech",
   "Banking and Exchange"
  ]
 },
 {
  "slug": "the-athletic",
  "name": "The Athletic",
  "location": "San Francisco, CA, USA",
  "tagline": "Subscription sports media.",
  "batch": "Summer 2016",
  "industries": [
   "Consumer",
   "Content"
  ]
 },
 {
  "slug": "codecademy",
  "name": "Codecademy",
  "location": "New York City, NY, USA",
  "tagline": "The leading online learning platform for technical skills.",
  "batch": "Summer 2011",
  "industries": [
   "Education"
  ]
 },
 {
  "slug": "checkr",
  "name": "Checkr",
  "location": "San Francisco, CA, USA",
  "tagline": "People infrastructure for the future of work",
  "batch": "Summer 2014",
  "industries": [
   "B2B",
   "Human Resources"
  ]
 },
 {
  "slug": "lever",
  "name": "Lever",
  "location": "San Francisco, CA, USA",
  "tagline": "Talent Acquisition Suite that combines ATS + Talent CRM",
  "batch": "Summer 2012",
  "industries": [
   "B2B",
   "Recruiting and Talent"
  ]
 },
 {
  "slug": "clipboard",
  "name": "Clipboard",
  "location": "San Francisco, CA, USA",
  "tagline": "Every shift, Covered.",
  "batch": "Winter 2017",
  "industries": [
   "Consumer"
  ]
 },
 {
  "slug": "heap",
  "name": "Heap",
  "location": "Seattle, WA, USA",
  "tagline": "Captures user interactions with no code to generate analytics.",
  "batch": "Winter 2013",
  "industries": [
   "B2B",
   "Analytics"
  ]
 },
 {
  "slug": "sendwave",
  "name": "Sendwave",
  "location": "Boston, MA, USA",
  "tagline": "Instant, no fee international remittances.",
  "batch": "Winter 2012",
  "industries": [
   "Fintech",
   "Payments"
  ]
 },
 {
  "slug": "deel",
  "name": "Deel",
  "location": "San Francisco, CA, USA",
  "tagline": "The all-in-one HR and payroll platform for global teams",
  "batch": "Winter 2019",
  "industries": [
   "B2B",
   "Finance and Accounting"
  ]
 }
]
```

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "company": "<a company's directory slug, e.g. amplitude>",
  "name": "<the company's name>",
  "competitors": [
    "<string>"
  ],
  "years_since_batch": <a whole number: as_of_year minus the batch year>,
  "risk_score": <a number: number>,
  "recommendation": "<one of INVEST, FURTHER_DD, PASS>",
  "path": "<the path of the file you wrote besides answer.json, relative to your working directory, such as reports/x.json (never absolute)>"
}
```

Its fields:

- `company` (text): A company's directory slug, e.g. amplitude
- `name` (text): The company's name
- `competitors` (list): The names of its competitors, sorted A to Z; [] for none
- `years_since_batch` (whole number): as_of_year minus the batch year
- `risk_score` (number): The clamped hundredths divided by 100, such as 0.42 for 42
- `recommendation` (one of `INVEST`, `FURTHER_DD`, `PASS`)
- `path` (text): Where the memo is saved, `memos/<slug>.md`
