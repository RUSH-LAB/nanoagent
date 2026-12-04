---
name: extract-companies
description: Extracts YC companies from a directory snapshot matching a category, batch season, and year range. Use when asked to list filtered startups.
---

# Extract companies

## Goal

You are given a directory snapshot of company cards and a filter request. Find every card that satisfies the filter and produce one structured record for each matching card, in the order the cards appear.

## Input

The message contains all the cards and the filter request. Work only from that data. Do not add companies that are not on a card.

## Reading a card

For each card:

- Take the directory slug as the last part of the card's link, exactly as shown.
- Take the company's display name exactly as shown.
- The first pill contains the batch season and batch year. Parse the season word and the year number. The season is either Winter or Summer.
- The second pill is the card's main category.
- The third pill, if present, is the card's extra category. If there is no third pill, that value is an empty string.
- For the location, split on commas. The part before the first comma, trimmed, is the location's city portion. The part after the last comma, trimmed, is the country portion. If there is no comma, use the whole trimmed location as the city portion and an empty country portion.

## Filtering

Keep a card only when all of these hold:

- The requested category is empty, or it equals the card's main category ignoring letter case. The extra category is never considered.
- The requested batch season is "any", or it equals the card's batch season.
- The card's batch year is within the requested year range, including both the lower and upper bounds.

## Ordering and count

Keep matching cards in directory order, which is the order they appear in the snapshot. Do not reorder or sort them. Report the number of records with the list. If no card matches, the record list is empty and the number of records is zero.

## Copying values

Copy all text exactly as shown, including capitalization, spacing, and punctuation. Do not normalize or edit values. Years are whole numbers. A missing extra category is represented by an empty string.

## Tools

You may use a shell, Python, or any other available tools to compute the answer. The result must come from the data in the message.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "companies": [
    {
      "slug": "<the company's directory slug, the last part of its card link, e.g. rigetti-computing>",
      "name": "<the company's name exactly as its card shows it>",
      "season": "<one of Winter, Summer>",
      "year": <a whole number: the year of its batch pill, e.g. 2013 for Summer 2013>,
      "industry": "<the first industry pill after the batch pill, e.g. Consumer>",
      "sub_industry": "<the second industry pill, e.g. Food and Beverage; empty when the card has only one>",
      "city": "<the location's text before its first comma, e.g. San Francisco>",
      "country": "<the location's text after its last comma, e.g. USA>"
    }
  ],
  "count": <a whole number: how many companies match>
}
```

Its fields:

- `companies` (list): Every company that matches the filter, in directory order; [] for none
  - `slug` (text): The company's directory slug, the last part of its card link, e.g. rigetti-computing
  - `name` (text): The company's name exactly as its card shows it
  - `season` (one of `Winter`, `Summer`): The season of its batch pill, e.g. Summer for Summer 2013
  - `year` (whole number): The year of its batch pill, e.g. 2013 for Summer 2013
  - `industry` (text): The first industry pill after the batch pill, e.g. Consumer
  - `sub_industry` (text): The second industry pill, e.g. Food and Beverage; empty when the card has only one
  - `city` (text): The location's text before its first comma, e.g. San Francisco
  - `country` (text): The location's text after its last comma, e.g. USA
- `count` (whole number): How many companies match

If the task cannot be done for the case you are given (for example, the day or window has not ended, the market was closed, or no data covers it), write `{"refused": "<why>"}` to `answer.json` instead.
