---
name: yc-directory-filter
description: List the companies on a saved YC Startup Directory page that match an industry, a batch season and a range of batch years.
---

# Filtering a saved YC directory page

The person saved the YC Startup Directory page from their browser and attached the HTML. Answer from that page only, never from the live directory or memory: it is the list they are working from.

## Reading the page

Each company is a card, a link to `https://www.ycombinator.com/companies/<slug>`. Its name and location are shown, followed by its tags in order: first the **batch** (`Winter 2014` or `Summer 2012`), then the company's **industry**, then, on most cards, a narrower **sub-industry**. Read every card on the page; there are many.

## Matching

- **Industry** is the card's first tag after the batch. Compare the whole tag, ignoring case. A word that only appears in the sub-industry or inside a longer tag does not count: `Consumer Finance` as a sub-industry does not make a company a consumer company.
- **Season** is the batch's word, `Winter` or `Summer`. When the person names no season, every season counts.
- **Years** are the batch's year, and a range includes both of its ends: "2010 to 2014" includes 2010 and 2014.

## Output format

Explain briefly, then end the reply with `<answer>`, one matching company's name per line exactly as the card shows it, and `</answer>`, each on a line of its own. If no company matches, the only line is `none`. For example:

```
<answer>
Dropbox
GitLab
</answer>
```
